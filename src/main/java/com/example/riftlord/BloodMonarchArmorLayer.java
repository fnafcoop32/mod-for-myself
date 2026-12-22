package com.example.riftlord;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.util.Mth;

/**
 * Real, separately rendered 3D armor plates and ornaments for Blood Monarch.
 * Crown, breastplate, arm guards, greaves and boots follow the player's model
 * parts; levitating shards keep their own subtle animation.
 */
final class BloodMonarchArmorLayer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
    private static final ResourceLocation GEOMETRY_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "textures/models/armor/blood_monarch_geometry.png");
    private static final ResourceLocation GLOW_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "textures/models/armor/blood_monarch_geometry_glow.png");

    private final ModelPart headGeometry;
    private final ModelPart headGlow;
    private final ModelPart bodyGeometry;
    private final ModelPart bodyGlow;
    private final ModelPart leftShard;
    private final ModelPart rightShard;
    private final ModelPart backShard;
    private final ModelPart legGeometry;
    private final ModelPart legGlow;
    private final ModelPart bootGeometry;
    private final ModelPart bootGlow;
    private final ModelPart armGeometry;
    private final ModelPart armGlow;

    BloodMonarchArmorLayer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) {
        super(parent);
        ModelPart root = createGeometry().bakeRoot();
        this.headGeometry = root.getChild("head_geometry");
        this.headGlow = root.getChild("head_glow");
        this.bodyGeometry = root.getChild("body_geometry");
        this.bodyGlow = root.getChild("body_glow");
        this.leftShard = bodyGeometry.getChild("left_shard");
        this.rightShard = bodyGeometry.getChild("right_shard");
        this.backShard = bodyGeometry.getChild("back_shard");
        this.legGeometry = root.getChild("leg_geometry");
        this.legGlow = root.getChild("leg_glow");
        this.bootGeometry = root.getChild("boot_geometry");
        this.bootGlow = root.getChild("boot_glow");
        this.armGeometry = root.getChild("arm_geometry");
        this.armGlow = root.getChild("arm_glow");
    }

    private static LayerDefinition createGeometry() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();

        // Head-mounted crown and two curved, stepped horns. These are actual
        // model cubes, not pixels painted onto the armor skin.
        PartDefinition head = root.addOrReplaceChild("head_geometry", CubeListBuilder.create(), PartPose.ZERO);
        head.addOrReplaceChild("crown_band", CubeListBuilder.create()
                .texOffs(24, 0).addBox(-4.5F, -8.0F, -4.55F, 9.0F, 1.8F, 1.8F)
                .texOffs(24, 6).addBox(-4.2F, -8.6F, -3.4F, 8.4F, 1.1F, 1.2F), PartPose.ZERO);
        head.addOrReplaceChild("left_horn", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-1.0F, -1.0F, -1.0F, 2.0F, 3.2F, 2.0F)
                .texOffs(8, 0).addBox(-3.0F, -4.0F, -0.8F, 2.0F, 3.0F, 1.8F)
                .texOffs(16, 0).addBox(-4.1F, -7.0F, -0.45F, 1.5F, 3.2F, 1.4F)
                .texOffs(20, 0).addBox(-4.7F, -9.0F, -0.25F, 1.0F, 2.2F, 1.0F),
                PartPose.offset(-2.7F, -7.2F, 0.0F));
        head.addOrReplaceChild("right_horn", CubeListBuilder.create()
                .texOffs(0, 8).addBox(-1.0F, -1.0F, -1.0F, 2.0F, 3.2F, 2.0F)
                .texOffs(8, 8).addBox(1.0F, -4.0F, -0.8F, 2.0F, 3.0F, 1.8F)
                .texOffs(16, 8).addBox(2.6F, -7.0F, -0.45F, 1.5F, 3.2F, 1.4F)
                .texOffs(20, 8).addBox(3.7F, -9.0F, -0.25F, 1.0F, 2.2F, 1.0F),
                PartPose.offset(2.7F, -7.2F, 0.0F));
        head.addOrReplaceChild("brow_spike", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-1.0F, -10.0F, -4.8F, 2.0F, 2.5F, 1.5F), PartPose.ZERO);
        // Angular cheek plates and a segmented lower faceguard make the crown
        // read as a complete monarch helm rather than a plain helmet with horns.
        head.addOrReplaceChild("left_cheek_guard", CubeListBuilder.create()
                .texOffs(0, 40).addBox(-4.45F, -4.1F, -3.95F, 1.75F, 5.0F, 1.45F)
                .texOffs(0, 40).addBox(-4.75F, -1.7F, -3.25F, 1.0F, 2.2F, 1.0F), PartPose.ZERO);
        head.addOrReplaceChild("right_cheek_guard", CubeListBuilder.create()
                .texOffs(12, 40).addBox(2.7F, -4.1F, -3.95F, 1.75F, 5.0F, 1.45F)
                .texOffs(12, 40).addBox(3.75F, -1.7F, -3.25F, 1.0F, 2.2F, 1.0F), PartPose.ZERO);
        head.addOrReplaceChild("lower_faceguard", CubeListBuilder.create()
                .texOffs(24, 40).addBox(-2.2F, -1.9F, -4.0F, 4.4F, 1.55F, 1.2F)
                .texOffs(24, 40).addBox(-1.1F, -0.8F, -3.8F, 2.2F, 0.9F, 1.0F), PartPose.ZERO);
        head.addOrReplaceChild("crown_side_fins", CubeListBuilder.create()
                .texOffs(36, 40).addBox(-5.0F, -8.0F, -0.8F, 1.0F, 3.0F, 1.3F)
                .texOffs(36, 40).addBox(4.0F, -8.0F, -0.8F, 1.0F, 3.0F, 1.3F), PartPose.ZERO);

        PartDefinition headGlow = root.addOrReplaceChild("head_glow", CubeListBuilder.create(), PartPose.ZERO);
        headGlow.addOrReplaceChild("left_eye", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-3.0F, -4.5F, -4.62F, 2.0F, 0.8F, 0.35F), PartPose.ZERO);
        headGlow.addOrReplaceChild("right_eye", CubeListBuilder.create()
                .texOffs(8, 0).addBox(1.0F, -4.5F, -4.62F, 2.0F, 0.8F, 0.35F), PartPose.ZERO);
        headGlow.addOrReplaceChild("crown_gem", CubeListBuilder.create()
                .texOffs(16, 0).addBox(-1.0F, -7.5F, -5.0F, 2.0F, 2.0F, 0.5F), PartPose.ZERO);

        // Broad 3D shoulder pauldrons and several freely levitating shards.
        PartDefinition body = root.addOrReplaceChild("body_geometry", CubeListBuilder.create(), PartPose.ZERO);
        body.addOrReplaceChild("left_pauldron", CubeListBuilder.create()
                .texOffs(0, 20).addBox(-7.2F, -6.0F, -2.8F, 5.2F, 3.0F, 5.5F)
                .texOffs(20, 20).addBox(-7.4F, -7.2F, -1.8F, 2.0F, 1.8F, 3.5F)
                .texOffs(32, 20).addBox(-6.8F, -8.1F, -0.8F, 1.2F, 2.0F, 1.5F), PartPose.ZERO);
        body.addOrReplaceChild("right_pauldron", CubeListBuilder.create()
                .texOffs(0, 30).addBox(2.0F, -6.0F, -2.8F, 5.2F, 3.0F, 5.5F)
                .texOffs(20, 30).addBox(5.4F, -7.2F, -1.8F, 2.0F, 1.8F, 3.5F)
                .texOffs(32, 30).addBox(5.6F, -8.1F, -0.8F, 1.2F, 2.0F, 1.5F), PartPose.ZERO);
        // Layered breastplate, central reliquary frame and segmented abdominal armor.
        body.addOrReplaceChild("collar_ridge", CubeListBuilder.create()
                .texOffs(36, 40).addBox(-3.5F, -11.2F, -2.6F, 7.0F, 1.5F, 1.0F), PartPose.ZERO);
        body.addOrReplaceChild("heart_frame", CubeListBuilder.create()
                .texOffs(48, 40).addBox(-2.2F, -8.8F, -3.15F, 4.4F, 4.5F, 1.0F)
                .texOffs(48, 40).addBox(-1.7F, -8.2F, -3.35F, 3.4F, 3.5F, 0.65F), PartPose.ZERO);
        body.addOrReplaceChild("lower_rib_plates", CubeListBuilder.create()
                .texOffs(0, 52).addBox(-3.0F, -3.7F, -2.65F, 6.0F, 1.25F, 0.8F)
                .texOffs(0, 52).addBox(-2.7F, -2.2F, -2.5F, 5.4F, 1.1F, 0.7F), PartPose.ZERO);
        body.addOrReplaceChild("back_spine", CubeListBuilder.create()
                .texOffs(30, 52).addBox(-1.0F, -10.0F, 2.0F, 2.0F, 8.5F, 0.8F)
                .texOffs(30, 52).addBox(-2.0F, -9.0F, 2.1F, 4.0F, 1.1F, 0.6F), PartPose.ZERO);

        PartDefinition leftShard = body.addOrReplaceChild("left_shard", CubeListBuilder.create()
                .texOffs(40, 0).addBox(-1.0F, -2.2F, -0.8F, 2.0F, 4.0F, 1.6F)
                .texOffs(48, 0).addBox(-0.5F, -3.0F, -0.4F, 1.0F, 1.3F, 0.9F),
                PartPose.offset(-8.0F, -5.0F, -0.5F));
        PartDefinition rightShard = body.addOrReplaceChild("right_shard", CubeListBuilder.create()
                .texOffs(40, 8).addBox(-1.0F, -2.2F, -0.8F, 2.0F, 4.0F, 1.6F)
                .texOffs(48, 8).addBox(-0.5F, -3.0F, -0.4F, 1.0F, 1.3F, 0.9F),
                PartPose.offset(8.0F, -4.2F, 0.2F));
        PartDefinition backShard = body.addOrReplaceChild("back_shard", CubeListBuilder.create()
                .texOffs(52, 0).addBox(-1.3F, -2.0F, -0.8F, 2.6F, 4.0F, 1.6F),
                PartPose.offset(0.0F, -7.2F, 4.4F));

        PartDefinition bodyGlow = root.addOrReplaceChild("body_glow", CubeListBuilder.create(), PartPose.ZERO);
        bodyGlow.addOrReplaceChild("left_rune", CubeListBuilder.create()
                .texOffs(24, 0).addBox(-5.4F, -5.4F, -2.91F, 1.0F, 2.0F, 0.25F), PartPose.ZERO);
        bodyGlow.addOrReplaceChild("right_rune", CubeListBuilder.create()
                .texOffs(32, 0).addBox(4.4F, -5.4F, -2.91F, 1.0F, 2.0F, 0.25F), PartPose.ZERO);
        bodyGlow.addOrReplaceChild("left_shard_core", CubeListBuilder.create()
                .texOffs(40, 0).addBox(-8.2F, -5.5F, -1.38F, 0.45F, 1.8F, 0.25F), PartPose.ZERO);
        bodyGlow.addOrReplaceChild("right_shard_core", CubeListBuilder.create()
                .texOffs(48, 0).addBox(7.75F, -4.7F, -0.68F, 0.45F, 1.8F, 0.25F), PartPose.ZERO);
        bodyGlow.addOrReplaceChild("heart_core", CubeListBuilder.create()
                .texOffs(24, 8).addBox(-0.9F, -7.9F, -3.72F, 1.8F, 2.2F, 0.22F)
                .texOffs(32, 8).addBox(-0.35F, -8.35F, -3.68F, 0.7F, 0.8F, 0.2F), PartPose.ZERO);
        bodyGlow.addOrReplaceChild("collar_runes", CubeListBuilder.create()
                .texOffs(16, 8).addBox(-2.6F, -10.0F, -2.78F, 0.55F, 0.65F, 0.18F)
                .texOffs(16, 8).addBox(2.05F, -10.0F, -2.78F, 0.55F, 0.65F, 0.18F), PartPose.ZERO);

        // Separate 3D greaves follow the player's leg rotations; boots have their
        // own overlapping toe and ankle shells, so every armor slot has depth.
        PartDefinition leg = root.addOrReplaceChild("leg_geometry", CubeListBuilder.create(), PartPose.ZERO);
        leg.addOrReplaceChild("thigh_plate", CubeListBuilder.create()
                .texOffs(0, 51).addBox(-2.25F, 1.0F, -2.5F, 4.5F, 4.0F, 0.9F)
                .texOffs(0, 51).addBox(-1.85F, 1.5F, -2.82F, 3.7F, 3.0F, 0.45F), PartPose.ZERO);
        leg.addOrReplaceChild("knee_guard", CubeListBuilder.create()
                .texOffs(15, 51).addBox(-2.2F, 4.8F, -2.95F, 4.4F, 2.25F, 1.0F)
                .texOffs(15, 51).addBox(-1.1F, 5.0F, -3.18F, 2.2F, 1.65F, 0.35F), PartPose.ZERO);
        leg.addOrReplaceChild("shin_guard", CubeListBuilder.create()
                .texOffs(30, 51).addBox(-2.05F, 7.0F, -2.7F, 4.1F, 4.7F, 0.9F)
                .texOffs(30, 51).addBox(-1.25F, 7.4F, -2.98F, 2.5F, 3.9F, 0.38F), PartPose.ZERO);
        leg.addOrReplaceChild("outer_shin_spikes", CubeListBuilder.create()
                .texOffs(47, 51).addBox(-2.8F, 6.6F, -1.5F, 1.0F, 2.8F, 1.4F)
                .texOffs(47, 51).addBox(1.8F, 6.6F, -1.5F, 1.0F, 2.8F, 1.4F), PartPose.ZERO);

        PartDefinition legGlow = root.addOrReplaceChild("leg_glow", CubeListBuilder.create(), PartPose.ZERO);
        legGlow.addOrReplaceChild("knee_ruby", CubeListBuilder.create()
                .texOffs(0, 16).addBox(-0.55F, 5.25F, -3.24F, 1.1F, 1.05F, 0.16F), PartPose.ZERO);
        legGlow.addOrReplaceChild("shin_inlay", CubeListBuilder.create()
                .texOffs(8, 16).addBox(-0.22F, 7.5F, -3.02F, 0.44F, 3.1F, 0.12F), PartPose.ZERO);

        PartDefinition boots = root.addOrReplaceChild("boot_geometry", CubeListBuilder.create(), PartPose.ZERO);
        boots.addOrReplaceChild("toe_shell", CubeListBuilder.create()
                .texOffs(0, 51).addBox(-2.2F, 9.35F, -3.1F, 4.4F, 2.45F, 5.0F)
                .texOffs(30, 51).addBox(-1.7F, 9.0F, -3.45F, 3.4F, 0.85F, 2.2F), PartPose.ZERO);
        boots.addOrReplaceChild("heel_spurs", CubeListBuilder.create()
                .texOffs(47, 51).addBox(-2.45F, 10.1F, 1.45F, 0.9F, 1.3F, 1.5F)
                .texOffs(47, 51).addBox(1.55F, 10.1F, 1.45F, 0.9F, 1.3F, 1.5F), PartPose.ZERO);
        PartDefinition bootGlow = root.addOrReplaceChild("boot_glow", CubeListBuilder.create(), PartPose.ZERO);
        bootGlow.addOrReplaceChild("toe_rune", CubeListBuilder.create()
                .texOffs(16, 16).addBox(-0.65F, 9.55F, -3.48F, 1.3F, 0.38F, 0.12F), PartPose.ZERO);

        PartDefinition arms = root.addOrReplaceChild("arm_geometry", CubeListBuilder.create(), PartPose.ZERO);
        arms.addOrReplaceChild("forearm_shell", CubeListBuilder.create()
                .texOffs(0, 40).addBox(-1.85F, 2.4F, -2.45F, 3.7F, 5.3F, 0.9F)
                .texOffs(12, 40).addBox(-1.55F, 2.8F, -2.72F, 3.1F, 4.5F, 0.38F), PartPose.ZERO);
        arms.addOrReplaceChild("wrist_cuff", CubeListBuilder.create()
                .texOffs(24, 40).addBox(-2.0F, 7.1F, -2.5F, 4.0F, 1.5F, 1.0F), PartPose.ZERO);
        arms.addOrReplaceChild("forearm_spurs", CubeListBuilder.create()
                .texOffs(36, 40).addBox(-2.2F, 3.8F, -1.0F, 0.7F, 2.4F, 1.5F)
                .texOffs(36, 40).addBox(1.5F, 3.8F, -1.0F, 0.7F, 2.4F, 1.5F), PartPose.ZERO);
        PartDefinition armGlow = root.addOrReplaceChild("arm_glow", CubeListBuilder.create(), PartPose.ZERO);
        armGlow.addOrReplaceChild("forearm_rune", CubeListBuilder.create()
                .texOffs(24, 16).addBox(-0.25F, 3.5F, -2.78F, 0.5F, 3.0F, 0.12F), PartPose.ZERO);
        armGlow.addOrReplaceChild("wrist_line", CubeListBuilder.create()
                .texOffs(32, 16).addBox(-1.1F, 7.35F, -2.78F, 2.2F, 0.18F, 0.12F), PartPose.ZERO);

        return LayerDefinition.create(mesh, 64, 64);
    }

    @Override

    /** Сбрасываем локальные углы, чтобы куски брони не «залипали» в воздухе. */
    private static void resetPart(ModelPart part) {
        part.xRot = 0.0F;
        part.yRot = 0.0F;
        part.zRot = 0.0F;
        part.x = 0.0F;
        part.y = 0.0F;
        part.z = 0.0F;
        for (ModelPart child : part.getAllParts()) {
            if (child != part) {
                child.xRot = 0.0F;
                child.yRot = 0.0F;
                child.zRot = 0.0F;
            }
        }
    }

    public void render(PoseStack poseStack, MultiBufferSource buffer, int packedLight,
                       AbstractClientPlayer player, float limbSwing, float limbSwingAmount,
                       float partialTicks, float ageInTicks, float netHeadYaw, float headPitch) {
        boolean hasHelmet = player.getItemBySlot(EquipmentSlot.HEAD).is(RiftLord.HELMET.get());
        boolean hasChestplate = player.getItemBySlot(EquipmentSlot.CHEST).is(RiftLord.ARMOR.get(0).get());
        boolean hasLeggings = player.getItemBySlot(EquipmentSlot.LEGS).is(RiftLord.ARMOR.get(1).get());
        boolean hasBoots = player.getItemBySlot(EquipmentSlot.FEET).is(RiftLord.ARMOR.get(2).get());
        if (!hasHelmet && !hasChestplate && !hasLeggings && !hasBoots) return;

        if (hasHelmet) {
            poseStack.pushPose();
            getParentModel().head.translateAndRotate(poseStack);
            resetPart(headGeometry);
            resetPart(headGlow);
            headGeometry.render(poseStack, buffer.getBuffer(RenderType.entityCutoutNoCull(GEOMETRY_TEXTURE)),
                    packedLight, OverlayTexture.NO_OVERLAY);
            headGlow.render(poseStack, buffer.getBuffer(RenderType.eyes(GLOW_TEXTURE)),
                    0x00F000F0, OverlayTexture.NO_OVERLAY);
            poseStack.popPose();
        }

        if (hasChestplate) {
            float wobble = ageInTicks * 0.075F;
            leftShard.setPos(-8.0F, -5.0F + Mth.sin(wobble) * 0.45F, -0.5F);
            leftShard.setRotation(0.16F + Mth.sin(wobble * 0.7F) * 0.10F,
                    0.18F + Mth.cos(wobble) * 0.18F, -0.28F + Mth.sin(wobble) * 0.12F);
            rightShard.setPos(8.0F, -4.2F + Mth.cos(wobble * 0.85F) * 0.48F, 0.2F);
            rightShard.setRotation(-0.18F + Mth.cos(wobble) * 0.10F,
                    -0.18F + Mth.sin(wobble * 0.9F) * 0.18F, 0.28F - Mth.cos(wobble) * 0.12F);
            backShard.setPos(0.0F, -7.2F + Mth.sin(wobble * 0.6F + 1.0F) * 0.36F, 4.4F);
            backShard.setRotation(0.15F, wobble * 0.25F, Mth.sin(wobble * 0.5F) * 0.16F);

            poseStack.pushPose();
            getParentModel().body.translateAndRotate(poseStack);
            resetPart(bodyGeometry);
            resetPart(bodyGlow);
            bodyGeometry.render(poseStack, buffer.getBuffer(RenderType.entityCutoutNoCull(GEOMETRY_TEXTURE)),
                    packedLight, OverlayTexture.NO_OVERLAY);
            bodyGlow.render(poseStack, buffer.getBuffer(RenderType.eyes(GLOW_TEXTURE)),
                    0x00F000F0, OverlayTexture.NO_OVERLAY);
            poseStack.popPose();
        }

        if (hasChestplate) {
            renderArm(poseStack, buffer, packedLight, getParentModel().leftArm);
            renderArm(poseStack, buffer, packedLight, getParentModel().rightArm);
        }
        if (hasLeggings) {
            renderLeg(poseStack, buffer, packedLight, getParentModel().leftLeg);
            renderLeg(poseStack, buffer, packedLight, getParentModel().rightLeg);
        }
        if (hasBoots) {
            renderBoot(poseStack, buffer, packedLight, getParentModel().leftLeg);
            renderBoot(poseStack, buffer, packedLight, getParentModel().rightLeg);
        }
    }

    private void renderArm(PoseStack poseStack, MultiBufferSource buffer, int packedLight, ModelPart playerArm) {
        poseStack.pushPose();
        playerArm.translateAndRotate(poseStack);
        resetPart(armGeometry);
        resetPart(armGlow);
        armGeometry.render(poseStack, buffer.getBuffer(RenderType.entityCutoutNoCull(GEOMETRY_TEXTURE)),
                packedLight, OverlayTexture.NO_OVERLAY);
        armGlow.render(poseStack, buffer.getBuffer(RenderType.eyes(GLOW_TEXTURE)),
                0x00F000F0, OverlayTexture.NO_OVERLAY);
        poseStack.popPose();
    }

    private void renderLeg(PoseStack poseStack, MultiBufferSource buffer, int packedLight, ModelPart playerLeg) {
        poseStack.pushPose();
        playerLeg.translateAndRotate(poseStack);
        resetPart(legGeometry);
        resetPart(legGlow);
        legGeometry.render(poseStack, buffer.getBuffer(RenderType.entityCutoutNoCull(GEOMETRY_TEXTURE)),
                packedLight, OverlayTexture.NO_OVERLAY);
        legGlow.render(poseStack, buffer.getBuffer(RenderType.eyes(GLOW_TEXTURE)),
                0x00F000F0, OverlayTexture.NO_OVERLAY);
        poseStack.popPose();
    }

    private void renderBoot(PoseStack poseStack, MultiBufferSource buffer, int packedLight, ModelPart playerLeg) {
        poseStack.pushPose();
        playerLeg.translateAndRotate(poseStack);
        resetPart(bootGeometry);
        resetPart(bootGlow);
        bootGeometry.render(poseStack, buffer.getBuffer(RenderType.entityCutoutNoCull(GEOMETRY_TEXTURE)),
                packedLight, OverlayTexture.NO_OVERLAY);
        bootGlow.render(poseStack, buffer.getBuffer(RenderType.eyes(GLOW_TEXTURE)),
                0x00F000F0, OverlayTexture.NO_OVERLAY);
        poseStack.popPose();
    }
}
