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
 * Real, separately rendered 3D ornaments for the Blood Monarch armor.
 * Horns are attached to the player's head; shoulder plates and levitating
 * shards are attached to the torso and animated independently.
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

        return LayerDefinition.create(mesh, 64, 64);
    }

    @Override
    public void render(PoseStack poseStack, MultiBufferSource buffer, int packedLight,
                       AbstractClientPlayer player, float limbSwing, float limbSwingAmount,
                       float partialTicks, float ageInTicks, float netHeadYaw, float headPitch) {
        boolean hasHelmet = player.getItemBySlot(EquipmentSlot.HEAD).is(RiftLord.HELMET.get());
        boolean hasChestplate = player.getItemBySlot(EquipmentSlot.CHEST).is(RiftLord.ARMOR.get(0).get());
        if (!hasHelmet && !hasChestplate) return;

        if (hasHelmet) {
            poseStack.pushPose();
            getParentModel().head.translateAndRotate(poseStack);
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
            bodyGeometry.render(poseStack, buffer.getBuffer(RenderType.entityCutoutNoCull(GEOMETRY_TEXTURE)),
                    packedLight, OverlayTexture.NO_OVERLAY);
            bodyGlow.render(poseStack, buffer.getBuffer(RenderType.eyes(GLOW_TEXTURE)),
                    0x00F000F0, OverlayTexture.NO_OVERLAY);
            poseStack.popPose();
        }
    }
}
