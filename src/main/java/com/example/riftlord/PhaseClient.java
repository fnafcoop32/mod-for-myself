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
        return s != null && level != null && s.data.state() != 1 && level.getGameTime() - s.received < 40;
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
            g.fill(0, 0, w, h, 0x55200830);
            g.fillGradient(0, 0, w, h / 4, 0xCC10001A, 0);
            g.fillGradient(0, h - h / 4, w, h, 0, 0xCC10001A);
            State s = STATES.get(Minecraft.getInstance().player.getId());
            if (s.data.state() == 2)
                g.drawCenteredString(Minecraft.getInstance().font,
                        "Изнанка: " + (s.data.ticksLeft() + 19) / 20 + " с", w / 2, 18, 0xFFE0B0FF);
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
            if (d.state() == 2) continue;
            float left = d.ticksLeft() - (mc.level.getGameTime() - s.received + partial);
            float k = Math.max(0, Math.min(1, 1 - left / 15f));
            double open = Math.sin(Math.min(1, k * 1.1) * Math.PI * 0.75);
            Vec3 side = Vec3.directionFromRotation(0, d.yaw() + 90);
            Vec3[] left_ = new Vec3[9], right = new Vec3[9];
            for (int i = 0; i < 9; i++) {
                double y = (i - 4) / 4.0;
                double half = 0.9 * open * (1 - y * y);
                double jag = Math.sin(i * 7.3 + k * 9) * 0.12 * (1 - y * y);
                Vec3 mid = d.rift().add(0, y * 1.7, 0).add(side.scale(jag));
                left_[i] = mid.subtract(side.scale(half));
                right[i] = mid.add(side.scale(half));
            }
            VertexConsumer dark = buffers.getBuffer(RenderType.debugQuads());
            for (int i = 0; i < 8; i++)
                DomainRender.quad(dark, m, left_[i], right[i], right[i + 1], left_[i + 1], 12, 0, 22, 245);
            buffers.endBatch(RenderType.debugQuads());
            VertexConsumer glow = buffers.getBuffer(RenderType.lightning());
            for (Vec3[] edge : new Vec3[][]{left_, right})
                for (int i = 0; i < 8; i++) {
                    DomainRender.line(glow, m, edge[i], edge[i + 1], side, 0.11, 150, 20, 220, 170);
                    DomainRender.line(glow, m, edge[i], edge[i + 1], side, 0.03, 255, 170, 220, 255);
                }
            buffers.endBatch(RenderType.lightning());
        }
        pose.popPose();
    }
}
