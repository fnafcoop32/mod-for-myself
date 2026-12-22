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

    static final class RiftMage extends Monster {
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
            goalSelector.addGoal(2, new MeleeAttackGoal(this, 0.72, true));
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
                return;
            }
            if (attackCooldown > 0) attackCooldown--;
            if (castTicks > 0) {
                castTicks--;
                drawCastLine(server);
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

        @Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return SoundEvents.ALLAY_AMBIENT_WITHOUT_ITEM; }
        @Override protected net.minecraft.sounds.SoundEvent getHurtSound(DamageSource source) { return SoundEvents.EVOKER_HURT; }
        @Override protected net.minecraft.sounds.SoundEvent getDeathSound() { return SoundEvents.EVOKER_DEATH; }
    }

    static final class RiftExecutioner extends Monster {
        private int chainCooldown = 95;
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
                return;
            }
            if (chainCooldown > 0) chainCooldown--;
            if (chainWindup > 0) {
                chainWindup--;
                drawChain(server);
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

        @Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return SoundEvents.RAVAGER_AMBIENT; }
        @Override protected net.minecraft.sounds.SoundEvent getHurtSound(DamageSource source) { return SoundEvents.RAVAGER_HURT; }
        @Override protected net.minecraft.sounds.SoundEvent getDeathSound() { return SoundEvents.RAVAGER_DEATH; }
    }

    private static double distanceToSegment(Vec3 point, Vec3 start, Vec3 end) {
        Vec3 line = end.subtract(start);
        double length = line.lengthSqr();
        if (length < 1.0E-6) return point.distanceTo(start);
        double t = Mth.clamp(point.subtract(start).dot(line) / length, 0.0, 1.0);
        return point.distanceTo(start.add(line.scale(t)));
    }


}
