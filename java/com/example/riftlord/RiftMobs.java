package com.example.riftlord;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.phys.Vec3;

/** Custom rift creatures. Both have bespoke cube geometry, textures and combat behaviour. */
final class RiftMobs {
    private RiftMobs() {}

    static final class RiftMage extends RiftMonster {
        private int attackCooldown = 55;
        private int castTicks;
        private Vec3 lockedAim = Vec3.ZERO;

        RiftMage(EntityType<? extends Monster> type, Level level) { super(type, level); }

        static AttributeSupplier.Builder createAttributes() {
            return Monster.createMonsterAttributes()
                    .add(Attributes.MAX_HEALTH, 42.0)
                    .add(Attributes.MOVEMENT_SPEED, 0.27)
                    .add(Attributes.ARMOR, 4.0)
                    .add(Attributes.ATTACK_DAMAGE, 4.0)
                    .add(Attributes.FOLLOW_RANGE, 24.0)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.18);
        }

        @Override protected void registerGoals() {
            goalSelector.addGoal(0, new FloatGoal(this));
            goalSelector.addGoal(2, new net.minecraft.world.entity.ai.goal.AvoidEntityGoal<>(this, Player.class, 8.0F, 0.9, 1.15));
            goalSelector.addGoal(3, new WaterAvoidingRandomStrollGoal(this, 0.72));
            goalSelector.addGoal(3, new LookAtPlayerGoal(this, Player.class, 18.0F));
            goalSelector.addGoal(4, new RandomLookAroundGoal(this));
            targetSelector.addGoal(1, new NearestAttackableTargetGoal<>(this, Player.class, true));
        }

        @Override public void tick() {
            super.tick();
            if (level().isClientSide || !(level() instanceof ServerLevel server)) return;
            LivingEntity target = getTarget();
            if (target == null || !target.isAlive()) {
                castTicks = 0;
                setWindup(false);
                return;
            }
            if (emerging()) return;
            if (attackCooldown > 0) attackCooldown--;
            setWindup(castTicks > 0);
            if (castTicks > 0) {
                castTicks--;
                drawCastLine(server);
                if (castTicks % 4 == 0) dangerCircle(server, lockedAim.add(0, -0.9, 0), 1.2);
                if (castTicks == 0) {
                    Vec3 start = position().add(0.0, getBbHeight() * 0.72, 0.0);
                    Vec3 end = lockedAim;
                    Vec3 current = target.position().add(0.0, target.getBbHeight() * 0.5, 0.0);
                    if (distanceToSegment(current, start, end) <= 1.15 && hasLineOfSight(target)) {
                        target.hurt(damageSources().magic(), 7.0F);
                        target.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                                net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN, 35, 0), this);
                    }
                    server.sendParticles(ParticleTypes.CRIMSON_SPORE, end.x, end.y, end.z,
                            24, 0.55, 0.65, 0.55, 0.025);
                    server.playSound(null, blockPosition(), SoundEvents.ILLUSIONER_CAST_SPELL,
                            SoundSource.HOSTILE, 0.38F, 0.72F);
                    attackCooldown = 72;
                }
            } else if (attackCooldown <= 0 && distanceToSqr(target) >= 25.0
                    && distanceToSqr(target) <= 400.0 && hasLineOfSight(target)) {
                lockedAim = target.position().add(0.0, target.getBbHeight() * 0.48, 0.0);
                castTicks = 18;
                server.playSound(null, blockPosition(), SoundEvents.EVOKER_PREPARE_SUMMON,
                        SoundSource.HOSTILE, 0.28F, 0.78F);
            }
        }

        private void drawCastLine(ServerLevel level) {
            if ((tickCount & 1) != 0) return;
            Vec3 start = position().add(0.0, getBbHeight() * 0.72, 0.0);
            Vec3 delta = lockedAim.subtract(start);
            int points = Math.max(2, (int) (delta.length() * 1.4));
            for (int i = 0; i <= points; i++) {
                Vec3 p = start.add(delta.scale(i / (double) points));
                level.sendParticles(i % 3 == 0 ? ParticleTypes.ELECTRIC_SPARK : ParticleTypes.CRIMSON_SPORE,
                        p.x, p.y, p.z, 1, 0.035, 0.035, 0.035, 0.0);
            }
        }

        @Override protected void dropCustomDeathLoot(ServerLevel level, DamageSource source, boolean recentlyHit) {
            super.dropCustomDeathLoot(level, source, recentlyHit);
            spawnAtLocation(RiftLord.RIFT_THREAD.get());
        }

        @Override public float getVoicePitch() { return 1.25f; }
        @Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return SoundEvents.ALLAY_AMBIENT_WITHOUT_ITEM; }
        @Override protected net.minecraft.sounds.SoundEvent getHurtSound(DamageSource source) { return SoundEvents.EVOKER_HURT; }
        @Override protected net.minecraft.sounds.SoundEvent getDeathSound() { return SoundEvents.EVOKER_DEATH; }
    }

    static final class RiftExecutioner extends RiftMonster {
        private int chainCooldown = 95;
        private int slamCooldown = 60;
        private int slamWindup;
        private boolean enraged;
        private int chainWindup;
        private Vec3 lockedChainPoint = Vec3.ZERO;

        RiftExecutioner(EntityType<? extends Monster> type, Level level) { super(type, level); }

        static AttributeSupplier.Builder createAttributes() {
            return Monster.createMonsterAttributes()
                    .add(Attributes.MAX_HEALTH, 230.0)
                    .add(Attributes.MOVEMENT_SPEED, 0.285)
                    .add(Attributes.ARMOR, 13.0)
                    .add(Attributes.ATTACK_DAMAGE, 16.0)
                    .add(Attributes.FOLLOW_RANGE, 32.0)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.68);
        }

        @Override protected void registerGoals() {
            goalSelector.addGoal(0, new FloatGoal(this));
            goalSelector.addGoal(2, new MeleeAttackGoal(this, 1.0, true));
            goalSelector.addGoal(3, new WaterAvoidingRandomStrollGoal(this, 0.65));
            goalSelector.addGoal(4, new LookAtPlayerGoal(this, Player.class, 18.0F));
            goalSelector.addGoal(5, new RandomLookAroundGoal(this));
            targetSelector.addGoal(1, new NearestAttackableTargetGoal<>(this, Player.class, true));
        }

        @Override public void tick() {
            super.tick();
            if (level().isClientSide || !(level() instanceof ServerLevel server)) return;
            LivingEntity target = getTarget();
            if (target == null || !target.isAlive()) {
                chainWindup = 0;
                slamWindup = 0;
                setWindup(false);
                return;
            }
            if (emerging()) return;
            if (!enraged && getHealth() < getMaxHealth() * 0.4f) {
                enraged = true;
                getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(0.36);
                server.playSound(null, blockPosition(), SoundEvents.RAVAGER_ROAR, SoundSource.HOSTILE, 2f, 0.55f);
            }
            if (enraged) {
                server.sendParticles(ParticleTypes.FLAME, getX(), getY(0.6), getZ(), 2, 0.5, 0.7, 0.5, 0.01);
                if (slamCooldown > 0) slamCooldown--;
                if (slamWindup == 0 && slamCooldown == 0 && chainWindup == 0 && distanceToSqr(target) < 30) slamWindup = 30;
            }
            if (slamWindup > 0) {
                setWindup(true);
                getNavigation().stop();
                if (slamWindup % 3 == 0) dangerCircle(server, position(), 5.0);
                if (--slamWindup == 0) {
                    for (LivingEntity e : server.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(5),
                            e -> !(e instanceof RiftMonster) && distanceToSqr(e) <= 25)) {
                        if (e.hurt(damageSources().mobAttack(this), 18f)) e.setDeltaMovement(e.getDeltaMovement().add(0, 0.6, 0));
                    }
                    server.sendParticles(ParticleTypes.EXPLOSION, getX(), getY() + 0.3, getZ(), 8, 2, 0.1, 2, 0);
                    server.playSound(null, blockPosition(), SoundEvents.ANVIL_LAND, SoundSource.HOSTILE, 1f, 0.5f);
                    slamCooldown = 110;
                    setWindup(false);
                }
                return;
            }
            setWindup(chainWindup > 0);
            if (chainCooldown > 0) chainCooldown--;
            if (chainWindup > 0) {
                chainWindup--;
                drawChain(server);
                if (chainWindup % 3 == 0) dangerLine(server, position(), lockedChainPoint);
                if (chainWindup == 0) {
                    Vec3 start = position().add(0.0, getBbHeight() * 0.62, 0.0);
                    Vec3 current = target.position().add(0.0, target.getBbHeight() * 0.5, 0.0);
                    double miss = distanceToSegment(current, start, lockedChainPoint);
                    // The chain is a narrow, telegraphed line. Side-stepping the marked lane avoids it.
                    if (miss <= 1.0 && start.distanceTo(current) <= 13.5) {
                        target.hurt(damageSources().mobAttack(this), 13.0F);
                        Vec3 pull = position().subtract(target.position()).normalize().scale(0.48);
                        target.setDeltaMovement(target.getDeltaMovement().add(pull.x, 0.16, pull.z));
                    } else {
                        server.sendParticles(ParticleTypes.SMOKE, lockedChainPoint.x, lockedChainPoint.y,
                                lockedChainPoint.z, 12, 0.35, 0.35, 0.35, 0.015);
                    }
                    server.playSound(null, blockPosition(), SoundEvents.CHAIN_HIT,
                            SoundSource.HOSTILE, 0.52F, 0.62F);
                    chainCooldown = 112;
                }
            } else if (chainCooldown <= 0 && distanceToSqr(target) >= 9.0
                    && distanceToSqr(target) <= 190.0 && hasLineOfSight(target)) {
                lockedChainPoint = target.position().add(0.0, target.getBbHeight() * 0.5, 0.0);
                chainWindup = 24;
                server.playSound(null, blockPosition(), SoundEvents.CHAIN_PLACE,
                        SoundSource.HOSTILE, 0.42F, 0.58F);
            }
        }

        private void drawChain(ServerLevel level) {
            Vec3 start = position().add(0.0, getBbHeight() * 0.62, 0.0);
            Vec3 delta = lockedChainPoint.subtract(start);
            int points = Math.max(2, (int) (delta.length() * 1.8));
            for (int i = 0; i <= points; i++) {
                Vec3 p = start.add(delta.scale(i / (double) points));
                if (i % 2 == 0) {
                    level.sendParticles(ParticleTypes.CRIMSON_SPORE, p.x, p.y, p.z,
                            1, 0.025, 0.025, 0.025, 0.0);
                }
                if (i % 5 == 0) {
                    level.sendParticles(ParticleTypes.ELECTRIC_SPARK, p.x, p.y, p.z,
                            1, 0.02, 0.02, 0.02, 0.0);
                }
            }
        }

        @Override protected void dropCustomDeathLoot(ServerLevel level, DamageSource source, boolean recentlyHit) {
            super.dropCustomDeathLoot(level, source, recentlyHit);
            spawnAtLocation(RiftLord.EXECUTIONER_BRAND.get());
        }

        @Override public float getVoicePitch() { return 0.6f; }
        @Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return SoundEvents.RAVAGER_AMBIENT; }
        @Override protected net.minecraft.sounds.SoundEvent getHurtSound(DamageSource source) { return SoundEvents.RAVAGER_HURT; }
        @Override protected net.minecraft.sounds.SoundEvent getDeathSound() { return SoundEvents.RAVAGER_DEATH; }
    }


    static final class RiftSentinel extends RiftMonster {
        private int blinkCooldown = 80;

        RiftSentinel(EntityType<? extends Monster> type, Level level) { super(type, level); }

        static AttributeSupplier.Builder createAttributes() {
            return Monster.createMonsterAttributes()
                    .add(Attributes.MAX_HEALTH, 80.0)
                    .add(Attributes.MOVEMENT_SPEED, 0.18)
                    .add(Attributes.ARMOR, 10.0)
                    .add(Attributes.ATTACK_DAMAGE, 9.0)
                    .add(Attributes.FOLLOW_RANGE, 28.0)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.85);
        }

        @Override protected void registerGoals() {
            goalSelector.addGoal(0, new FloatGoal(this));
            goalSelector.addGoal(1, new GuardMageGoal(this));
            goalSelector.addGoal(2, new MeleeAttackGoal(this, 0.85, true));
            goalSelector.addGoal(3, new WaterAvoidingRandomStrollGoal(this, 0.6));
            goalSelector.addGoal(3, new LookAtPlayerGoal(this, Player.class, 16.0F));
            goalSelector.addGoal(4, new RandomLookAroundGoal(this));
            targetSelector.addGoal(1, new NearestAttackableTargetGoal<>(this, Player.class, true));
        }

        @Override public void aiStep() {
            super.aiStep();
            if (level().isClientSide) return;
            if (emerging()) return;
            if (blinkCooldown > 0) blinkCooldown--;
            LivingEntity target = getTarget();
            if (target == null || blinkCooldown > 0 || random.nextInt(40) != 0) return;
            if (distanceTo(target) < 4.0 || distanceTo(target) > 16.0) return;
            float yaw = target.getYRot() * ((float) Math.PI / 180F);
            double bx = target.getX() + Mth.sin(yaw) * 2.4;
            double bz = target.getZ() - Mth.cos(yaw) * 2.4;
            teleportTo(bx, target.getY(), bz);
            blinkCooldown = 100 + random.nextInt(40);
            level().playSound(null, blockPosition(), SoundEvents.ENDERMAN_TELEPORT, SoundSource.HOSTILE, 1.0F, 0.7F);
            if (level() instanceof ServerLevel sl) {
                sl.sendParticles(ParticleTypes.PORTAL, getX(), getY() + 1.2, getZ(), 24, 0.4, 0.6, 0.4, 0.15);
            }
        }

        @Override protected void dropCustomDeathLoot(ServerLevel level, DamageSource source, boolean recentlyHit) {
            super.dropCustomDeathLoot(level, source, recentlyHit);
            spawnAtLocation(RiftLord.SENTINEL_CORE.get());
        }

        @Override public float getVoicePitch() { return 0.55f; }
        @Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return SoundEvents.IRON_GOLEM_STEP; }
        @Override protected net.minecraft.sounds.SoundEvent getHurtSound(DamageSource source) { return SoundEvents.IRON_GOLEM_HURT; }
        @Override protected net.minecraft.sounds.SoundEvent getDeathSound() { return SoundEvents.IRON_GOLEM_DEATH; }
    }

    static final class FallenBlade extends RiftMonster {
        private int comboStep;
        private int comboReset;
        private int dashCooldown;

        FallenBlade(EntityType<? extends Monster> type, Level level) { super(type, level); }

        static AttributeSupplier.Builder createAttributes() {
            return Monster.createMonsterAttributes()
                    .add(Attributes.MAX_HEALTH, 36.0)
                    .add(Attributes.MOVEMENT_SPEED, 0.38)
                    .add(Attributes.ARMOR, 3.0)
                    .add(Attributes.ATTACK_DAMAGE, 7.0)
                    .add(Attributes.FOLLOW_RANGE, 22.0)
                    .add(Attributes.ATTACK_KNOCKBACK, 0.4);
        }

        @Override protected void registerGoals() {
            goalSelector.addGoal(0, new FloatGoal(this));
            goalSelector.addGoal(1, new FlankGoal(this));
            goalSelector.addGoal(2, new MeleeAttackGoal(this, 1.25, true));
            goalSelector.addGoal(3, new WaterAvoidingRandomStrollGoal(this, 0.9));
            goalSelector.addGoal(3, new LookAtPlayerGoal(this, Player.class, 14.0F));
            goalSelector.addGoal(4, new RandomLookAroundGoal(this));
            targetSelector.addGoal(1, new NearestAttackableTargetGoal<>(this, Player.class, true));
        }

        @Override public void aiStep() {
            super.aiStep();
            if (level().isClientSide) return;
            if (comboReset > 0 && --comboReset == 0) comboStep = 0;
            if (dashCooldown > 0) dashCooldown--;
        }

        @Override public boolean doHurtTarget(net.minecraft.world.entity.Entity target) {
            boolean hit = super.doHurtTarget(target);
            if (!hit || level().isClientSide) return hit;
            comboStep++;
            comboReset = 30;
            if (comboStep >= 3 && dashCooldown <= 0 && target instanceof LivingEntity living) {
                comboStep = 0;
                dashCooldown = 50;
                Vec3 dir = living.position().subtract(position()).normalize();
                setDeltaMovement(dir.x * 1.35, 0.12, dir.z * 1.35);
                hasImpulse = true;
                level().playSound(null, blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.HOSTILE, 1.0F, 1.3F);
                if (level() instanceof ServerLevel sl) {
                    sl.sendParticles(ParticleTypes.SWEEP_ATTACK, getX(), getY() + 1.0, getZ(), 1, 0, 0, 0, 0);
                    sl.sendParticles(ParticleTypes.CRIMSON_SPORE, getX(), getY() + 1.0, getZ(), 12, 0.3, 0.2, 0.3, 0.02);
                }
            }
            return hit;
        }

        @Override protected void dropCustomDeathLoot(ServerLevel level, DamageSource source, boolean recentlyHit) {
            super.dropCustomDeathLoot(level, source, recentlyHit);
            spawnAtLocation(RiftLord.BLADE_SHARD.get());
        }

        @Override public float getVoicePitch() { return 1.4f; }
        @Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return SoundEvents.VEX_AMBIENT; }
        @Override protected net.minecraft.sounds.SoundEvent getHurtSound(DamageSource source) { return SoundEvents.VEX_HURT; }
        @Override protected net.minecraft.sounds.SoundEvent getDeathSound() { return SoundEvents.VEX_DEATH; }
    }

    private static final class GuardMageGoal extends net.minecraft.world.entity.ai.goal.Goal {
        private final RiftSentinel self;
        private Vec3 spot;
        GuardMageGoal(RiftSentinel self) {
            this.self = self;
            setFlags(java.util.EnumSet.of(Flag.MOVE));
        }
        @Override public boolean canUse() {
            LivingEntity target = self.getTarget();
            if (target == null || self.emerging() || self.distanceToSqr(target) < 25) return false;
            var mages = self.level().getEntitiesOfClass(RiftMage.class, self.getBoundingBox().inflate(20), RiftMage::isAlive);
            if (mages.isEmpty()) return false;
            Vec3 mage = mages.get(0).position();
            spot = mage.add(target.position().subtract(mage).normalize().scale(2.5));
            return self.position().distanceToSqr(spot) > 2;
        }
        @Override public void start() { self.getNavigation().moveTo(spot.x, spot.y, spot.z, 1.1); }
        @Override public boolean canContinueToUse() { return !self.getNavigation().isDone() && self.tickCount % 20 != 0; }
    }

    private static final class FlankGoal extends net.minecraft.world.entity.ai.goal.Goal {
        private final FallenBlade self;
        FlankGoal(FallenBlade self) {
            this.self = self;
            setFlags(java.util.EnumSet.of(Flag.MOVE));
        }
        @Override public boolean canUse() {
            LivingEntity target = self.getTarget();
            if (target == null || self.emerging()) return false;
            double d = self.distanceToSqr(target);
            Vec3 toSelf = self.position().subtract(target.position()).normalize();
            boolean inFront = toSelf.dot(Vec3.directionFromRotation(0, target.getYRot())) > -0.3;
            return inFront && d > 9 && d < 200;
        }
        @Override public void tick() {
            LivingEntity target = self.getTarget();
            if (target == null || self.tickCount % 5 != 0) return;
            Vec3 behind = target.position().subtract(Vec3.directionFromRotation(0, target.getYRot()).scale(2.5));
            self.getNavigation().moveTo(behind.x, behind.y, behind.z, 1.3);
        }
    }

    private static double distanceToSegment(Vec3 point, Vec3 start, Vec3 end) {
        Vec3 line = end.subtract(start);
        double length = line.lengthSqr();
        if (length < 1.0E-6) return point.distanceTo(start);
        double t = Mth.clamp(point.subtract(start).dot(line) / length, 0.0, 1.0);
        return point.distanceTo(start.add(line.scale(t)));
    }


}
