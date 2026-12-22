package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** Marker block entity used by the client renderer for the single visible centre of a rift. */
final class RiftPortalBlockEntity extends BlockEntity {
    RiftPortalBlockEntity(BlockPos pos, BlockState state) {
        super(RiftLord.RIFT_PORTAL_ENTITY.get(), pos, state);
    }
}
