package com.example.riftlord;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;

/** Купол, трещины, красное солнце, ударная волна и частицы: всё рисуется на клиенте. */
final class DomainRender {
    private static final double R = CrimsonDimension.RADIUS;

    static void draw(Matrix4f m, Vec3 c, float age) {
        Minecraft mc = Minecraft.getInstance();
        var buffers = mc.renderBuffers().bufferSource();
        double rise = Math.max(0, Math.min(1, (age - 40) / 40.0));
        if (rise > 0) {
            VertexConsumer dark = buffers.getBuffer(RenderType.debugQuads());
            for (int i = 0; i < 40; i++)
                for (int j = 0; j < 12; j++) {
                    double a0 = i * Math.PI / 20, a1 = (i + 1) * Math.PI / 20;
                    double b0 = j * Math.PI / 24 * rise, b1 = (j + 1) * Math.PI / 24 * rise;
                    quad(dark, m, dome(c, a0, b0, R), dome(c, a1, b0, R), dome(c, a1, b1, R), dome(c, a0, b1, R),
                            14, 2, 6, 238);
                }
            buffers.endBatch(RenderType.debugQuads());
        }
        VertexConsumer glow = buffers.getBuffer(RenderType.lightning());
        int pulse = (int) (170 + 60 * Math.sin(age * 0.12));
        // трещины на куполе
        for (int s = 0; s < 10 && rise > 0; s++) {
            Vec3 last = dome(c, s * Math.PI / 5, 0, R - 0.3);
            for (int k = 1; k <= 14; k++) {
                double b = k * Math.PI / 32 * rise;
                Vec3 next = dome(c, s * Math.PI / 5 + Math.sin(k * 2.3 + s) * 0.09, b, R - 0.3);
                line(glow, m, last, next, new Vec3(0, 0, 0.0).add(next.subtract(c).cross(next.subtract(last)).normalize()),
                        0.22, 210, 8, 24, pulse);
                last = next;
            }
        }
        // светящиеся трещины на полу разбегаются от центра
        double spread = Math.min(1, age / 70.0) * (R - 1);
        for (int s = 0; s < 8; s++) {
            Vec3 last = c.add(0, 0.04, 0);
            for (double d = 3; d <= spread; d += 3) {
                double a = s * Math.PI / 4 + Math.sin(d * 0.7 + s) * 0.07;
                Vec3 next = c.add(Math.cos(a) * d, 0.04, Math.sin(a) * d);
                Vec3 side = next.subtract(last).cross(new Vec3(0, 1, 0)).normalize();
                line(glow, m, last, next, side, 0.14, 255, 20, 30, pulse);
                last = next;
            }
        }
        // ударная волна при запечатывании
        float wave = (age - 78) / 16f;
        if (wave >= 0 && wave < 1) ring(glow, m, c.add(0, 0.6, 0), R * wave, 2.5, (int) (255 * (1 - wave)));
        // красное солнце в зените
        if (rise >= 1) {
            Vec3 top = c.add(0, R - 4, 0);
            for (int i = 0; i < 32; i++) {
                double a0 = i * Math.PI / 16, a1 = (i + 1) * Math.PI / 16;
                Vec3 p0 = top.add(Math.cos(a0) * 7, 0, Math.sin(a0) * 7);
                Vec3 p1 = top.add(Math.cos(a1) * 7, 0, Math.sin(a1) * 7);
                quad(glow, m, top, p0, p1, top, 230, 25, 25, 200);
            }
            ring(glow, m, top, 8 + Math.sin(age * 0.08), 0.6, 160);
        }
        // вращающиеся кольца рун на полу
        if (age > 60) {
            for (int k = 0; k < 3; k++) {
                double radius = 8 + k * 14, turn = age * 0.006 * (k % 2 == 0 ? 1 : -1);
                ring(glow, m, c.add(0, 0.05 + k * 0.005, 0), radius, 0.18, 150);
                ring(glow, m, c.add(0, 0.05 + k * 0.005, 0), radius + 1.2, 0.08, 120);
                for (int i = 0; i < 12 + k * 8; i++) {
                    double a = turn + i * Math.PI * 2 / (12 + k * 8);
                    Vec3 in = c.add(Math.cos(a) * radius, 0.06, Math.sin(a) * radius);
                    Vec3 out = c.add(Math.cos(a + 0.05) * (radius + 1.2), 0.06, Math.sin(a + 0.05) * (radius + 1.2));
                    line(glow, m, in, out, out.subtract(in).cross(new Vec3(0, 1, 0)).normalize(), 0.09, 255, 40, 60, 170);
                }
            }
        }
        buffers.endBatch(RenderType.lightning());
        if (rise >= 1) shards(buffers, m, c, age);
    }

    /** Огромные чёрные обломки, медленно парящие по периметру. */
    private static void shards(net.minecraft.client.renderer.MultiBufferSource.BufferSource buffers,
                               Matrix4f m, Vec3 c, float age) {
        VertexConsumer dark = buffers.getBuffer(RenderType.debugQuads());
        for (int i = 0; i < 14; i++) {
            double a = i * Math.PI / 7 + age * 0.0015;
            Vec3 p = c.add(Math.cos(a) * (R - 9), 9 + (i * 7) % 16 + Math.sin(age * 0.03 + i), Math.sin(a) * (R - 9));
            Vec3 up = new Vec3(Math.sin(i) * 1.2, 4 + i % 3, Math.cos(i) * 1.2);
            Vec3 side = new Vec3(-Math.sin(a), 0, Math.cos(a)).scale(1.1);
            quad(dark, m, p.add(up), p.add(side), p.subtract(up), p.subtract(side), 8, 4, 10, 255);
        }
        buffers.endBatch(RenderType.debugQuads());
        VertexConsumer glow = buffers.getBuffer(RenderType.lightning());
        for (int i = 0; i < 14; i++) {
            double a = i * Math.PI / 7 + age * 0.0015;
            Vec3 p = c.add(Math.cos(a) * (R - 9.2), 9 + (i * 7) % 16 + Math.sin(age * 0.03 + i), Math.sin(a) * (R - 9.2));
            Vec3 up = new Vec3(Math.sin(i) * 1.2, 4 + i % 3, Math.cos(i) * 1.2);
            line(glow, m, p.add(up), p.subtract(up), new Vec3(-Math.sin(a), 0, Math.cos(a)), 0.09, 255, 30, 55, 210);
        }
        buffers.endBatch(RenderType.lightning());
    }

    static void particles(Vec3 c) {
        var mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null || mc.player.position().distanceToSqr(c) > R * R) return;
        var random = mc.level.random;
        for (int i = 0; i < 6; i++) {
            double x = mc.player.getX() + (random.nextDouble() - 0.5) * 24;
            double z = mc.player.getZ() + (random.nextDouble() - 0.5) * 24;
            mc.level.addParticle(ParticleTypes.ASH, x, c.y + 2 + random.nextDouble() * 10, z, 0, -0.04, 0);
            if (i % 2 == 0)
                mc.level.addParticle(CrimsonDimension.scarletDust(0.8f), x, c.y + 0.2, z, 0, 0.08, 0);
        }
    }

    private static Vec3 dome(Vec3 c, double a, double b, double r) {
        return c.add(Math.cos(b) * Math.cos(a) * r, Math.sin(b) * r, Math.cos(b) * Math.sin(a) * r);
    }

    static void ring(VertexConsumer vc, Matrix4f m, Vec3 c, double r, double width, int alpha) {
        for (int i = 0; i < 64; i++) {
            double a0 = i * Math.PI / 32, a1 = (i + 1) * Math.PI / 32;
            quad(vc, m, c.add(Math.cos(a0) * r, 0, Math.sin(a0) * r), c.add(Math.cos(a1) * r, 0, Math.sin(a1) * r),
                    c.add(Math.cos(a1) * (r + width), 0, Math.sin(a1) * (r + width)),
                    c.add(Math.cos(a0) * (r + width), 0, Math.sin(a0) * (r + width)), 255, 30, 40, alpha);
        }
    }

    static void line(VertexConsumer vc, Matrix4f m, Vec3 a, Vec3 b, Vec3 side, double w,
                     int r, int g, int bl, int alpha) {
        Vec3 o = side.scale(w);
        quad(vc, m, a.subtract(o), a.add(o), b.add(o), b.subtract(o), r, g, bl, alpha);
    }

    /** Квад с обеих сторон. */
    static void quad(VertexConsumer vc, Matrix4f m, Vec3 a, Vec3 b, Vec3 c, Vec3 d,
                     int r, int g, int bl, int alpha) {
        for (Vec3 v : new Vec3[]{a, b, c, d, d, c, b, a})
            vc.addVertex(m, (float) v.x, (float) v.y, (float) v.z).setColor(r, g, bl, alpha);
    }
}
