package com.example.riftlord;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.phys.BlockHitResult;

/** Invisible trigger cells; one centre block entity renders the full phase-style tear. */
final class RiftPortalBlock extends BaseEntityBlock {
    private static final MapCodec<RiftPortalBlock> CODEC = simpleCodec(RiftPortalBlock::new);
    static final DirectionProperty FACING = BlockStateProperties.HORIZONTAL_FACING;
    static final BooleanProperty CORE = BooleanProperty.create("core");
    static final BooleanProperty DANGEROUS = BooleanProperty.create("dangerous");

    RiftPortalBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any()
                .setValue(FACING, Direction.NORTH)
                .setValue(CORE, false)
                .setValue(DANGEROUS, false));
    }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<net.minecraft.world.level.block.Block, BlockState> builder) {
        builder.add(FACING, CORE, DANGEROUS);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new RiftPortalBlockEntity(pos, state);
    }

    @Override
    public RenderShape getRenderShape(BlockState state) {
        return state.getValue(CORE) ? RenderShape.INVISIBLE : RenderShape.MODEL;
    }

    @Override
    public void entityInside(BlockState state, Level level, BlockPos pos, Entity entity) {
        if (!level.isClientSide && entity instanceof ServerPlayer player) {
            RiftArenaManager.portalContact(player, pos);
        }
        super.entityInside(state, level, pos, entity);
    }

    @Override
    public InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos,
                                             Player player, BlockHitResult hit) {
        if (!level.isClientSide && player instanceof ServerPlayer serverPlayer) {
            RiftArenaManager.portalContact(serverPlayer, pos);
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (!state.getValue(CORE)) return;
        if (random.nextInt(2) == 0) {
            level.addParticle(ParticleTypes.CRIMSON_SPORE,
                    pos.getX() + 0.5 + (random.nextDouble() - 0.5) * 1.5,
                    pos.getY() + random.nextDouble() * 3.0 - 1.0,
                    pos.getZ() + 0.5,
                    (random.nextDouble() - 0.5) * 0.025,
                    (random.nextDouble() - 0.5) * 0.04,
                    (random.nextDouble() - 0.5) * 0.025);
        }
        if (random.nextInt(state.getValue(DANGEROUS) ? 5 : 8) == 0) {
            level.addParticle(ParticleTypes.ELECTRIC_SPARK,
                    pos.getX() + 0.5 + (random.nextDouble() - 0.5) * 1.8,
                    pos.getY() + random.nextDouble() * 3.0 - 1.0,
                    pos.getZ() + 0.5,
                    (random.nextDouble() - 0.5) * 0.04,
                    (random.nextDouble() - 0.5) * 0.06,
                    (random.nextDouble() - 0.5) * 0.04);
        }
        if (state.getValue(DANGEROUS) && random.nextInt(4) == 0) {
            level.addParticle(ParticleTypes.WITCH,
                    pos.getX() + 0.5 + (random.nextDouble() - 0.5) * 1.7,
                    pos.getY() + random.nextDouble() * 3.0 - 1.0,
                    pos.getZ() + 0.5,
                    (random.nextDouble() - 0.5) * 0.018,
                    (random.nextDouble() - 0.5) * 0.025,
                    (random.nextDouble() - 0.5) * 0.018);
        }
    }
}
