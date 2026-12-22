package com.example.riftlord;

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
            RiftTearVisual.draw(m, buffers, d.rift(), d.yaw(), age, mc.level.getGameTime() + partial, d.state());
        }
        buffers.endBatch(RenderType.debugQuads());
        buffers.endBatch(RenderType.lightning());
        pose.popPose();
    }
}
