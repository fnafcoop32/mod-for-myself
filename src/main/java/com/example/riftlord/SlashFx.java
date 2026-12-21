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
                // Обычный Slash: широкая дуга с динамическим раскрытием.
                // Это только клиентская геометрия; параметры атаки на сервере не меняются.
                double progress = Math.min(1.0, dist / 7.0);
                double ease = progress * progress * (3.0 - 2.0 * progress);
                double pulse = 0.96 + 0.04 * Math.sin(age * 1.35);
                double w = (1.45 + 1.85 * ease) * pulse;

                arc(vc, m, center, across, f, w * 1.12, 1.05, 105, 5, 18, alpha / 3);
                arc(vc, m, center, across, f, w, 0.72, 205, 12, 32, alpha * 3 / 4);
                arc(vc, m, center, across, f, w * 0.91, 0.27, 255, 54, 38, alpha);
                arc(vc, m, center, across, f, w * 0.76, 0.095, 255, 205, 178, alpha * 4 / 5);
            } else {
                // Прежний стиль для Double Slash и Space Slash.
                double w = (fx.big() ? 5 : 2) * Math.min(1, 0.25 + dist / 5);
                if (fx.big()) {
                    arc(vc, m, center, across, f, w, 1.4, 130, 40, 255, alpha / 2);
                    arc(vc, m, center, across, f, w * 0.95, 0.45, 235, 220, 255, alpha);
                } else {
                    arc(vc, m, center, across, f, w, 0.7, 255, 60, 20, alpha / 2);
                    arc(vc, m, center, across, f, w * 0.9, 0.22, 255, 220, 140, alpha);
                }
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
