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
        var vc = Fx.glow(buffers);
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
                    .texOffs(88, 59).addBox(0f, 2f, -3f, 5f, 10f, 6f)
                    .texOffs(108, 72).addBox(0f, 12f, -4f, 7f, 7f, 8f)
                    .texOffs(24, 43).addBox(1f, 15f, -14f, 2f, 2f, 11f)
                    .texOffs(40, 43).addBox(2f, 8f, -22f, 1f, 17f, 9f),
                    PartPose.offset(9f, -3f, 0f));
            r.addOrReplaceChild("left_leg", CubeListBuilder.create()
                    .texOffs(40, 0).addBox(-4f, -2f, -3f, 8f, 12f, 6f)
                    .texOffs(96, 0).addBox(-4f, 10f, -3f, 8f, 8f, 6f),
                    PartPose.offset(4f, 10f, 0f));
            r.addOrReplaceChild("right_leg", CubeListBuilder.create()
                    .texOffs(72, 84).addBox(-4f, -2f, -3f, 8f, 12f, 6f)
                    .texOffs(104, 0).addBox(-4f, 10f, -3f, 8f, 8f, 6f),
                    PartPose.offset(-4f, 10f, 0f));
            r.addOrReplaceChild("cape", CubeListBuilder.create()
                    .texOffs(0, 106).addBox(-7f, -7f, 3f, 14f, 20f, 1f),
                    PartPose.offset(0f, -3f, 0f));
            return LayerDefinition.create(mesh, 128, 128);
        }
    }

    static final class ExecutionerRenderer extends MobRenderer<RiftMobs.RiftExecutioner, ExecutionerModel> {
        ExecutionerRenderer(EntityRendererProvider.Context c) {
            super(c, new ExecutionerModel(c.bakeLayer(ExecutionerModel.LAYER)), 0.58f);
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
                    .texOffs(0, 0).addBox(-6f, 0f, -3f, 12f, 15f, 6f)
                    .texOffs(40, 0).addBox(-7f, 2f, -4f, 14f, 2f, 8f)
                    .texOffs(40, 10).addBox(-8f, 13f, -5f, 16f, 3f, 10f)
                    .texOffs(92, 0).addBox(-5f, 16f, -3f, 10f, 5f, 6f),
                    PartPose.offset(0f, -7f, 0f));
            r.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(64, 20).addBox(-4f, -8f, -4f, 8f, 8f, 8f)
                    .texOffs(80, 20).addBox(-5f, -10f, -5f, 10f, 2f, 10f)
                    .texOffs(0, 30).addBox(-2f, -3f, -5f, 4f, 2f, 1f)
                    .texOffs(10, 30).addBox(-1f, -8f, -5f, 2f, 5f, 1f)
                    .texOffs(24, 30).addBox(-5f, -12f, -2f, 3f, 3f, 3f)
                    .texOffs(36, 30).addBox(2f, -12f, -2f, 3f, 3f, 3f),
                    PartPose.offset(0f, -7f, 0f));
            r.addOrReplaceChild("right_arm", CubeListBuilder.create()
                    .texOffs(40, 24).addBox(-4f, -3f, -3f, 4f, 13f, 6f)
                    .texOffs(60, 30).addBox(-5f, 8f, -4f, 6f, 5f, 8f)
                    .texOffs(88, 28).addBox(-3f, 13f, -3f, 4f, 5f, 6f),
                    PartPose.offset(-7f, -5f, 0f));
            r.addOrReplaceChild("left_arm", CubeListBuilder.create()
                    .texOffs(20, 40).addBox(0f, -3f, -3f, 4f, 13f, 6f)
                    .texOffs(0, 40).addBox(-1f, 8f, -4f, 6f, 5f, 8f)
                    .texOffs(96, 30).addBox(-1f, 13f, -3f, 4f, 5f, 6f),
                    PartPose.offset(7f, -5f, 0f));
            r.addOrReplaceChild("right_leg", CubeListBuilder.create()
                    .texOffs(0, 18).addBox(-3f, -2f, -3f, 6f, 10f, 6f),
                    PartPose.offset(-4f, 10f, 0f));
            r.addOrReplaceChild("left_leg", CubeListBuilder.create()
                    .texOffs(84, 10).addBox(-3f, -2f, -3f, 6f, 10f, 6f),
                    PartPose.offset(4f, 10f, 0f));
            return LayerDefinition.create(mesh, 128, 128);
        }
    }

    static final class SentinelRenderer extends MobRenderer<RiftMobs.RiftSentinel, SentinelModel> {
        SentinelRenderer(EntityRendererProvider.Context c) {
            super(c, new SentinelModel(c.bakeLayer(SentinelModel.LAYER)), 0.5f);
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
                    .texOffs(0, 0).addBox(-3f, -1f, -1f, 6f, 15f, 2f)
                    .texOffs(16, 0).addBox(-5f, 3f, -1f, 10f, 8f, 2f)
                    .texOffs(40, 0).addBox(-2f, 14f, -2f, 4f, 2f, 4f),
                    PartPose.offset(0f, -7f, 0f));
            r.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(24, 0).addBox(-3f, -4f, -2f, 6f, 5f, 4f)
                    .texOffs(48, 0).addBox(-6f, 0f, -1f, 12f, 2f, 2f),
                    PartPose.offset(0f, -7f, 0f));
            r.addOrReplaceChild("cape", CubeListBuilder.create()
                    .texOffs(40, 10).addBox(-6f, -5f, 2f, 12f, 17f, 1f),
                    PartPose.offset(0f, -3f, 0f));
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

    // --- Devourer: a towering skeletal creature with a hanging rib cage and jaw. ---
    static final class DevourerModel extends HierarchicalModel<Devourer> {
        static final ModelLayerLocation LAYER = layer("devourer");
        private final ModelPart root, head, body, leftArm, rightArm, leftLeg, rightLeg, ribs, lowerJaw;
        DevourerModel(ModelPart root) {
            this.root = root;
            head = root.getChild("head"); body = root.getChild("body");
            leftArm = root.getChild("left_arm"); rightArm = root.getChild("right_arm");
            leftLeg = root.getChild("left_leg"); rightLeg = root.getChild("right_leg");
            ribs = root.getChild("ribs"); lowerJaw = head.getChild("lower_jaw");
        }
        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition r = mesh.getRoot();
            r.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(0, 0).addBox(-5f, -10f, -4f, 10f, 10f, 8f)
                    .texOffs(36, 0).addBox(-4f, -6f, -5f, 8f, 7f, 2f)
                    .texOffs(80, 0).addBox(-5f, -12f, -1f, 3f, 4f, 3f)
                    .texOffs(92, 0).addBox(2f, -12f, -1f, 3f, 4f, 3f),
                    PartPose.offset(0f, -7f, 0f));
            r.getChild("head").addOrReplaceChild("lower_jaw", CubeListBuilder.create()
                    .texOffs(52, 0).addBox(-3f, -1f, -5f, 6f, 3f, 5f),
                    PartPose.offset(0f, -1f, -2f));
            r.addOrReplaceChild("body", CubeListBuilder.create()
                    .texOffs(0, 20).addBox(-5f, -6f, -3f, 10f, 11f, 6f)
                    .texOffs(32, 20).addBox(-4f, 5f, -2f, 8f, 8f, 4f),
                    PartPose.offset(0f, -6f, 0f));
            r.addOrReplaceChild("ribs", CubeListBuilder.create()
                    .texOffs(70, 20).addBox(-6f, -6f, -4f, 12f, 11f, 8f),
                    PartPose.offset(0f, -6f, 0f));
            r.addOrReplaceChild("left_arm", CubeListBuilder.create()
                    .texOffs(40, 35).addBox(-3f, -2f, -3f, 5f, 15f, 5f)
                    .texOffs(80, 35).addBox(-2f, 12f, -2f, 3f, 10f, 3f),
                    PartPose.offset(6f, -4f, 0f));
            r.addOrReplaceChild("right_arm", CubeListBuilder.create()
                    .texOffs(60, 35).addBox(-2f, -2f, -3f, 5f, 15f, 5f)
                    .texOffs(92, 35).addBox(-1f, 12f, -2f, 3f, 10f, 3f),
                    PartPose.offset(-6f, -4f, 0f));
            r.addOrReplaceChild("left_leg", CubeListBuilder.create()
                    .texOffs(0, 48).addBox(-3f, -1f, -3f, 6f, 13f, 6f),
                    PartPose.offset(3f, 8f, 0f));
            r.addOrReplaceChild("right_leg", CubeListBuilder.create()
                    .texOffs(24, 48).addBox(-3f, -1f, -3f, 6f, 13f, 6f),
                    PartPose.offset(-3f, 8f, 0f));
            return LayerDefinition.create(mesh, 128, 128);
        }
        @Override public ModelPart root() { return root; }
        @Override public void setupAnim(Devourer e, float swing, float amount, float age, float yaw, float pitch) {
            head.yRot = yaw * Mth.DEG_TO_RAD; head.xRot = pitch * Mth.DEG_TO_RAD;
            float step = Mth.cos(swing * 0.7f) * amount;
            leftLeg.xRot = step; rightLeg.xRot = -step;
            leftArm.xRot = -0.3f - step * 0.4f; rightArm.xRot = -0.3f + step * 0.4f;
            ribs.xRot = 0.03f * Mth.sin(age * 0.09f);
            lowerJaw.xRot = e.isAggressive() ? 0.18f + 0.06f * Mth.sin(age * 0.3f) : 0.02f * Mth.sin(age * 0.09f);
        }
    }
    static final class DevourerRenderer extends MobRenderer<Devourer, DevourerModel> {
        private static final ResourceLocation TEXTURE = texture("devourer");
        DevourerRenderer(EntityRendererProvider.Context context) {
            super(context, new DevourerModel(context.bakeLayer(DevourerModel.LAYER)), 0.8F);
            addLayer(glow(this, "devourer"));
        }
        @Override public void render(Devourer e, float yaw, float partial, com.mojang.blaze3d.vertex.PoseStack pose,
                                     net.minecraft.client.renderer.MultiBufferSource buffers, int light) {
            emerge(e, partial, pose, buffers);
            super.render(e, yaw, partial, pose, buffers, light);
        }
        @Override public ResourceLocation getTextureLocation(Devourer entity) { return TEXTURE; }
    }

    /** Twisted Stalker v2 — hooded three-block wraith with long arms and a torn cloak. */
    static final class StalkerModel extends HierarchicalModel<RiftMobs.RiftStalker> {
        static final ModelLayerLocation LAYER = new ModelLayerLocation(
                ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "rift_stalker"), "main");
        private final ModelPart root, head, body, leftArm, rightArm, leftLeg, rightLeg, mantle, robe;

        StalkerModel(ModelPart root) {
            this.root = root;
            this.head = root.getChild("head");
            this.body = root.getChild("body");
            this.leftArm = root.getChild("left_arm");
            this.rightArm = root.getChild("right_arm");
            this.leftLeg = root.getChild("left_leg");
            this.rightLeg = root.getChild("right_leg");
            this.mantle = root.getChild("mantle");
            this.robe = root.getChild("robe");
        }

        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition r = mesh.getRoot();

            // Hooded skull (the face, eyes and maw are painted on the front face),
            // hood brow and cheeks, a tall hood tip and two pairs of crown horns.
            r.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(0, 0).addBox(-4.0F, -12.0F, -4.0F, 8.0F, 12.0F, 8.0F)
                    .texOffs(0, 76).addBox(-4.5F, -11.0F, -5.0F, 9.0F, 2.0F, 1.0F)
                    .texOffs(68, 34).addBox(3.5F, -10.0F, -4.0F, 1.0F, 8.0F, 3.0F)
                    .texOffs(76, 34).addBox(-4.5F, -10.0F, -4.0F, 1.0F, 8.0F, 3.0F)
                    .texOffs(88, 20).addBox(-4.5F, -11.0F, 4.0F, 9.0F, 11.0F, 1.0F)
                    .texOffs(52, 45).addBox(-2.0F, -17.0F, -1.0F, 4.0F, 5.0F, 4.0F)
                    .texOffs(104, 54).addBox(-1.0F, -23.0F, 0.0F, 2.0F, 6.0F, 2.0F)
                    .texOffs(40, 69).addBox(4.0F, -17.0F, -1.0F, 2.0F, 4.0F, 2.0F)
                    .texOffs(48, 69).addBox(6.0F, -21.0F, -1.0F, 2.0F, 4.0F, 2.0F)
                    .texOffs(56, 69).addBox(-6.0F, -17.0F, -1.0F, 2.0F, 4.0F, 2.0F)
                    .texOffs(64, 69).addBox(-8.0F, -21.0F, -1.0F, 2.0F, 4.0F, 2.0F)
                    .texOffs(100, 69).addBox(-1.0F, -15.0F, -5.0F, 2.0F, 3.0F, 1.0F),
                    PartPose.offset(0.0F, -6.0F, 0.0F));
            r.addOrReplaceChild("body", CubeListBuilder.create()
                    .texOffs(88, 0).addBox(-5.0F, -14.0F, -3.0F, 10.0F, 8.0F, 6.0F)
                    .texOffs(0, 45).addBox(-4.0F, -6.0F, -3.0F, 8.0F, 4.0F, 5.0F)
                    .texOffs(92, 34).addBox(-4.0F, -2.0F, -3.0F, 8.0F, 4.0F, 6.0F)
                    .texOffs(34, 62).addBox(-6.0F, -14.0F, -2.0F, 12.0F, 3.0F, 4.0F)
                    .texOffs(66, 62).addBox(-4.0F, -13.0F, 3.0F, 8.0F, 5.0F, 2.0F),
                    PartPose.offset(0.0F, 8.0F, 0.0F));
            r.addOrReplaceChild("left_arm", CubeListBuilder.create()
                    .texOffs(0, 34).addBox(-3.0F, -4.0F, -3.0F, 6.0F, 5.0F, 6.0F)
                    .texOffs(86, 62).addBox(-2.0F, 1.0F, -3.0F, 5.0F, 2.0F, 5.0F)
                    .texOffs(72, 69).addBox(0.0F, -8.0F, -1.0F, 2.0F, 4.0F, 2.0F)
                    .texOffs(40, 20).addBox(-2.0F, 1.0F, -2.0F, 4.0F, 10.0F, 4.0F)
                    .texOffs(106, 62).addBox(-2.5F, 11.0F, -2.5F, 5.0F, 2.0F, 5.0F)
                    .texOffs(0, 20).addBox(-2.5F, 13.0F, -2.5F, 5.0F, 9.0F, 5.0F)
                    .texOffs(40, 54).addBox(-2.0F, 22.0F, -2.0F, 4.0F, 4.0F, 4.0F)
                    .texOffs(106, 69).addBox(-2.0F, 26.0F, -2.0F, 1.0F, 3.0F, 1.0F)
                    .texOffs(110, 69).addBox(1.0F, 26.0F, -2.0F, 1.0F, 3.0F, 1.0F)
                    .texOffs(88, 69).addBox(-1.0F, 26.0F, 1.0F, 2.0F, 4.0F, 1.0F),
                    PartPose.offset(7.0F, -4.0F, 0.0F));
            r.addOrReplaceChild("right_arm", CubeListBuilder.create()
                    .texOffs(24, 34).addBox(-3.0F, -4.0F, -3.0F, 6.0F, 5.0F, 6.0F)
                    .texOffs(0, 69).addBox(-3.0F, 1.0F, -3.0F, 5.0F, 2.0F, 5.0F)
                    .texOffs(80, 69).addBox(-2.0F, -8.0F, -1.0F, 2.0F, 4.0F, 2.0F)
                    .texOffs(56, 20).addBox(-2.0F, 1.0F, -2.0F, 4.0F, 10.0F, 4.0F)
                    .texOffs(20, 69).addBox(-2.5F, 11.0F, -2.5F, 5.0F, 2.0F, 5.0F)
                    .texOffs(20, 20).addBox(-2.5F, 13.0F, -2.5F, 5.0F, 9.0F, 5.0F)
                    .texOffs(56, 54).addBox(-2.0F, 22.0F, -2.0F, 4.0F, 4.0F, 4.0F)
                    .texOffs(114, 69).addBox(1.0F, 26.0F, -2.0F, 1.0F, 3.0F, 1.0F)
                    .texOffs(118, 69).addBox(-2.0F, 26.0F, -2.0F, 1.0F, 3.0F, 1.0F)
                    .texOffs(94, 69).addBox(-1.0F, 26.0F, 1.0F, 2.0F, 4.0F, 1.0F),
                    PartPose.offset(-7.0F, -4.0F, 0.0F));
            r.addOrReplaceChild("left_leg", CubeListBuilder.create()
                    .texOffs(48, 0).addBox(-2.5F, 0.0F, -2.5F, 5.0F, 10.0F, 5.0F)
                    .texOffs(76, 45).addBox(-2.5F, 10.0F, -2.5F, 5.0F, 3.0F, 5.0F)
                    .texOffs(72, 54).addBox(-2.0F, 13.0F, -2.0F, 4.0F, 4.0F, 4.0F)
                    .texOffs(96, 45).addBox(-2.0F, 17.0F, -3.0F, 4.0F, 2.0F, 6.0F)
                    .texOffs(20, 76).addBox(-1.0F, 18.0F, -4.0F, 2.0F, 1.0F, 1.0F),
                    PartPose.offset(3.0F, 8.0F, 0.0F));
            r.addOrReplaceChild("right_leg", CubeListBuilder.create()
                    .texOffs(68, 0).addBox(-2.5F, 0.0F, -2.5F, 5.0F, 10.0F, 5.0F)
                    .texOffs(0, 54).addBox(-2.5F, 10.0F, -2.5F, 5.0F, 3.0F, 5.0F)
                    .texOffs(88, 54).addBox(-2.0F, 13.0F, -2.0F, 4.0F, 4.0F, 4.0F)
                    .texOffs(20, 54).addBox(-2.0F, 17.0F, -3.0F, 4.0F, 2.0F, 6.0F)
                    .texOffs(26, 76).addBox(-1.0F, 18.0F, -4.0F, 2.0F, 1.0F, 1.0F),
                    PartPose.offset(-3.0F, 8.0F, 0.0F));
            r.addOrReplaceChild("mantle", CubeListBuilder.create()
                    .texOffs(0, 62).addBox(-7.0F, -2.0F, -1.0F, 14.0F, 4.0F, 3.0F)
                    .texOffs(26, 45).addBox(-6.0F, 2.0F, 0.0F, 12.0F, 8.0F, 1.0F)
                    .texOffs(80, 20).addBox(-6.0F, 10.0F, 0.0F, 3.0F, 12.0F, 1.0F)
                    .texOffs(32, 0).addBox(-3.0F, 10.0F, 0.0F, 3.0F, 17.0F, 1.0F)
                    .texOffs(40, 0).addBox(0.0F, 10.0F, 0.0F, 3.0F, 15.0F, 1.0F)
                    .texOffs(72, 20).addBox(3.0F, 10.0F, 0.0F, 3.0F, 13.0F, 1.0F)
                    .texOffs(112, 54).addBox(6.0F, 0.0F, 0.0F, 2.0F, 7.0F, 1.0F)
                    .texOffs(118, 54).addBox(-8.0F, 0.0F, 0.0F, 2.0F, 7.0F, 1.0F),
                    PartPose.offset(0.0F, -6.0F, 3.0F));
            r.addOrReplaceChild("robe", CubeListBuilder.create()
                    .texOffs(68, 45).addBox(-4.0F, 0.0F, -3.0F, 3.0F, 8.0F, 1.0F)
                    .texOffs(84, 34).addBox(1.0F, 0.0F, -3.0F, 3.0F, 10.0F, 1.0F)
                    .texOffs(108, 20).addBox(-4.0F, 0.0F, 2.0F, 3.0F, 11.0F, 1.0F)
                    .texOffs(120, 34).addBox(1.0F, 0.0F, 2.0F, 3.0F, 9.0F, 1.0F)
                    .texOffs(48, 34).addBox(4.0F, 0.0F, -2.0F, 1.0F, 7.0F, 4.0F)
                    .texOffs(58, 34).addBox(-5.0F, 0.0F, -2.0F, 1.0F, 7.0F, 4.0F),
                    PartPose.offset(0.0F, 8.0F, 0.0F));

            return LayerDefinition.create(mesh, 128, 128);
        }

        @Override public ModelPart root() { return root; }

        @Override public void setupAnim(RiftMobs.RiftStalker entity, float limbSwing, float limbSwingAmount,
                                        float ageInTicks, float netHeadYaw, float headPitch) {
            head.yRot = netHeadYaw * Mth.DEG_TO_RAD;
            head.xRot = headPitch * Mth.DEG_TO_RAD * 0.62F + 0.05F * Mth.sin(ageInTicks * 0.06F);
            head.zRot = 0.05F * Mth.sin(ageInTicks * 0.045F);

            float walk = Mth.cos(limbSwing * 0.46F) * limbSwingAmount;
            leftLeg.xRot = walk * 0.72F;
            rightLeg.xRot = -walk * 0.72F;

            // Long dangling arms: counter-swing, slow breathing sway and idle claw drift.
            leftArm.xRot = -0.18F - walk * 0.34F + 0.06F * Mth.sin(ageInTicks * 0.09F);
            rightArm.xRot = -0.22F + walk * 0.34F - 0.06F * Mth.sin(ageInTicks * 0.09F);
            leftArm.zRot = 0.07F + 0.05F * Mth.sin(ageInTicks * 0.07F);
            rightArm.zRot = -0.07F - 0.05F * Mth.sin(ageInTicks * 0.07F + 0.9F);

            body.xRot = 0.045F + 0.02F * Mth.sin(ageInTicks * 0.08F);
            body.yRot = 0.03F * Mth.sin(ageInTicks * 0.05F);

            // Torn cloak: idle wind + drag from movement so it streams behind.
            float wind = 0.09F * Mth.sin(ageInTicks * 0.10F) + 0.04F * Mth.cos(ageInTicks * 0.19F);
            mantle.xRot = 0.08F + wind + limbSwingAmount * 0.28F;
            mantle.yRot = 0.05F * Mth.sin(ageInTicks * 0.07F);
            mantle.zRot = 0.04F * Mth.sin(ageInTicks * 0.06F + 1.3F);

            robe.xRot = -0.03F + wind * 0.5F - limbSwingAmount * 0.10F;
            robe.zRot = 0.03F * Mth.sin(ageInTicks * 0.08F + 0.5F);
        }
    }

    static final class StalkerRenderer extends MobRenderer<RiftMobs.RiftStalker, StalkerModel> {
        private static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(
                RiftLord.ID, "textures/entity/rift_stalker.png");
        StalkerRenderer(EntityRendererProvider.Context context) {
            super(context, new StalkerModel(context.bakeLayer(StalkerModel.LAYER)), 0.64F);
            this.addLayer(RiftMobClientModels.glow(this, "rift_stalker"));
        }
        @Override protected void scale(RiftMobs.RiftStalker entity,
                                       com.mojang.blaze3d.vertex.PoseStack poseStack,
                                       float partialTick) {
            // 27 model pixels are the ground line at this scale; the crown reaches 3.1 blocks.
            poseStack.scale(0.889F, 0.889F, 0.889F);
        }

        @Override public ResourceLocation getTextureLocation(RiftMobs.RiftStalker entity) { return TEXTURE; }
    }
}