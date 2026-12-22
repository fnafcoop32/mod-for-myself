package com.example.riftlord;

import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

/** Client-only bespoke geometry and renderers for the rift creatures. */
final class RiftMobClientModels {
    private RiftMobClientModels() {}

    static final class MageModel extends HierarchicalModel<RiftMobs.RiftMage> {
        static final ModelLayerLocation LAYER = new ModelLayerLocation(
                ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "rift_mage"), "main");
        private final ModelPart root;
        private final ModelPart robe;
        private final ModelPart head;
        private final ModelPart leftArm;
        private final ModelPart rightArm;
        private final ModelPart shards;

        MageModel(ModelPart root) {
            this.root = root;
            this.robe = root.getChild("robe");
            this.head = root.getChild("head");
            this.leftArm = root.getChild("left_arm");
            this.rightArm = root.getChild("right_arm");
            this.shards = root.getChild("shards");
        }

        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition root = mesh.getRoot();
            root.addOrReplaceChild("robe", CubeListBuilder.create()
                    .texOffs(0, 20).addBox(-6.0F, -2.0F, -4.0F, 12.0F, 18.0F, 8.0F)
                    .texOffs(0, 44).addBox(-8.0F, 8.0F, -6.0F, 16.0F, 7.0F, 12.0F),
                    PartPose.offset(0.0F, 10.0F, 0.0F));
            root.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(0, 0).addBox(-4.0F, -5.0F, -4.0F, 8.0F, 8.0F, 8.0F)
                    .texOffs(32, 0).addBox(-5.0F, -7.0F, -5.0F, 10.0F, 3.0F, 10.0F)
                    .texOffs(40, 0).addBox(-1.5F, -1.0F, -4.6F, 3.0F, 2.0F, 1.0F),
                    PartPose.offset(0.0F, 2.0F, 0.0F));
            root.addOrReplaceChild("left_arm", CubeListBuilder.create()
                    .texOffs(56, 20).addBox(-2.0F, -1.0F, -2.0F, 4.0F, 14.0F, 4.0F)
                    .texOffs(72, 20).addBox(-3.0F, 9.0F, -3.0F, 6.0F, 5.0F, 6.0F),
                    PartPose.offset(7.0F, 10.0F, 0.0F));
            root.addOrReplaceChild("right_arm", CubeListBuilder.create()
                    .texOffs(88, 20).addBox(-2.0F, -1.0F, -2.0F, 4.0F, 14.0F, 4.0F)
                    .texOffs(104, 20).addBox(-3.0F, 9.0F, -3.0F, 6.0F, 5.0F, 6.0F),
                    PartPose.offset(-7.0F, 10.0F, 0.0F));
            root.addOrReplaceChild("shards", CubeListBuilder.create()
                    .texOffs(56, 48).addBox(-10.0F, -8.0F, -1.5F, 3.0F, 8.0F, 3.0F)
                    .texOffs(68, 48).addBox(7.0F, -4.0F, -1.5F, 3.0F, 8.0F, 3.0F)
                    .texOffs(80, 48).addBox(-1.5F, -14.0F, 2.5F, 3.0F, 8.0F, 3.0F),
                    PartPose.offset(0.0F, 10.0F, 4.0F));
            return LayerDefinition.create(mesh, 128, 128);
        }

        @Override public ModelPart root() { return root; }
        @Override public void setupAnim(RiftMobs.RiftMage entity, float limbSwing, float limbSwingAmount,
                                        float ageInTicks, float netHeadYaw, float headPitch) {
            head.yRot = netHeadYaw * ((float)Math.PI / 180F);
            head.xRot = headPitch * ((float)Math.PI / 180F) * 0.65F;
            float wave = Mth.sin(ageInTicks * 0.075F);
            robe.y = 10.0F + wave * 0.7F;
            robe.xRot = 0.035F * Mth.sin(ageInTicks * 0.055F);
            leftArm.xRot = -0.22F + 0.12F * wave;
            rightArm.xRot = -0.22F - 0.12F * wave;
            leftArm.zRot = 0.12F + 0.08F * wave;
            rightArm.zRot = -0.12F - 0.08F * wave;
            shards.yRot = ageInTicks * 0.035F;
            shards.xRot = 0.12F * Mth.cos(ageInTicks * 0.06F);
        }
    }

    static final class ExecutionerModel extends HierarchicalModel<RiftMobs.RiftExecutioner> {
        static final ModelLayerLocation LAYER = new ModelLayerLocation(
                ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "rift_executioner"), "main");
        private final ModelPart root;
        private final ModelPart head;
        private final ModelPart body;
        private final ModelPart leftArm;
        private final ModelPart rightArm;
        private final ModelPart leftLeg;
        private final ModelPart rightLeg;
        private final ModelPart chain;

        ExecutionerModel(ModelPart root) {
            this.root = root;
            this.head = root.getChild("head");
            this.body = root.getChild("body");
            this.leftArm = root.getChild("left_arm");
            this.rightArm = root.getChild("right_arm");
            this.leftLeg = root.getChild("left_leg");
            this.rightLeg = root.getChild("right_leg");
            this.chain = root.getChild("chain");
        }

        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition root = mesh.getRoot();
            root.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(0, 0).addBox(-4.5F, -5.0F, -4.5F, 9.0F, 9.0F, 9.0F)
                    .texOffs(36, 0).addBox(-5.5F, -7.0F, -5.5F, 11.0F, 3.0F, 11.0F)
                    .texOffs(80, 0).addBox(-7.0F, -11.0F, -1.0F, 2.0F, 6.0F, 2.0F)
                    .texOffs(88, 0).addBox(5.0F, -11.0F, -1.0F, 2.0F, 6.0F, 2.0F)
                    .texOffs(96, 0).addBox(-1.0F, -1.0F, -5.2F, 2.0F, 2.0F, 1.0F),
                    PartPose.offset(0.0F, -8.0F, 0.0F));
            root.addOrReplaceChild("body", CubeListBuilder.create()
                    .texOffs(0, 22).addBox(-7.0F, -8.0F, -4.0F, 14.0F, 16.0F, 8.0F)
                    .texOffs(44, 22).addBox(-8.0F, 2.0F, -4.8F, 16.0F, 8.0F, 10.0F)
                    .texOffs(96, 22).addBox(-3.0F, -4.0F, -5.0F, 6.0F, 8.0F, 2.0F),
                    PartPose.offset(0.0F, 4.0F, 0.0F));
            root.addOrReplaceChild("left_arm", CubeListBuilder.create()
                    .texOffs(0, 50).addBox(-3.0F, -2.0F, -3.0F, 6.0F, 16.0F, 6.0F)
                    .texOffs(24, 50).addBox(-4.0F, -4.0F, -4.0F, 8.0F, 7.0F, 8.0F),
                    PartPose.offset(9.0F, -1.0F, 0.0F));
            root.addOrReplaceChild("right_arm", CubeListBuilder.create()
                    .texOffs(48, 50).addBox(-3.0F, -2.0F, -3.0F, 6.0F, 16.0F, 6.0F)
                    .texOffs(72, 50).addBox(-4.0F, -4.0F, -4.0F, 8.0F, 7.0F, 8.0F)
                    .texOffs(96, 50).addBox(-2.0F, 11.0F, -2.0F, 4.0F, 8.0F, 4.0F),
                    PartPose.offset(-9.0F, -1.0F, 0.0F));
            root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                    .texOffs(0, 78).addBox(-3.0F, 0.0F, -3.0F, 6.0F, 13.0F, 6.0F),
                    PartPose.offset(4.0F, 11.0F, 0.0F));
            root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                    .texOffs(24, 78).addBox(-3.0F, 0.0F, -3.0F, 6.0F, 13.0F, 6.0F),
                    PartPose.offset(-4.0F, 11.0F, 0.0F));
            root.addOrReplaceChild("chain", CubeListBuilder.create()
                    .texOffs(48, 78).addBox(-12.0F, -3.0F, -2.0F, 2.0F, 15.0F, 2.0F)
                    .texOffs(56, 78).addBox(10.0F, 1.0F, -2.0F, 2.0F, 17.0F, 2.0F)
                    .texOffs(64, 78).addBox(-13.0F, 9.0F, -3.0F, 4.0F, 4.0F, 4.0F)
                    .texOffs(80, 78).addBox(9.0F, 15.0F, -3.0F, 4.0F, 4.0F, 4.0F),
                    PartPose.offset(0.0F, -1.0F, 4.5F));
            return LayerDefinition.create(mesh, 128, 128);
        }

        @Override public ModelPart root() { return root; }
        @Override public void setupAnim(RiftMobs.RiftExecutioner entity, float limbSwing, float limbSwingAmount,
                                        float ageInTicks, float netHeadYaw, float headPitch) {
            head.yRot = netHeadYaw * ((float)Math.PI / 180F);
            head.xRot = headPitch * ((float)Math.PI / 180F);
            leftLeg.xRot = Mth.cos(limbSwing * 0.62F) * 1.15F * limbSwingAmount;
            rightLeg.xRot = Mth.cos(limbSwing * 0.62F + (float)Math.PI) * 1.15F * limbSwingAmount;
            leftArm.xRot = -0.14F + Mth.cos(limbSwing * 0.62F + (float)Math.PI) * 0.42F * limbSwingAmount;
            rightArm.xRot = -0.35F + Mth.cos(limbSwing * 0.62F) * 0.42F * limbSwingAmount;
            body.xRot = 0.045F * Mth.sin(ageInTicks * 0.08F);
            chain.zRot = 0.08F * Mth.sin(ageInTicks * 0.11F);
            chain.yRot = 0.07F * Mth.cos(ageInTicks * 0.08F);
        }
    }

    static final class MageRenderer extends MobRenderer<RiftMobs.RiftMage, MageModel> {
        private static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(
                RiftLord.ID, "textures/entity/rift_mage.png");
        MageRenderer(EntityRendererProvider.Context context) {
            super(context, new MageModel(context.bakeLayer(MageModel.LAYER)), 0.42F);
        }
        @Override public ResourceLocation getTextureLocation(RiftMobs.RiftMage entity) { return TEXTURE; }
    }

    static final class ExecutionerRenderer extends MobRenderer<RiftMobs.RiftExecutioner, ExecutionerModel> {
        private static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(
                RiftLord.ID, "textures/entity/rift_executioner.png");
        ExecutionerRenderer(EntityRendererProvider.Context context) {
            super(context, new ExecutionerModel(context.bakeLayer(ExecutionerModel.LAYER)), 0.72F);
        }
        @Override public ResourceLocation getTextureLocation(RiftMobs.RiftExecutioner entity) { return TEXTURE; }
    }

    static final class SentinelModel extends HierarchicalModel<RiftMobs.RiftSentinel> {
        static final ModelLayerLocation LAYER = new ModelLayerLocation(
                ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "rift_sentinel"), "main");
        private final ModelPart root;
        private final ModelPart body;
        private final ModelPart head;
        SentinelModel(ModelPart root) {
            this.root = root;
            this.body = root.getChild("body");
            this.head = body.getChild("head");
        }
        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition root = mesh.getRoot();
            PartDefinition body = root.addOrReplaceChild("body", CubeListBuilder.create()
                    .texOffs(0, 0).addBox(-5.0F, -20.0F, -3.0F, 10.0F, 20.0F, 6.0F),
                    PartPose.offset(0.0F, 24.0F, 0.0F));
            body.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(32, 0).addBox(-3.5F, -10.0F, -3.5F, 7.0F, 10.0F, 7.0F),
                    PartPose.offset(0.0F, -20.0F, 0.0F));
            body.addOrReplaceChild("left_leg", CubeListBuilder.create()
                    .texOffs(0, 26).addBox(-2.2F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F),
                    PartPose.offset(-2.5F, 0.0F, 0.0F));
            body.addOrReplaceChild("right_leg", CubeListBuilder.create()
                    .texOffs(16, 26).addBox(-1.8F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F),
                    PartPose.offset(2.5F, 0.0F, 0.0F));
            return LayerDefinition.create(mesh, 64, 64);
        }
        @Override public ModelPart root() { return root; }
        @Override public void setupAnim(RiftMobs.RiftSentinel entity, float limbSwing, float limbSwingAmount,
                                        float ageInTicks, float netHeadYaw, float headPitch) {
            head.yRot = netHeadYaw * ((float) Math.PI / 180F);
            head.xRot = headPitch * ((float) Math.PI / 180F);
            body.getChild("left_leg").xRot = Mth.cos(limbSwing * 0.55F) * 0.8F * limbSwingAmount;
            body.getChild("right_leg").xRot = Mth.cos(limbSwing * 0.55F + (float) Math.PI) * 0.8F * limbSwingAmount;
        }
    }

    static final class BladeModel extends HierarchicalModel<RiftMobs.FallenBlade> {
        static final ModelLayerLocation LAYER = new ModelLayerLocation(
                ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "fallen_blade"), "main");
        private final ModelPart root;
        private final ModelPart body;
        private final ModelPart head;
        BladeModel(ModelPart root) {
            this.root = root;
            this.body = root.getChild("body");
            this.head = body.getChild("head");
        }
        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition root = mesh.getRoot();
            PartDefinition body = root.addOrReplaceChild("body", CubeListBuilder.create()
                    .texOffs(0, 0).addBox(-3.5F, -14.0F, -2.0F, 7.0F, 14.0F, 4.0F),
                    PartPose.offset(0.0F, 24.0F, 0.0F));
            body.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(22, 0).addBox(-3.0F, -7.0F, -3.0F, 6.0F, 7.0F, 6.0F),
                    PartPose.offset(0.0F, -14.0F, 0.0F));
            body.addOrReplaceChild("left_arm", CubeListBuilder.create()
                    .texOffs(0, 18).addBox(-1.5F, -1.0F, -1.5F, 3.0F, 12.0F, 3.0F)
                    .texOffs(46, 0).addBox(-1.0F, 9.0F, -6.0F, 2.0F, 2.0F, 10.0F),
                    PartPose.offset(-5.0F, -12.0F, 0.0F));
            body.addOrReplaceChild("right_arm", CubeListBuilder.create()
                    .texOffs(12, 18).addBox(-1.5F, -1.0F, -1.5F, 3.0F, 12.0F, 3.0F)
                    .texOffs(46, 12).addBox(-1.0F, 9.0F, -6.0F, 2.0F, 2.0F, 10.0F),
                    PartPose.offset(5.0F, -12.0F, 0.0F));
            body.addOrReplaceChild("left_leg", CubeListBuilder.create()
                    .texOffs(24, 18).addBox(-1.6F, 0.0F, -1.6F, 3.0F, 10.0F, 3.0F),
                    PartPose.offset(-2.0F, 0.0F, 0.0F));
            body.addOrReplaceChild("right_leg", CubeListBuilder.create()
                    .texOffs(36, 18).addBox(-1.4F, 0.0F, -1.6F, 3.0F, 10.0F, 3.0F),
                    PartPose.offset(2.0F, 0.0F, 0.0F));
            return LayerDefinition.create(mesh, 64, 64);
        }
        @Override public ModelPart root() { return root; }
        @Override public void setupAnim(RiftMobs.FallenBlade entity, float limbSwing, float limbSwingAmount,
                                        float ageInTicks, float netHeadYaw, float headPitch) {
            head.yRot = netHeadYaw * ((float) Math.PI / 180F);
            head.xRot = headPitch * ((float) Math.PI / 180F);
            float swing = Mth.cos(limbSwing * 0.6662F) * limbSwingAmount;
            body.getChild("left_arm").xRot = swing;
            body.getChild("right_arm").xRot = -swing;
            body.getChild("left_leg").xRot = -swing;
            body.getChild("right_leg").xRot = swing;
        }
    }

    static final class SentinelRenderer extends MobRenderer<RiftMobs.RiftSentinel, SentinelModel> {
        private static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(
                RiftLord.ID, "textures/entity/rift_executioner.png");
        SentinelRenderer(EntityRendererProvider.Context context) {
            super(context, new SentinelModel(context.bakeLayer(SentinelModel.LAYER)), 0.55F);
        }
        @Override public ResourceLocation getTextureLocation(RiftMobs.RiftSentinel entity) { return TEXTURE; }
    }

    static final class BladeRenderer extends MobRenderer<RiftMobs.FallenBlade, BladeModel> {
        private static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(
                RiftLord.ID, "textures/entity/rift_mage.png");
        BladeRenderer(EntityRendererProvider.Context context) {
            super(context, new BladeModel(context.bakeLayer(BladeModel.LAYER)), 0.4F);
        }
        @Override public ResourceLocation getTextureLocation(RiftMobs.FallenBlade entity) { return TEXTURE; }
    }
}
