package com.example.riftlord;

import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.*;
import net.minecraft.client.model.geom.builders.*;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.*;
import net.minecraft.client.renderer.entity.layers.EyesLayer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;

/** Модели, свечение и анимации существ разлома. */
final class RiftMobClientModels {
    private RiftMobClientModels() {}

    private static ModelLayerLocation layer(String name) {
        return new ModelLayerLocation(ResourceLocation.fromNamespaceAndPath(RiftLord.ID, name), "main");
    }

    private static ResourceLocation texture(String name) {
        return ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "textures/entity/" + name + ".png");
    }

    private static <T extends LivingEntity, M extends EntityModel<T>> RenderLayer<T, M> glow(
            RenderLayerParent<T, M> parent, String name) {
        RenderType type = RenderType.eyes(texture(name + "_glow"));
        return new EyesLayer<T, M>(parent) {
            @Override public RenderType renderType() { return type; }
        };
    }

    /** Моб вырастает из щели в пространстве. */
    private static void emerge(LivingEntity e, float partial, com.mojang.blaze3d.vertex.PoseStack pose,
                               net.minecraft.client.renderer.MultiBufferSource buffers) {
        float k = Math.min(1f, (e.tickCount + partial) / RiftMonster.EMERGE);
        if (k >= 1) return;
        float open = Mth.sin(k * Mth.PI), h = e.getBbHeight() * 1.2f, w = e.getBbWidth() * 0.9f * open;
        var vc = buffers.getBuffer(RenderType.lightning());
        var matrix = pose.last().pose();
        for (int i = 0; i < 4; i++) {
            double a = i * Math.PI / 4;
            var side = new net.minecraft.world.phys.Vec3(Math.cos(a) * w, 0, Math.sin(a) * w);
            var mid = new net.minecraft.world.phys.Vec3(0, h / 2, 0);
            var top = mid.add(0, h / 2 * open + 0.2, 0);
            var bottom = mid.add(0, -h / 2 * open - 0.2, 0);
            DomainRender.quad(vc, matrix, top, mid.add(side), bottom, mid.subtract(side), 150, 15, 90, 70);
        }
    }

    static class RiftModel<T extends LivingEntity> extends HierarchicalModel<T> {
        private final ModelPart root;
        RiftModel(ModelPart root) { this.root = root; }
        @Override public ModelPart root() { return root; }

        private ModelPart part(String name) { return getAnyDescendantWithName(name).orElse(null); }

        @Override
        public void setupAnim(T entity, float swing, float amount, float age, float yaw, float pitch) {
            root.getAllParts().forEach(ModelPart::resetPose);
            ModelPart head = part("head"), right = part("right_arm"), left = part("left_arm");
            ModelPart rightLeg = part("right_leg"), leftLeg = part("left_leg");
            ModelPart orbit = part("orbit"), cape = part("cape");
            float breathe = Mth.sin(age * 0.08f);
            head.yRot = yaw * Mth.DEG_TO_RAD;
            head.xRot = pitch * Mth.DEG_TO_RAD;
            float step = Mth.cos(swing * 0.6f) * amount;
            right.xRot = -step * 0.6f;
            left.xRot = step * 0.6f;
            right.zRot = 0.07f + breathe * 0.04f;
            left.zRot = -right.zRot;
            if (rightLeg != null) {
                rightLeg.xRot = step;
                leftLeg.xRot = -step;
            }
            if (orbit != null) { // маг парит, осколки вращаются
                root.getAllParts().forEach(p -> { if (p != root) p.y += breathe * 0.12f; });
                orbit.yRot = age * 0.05f;
                right.xRot = -0.5f + breathe * 0.15f;
                left.xRot = -0.5f - breathe * 0.15f;
            }
            if (cape != null) cape.xRot = 0.12f + amount * 0.8f + breathe * 0.05f;
            if (entity instanceof RiftMonster mob && mob.windingUp()) { // телеграф: оружие поднято и дрожит
                right.xRot = -2.6f + Mth.sin(age * 1.7f) * 0.08f;
                left.xRot = -2.2f - Mth.sin(age * 1.7f) * 0.08f;
            }
            if (attackTime > 0) { // тяжёлый замах сверху вниз
                float hit = Mth.sin(Mth.sqrt(attackTime) * Mth.PI);
                right.xRot = -2.4f * hit;
                left.xRot = -0.9f * hit;
                part("body").yRot = 0.25f * hit;
            }
        }
    }

    static final class MageModel extends RiftModel<RiftMobs.RiftMage> {
        static final ModelLayerLocation LAYER = layer("rift_mage");
        MageModel(ModelPart root) { super(root); }
        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition r = mesh.getRoot();
            r.addOrReplaceChild("body", CubeListBuilder.create()
                    .texOffs(68, 0).addBox(-4f, 1f, -2f, 8f, 11f, 4f)
                    .texOffs(44, 29).addBox(-5f, 0f, -3f, 10f, 3f, 6f)
                    .texOffs(0, 17).addBox(-5f, 11f, -3f, 10f, 6f, 6f)
                    .texOffs(32, 17).addBox(-6f, 17f, -4f, 12f, 4f, 8f),
                    PartPose.offset(0f, 0f, 0f));
            r.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(36, 0).addBox(-4f, -8f, -4f, 8f, 8f, 8f)
                    .texOffs(72, 17).addBox(-5f, -10f, -4f, 10f, 2f, 9f)
                    .texOffs(0, 0).addBox(-5f, -8f, -3f, 1f, 9f, 8f)
                    .texOffs(18, 0).addBox(4f, -8f, -3f, 1f, 9f, 8f)
                    .texOffs(92, 29).addBox(-2f, -12f, 0f, 4f, 2f, 5f),
                    PartPose.offset(0f, 0f, 0f));
            r.addOrReplaceChild("right_arm", CubeListBuilder.create()
                    .texOffs(92, 0).addBox(-3f, -2f, -2f, 3f, 9f, 4f)
                    .texOffs(0, 29).addBox(-4f, 6f, -3f, 5f, 5f, 6f)
                    .texOffs(8, 40).addBox(-2f, 11f, -1f, 2f, 3f, 2f),
                    PartPose.offset(-6f, 2f, 0f));
            r.addOrReplaceChild("left_arm", CubeListBuilder.create()
                    .texOffs(106, 0).addBox(0f, -2f, -2f, 3f, 9f, 4f)
                    .texOffs(22, 29).addBox(-1f, 6f, -3f, 5f, 5f, 6f)
                    .texOffs(16, 40).addBox(0f, 11f, -1f, 2f, 3f, 2f),
                    PartPose.offset(6f, 2f, 0f));
            r.addOrReplaceChild("orbit", CubeListBuilder.create()
                    .texOffs(76, 29).addBox(-13f, -7f, -1f, 2f, 7f, 2f)
                    .texOffs(84, 29).addBox(11f, -5f, -1f, 2f, 7f, 2f)
                    .texOffs(110, 29).addBox(-1f, -17f, 3f, 2f, 5f, 2f)
                    .texOffs(118, 29).addBox(-10f, 9f, 4f, 2f, 4f, 2f)
                    .texOffs(0, 40).addBox(8f, 10f, 4f, 2f, 4f, 2f),
                    PartPose.offset(0f, 0f, 0f));
            return LayerDefinition.create(mesh, 128, 128);
        }
    }

    static final class MageRenderer extends MobRenderer<RiftMobs.RiftMage, MageModel> {
        MageRenderer(EntityRendererProvider.Context c) {
            super(c, new MageModel(c.bakeLayer(MageModel.LAYER)), 0.42f);
            addLayer(glow(this, "rift_mage"));
        }
        @Override public void render(RiftMobs.RiftMage e, float yaw, float partial, com.mojang.blaze3d.vertex.PoseStack pose,
                                     net.minecraft.client.renderer.MultiBufferSource buffers, int light) {
            emerge(e, partial, pose, buffers);
            super.render(e, yaw, partial, pose, buffers, light);
        }
        @Override protected void scale(RiftMobs.RiftMage e, com.mojang.blaze3d.vertex.PoseStack pose, float partial) {
            float k = Mth.clamp((e.tickCount + partial - 10) / (RiftMonster.EMERGE - 10f), 0.02f, 1f);
            pose.scale(k, k, k);
        }
        @Override public ResourceLocation getTextureLocation(RiftMobs.RiftMage e) { return texture("rift_mage"); }
    }

    static final class ExecutionerModel extends RiftModel<RiftMobs.RiftExecutioner> {
        static final ModelLayerLocation LAYER = layer("rift_executioner");
        ExecutionerModel(ModelPart root) { super(root); }
        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition r = mesh.getRoot();
            r.addOrReplaceChild("body", CubeListBuilder.create()
                    .texOffs(20, 0).addBox(-8f, 0f, -5f, 16f, 9f, 9f)
                    .texOffs(0, 59).addBox(-6f, 9f, -3f, 12f, 7f, 6f)
                    .texOffs(64, 72).addBox(-7f, 16f, -4f, 14f, 3f, 8f)
                    .texOffs(0, 84).addBox(-4f, 19f, -4f, 8f, 8f, 1f),
                    PartPose.offset(0f, -6f, 0f));
            r.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(84, 26).addBox(-4f, -8f, -4f, 8f, 8f, 8f)
                    .texOffs(36, 59).addBox(-5f, -10f, -5f, 10f, 3f, 10f)
                    .texOffs(18, 84).addBox(-8f, -12f, -1f, 3f, 7f, 2f)
                    .texOffs(28, 84).addBox(5f, -12f, -1f, 3f, 7f, 2f)
                    .texOffs(38, 84).addBox(-10f, -16f, -1f, 2f, 5f, 2f)
                    .texOffs(46, 84).addBox(8f, -16f, -1f, 2f, 5f, 2f),
                    PartPose.offset(0f, -6f, -1f));
            r.addOrReplaceChild("right_arm", CubeListBuilder.create()
                    .texOffs(70, 0).addBox(-7f, -5f, -5f, 8f, 7f, 10f)
                    .texOffs(0, 43).addBox(-5f, 2f, -3f, 5f, 10f, 6f)
                    .texOffs(44, 43).addBox(-6f, 12f, -4f, 7f, 7f, 8f)
                    .texOffs(76, 59).addBox(-3f, 15f, -14f, 2f, 2f, 11f)
                    .texOffs(0, 0).addBox(-3f, 8f, -22f, 1f, 17f, 9f),
                    PartPose.offset(-9f, -3f, 0f));
            r.addOrReplaceChild("left_arm", CubeListBuilder.create()
                    .texOffs(0, 26).addBox(-1f, -5f, -5f, 8f, 7f, 10f)
                    .texOffs(22, 43).addBox(0f, 2f, -3f, 5f, 10f, 6f)
                    .texOffs(74, 43).addBox(-1f, 12f, -4f, 7f, 7f, 8f)
                    .texOffs(108, 72).addBox(2f, 19f, 0f, 2f, 8f, 2f)
                    .texOffs(54, 84).addBox(1f, 27f, -1f, 4f, 3f, 4f),
                    PartPose.offset(9f, -3f, 0f));
            r.addOrReplaceChild("right_leg", CubeListBuilder.create()
                    .texOffs(36, 26).addBox(-3f, 0f, -3f, 6f, 11f, 6f)
                    .texOffs(0, 72).addBox(-4f, 11f, -4f, 8f, 4f, 8f),
                    PartPose.offset(-4f, 9f, 0f));
            r.addOrReplaceChild("left_leg", CubeListBuilder.create()
                    .texOffs(60, 26).addBox(-3f, 0f, -3f, 6f, 11f, 6f)
                    .texOffs(32, 72).addBox(-4f, 11f, -4f, 8f, 4f, 8f),
                    PartPose.offset(4f, 9f, 0f));
            return LayerDefinition.create(mesh, 128, 128);
        }
    }

    static final class ExecutionerRenderer extends MobRenderer<RiftMobs.RiftExecutioner, ExecutionerModel> {
        ExecutionerRenderer(EntityRendererProvider.Context c) {
            super(c, new ExecutionerModel(c.bakeLayer(ExecutionerModel.LAYER)), 0.8f);
            addLayer(glow(this, "rift_executioner"));
        }
        @Override public void render(RiftMobs.RiftExecutioner e, float yaw, float partial, com.mojang.blaze3d.vertex.PoseStack pose,
                                     net.minecraft.client.renderer.MultiBufferSource buffers, int light) {
            emerge(e, partial, pose, buffers);
            super.render(e, yaw, partial, pose, buffers, light);
        }
        @Override protected void scale(RiftMobs.RiftExecutioner e, com.mojang.blaze3d.vertex.PoseStack pose, float partial) {
            float k = Mth.clamp((e.tickCount + partial - 10) / (RiftMonster.EMERGE - 10f), 0.02f, 1f);
            pose.scale(k, k, k);
        }
        @Override public ResourceLocation getTextureLocation(RiftMobs.RiftExecutioner e) { return texture("rift_executioner"); }
    }

    static final class SentinelModel extends RiftModel<RiftMobs.RiftSentinel> {
        static final ModelLayerLocation LAYER = layer("rift_sentinel");
        SentinelModel(ModelPart root) { super(root); }
        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition r = mesh.getRoot();
            r.addOrReplaceChild("body", CubeListBuilder.create()
                    .texOffs(56, 0).addBox(-7f, 0f, -4f, 14f, 8f, 8f)
                    .texOffs(60, 20).addBox(-4f, 8f, -3f, 8f, 8f, 6f)
                    .texOffs(50, 36).addBox(-6f, 16f, -4f, 12f, 3f, 8f),
                    PartPose.offset(0f, -7f, 0f));
            r.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(88, 20).addBox(-3f, -7f, -3f, 6f, 7f, 6f)
                    .texOffs(44, 49).addBox(-1f, -12f, -1f, 2f, 4f, 2f)
                    .texOffs(28, 49).addBox(-6f, -9f, -1f, 2f, 8f, 2f)
                    .texOffs(36, 49).addBox(4f, -9f, -1f, 2f, 8f, 2f),
                    PartPose.offset(0f, -10f, 0f));
            r.addOrReplaceChild("right_arm", CubeListBuilder.create()
                    .texOffs(0, 20).addBox(-6f, -6f, -4f, 7f, 8f, 8f)
                    .texOffs(112, 20).addBox(-4f, 2f, -2f, 3f, 9f, 4f)
                    .texOffs(0, 0).addBox(-6f, 11f, -4f, 6f, 12f, 8f),
                    PartPose.offset(-8f, -5f, 0f));
            r.addOrReplaceChild("left_arm", CubeListBuilder.create()
                    .texOffs(30, 20).addBox(-1f, -6f, -4f, 7f, 8f, 8f)
                    .texOffs(0, 36).addBox(1f, 2f, -2f, 3f, 9f, 4f)
                    .texOffs(28, 0).addBox(0f, 11f, -4f, 6f, 12f, 8f),
                    PartPose.offset(8f, -5f, 0f));
            r.addOrReplaceChild("right_leg", CubeListBuilder.create()
                    .texOffs(14, 36).addBox(-3f, 0f, -2f, 5f, 8f, 4f)
                    .texOffs(90, 36).addBox(-4f, 8f, -4f, 7f, 4f, 7f),
                    PartPose.offset(-3f, 12f, 0f));
            r.addOrReplaceChild("left_leg", CubeListBuilder.create()
                    .texOffs(32, 36).addBox(-2f, 0f, -2f, 5f, 8f, 4f)
                    .texOffs(0, 49).addBox(-3f, 8f, -4f, 7f, 4f, 7f),
                    PartPose.offset(3f, 12f, 0f));
            return LayerDefinition.create(mesh, 128, 128);
        }
    }

    static final class SentinelRenderer extends MobRenderer<RiftMobs.RiftSentinel, SentinelModel> {
        SentinelRenderer(EntityRendererProvider.Context c) {
            super(c, new SentinelModel(c.bakeLayer(SentinelModel.LAYER)), 0.7f);
            addLayer(glow(this, "rift_sentinel"));
        }
        @Override public void render(RiftMobs.RiftSentinel e, float yaw, float partial, com.mojang.blaze3d.vertex.PoseStack pose,
                                     net.minecraft.client.renderer.MultiBufferSource buffers, int light) {
            emerge(e, partial, pose, buffers);
            super.render(e, yaw, partial, pose, buffers, light);
        }
        @Override protected void scale(RiftMobs.RiftSentinel e, com.mojang.blaze3d.vertex.PoseStack pose, float partial) {
            float k = Mth.clamp((e.tickCount + partial - 10) / (RiftMonster.EMERGE - 10f), 0.02f, 1f);
            pose.scale(k, k, k);
        }
        @Override public ResourceLocation getTextureLocation(RiftMobs.RiftSentinel e) { return texture("rift_sentinel"); }
    }

    static final class BladeModel extends RiftModel<RiftMobs.FallenBlade> {
        static final ModelLayerLocation LAYER = layer("fallen_blade");
        BladeModel(ModelPart root) { super(root); }
        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition r = mesh.getRoot();
            r.addOrReplaceChild("body", CubeListBuilder.create()
                    .texOffs(24, 17).addBox(-4f, 0f, -2f, 8f, 8f, 4f)
                    .texOffs(94, 17).addBox(-3f, 8f, -2f, 6f, 4f, 4f)
                    .texOffs(0, 30).addBox(-4f, 11f, -3f, 8f, 2f, 6f),
                    PartPose.offset(0f, 0f, 0f));
            r.addOrReplaceChild("cape", CubeListBuilder.create()
                    .texOffs(92, 0).addBox(-5f, 0f, 0f, 10f, 14f, 1f)
                    .texOffs(88, 30).addBox(-4f, 14f, 0f, 3f, 4f, 1f)
                    .texOffs(82, 30).addBox(2f, 14f, 0f, 2f, 6f, 1f),
                    PartPose.offset(0f, 1f, 3f));
            r.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(0, 17).addBox(-3f, -7f, -3f, 6f, 7f, 6f)
                    .texOffs(64, 17).addBox(-4f, -8f, -3f, 8f, 3f, 7f)
                    .texOffs(28, 30).addBox(-4f, -5f, 1f, 8f, 5f, 3f),
                    PartPose.offset(0f, 0f, 0f));
            r.addOrReplaceChild("right_arm", CubeListBuilder.create()
                    .texOffs(50, 30).addBox(-3f, -2f, -2f, 4f, 4f, 4f)
                    .texOffs(48, 17).addBox(-2f, 2f, -1f, 2f, 9f, 2f)
                    .texOffs(96, 30).addBox(-2f, 10f, -4f, 2f, 2f, 3f)
                    .texOffs(0, 0).addBox(-2f, 10f, -19f, 1f, 2f, 15f),
                    PartPose.offset(-5f, 2f, 0f));
            r.addOrReplaceChild("left_arm", CubeListBuilder.create()
                    .texOffs(66, 30).addBox(-1f, -2f, -2f, 4f, 4f, 4f)
                    .texOffs(56, 17).addBox(0f, 2f, -1f, 2f, 9f, 2f)
                    .texOffs(106, 30).addBox(0f, 10f, -4f, 2f, 2f, 3f)
                    .texOffs(32, 0).addBox(1f, 10f, -19f, 1f, 2f, 15f),
                    PartPose.offset(5f, 2f, 0f));
            r.addOrReplaceChild("right_leg", CubeListBuilder.create()
                    .texOffs(64, 0).addBox(-2f, 0f, -2f, 3f, 12f, 4f),
                    PartPose.offset(-2f, 12f, 0f));
            r.addOrReplaceChild("left_leg", CubeListBuilder.create()
                    .texOffs(78, 0).addBox(-1f, 0f, -2f, 3f, 12f, 4f),
                    PartPose.offset(2f, 12f, 0f));
            return LayerDefinition.create(mesh, 128, 128);
        }
    }

    static final class BladeRenderer extends MobRenderer<RiftMobs.FallenBlade, BladeModel> {
        BladeRenderer(EntityRendererProvider.Context c) {
            super(c, new BladeModel(c.bakeLayer(BladeModel.LAYER)), 0.4f);
            addLayer(glow(this, "fallen_blade"));
        }
        @Override public void render(RiftMobs.FallenBlade e, float yaw, float partial, com.mojang.blaze3d.vertex.PoseStack pose,
                                     net.minecraft.client.renderer.MultiBufferSource buffers, int light) {
            emerge(e, partial, pose, buffers);
            super.render(e, yaw, partial, pose, buffers, light);
        }
        @Override protected void scale(RiftMobs.FallenBlade e, com.mojang.blaze3d.vertex.PoseStack pose, float partial) {
            float k = Mth.clamp((e.tickCount + partial - 10) / (RiftMonster.EMERGE - 10f), 0.02f, 1f);
            pose.scale(k, k, k);
        }
        @Override public ResourceLocation getTextureLocation(RiftMobs.FallenBlade e) { return texture("fallen_blade"); }
    }
}
