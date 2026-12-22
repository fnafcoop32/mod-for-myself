package com.example.riftlord;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.*;
import net.neoforged.neoforge.common.NeoForge;
import java.util.*;

final class PhaseClient {
    private record State(PhasePayload data, long received) {}
    private static final Map<Integer, State> STATES = new HashMap<>();

    static void accept(PhasePayload p) {
        var level = Minecraft.getInstance().level;
        if (level == null || p.state() == 0) STATES.remove(p.entityId());
        else STATES.put(p.entityId(), new State(p, level.getGameTime()));
    }

    private static boolean hidden(int id) {
        State s = STATES.get(id);
        var level = Minecraft.getInstance().level;
        return s != null && level != null && s.data.state() == 2 && level.getGameTime() - s.received < 40;
    }

    private static boolean selfHidden() {
        var player = Minecraft.getInstance().player;
        return player != null && hidden(player.getId());
    }

    static void init() {
        var bus = NeoForge.EVENT_BUS;
        // скрываем модель вместе с бронёй и предметами
        bus.addListener((RenderPlayerEvent.Pre e) -> { if (hidden(e.getEntity().getId())) e.setCanceled(true); });
        bus.addListener((RenderHandEvent e) -> { if (selfHidden()) e.setCanceled(true); });
        bus.addListener((RenderGuiEvent.Post e) -> {
            if (!selfHidden()) return;
            var g = e.getGuiGraphics();
            int w = g.guiWidth(), h = g.guiHeight();
            g.fill(0, 0, w, h, 0x5520080B);
            g.fillGradient(0, 0, w, h / 4, 0xCC160006, 0);
            g.fillGradient(0, h - h / 4, w, h, 0, 0xCC160006);
            State s = STATES.get(Minecraft.getInstance().player.getId());
            if (s.data.state() == 2)
                g.drawCenteredString(Minecraft.getInstance().font,
                        "Изнанка: " + (s.data.ticksLeft() + 19) / 20 + " с", w / 2, 18, 0xFFFF5964);
        });
        bus.addListener(PhaseClient::render);
    }

    /** Рваная вертикальная щель в воздухе. */
    private static void render(RenderLevelStageEvent e) {
        if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_PARTICLES) return;
        var mc = Minecraft.getInstance();
        if (mc.level == null) { STATES.clear(); return; }
        if (STATES.isEmpty()) return;
        float partial = e.getPartialTick().getGameTimeDeltaPartialTick(false);
        var pose = e.getPoseStack();
        Vec3 cam = e.getCamera().getPosition();
        pose.pushPose();
        pose.translate(-cam.x, -cam.y, -cam.z);
        var m = pose.last().pose();
        var buffers = mc.renderBuffers().bufferSource();
        for (State s : STATES.values()) {
            PhasePayload d = s.data;
            float age = mc.level.getGameTime() - s.received + partial;
            float left = d.ticksLeft() - age;
            float k = Math.max(0, Math.min(1, age / 15f));
            double open;
            if (d.state() == 2) {
                // Портал остаётся раскрытым все 30 секунд и медленно пульсирует.
                open = 0.92 + 0.06 * Math.sin((mc.level.getGameTime() + partial) * 0.18);
            } else if (d.state() == 3) {
                // При выходе разлом схлопывается, а не раскрывается заново.
                open = 1.0 - k;
            } else {
                open = Math.sin(Math.min(1, k * 1.1) * Math.PI * 0.75);
            }
            Vec3 side = Vec3.directionFromRotation(0, d.yaw() + 90);
            Vec3[] left_ = new Vec3[9], right = new Vec3[9];
            for (int i = 0; i < 9; i++) {
                double y = (i - 4) / 4.0;
                double pulse = d.state() == 2 ? 1.0 + 0.06 * Math.sin(i * 1.7 + age * 0.22) : 1.0;
                double half = 0.95 * open * pulse * (1 - y * y);
                double jag = Math.sin(i * 7.3 + age * 0.34) * 0.15 * (1 - y * y);
                Vec3 mid = d.rift().add(0, y * 1.7, 0).add(side.scale(jag));
                left_[i] = mid.subtract(side.scale(half));
                right[i] = mid.add(side.scale(half));
            }
            VertexConsumer dark = buffers.getBuffer(RenderType.debugQuads());
            for (int i = 0; i < 8; i++)
                DomainRender.quad(dark, m, left_[i], right[i], right[i + 1], left_[i + 1], 18, 0, 5, 248);
            buffers.endBatch(RenderType.debugQuads());
            VertexConsumer glow = buffers.getBuffer(RenderType.lightning());
            for (Vec3[] edge : new Vec3[][]{left_, right})
                for (int i = 0; i < 8; i++) {
                    DomainRender.line(glow, m, edge[i], edge[i + 1], side, 0.13, 165, 0, 18, 205);
                    DomainRender.line(glow, m, edge[i], edge[i + 1], side, 0.035, 255, 42, 48, 255);
                }
            buffers.endBatch(RenderType.lightning());
        }
        pose.popPose();
    }
}
