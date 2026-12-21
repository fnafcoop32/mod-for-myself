package com.example.riftlord;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix4f;
import java.util.*;

final class SlashFx {
    private record Active(FxPayload fx, long start) {}
    private static final List<Active> LIST = new ArrayList<>();

    static void add(FxPayload fx) {
        var level = Minecraft.getInstance().level;
        if (level != null) LIST.add(new Active(fx, level.getGameTime()));
    }

    private static int life(FxPayload fx) {
        return (int) Math.ceil(fx.range() / (fx.big() ? 4 : 3)) + 4;
    }

    static void render(RenderLevelStageEvent e) {
        if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_PARTICLES) return;
        var mc = Minecraft.getInstance();
        if (mc.level == null) { LIST.clear(); return; }
        float partial = e.getPartialTick().getGameTimeDeltaPartialTick(false);
        long now = mc.level.getGameTime();
        LIST.removeIf(a -> now - a.start >= life(a.fx) || now < a.start);
        if (LIST.isEmpty()) return;

        PoseStack pose = e.getPoseStack();
        Vec3 cam = e.getCamera().getPosition();
        pose.pushPose();
        pose.translate(-cam.x, -cam.y, -cam.z);
        Matrix4f m = pose.last().pose();
        var buffers = mc.renderBuffers().bufferSource();
        VertexConsumer vc = buffers.getBuffer(RenderType.lightning());

        for (Active a : LIST) {
            FxPayload fx = a.fx;
            float age = now - a.start + partial;
            double dist = Math.min(fx.range(), age * (fx.big() ? 4 : 3));
            float fade = Math.max(0, Math.min(1, (life(fx) - age) / 4));
            int alpha = (int) (255 * fade);
            Vec3 f = fx.dir().normalize();
            Vec3 side = f.cross(new Vec3(0, 1, 0));
            side = side.lengthSqr() < 1e-4 ? new Vec3(1, 0, 0) : side.normalize();
            Vec3 up = side.cross(f);
            double roll = fx.tilt() == 0 ? 0.25 : fx.tilt() * 0.8;
            Vec3 across = side.scale(Math.cos(roll)).add(up.scale(Math.sin(roll)));
            Vec3 center = fx.start().add(f.scale(dist));

            if (!fx.big() && fx.tilt() == 0) {
                // Default Slash: широкая раскрывающаяся дуга, увеличенная для вида от первого лица.
                double progress = Math.min(1.0, dist / 8.0);
                double ease = progress * progress * (3.0 - 2.0 * progress);
                double pulse = 0.96 + 0.04 * Math.sin(age * 1.35);
                double w = (2.8 + 2.0 * ease) * pulse;
                arc(vc, m, center, across, f, w * 1.13, 1.25, 100, 4, 15, alpha / 3);
                arc(vc, m, center, across, f, w, 0.82, 205, 8, 28, alpha * 3 / 4);
                arc(vc, m, center, across, f, w * 0.91, 0.32, 255, 48, 34, alpha);
                arc(vc, m, center, across, f, w * 0.76, 0.12, 255, 210, 185, alpha * 4 / 5);
            } else if (!fx.big()) {
                // Double Slash: две увеличенные дуги с разными наклонами.
                double w = 3.6 * Math.min(1, 0.35 + dist / 6);
                arc(vc, m, center, across, f, w * 1.12, 1.0, 95, 0, 15, alpha / 3);
                arc(vc, m, center, across, f, w, 0.55, 235, 18, 30, alpha * 3 / 4);
                arc(vc, m, center, across, f, w * 0.9, 0.2, 255, 100, 80, alpha);
            } else {
                // Space Slash: массивный пространственный разрез.
                double w = 8.5 * Math.min(1, 0.35 + dist / 9);
                arc(vc, m, center, across, f, w * 1.12, 2.0, 35, 0, 12, alpha / 2);
                arc(vc, m, center, across, f, w, 1.15, 155, 8, 38, alpha * 3 / 4);
                arc(vc, m, center, across, f, w * 0.92, 0.55, 255, 30, 55, alpha);
                arc(vc, m, center, across, f, w * 0.78, 0.2, 255, 190, 210, alpha * 4 / 5);
            }
        }
        buffers.endBatch(RenderType.lightning());
        pose.popPose();
    }

    private static void arc(VertexConsumer vc, Matrix4f m, Vec3 c, Vec3 across, Vec3 f,
                            double w, double thick, int r, int g, int b, int a) {
        for (int i = 0; i < 24; i++) {
            double t0 = i / 12.0 - 1, t1 = (i + 1) / 12.0 - 1;
            Vec3 o0 = c.add(across.scale(t0 * w)).subtract(f.scale(t0 * t0 * w * 0.58));
            Vec3 o1 = c.add(across.scale(t1 * w)).subtract(f.scale(t1 * t1 * w * 0.58));
            Vec3 i0 = o0.subtract(f.scale(thick * (1 - t0 * t0)));
            Vec3 i1 = o1.subtract(f.scale(thick * (1 - t1 * t1)));
            for (Vec3 v : new Vec3[]{o0, o1, i1, i0, i0, i1, o1, o0})
                vc.addVertex(m, (float) v.x, (float) v.y, (float) v.z).setColor(r, g, b, a);
        }
    }
}
