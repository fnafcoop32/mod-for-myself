package com.example.riftlord;

import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Server-owned item prop used for the Armorer's hand, crate, planted weapons and barrage. */
final class ArmorerWeaponDisplay extends Entity {
    static final int MODE_PROP = 0;
    static final int MODE_UPRIGHT = 1;
    static final int MODE_FLYING = 2;

    private static final EntityDataAccessor<ItemStack> STACK =
            SynchedEntityData.defineId(ArmorerWeaponDisplay.class, EntityDataSerializers.ITEM_STACK);
    private static final EntityDataAccessor<Integer> MODE =
            SynchedEntityData.defineId(ArmorerWeaponDisplay.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> LIFETIME =
            SynchedEntityData.defineId(ArmorerWeaponDisplay.class, EntityDataSerializers.INT);

    ArmorerWeaponDisplay(EntityType<? extends ArmorerWeaponDisplay> type, Level level) {
        super(type, level);
        noPhysics = true;
        setNoGravity(true);
        setInvulnerable(true);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(STACK, ItemStack.EMPTY);
        builder.define(MODE, MODE_PROP);
        builder.define(LIFETIME, 1200);
    }

    void setDisplayStack(ItemStack stack) {
        entityData.set(STACK, stack == null ? ItemStack.EMPTY : stack.copy());
    }

    ItemStack getDisplayStack() {
        return entityData.get(STACK);
    }

    void setDisplayMode(int mode) {
        entityData.set(MODE, mode);
    }

    int getDisplayMode() {
        return entityData.get(MODE);
    }

    void setLifetime(int ticks) {
        entityData.set(LIFETIME, Math.max(1, ticks));
    }

    @Override
    public void tick() {
        super.tick();
        setDeltaMovement(Vec3.ZERO);
        if (!level().isClientSide && tickCount >= entityData.get(LIFETIME)) discard();
    }

    @Override protected void readAdditionalSaveData(net.minecraft.nbt.CompoundTag tag) {}
    @Override protected void addAdditionalSaveData(net.minecraft.nbt.CompoundTag tag) {}
    @Override public boolean shouldBeSaved() { return false; }
}
