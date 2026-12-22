package com.example.riftlord;

import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.core.Direction;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import com.mojang.blaze3d.vertex.PoseStack;

/** Renders a natural rift using the exact same mesh and dimensions as PhaseClient. */
final class RiftPortalBlockRenderer implements BlockEntityRenderer<RiftPortalBlockEntity> {
    RiftPortalBlockRenderer(BlockEntityRendererProvider.Context context) {}

    @Override
    public void render(RiftPortalBlockEntity entity, float partialTick, PoseStack poseStack,
                       MultiBufferSource buffers, int packedLight, int packedOverlay) {
        if (!entity.getBlockState().getValue(RiftPortalBlock.CORE) || entity.getLevel() == null) return;
        Direction facing = entity.getBlockState().getValue(RiftPortalBlock.FACING);
        float yaw = facing.toYRot();
        float age = entity.getLevel().getGameTime() + partialTick;
        int stage = entity.getBlockState().getValue(RiftPortalBlock.DANGEROUS) ? 4 : 2;
        RiftTearVisual.draw(poseStack.last().pose(), buffers, new Vec3(0.5, 0.2, 0.5), yaw, age,
                entity.getLevel().getGameTime() + partialTick, stage);
    }

    @Override
    public int getViewDistance() { return 96; }

    @Override
    public AABB getRenderBoundingBox(RiftPortalBlockEntity entity) {
        return new AABB(entity.getBlockPos()).inflate(2.0, 2.0, 2.0);
    }
}
