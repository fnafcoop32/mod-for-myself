package com.example.riftlord;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix4f;

import java.util.ArrayList;
import java.util.List;

/**
 * Client-side procedural VFX for Rift Lord.
 *
 * The slash is rendered as several animated ribbons instead of one flat
 * lightning quad: a dark crimson outer halo, a saturated red body, a hot core,
 * and irregular fracture filaments. Geometry is generated every frame, so
 * there are no external texture dependencies.
 */
final class SlashFx {
    private record Active(FxPayload fx, long start, long seed) {}
    private static final List<Active> LIST = new ArrayList<>();

    private SlashFx() {}

    static void add(FxPayload fx) {
        var level = Minecraft.getInstance().level;
        if (level != null) {
            long seed = Double.doubleToLongBits(fx.start().x * 31.0
                    + fx.start().y * 17.0 + fx.start().z * 13.0)
                    ^ level.getGameTime();
            LIST.add(new Active(fx, level.getGameTime(), seed));
        }
    }

    private static int life(FxPayload fx) {
        return (int) Math.ceil(fx.range() / (fx.big() ? 4 : 3)) + 7;
    }

    static void render(RenderLevelStageEvent e) {
        if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_PARTICLES) return;

        var mc = Minecraft.getInstance();
        if (mc.level == null) {
            LIST.clear();
            return;
        }

        float partial = e.getPartialTick().getGameTimeDeltaPartialTick(false);
        long now = mc.level.getGameTime();
        LIST.removeIf(a -> now - a.start >= life(a.fx) || now < a.start);
        if (LIST.isEmpty()) return;

        PoseStack pose = e.getPoseStack();
        Vec3 camera = e.getCamera().getPosition();
        pose.pushPose();
        pose.translate(-camera.x, -camera.y, -camera.z);
        Matrix4f matrix = pose.last().pose();

        var buffers = mc.renderBuffers().bufferSource();
        VertexConsumer vc = buffers.getBuffer(RenderType.lightning());

        for (Active active : LIST) {
            FxPayload fx = active.fx;
            float age = now - active.start + partial;
            float duration = life(fx);
            float progress = clamp(age / duration, 0, 1);
            float fadeIn = smooth(clamp(age / 1.6f, 0, 1));
            float fadeOut = 1.0f - smooth(clamp((age - (duration - 3.5f)) / 3.5f, 0, 1));
            float alpha = fadeIn * fadeOut;

            Vec3 forward = fx.dir().normalize();
            Vec3 side = forward.cross(new Vec3(0, 1, 0));
            if (side.lengthSqr() < 1.0e-4) side = new Vec3(1, 0, 0);
            else side = side.normalize();
            Vec3 up = side.cross(forward).normalize();

            double travel = Math.min(fx.range(), age * (fx.big() ? 4.0 : 3.0));
            Vec3 center = fx.start().add(forward.scale(travel));
            double baseWidth = (fx.big() ? 5.2 : fx.tilt() != 0 ? 2.15 : 1.55)
                    * Math.min(1.0, 0.22 + travel / 5.0);
            double pulse = 0.88 + 0.12 * Math.sin(age * 1.35);
            double width = baseWidth * pulse;

            // Three nested ribbons create a dark edge, red body and incandescent core.
            ribbon(vc, matrix, center, side, up, forward, width * 1.10,
                    fx.big() ? 1.05 : 0.62, 90, 0, 12, (int)(145 * alpha), age, active.seed);
            ribbon(vc, matrix, center, side, up, forward, width * 0.83,
                    fx.big() ? 0.66 : 0.39, 205, 8, 28, (int)(220 * alpha), age, active.seed + 11);
            ribbon(vc, matrix, center, side, up, forward, width * 0.56,
                    fx.big() ? 0.28 : 0.18, 255, 54, 65, (int)(245 * alpha), age, active.seed + 23);
            ribbon(vc, matrix, center, side, up, forward, width * 0.25,
                    fx.big() ? 0.12 : 0.085, 255, 190, 175, (int)(220 * alpha), age, active.seed + 37);

            // Fracture filaments crawl along the slash and flicker independently.
            int branches = fx.big() ? 13 : 7;
            for (int i = 0; i < branches; i++) {
                double seed = noise(active.seed, i);
                double t = -0.88 + 1.76 * (i / (double)Math.max(1, branches - 1));
                Vec3 root = slashPoint(center, side, forward, t, width);
                double sign = (i % 2 == 0) ? 1 : -1;
                double length = width * (0.20 + 0.25 * seed);
                Vec3 tip = root.add(up.scale(sign * length))
                        .add(side.scale((seed - 0.5) * width * 0.30))
                        .add(forward.scale(-length * 0.22));
                Vec3 mid = root.lerp(tip, 0.55)
                        .add(side.scale((noise(active.seed + 3, i) - 0.5) * length));
                int flicker = (int)(alpha * (125 + 100 * Math.abs(Math.sin(age * 2.4 + i))));
                line(vc, matrix, root, mid, width * 0.026, 255, 28, 48, flicker);
                line(vc, matrix, mid, tip, width * 0.016, 255, 110, 100, flicker);
            }

            // A short afterimage trails behind the moving cut.
            for (int ghost = 1; ghost <= 2; ghost++) {
                Vec3 ghostCenter = center.subtract(forward.scale(ghost * (fx.big() ? 0.72 : 0.48)));
                float ghostAlpha = alpha * (0.22f / ghost);
                ribbon(vc, matrix, ghostCenter, side, up, forward, width * (1.0 - ghost * 0.12),
                        0.22, 130, 0, 20, (int)(100 * ghostAlpha), age, active.seed + ghost * 101);
            }
        }

        buffers.endBatch(RenderType.lightning());
        pose.popPose();
    }

    private static Vec3 slashPoint(Vec3 center, Vec3 side, Vec3 forward, double t, double width) {
        // Curved blade silhouette with a slight forward hook at both tips.
        return center.add(side.scale(t * width))
                .subtract(forward.scale(t * t * width * 0.58));
    }

    private static void ribbon(VertexConsumer vc, Matrix4f matrix, Vec3 center,
                               Vec3 side, Vec3 up, Vec3 forward, double width,
                               double thickness, int r, int g, int b, int a,
                               float age, long seed) {
        if (a <= 0) return;
        final int segments = 22;
        for (int i = 0; i < segments; i++) {
            double t0 = i / 11.0 - 1.0;
            double t1 = (i + 1) / 11.0 - 1.0;
            double n0 = (noise(seed, i) - 0.5) * width * 0.055;
            double n1 = (noise(seed, i + 1) - 0.5) * width * 0.055;
            Vec3 o0 = slashPoint(center, side, forward, t0, width).add(up.scale(n0));
            Vec3 o1 = slashPoint(center, side, forward, t1, width).add(up.scale(n1));
            Vec3 i0 = o0.subtract(forward.scale(thickness * (1 - t0 * t0)));
            Vec3 i1 = o1.subtract(forward.scale(thickness * (1 - t1 * t1)));
            quad(vc, matrix, o0, o1, i1, i0, r, g, b, a);
            quad(vc, matrix, i0, i1, o1, o0, r, g, b, a);
        }
    }

    private static void line(VertexConsumer vc, Matrix4f matrix, Vec3 from, Vec3 to,
                             double thickness, int r, int g, int b, int a) {
        Vec3 axis = to.subtract(from);
        if (axis.lengthSqr() < 1.0e-8 || a <= 0) return;
        Vec3 view = axis.cross(new Vec3(0, 1, 0));
        if (view.lengthSqr() < 1.0e-5) view = axis.cross(new Vec3(1, 0, 0));
        view = view.normalize().scale(thickness);
        quad(vc, matrix, from.add(view), to.add(view), to.subtract(view), from.subtract(view), r, g, b, a);
        quad(vc, matrix, from.subtract(view), to.subtract(view), to.add(view), from.add(view), r, g, b, a);
    }

    private static void quad(VertexConsumer vc, Matrix4f matrix, Vec3 a, Vec3 b,
                             Vec3 c, Vec3 d, int r, int g, int bl, int alpha) {
        vertex(vc, matrix, a, r, g, bl, alpha);
        vertex(vc, matrix, b, r, g, bl, alpha);
        vertex(vc, matrix, c, r, g, bl, alpha);
        vertex(vc, matrix, d, r, g, bl, alpha);
    }

    private static void vertex(VertexConsumer vc, Matrix4f matrix, Vec3 p,
                               int r, int g, int b, int a) {
        vc.addVertex(matrix, (float)p.x, (float)p.y, (float)p.z).setColor(r, g, b, a);
    }

    private static double noise(long seed, int index) {
        double x = Math.sin(seed * 0.0000001 + index * 127.1) * 43758.5453;
        return x - Math.floor(x);
    }

    private static float smooth(float x) { return x * x * (3 - 2 * x); }
    private static float clamp(float x, float min, float max) { return Math.max(min, Math.min(max, x)); }
}
