package com.example.riftlord;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

/** Fixed-orientation item renderer for Armorer props; no inaccessible ItemDisplay setters are needed. */
final class ArmorerWeaponDisplayRenderer extends EntityRenderer<ArmorerWeaponDisplay> {
    private final ItemRenderer itemRenderer;

    @Override
    public ResourceLocation getTextureLocation(ArmorerWeaponDisplay entity) {
        return TextureAtlas.LOCATION_BLOCKS;
    }

    ArmorerWeaponDisplayRenderer(EntityRendererProvider.Context context) {
        super(context);
        itemRenderer = context.getItemRenderer();
        shadowRadius = 0.0F;
    }

    @Override
    public void render(ArmorerWeaponDisplay entity, float entityYaw, float partialTick,
                       PoseStack poseStack, MultiBufferSource buffers, int packedLight) {
        ItemStack stack = entity.getDisplayStack();
        if (!stack.isEmpty()) {
            poseStack.pushPose();
            float yaw = 180.0F - entityYaw;
            poseStack.mulPose(Axis.YP.rotationDegrees(yaw));
            if (entity.getDisplayMode() == ArmorerWeaponDisplay.MODE_FLYING) {
                poseStack.mulPose(Axis.XP.rotationDegrees(-entity.getXRot()));
            }
            if (entity.getDisplayMode() == ArmorerWeaponDisplay.MODE_UPRIGHT) {
                poseStack.translate(0.0D, 0.02D, 0.0D);
            }
            itemRenderer.renderStatic(stack, ItemDisplayContext.FIXED,
                    packedLight, OverlayTexture.NO_OVERLAY, poseStack, buffers,
                    entity.level(), entity.getId());
            poseStack.popPose();
        }
        super.render(entity, entityYaw, partialTick, poseStack, buffers, packedLight);
    }
}
