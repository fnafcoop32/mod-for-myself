package com.example.riftlord;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;

/** One shared jagged tear mesh for the Phase ability and natural world rifts. */
final class RiftTearVisual {
    private RiftTearVisual() {}

    static void draw(Matrix4f matrix, MultiBufferSource buffers, Vec3 center,
                     float yaw, float age, float worldTime, int stage) {
        Vec3 side = Vec3.directionFromRotation(0, yaw + 90);
        double open;
        if (stage == 2 || stage == 4) {
            open = (stage == 4 ? 1.0 : 0.92) + (stage == 4 ? 0.10 : 0.06) * Math.sin(worldTime * (stage == 4 ? 0.24 : 0.18));
        } else if (stage == 3) {
            open = 1.0 - Math.max(0.0, Math.min(1.0, age / 15.0));
        } else {
            open = Math.sin(Math.min(1.0, Math.max(0.0, age / 15.0) * 1.1) * Math.PI * 0.75);
        }

        Vec3[] left = new Vec3[9];
        Vec3[] right = new Vec3[9];
        for (int i = 0; i < 9; i++) {
            double y = (i - 4) / 4.0;
            double pulse = stage == 2 ? 1.0 + 0.06 * Math.sin(i * 1.7 + age * 0.22) : 1.0;
            double half = (stage == 4 ? 1.08 : 0.95) * open * pulse * (1.0 - y * y);
            double jag = Math.sin(i * 7.3 + age * 0.34) * 0.15 * (1.0 - y * y);
            Vec3 mid = center.add(0, y * 1.7, 0).add(side.scale(jag));
            left[i] = mid.subtract(side.scale(half));
            right[i] = mid.add(side.scale(half));
        }

        VertexConsumer dark = buffers.getBuffer(RenderType.debugQuads());
        for (int i = 0; i < 8; i++) {
            DomainRender.quad(dark, matrix, left[i], right[i], right[i + 1], left[i + 1],
                    18, 0, 5, 248);
        }

        VertexConsumer glow = buffers.getBuffer(RenderType.lightning());
        for (Vec3[] edge : new Vec3[][]{left, right}) {
            for (int i = 0; i < 8; i++) {
                if (stage == 4) {
                    DomainRender.line(glow, matrix, edge[i], edge[i + 1], side, 0.19,
                            95, 0, 145, 210);
                    DomainRender.line(glow, matrix, edge[i], edge[i + 1], side, 0.075,
                            210, 8, 92, 250);
                    DomainRender.line(glow, matrix, edge[i], edge[i + 1], side, 0.028,
                            255, 86, 116, 255);
                } else {
                    DomainRender.line(glow, matrix, edge[i], edge[i + 1], side, 0.13,
                            165, 0, 18, 205);
                    DomainRender.line(glow, matrix, edge[i], edge[i + 1], side, 0.035,
                            255, 42, 48, 255);
                }
            }
        }
        if (stage == 4) {
            // High-risk rifts carry a second, violet-red crack across the dark centre.
            for (int i = 1; i < 8; i += 2) {
                Vec3 a = left[i].lerp(right[i], 0.42);
                Vec3 b = left[i + 1].lerp(right[i + 1], 0.58);
                DomainRender.line(glow, matrix, a, b, side, 0.045, 255, 28, 112, 220);
            }
        }
    }
}
