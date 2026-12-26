package com.example.riftlord;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EquipmentSlot;

/**
 * Master Armorer: broad black-steel plates, split crown horns, a visible back-mounted
 * weapon rack, oversized shoulders, crimson blade-runes and a layered smith's mantle.
 */
final class MasterArmorerArmorLayer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
    private static final ResourceLocation ARMOR_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "textures/models/armor/master_armorer_geometry.png");
    private static final ResourceLocation GLOW_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "textures/models/armor/master_armorer_geometry_glow.png");

    private final ModelPart headBase, headGlow, bodyBase, bodyGlow;
    private final ModelPart rightArmBase, rightArmGlow, leftArmBase, leftArmGlow;
    private final ModelPart legBase, legGlow, bootBase, bootGlow;
    private final ModelPart tabard, tabardGlow, mantle, mantleGlow;

    MasterArmorerArmorLayer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) {
        super(parent);
        ModelPart root = createGeometry().bakeRoot();
        headBase = root.getChild("head_base");
        headGlow = root.getChild("head_glow");
        bodyBase = root.getChild("body_base");
        bodyGlow = root.getChild("body_glow");
        rightArmBase = root.getChild("arm_right_base");
        rightArmGlow = root.getChild("arm_right_glow");
        leftArmBase = root.getChild("arm_left_base");
        leftArmGlow = root.getChild("arm_left_glow");
        legBase = root.getChild("leg_base");
        legGlow = root.getChild("leg_glow");
        bootBase = root.getChild("boot_base");
        bootGlow = root.getChild("boot_glow");
        tabard = bodyBase.getChild("body_tabard");
        tabardGlow = bodyGlow.getChild("body_tabard_glow");
        mantle = bodyBase.getChild("body_mantle");
        mantleGlow = bodyGlow.getChild("body_mantle_glow");
    }

    private static LayerDefinition createGeometry() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();

        // Crown helmet: heavy jaw, angular visor, split horns and a central blade crest.
        root.addOrReplaceChild("head_base", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-5.0F, -9.0F, -5.0F, 10.0F, 10.0F, 10.0F)
                .texOffs(0, 42).addBox(-5.5F, -6.0F, -6.0F, 11.0F, 3.0F, 1.0F)
                .texOffs(24, 42).addBox(-4.5F, -2.0F, -6.0F, 9.0F, 4.0F, 2.0F)
                .texOffs(48, 42).addBox(-5.0F, 1.0F, -5.5F, 3.0F, 3.0F, 2.0F)
                .texOffs(58, 42).addBox(2.0F, 1.0F, -5.5F, 3.0F, 3.0F, 2.0F)
                .texOffs(74, 0).addBox(-7.0F, -7.0F, -3.0F, 2.0F, 5.0F, 7.0F)
                .texOffs(92, 0).addBox(5.0F, -7.0F, -3.0F, 2.0F, 5.0F, 7.0F)
                .texOffs(74, 14).addBox(-8.0F, -13.0F, -1.0F, 2.0F, 7.0F, 3.0F)
                .texOffs(84, 14).addBox(6.0F, -13.0F, -1.0F, 2.0F, 7.0F, 3.0F)
                .texOffs(96, 14).addBox(-1.5F, -14.0F, -2.0F, 3.0F, 7.0F, 4.0F)
                .texOffs(110, 14).addBox(-3.0F, -11.0F, 3.0F, 6.0F, 3.0F, 3.0F)
                .texOffs(110, 0).addBox(-2.0F, 2.0F, -3.0F, 4.0F, 3.0F, 4.0F),
                PartPose.ZERO);
        root.addOrReplaceChild("head_glow", CubeListBuilder.create()
                .texOffs(0, 56).addBox(-3.0F, -5.0F, -6.08F, 6.0F, 1.0F, 1.0F)
                .texOffs(14, 56).addBox(-1.0F, -8.0F, -6.08F, 2.0F, 4.0F, 1.0F)
                .texOffs(22, 56).addBox(-1.0F, -13.0F, -1.0F, 2.0F, 5.0F, 1.0F)
                .texOffs(30, 56).addBox(-8.1F, -11.0F, -1.0F, 1.0F, 2.0F, 2.0F)
                .texOffs(36, 56).addBox(7.1F, -11.0F, -1.0F, 1.0F, 2.0F, 2.0F),
                PartPose.ZERO);

        // Smith's chest, belt, back harness and two miniature weapon silhouettes.
        root.addOrReplaceChild("body_base", CubeListBuilder.create()
                .texOffs(0, 64).addBox(-5.0F, 0.0F, -3.4F, 10.0F, 7.0F, 7.0F)
                .texOffs(36, 64).addBox(-4.5F, 6.0F, -3.5F, 9.0F, 4.0F, 7.0F)
                .texOffs(68, 64).addBox(-5.0F, 9.0F, -3.2F, 10.0F, 2.0F, 6.5F)
                .texOffs(0, 82).addBox(-4.0F, -1.0F, -3.0F, 8.0F, 2.0F, 6.0F)
                .texOffs(28, 82).addBox(-5.0F, 10.0F, -4.0F, 2.0F, 4.0F, 2.0F)
                .texOffs(36, 82).addBox(3.0F, 10.0F, -4.0F, 2.0F, 4.0F, 2.0F)
                // Back harness and weapon rack. These pieces sit on the back of the torso.
                .texOffs(44, 82).addBox(-5.5F, -1.0F, 3.35F, 11.0F, 2.0F, 1.0F)
                .texOffs(68, 82).addBox(-5.5F, 0.0F, 4.1F, 1.5F, 8.0F, 1.0F)
                .texOffs(76, 82).addBox(4.0F, 0.0F, 4.1F, 1.5F, 8.0F, 1.0F)
                .texOffs(88, 82).addBox(-3.5F, -5.0F, 4.0F, 1.0F, 8.0F, 1.0F)
                .texOffs(96, 82).addBox(2.5F, -5.0F, 4.0F, 1.0F, 8.0F, 1.0F)
                .texOffs(104, 82).addBox(-4.5F, -5.0F, 4.0F, 3.0F, 1.0F, 1.0F)
                .texOffs(112, 82).addBox(1.5F, -5.0F, 4.0F, 3.0F, 1.0F, 1.0F),
                PartPose.ZERO);
        root.addOrReplaceChild("body_glow", CubeListBuilder.create()
                .texOffs(0, 94).addBox(-1.0F, 1.0F, -3.48F, 2.0F, 6.0F, 1.0F)
                .texOffs(8, 94).addBox(-3.0F, 3.0F, -3.5F, 6.0F, 1.0F, 1.0F)
                .texOffs(22, 94).addBox(-1.0F, 3.0F, -3.6F, 2.0F, 2.0F, 1.0F)
                .texOffs(30, 94).addBox(-1.0F, 8.0F, -3.45F, 2.0F, 2.0F, 1.0F)
                .texOffs(38, 94).addBox(-5.65F, 1.0F, 4.15F, 1.0F, 6.0F, 1.0F)
                .texOffs(44, 94).addBox(4.65F, 1.0F, 4.15F, 1.0F, 6.0F, 1.0F),
                PartPose.ZERO);

        // Broad layered pauldrons and heavy gauntlets.
        root.addOrReplaceChild("arm_right_base", CubeListBuilder.create()
                .texOffs(0, 100).addBox(-6.0F, -4.5F, -3.7F, 7.0F, 4.0F, 7.4F)
                .texOffs(30, 100).addBox(-7.0F, -2.0F, -3.0F, 2.0F, 3.0F, 6.0F)
                .texOffs(48, 100).addBox(-7.0F, -7.0F, -1.0F, 2.0F, 3.0F, 2.0F)
                .texOffs(0, 112).addBox(-4.5F, 4.0F, -3.0F, 5.5F, 5.0F, 6.0F)
                .texOffs(26, 112).addBox(-4.5F, 8.0F, -3.3F, 5.5F, 2.0F, 6.6F),
                PartPose.ZERO);
        root.addOrReplaceChild("arm_right_glow", CubeListBuilder.create()
                .texOffs(56, 100).addBox(-6.0F, -2.0F, -3.76F, 6.0F, 1.0F, 1.0F)
                .texOffs(70, 100).addBox(-4.0F, 5.0F, -3.08F, 2.0F, 4.0F, 1.0F),
                PartPose.ZERO);
        root.addOrReplaceChild("arm_left_base", CubeListBuilder.create()
                .texOffs(72, 100).addBox(-1.0F, -4.5F, -3.7F, 7.0F, 4.0F, 7.4F)
                .texOffs(102, 100).addBox(5.0F, -2.0F, -3.0F, 2.0F, 3.0F, 6.0F)
                .texOffs(112, 100).addBox(5.0F, -7.0F, -1.0F, 2.0F, 3.0F, 2.0F)
                .texOffs(72, 112).addBox(-1.0F, 4.0F, -3.0F, 5.5F, 5.0F, 6.0F)
                .texOffs(96, 112).addBox(-1.0F, 8.0F, -3.3F, 5.5F, 2.0F, 6.6F),
                PartPose.ZERO);
        root.addOrReplaceChild("arm_left_glow", CubeListBuilder.create()
                .texOffs(0, 122).addBox(0.0F, -2.0F, -3.76F, 6.0F, 1.0F, 1.0F)
                .texOffs(14, 122).addBox(2.0F, 5.0F, -3.08F, 2.0F, 4.0F, 1.0F),
                PartPose.ZERO);

        // Layered tassets, knee guards and pointed greaves.
        root.addOrReplaceChild("leg_base", CubeListBuilder.create()
                .texOffs(20, 0).addBox(-3.2F, 0.0F, -3.3F, 6.4F, 6.0F, 6.6F)
                .texOffs(48, 0).addBox(-3.7F, 5.0F, -3.7F, 7.4F, 3.0F, 7.4F)
                .texOffs(78, 0).addBox(-3.0F, 8.0F, -3.1F, 6.0F, 2.0F, 6.2F)
                .texOffs(100, 0).addBox(-1.0F, 5.0F, -5.0F, 2.0F, 3.0F, 2.0F)
                .texOffs(112, 0).addBox(-2.5F, 9.0F, -3.2F, 5.0F, 2.0F, 6.4F),
                PartPose.ZERO);
        root.addOrReplaceChild("leg_glow", CubeListBuilder.create()
                .texOffs(0, 18).addBox(-1.0F, 1.0F, -3.38F, 2.0F, 4.0F, 1.0F)
                .texOffs(8, 18).addBox(-3.0F, 7.0F, -3.78F, 6.0F, 1.0F, 1.0F)
                .texOffs(22, 18).addBox(-1.0F, 9.0F, -3.28F, 2.0F, 2.0F, 1.0F),
                PartPose.ZERO);
        root.addOrReplaceChild("boot_base", CubeListBuilder.create()
                .texOffs(32, 18).addBox(-3.0F, 9.0F, -3.1F, 6.0F, 3.0F, 6.2F)
                .texOffs(58, 18).addBox(-3.5F, 10.0F, -5.0F, 7.0F, 2.0F, 2.0F)
                .texOffs(88, 18).addBox(-2.0F, 11.0F, 2.8F, 4.0F, 1.0F, 2.0F),
                PartPose.ZERO);
        root.addOrReplaceChild("boot_glow", CubeListBuilder.create()
                .texOffs(0, 26).addBox(-2.0F, 10.0F, -3.18F, 4.0F, 1.0F, 1.0F)
                .texOffs(10, 26).addBox(-1.0F, 11.0F, -5.08F, 2.0F, 1.0F, 1.0F),
                PartPose.ZERO);

        PartDefinition tabard = root.getChild("body_base").addOrReplaceChild("body_tabard",
                CubeListBuilder.create().texOffs(0, 30).addBox(-2.5F, 0.0F, -1.0F, 5.0F, 8.0F, 1.0F)
                        .texOffs(12, 30).addBox(-3.5F, 7.0F, -1.0F, 2.0F, 5.0F, 1.0F)
                        .texOffs(20, 30).addBox(1.5F, 7.0F, -1.0F, 2.0F, 5.0F, 1.0F),
                PartPose.offset(0.0F, 11.0F, -3.5F));
        root.getChild("body_glow").addOrReplaceChild("body_tabard_glow",
                CubeListBuilder.create().texOffs(28, 30).addBox(-1.0F, 6.0F, -1.08F, 2.0F, 1.0F, 1.0F)
                        .texOffs(34, 30).addBox(-1.0F, 1.0F, -1.08F, 2.0F, 3.0F, 1.0F),
                PartPose.offset(0.0F, 11.0F, -3.5F));

        root.getChild("body_base").addOrReplaceChild("body_mantle",
                CubeListBuilder.create().texOffs(44, 30).addBox(-5.0F, 0.0F, 0.0F, 10.0F, 6.0F, 1.0F)
                        .texOffs(68, 30).addBox(-5.0F, 6.0F, 0.0F, 4.0F, 7.0F, 1.0F)
                        .texOffs(80, 30).addBox(-1.0F, 6.0F, 0.0F, 4.0F, 8.0F, 1.0F)
                        .texOffs(92, 30).addBox(3.0F, 6.0F, 0.0F, 2.0F, 5.0F, 1.0F),
                PartPose.offset(0.0F, 1.0F, 3.5F));
        root.getChild("body_glow").addOrReplaceChild("body_mantle_glow",
                CubeListBuilder.create().texOffs(104, 30).addBox(-4.0F, 12.0F, -0.08F, 3.0F, 1.0F, 1.0F)
                        .texOffs(116, 30).addBox(-1.0F, 13.0F, -0.08F, 3.0F, 1.0F, 1.0F),
                PartPose.offset(0.0F, 1.0F, 3.5F));

        return LayerDefinition.create(mesh, 128, 128);
    }

    private static void renderPart(PoseStack poseStack, MultiBufferSource buffers, int light,
                                   ModelPart anchor, ModelPart base, ModelPart glow) {
        poseStack.pushPose();
        anchor.translateAndRotate(poseStack);
        base.render(poseStack, buffers.getBuffer(RenderType.entityCutoutNoCull(ARMOR_TEXTURE)),
                light, OverlayTexture.NO_OVERLAY);
        glow.render(poseStack, buffers.getBuffer(RenderType.eyes(GLOW_TEXTURE)),
                light, OverlayTexture.NO_OVERLAY);
        poseStack.popPose();
    }

    @Override
    public void render(PoseStack poseStack, MultiBufferSource buffers, int packedLight,
                       AbstractClientPlayer player, float limbSwing, float limbSwingAmount,
                       float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
        PlayerModel<AbstractClientPlayer> model = getParentModel();
        float wind = 0.095F * Mth.sin(ageInTicks * 0.075F) + 0.045F * Mth.cos(ageInTicks * 0.15F);
        float speed = (float)Math.min(0.4D, player.getDeltaMovement().horizontalDistance() * 0.32D);
        tabard.xRot = -0.05F + wind * 0.6F - speed * 0.3F;
        tabardGlow.xRot = tabard.xRot;
        mantle.xRot = 0.08F + wind + speed * 0.9F;
        mantleGlow.xRot = mantle.xRot;

        if (player.getItemBySlot(EquipmentSlot.HEAD).is(RiftLord.MASTER_ARMORER_HELMET.get()))
            renderPart(poseStack, buffers, packedLight, model.head, headBase, headGlow);
        if (player.getItemBySlot(EquipmentSlot.CHEST).is(RiftLord.MASTER_ARMORER_ARMOR.get(0).get())) {
            renderPart(poseStack, buffers, packedLight, model.body, bodyBase, bodyGlow);
            renderPart(poseStack, buffers, packedLight, model.rightArm, rightArmBase, rightArmGlow);
            renderPart(poseStack, buffers, packedLight, model.leftArm, leftArmBase, leftArmGlow);
        }
        if (player.getItemBySlot(EquipmentSlot.LEGS).is(RiftLord.MASTER_ARMORER_ARMOR.get(1).get())) {
            renderPart(poseStack, buffers, packedLight, model.rightLeg, legBase, legGlow);
            renderPart(poseStack, buffers, packedLight, model.leftLeg, legBase, legGlow);
        }
        if (player.getItemBySlot(EquipmentSlot.FEET).is(RiftLord.MASTER_ARMORER_ARMOR.get(2).get())) {
            renderPart(poseStack, buffers, packedLight, model.rightLeg, bootBase, bootGlow);
            renderPart(poseStack, buffers, packedLight, model.leftLeg, bootBase, bootGlow);
        }
    }
}
