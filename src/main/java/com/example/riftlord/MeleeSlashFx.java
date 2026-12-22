package com.example.riftlord;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix4f;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

/** Короткая багровая дуга на попадании обычным ударом. */
final class MeleeSlashFx {
    private record Active(MeleeSlashPayload data, long start) {}
    private static final List<Active> ACTIVE = new ArrayList<>();

    static void add(MeleeSlashPayload payload) {
        var level = Minecraft.getInstance().level;
        if (level != null) ACTIVE.add(new Active(payload, level.getGameTime()));
    }

    static void render(RenderLevelStageEvent event) {
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_PARTICLES) return;
        var mc = Minecraft.getInstance();
        if (mc.level == null) { ACTIVE.clear(); return; }
        long now = mc.level.getGameTime();
        ACTIVE.removeIf(a -> now - a.start() > 5 || now < a.start());
        if (ACTIVE.isEmpty()) return;

        float partial = event.getPartialTick().getGameTimeDeltaPartialTick(false);
        PoseStack pose = event.getPoseStack();
        Vec3 camera = event.getCamera().getPosition();
        pose.pushPose();
        pose.translate(-camera.x, -camera.y, -camera.z);
        Matrix4f matrix = pose.last().pose();
        var buffers = mc.renderBuffers().bufferSource();
        VertexConsumer vc = buffers.getBuffer(RenderType.lightning());

        for (Active active : ACTIVE) {
            float age = now - active.start() + partial;
            float fadeIn = Math.min(1.0f, age / 1.2f);
            float fadeOut = Math.max(0.0f, Math.min(1.0f, (5.0f - age) / 2.8f));
            float fade = fadeIn * fadeOut;
            if (fade <= 0.001f) continue;

            Vec3 forward = active.data().direction().normalize();
            Vec3 side = forward.cross(new Vec3(0, 1, 0));
            if (side.lengthSqr() < 1.0e-5) side = new Vec3(1, 0, 0);
            else side = side.normalize();
            Vec3 up = side.cross(forward).normalize();
            Vec3 center = active.data().center().add(forward.scale(age * 0.035));
            Vec3 previous = null;
            int alpha = (int) (245 * fade);
            for (int i = 0; i <= 18; i++) {
                double t = i / 9.0 - 1.0;
                Vec3 point = center.add(side.scale(t * 0.62))
                        .add(up.scale(0.22 * (1.0 - t * t)))
                        .subtract(forward.scale(Math.abs(t) * 0.10));
                if (previous != null) {
                    DomainRender.line(vc, matrix, previous, point, forward, 0.12 * fade,
                            170, 4, 22, alpha * 3 / 4);
                    DomainRender.line(vc, matrix, previous, point, forward, 0.035 * fade,
                            255, 74, 66, alpha);
                }
                previous = point;
            }
            // Короткий центральный блик, как след от лезвия.
            DomainRender.line(vc, matrix, center.subtract(side.scale(0.22)),
                    center.add(side.scale(0.22)), forward, 0.045 * fade,
                    255, 220, 190, alpha * 4 / 5);
        }
        buffers.endBatch(RenderType.lightning());
        pose.popPose();
    }
}
