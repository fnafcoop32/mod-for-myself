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
 * Abyss armor ("Броня Бездны") — real 3D plates rendered on top of the player model:
 * horned crown-helm with a glowing cross visor, layered pauldrons with spikes,
 * a cross-marked breastplate, a swaying tabard and a torn, glowing cape.
 * The whole mesh is packed into 128x128 atlases (abyssal_geometry.png / _glow.png);
 * the vanilla armor layer textures are intentionally transparent so only this
 * geometry is drawn (no doubled armor and no z-fighting).
 */
final class AbyssalArmorLayer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
    private static final ResourceLocation ARMOR_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "textures/models/armor/abyssal_geometry.png");
    private static final ResourceLocation GLOW_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "textures/models/armor/abyssal_geometry_glow.png");

    private final ModelPart headBase, headGlow;
    private final ModelPart bodyBase, bodyGlow;
    private ModelPart armBase, armGlow;
    private final ModelPart rightArmBase, rightArmGlow, leftArmBase, leftArmGlow;
    private final ModelPart legBase, legGlow;
    private final ModelPart bootBase, bootGlow;
    private final ModelPart tabard, tabardGlow, cape, capeGlow;

    AbyssalArmorLayer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) {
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
        armBase = rightArmBase;
        armGlow = rightArmGlow;
        legBase = root.getChild("leg_base");
        legGlow = root.getChild("leg_glow");
        bootBase = root.getChild("boot_base");
        bootGlow = root.getChild("boot_glow");
        tabard = bodyBase.getChild("body_tabard");
        tabardGlow = bodyGlow.getChild("body_tabard_glow");
        cape = bodyBase.getChild("body_cape");
        capeGlow = bodyGlow.getChild("body_cape_glow");
    }

    private static LayerDefinition createGeometry() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();

        // ---- helm: crown crest, twin horns, brow, cheek guards and chin plate ----
        root.addOrReplaceChild("head_base", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-5.0F, -9.0F, -5.0F, 10.0F, 10.0F, 10.0F)
                .texOffs(12, 58).addBox(-5.0F, -7.0F, -6.0F, 10.0F, 2.0F, 1.0F)
                .texOffs(84, 53).addBox(-3.0F, -3.0F, -6.0F, 6.0F, 3.0F, 1.0F)
                .texOffs(42, 38).addBox(-6.0F, -6.0F, -5.0F, 1.0F, 5.0F, 3.0F)
                .texOffs(50, 38).addBox(5.0F, -6.0F, -5.0F, 1.0F, 5.0F, 3.0F)
                .texOffs(88, 20).addBox(-4.0F, -10.0F, 4.0F, 8.0F, 8.0F, 1.0F)
                .texOffs(106, 20).addBox(-1.0F, -14.0F, -2.0F, 2.0F, 5.0F, 4.0F)
                .texOffs(114, 46).addBox(-2.0F, -12.0F, -1.0F, 4.0F, 3.0F, 2.0F)
                .texOffs(32, 46).addBox(-6.0F, -12.0F, -1.0F, 2.0F, 4.0F, 2.0F)
                .texOffs(98, 53).addBox(-8.0F, -14.0F, -1.0F, 2.0F, 2.0F, 2.0F)
                .texOffs(40, 46).addBox(4.0F, -12.0F, -1.0F, 2.0F, 4.0F, 2.0F)
                .texOffs(106, 53).addBox(6.0F, -14.0F, -1.0F, 2.0F, 2.0F, 2.0F)
                .texOffs(58, 38).addBox(-4.0F, 1.0F, 1.0F, 8.0F, 3.0F, 4.0F),
                PartPose.ZERO);
        // ---- glowing visor cross, crest and horn cores ----
        root.addOrReplaceChild("head_glow", CubeListBuilder.create()
                .texOffs(56, 46).addBox(-1.0F, -8.0F, -5.05F, 2.0F, 5.0F, 1.0F)
                .texOffs(86, 58).addBox(-3.0F, -5.0F, -5.05F, 6.0F, 1.0F, 1.0F)
                .texOffs(32, 53).addBox(-1.0F, -13.0F, -2.05F, 2.0F, 4.0F, 1.0F)
                .texOffs(38, 53).addBox(-1.0F, -13.0F, 1.05F, 2.0F, 4.0F, 1.0F)
                .texOffs(62, 58).addBox(-8.0F, -14.0F, -1.05F, 2.0F, 2.0F, 1.0F)
                .texOffs(68, 58).addBox(6.0F, -14.0F, -1.05F, 2.0F, 2.0F, 1.0F),
                PartPose.ZERO);
        // ---- breastplate, belt, collar and hip plates ----
        root.addOrReplaceChild("body_base", CubeListBuilder.create()
                .texOffs(40, 0).addBox(-5.0F, 0.0F, -3.0F, 10.0F, 6.0F, 6.0F)
                .texOffs(32, 30).addBox(-4.0F, 6.0F, -3.0F, 8.0F, 3.0F, 5.0F)
                .texOffs(0, 30).addBox(-5.0F, 9.0F, -3.0F, 10.0F, 2.0F, 6.0F)
                .texOffs(68, 46).addBox(-4.0F, -1.0F, -2.0F, 8.0F, 1.0F, 4.0F)
                .texOffs(34, 58).addBox(-4.0F, -2.0F, 3.0F, 8.0F, 2.0F, 1.0F)
                .texOffs(22, 20).addBox(-4.0F, 0.0F, 3.0F, 8.0F, 9.0F, 1.0F)
                .texOffs(44, 53).addBox(-5.0F, 9.0F, -4.0F, 2.0F, 4.0F, 1.0F)
                .texOffs(50, 53).addBox(3.0F, 9.0F, -4.0F, 2.0F, 4.0F, 1.0F)
                .texOffs(56, 53).addBox(-5.0F, 9.0F, 3.0F, 2.0F, 4.0F, 1.0F)
                .texOffs(62, 53).addBox(3.0F, 9.0F, 3.0F, 2.0F, 4.0F, 1.0F),
                PartPose.ZERO);
        // ---- chest cross, gem and belt gem ----
        root.addOrReplaceChild("body_glow", CubeListBuilder.create()
                .texOffs(62, 46).addBox(-1.0F, 1.0F, -3.05F, 2.0F, 5.0F, 1.0F)
                .texOffs(100, 58).addBox(-3.0F, 3.0F, -3.05F, 6.0F, 1.0F, 1.0F)
                .texOffs(74, 62).addBox(-1.0F, 3.0F, -3.1F, 2.0F, 1.0F, 1.0F)
                .texOffs(74, 58).addBox(-1.0F, 9.0F, -3.1F, 2.0F, 2.0F, 1.0F),
                PartPose.ZERO);
        // ---- layered pauldrons and bracers (mirrored local spaces) ----
        root.addOrReplaceChild("arm_right_base", CubeListBuilder.create()
                .texOffs(40, 20).addBox(-5.0F, -4.0F, -3.0F, 6.0F, 3.0F, 6.0F)
                .texOffs(0, 38).addBox(-5.0F, -1.0F, -3.0F, 2.0F, 2.0F, 6.0F)
                .texOffs(8, 53).addBox(-6.0F, -7.0F, -1.0F, 2.0F, 3.0F, 2.0F)
                .texOffs(96, 0).addBox(-3.5F, 5.0F, -3.0F, 5.0F, 4.0F, 6.0F)
                .texOffs(82, 38).addBox(-3.5F, 9.0F, -3.0F, 5.0F, 1.0F, 6.0F),
                PartPose.ZERO);
        root.addOrReplaceChild("arm_right_glow", CubeListBuilder.create()
                .texOffs(114, 58).addBox(-5.0F, -2.0F, -3.05F, 6.0F, 1.0F, 1.0F)
                .texOffs(120, 53).addBox(-2.0F, 6.0F, -3.05F, 2.0F, 3.0F, 1.0F),
                PartPose.ZERO);
        root.addOrReplaceChild("arm_left_base", CubeListBuilder.create()
                .texOffs(64, 20).addBox(-1.0F, -4.0F, -3.0F, 6.0F, 3.0F, 6.0F)
                .texOffs(16, 38).addBox(3.0F, -1.0F, -3.0F, 2.0F, 2.0F, 6.0F)
                .texOffs(16, 53).addBox(4.0F, -7.0F, -1.0F, 2.0F, 3.0F, 2.0F)
                .texOffs(0, 20).addBox(-1.5F, 5.0F, -3.0F, 5.0F, 4.0F, 6.0F)
                .texOffs(104, 38).addBox(-1.5F, 9.0F, -3.0F, 5.0F, 1.0F, 6.0F),
                PartPose.ZERO);
        root.addOrReplaceChild("arm_left_glow", CubeListBuilder.create()
                .texOffs(0, 62).addBox(-1.0F, -2.0F, -3.05F, 6.0F, 1.0F, 1.0F)
                .texOffs(0, 58).addBox(0.0F, 6.0F, -3.05F, 2.0F, 3.0F, 1.0F),
                PartPose.ZERO);
        // ---- cuisses, knee spikes and greaves ----
        root.addOrReplaceChild("leg_base", CubeListBuilder.create()
                .texOffs(72, 0).addBox(-3.0F, 1.0F, -3.0F, 6.0F, 5.0F, 6.0F)
                .texOffs(58, 30).addBox(-3.0F, 6.0F, -3.0F, 6.0F, 2.0F, 6.0F)
                .texOffs(24, 53).addBox(-1.0F, 5.0F, -5.0F, 2.0F, 3.0F, 2.0F)
                .texOffs(106, 30).addBox(-2.5F, 8.0F, -3.0F, 5.0F, 2.0F, 6.0F),
                PartPose.ZERO);
        root.addOrReplaceChild("leg_glow", CubeListBuilder.create()
                .texOffs(6, 58).addBox(-1.0F, 2.0F, -3.05F, 2.0F, 3.0F, 1.0F)
                .texOffs(14, 62).addBox(-3.0F, 7.0F, -3.55F, 6.0F, 1.0F, 1.0F)
                .texOffs(80, 58).addBox(-1.0F, 8.0F, -3.05F, 2.0F, 2.0F, 1.0F),
                PartPose.ZERO);
        // ---- armoured boots ----
        root.addOrReplaceChild("boot_base", CubeListBuilder.create()
                .texOffs(82, 30).addBox(-3.0F, 10.0F, -3.0F, 6.0F, 2.0F, 6.0F)
                .texOffs(68, 53).addBox(-3.0F, 10.0F, -5.0F, 6.0F, 2.0F, 2.0F)
                .texOffs(52, 58).addBox(-2.0F, 10.0F, 3.0F, 4.0F, 2.0F, 1.0F),
                PartPose.ZERO);
        root.addOrReplaceChild("boot_glow", CubeListBuilder.create()
                .texOffs(48, 62).addBox(-2.0F, 10.0F, -3.05F, 4.0F, 1.0F, 1.0F)
                .texOffs(80, 62).addBox(-1.0F, 11.0F, -5.05F, 2.0F, 1.0F, 1.0F),
                PartPose.ZERO);
        // ---- swaying tabard and torn cape, parented to the chest ----
        PartDefinition body_tabard_def = root.getChild("body_base").addOrReplaceChild("body_tabard", CubeListBuilder.create()
                .texOffs(32, 38).addBox(-2.0F, 0.0F, -1.0F, 4.0F, 7.0F, 1.0F),
                PartPose.offset(0.0F, 11.0F, -3.5F));
        PartDefinition body_tabard_glow_def = root.getChild("body_glow").addOrReplaceChild("body_tabard_glow", CubeListBuilder.create()
                .texOffs(28, 62).addBox(-2.0F, 6.0F, -1.1F, 4.0F, 1.0F, 1.0F)
                .texOffs(114, 53).addBox(-1.0F, 1.0F, -1.1F, 2.0F, 3.0F, 1.0F),
                PartPose.offset(0.0F, 11.0F, -3.5F));
        PartDefinition body_cape_def = root.getChild("body_base").addOrReplaceChild("body_cape", CubeListBuilder.create()
                .texOffs(10, 46).addBox(-5.0F, 0.0F, 0.0F, 10.0F, 5.0F, 1.0F)
                .texOffs(92, 46).addBox(-5.0F, 5.0F, 0.0F, 10.0F, 4.0F, 1.0F)
                .texOffs(48, 46).addBox(-5.0F, 9.0F, 0.0F, 3.0F, 5.0F, 1.0F)
                .texOffs(0, 46).addBox(-2.0F, 9.0F, 0.0F, 4.0F, 6.0F, 1.0F)
                .texOffs(0, 53).addBox(2.0F, 9.0F, 0.0F, 3.0F, 4.0F, 1.0F),
                PartPose.offset(0.0F, 1.0F, 3.5F));
        PartDefinition body_cape_glow_def = root.getChild("body_glow").addOrReplaceChild("body_cape_glow", CubeListBuilder.create()
                .texOffs(58, 62).addBox(-5.0F, 13.0F, -0.1F, 3.0F, 1.0F, 1.0F)
                .texOffs(38, 62).addBox(-2.0F, 14.0F, -0.1F, 4.0F, 1.0F, 1.0F)
                .texOffs(66, 62).addBox(2.0F, 12.0F, -0.1F, 3.0F, 1.0F, 1.0F),
                PartPose.offset(0.0F, 1.0F, 3.5F));

        return LayerDefinition.create(mesh, 128, 128);
    }

    private static void renderAttached(PoseStack poseStack, MultiBufferSource buffers, int packedLight,
                                       ModelPart anchor, ModelPart base, ModelPart glow) {
        poseStack.pushPose();
        anchor.translateAndRotate(poseStack);
        base.render(poseStack, buffers.getBuffer(RenderType.entityCutoutNoCull(ARMOR_TEXTURE)),
                packedLight, OverlayTexture.NO_OVERLAY);
        glow.render(poseStack, buffers.getBuffer(RenderType.eyes(GLOW_TEXTURE)),
                packedLight, OverlayTexture.NO_OVERLAY);
        poseStack.popPose();
    }

    @Override
    public void render(PoseStack poseStack, MultiBufferSource buffers, int packedLight,
                       AbstractClientPlayer player, float limbSwing, float limbSwingAmount,
                       float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
        PlayerModel<AbstractClientPlayer> model = getParentModel();

        // Cloth secondary motion: the tabard and the torn cape always sway a little,
        // and the cape lifts with speed so it never clips the legs while sprinting.
        float wind = 0.10F * Mth.sin(ageInTicks * 0.08F) + 0.05F * Mth.cos(ageInTicks * 0.17F);
        float drift = (float) Math.min(0.35D, player.getDeltaMovement().horizontalDistance() * 0.30D);
        tabard.xRot = -0.06F + wind * 0.55F - drift * 0.35F;
        tabardGlow.xRot = tabard.xRot;
        cape.xRot = 0.10F + wind + drift * 0.85F;
        capeGlow.xRot = cape.xRot;

        if (player.getItemBySlot(EquipmentSlot.HEAD).is(RiftLord.ABYSSAL_HELMET.get())) {
            renderAttached(poseStack, buffers, packedLight, model.head, headBase, headGlow);
        }
        if (player.getItemBySlot(EquipmentSlot.CHEST).is(RiftLord.ABYSSAL_ARMOR.get(0).get())) {
            renderAttached(poseStack, buffers, packedLight, model.body, bodyBase, bodyGlow);
            armBase = rightArmBase;
            armGlow = rightArmGlow;
            renderAttached(poseStack, buffers, packedLight, model.rightArm, armBase, armGlow);
            armBase = leftArmBase;
            armGlow = leftArmGlow;
            renderAttached(poseStack, buffers, packedLight, model.leftArm, armBase, armGlow);
        }
        if (player.getItemBySlot(EquipmentSlot.LEGS).is(RiftLord.ABYSSAL_ARMOR.get(1).get())) {
            renderAttached(poseStack, buffers, packedLight, model.rightLeg, legBase, legGlow);
            renderAttached(poseStack, buffers, packedLight, model.leftLeg, legBase, legGlow);
        }
        if (player.getItemBySlot(EquipmentSlot.FEET).is(RiftLord.ABYSSAL_ARMOR.get(2).get())) {
            renderAttached(poseStack, buffers, packedLight, model.leftLeg, bootBase, bootGlow);
            renderAttached(poseStack, buffers, packedLight, model.rightLeg, bootBase, bootGlow);
        }
    }
}