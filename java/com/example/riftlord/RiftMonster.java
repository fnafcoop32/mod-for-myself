package com.example.riftlord;

import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

/** Общее для существ разлома: выход из щели, замахи, красные зоны и распад при смерти. */
abstract class RiftMonster extends Monster {
    static final int EMERGE = 35;
    private static final EntityDataAccessor<Boolean> WINDUP =
            SynchedEntityData.defineId(RiftMonster.class, EntityDataSerializers.BOOLEAN);
    private static final DustParticleOptions DANGER = new DustParticleOptions(new Vector3f(1f, 0.05f, 0.08f), 1.5f);

    RiftMonster(EntityType<? extends Monster> type, Level level) { super(type, level); }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(WINDUP, false);
    }

    boolean windingUp() { return entityData.get(WINDUP); }
    void setWindup(boolean value) { entityData.set(WINDUP, value); }
    boolean emerging() { return tickCount < EMERGE; }

    @Override
    protected boolean isImmobile() { return super.isImmobile() || emerging() || windingUp(); }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (emerging() && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) return false;
        return super.hurt(source, amount);
    }

    @Override
    public void tick() {
        super.tick();
        if (tickCount == 1 && level() instanceof ServerLevel server)
            server.playSound(null, blockPosition(), SoundEvents.PORTAL_TRIGGER, SoundSource.HOSTILE, 0.25f, 1.7f);
    }

    void dangerCircle(ServerLevel level, Vec3 c, double radius) {
        int points = (int) (radius * 10);
        for (int i = 0; i < points; i++) {
            double a = i * Math.PI * 2 / points;
            level.sendParticles(DANGER, c.x + Math.cos(a) * radius, c.y + 0.1, c.z + Math.sin(a) * radius, 1, 0, 0, 0, 0);
        }
    }

    void dangerLine(ServerLevel level, Vec3 from, Vec3 to) {
        Vec3 d = new Vec3(to.x - from.x, 0, to.z - from.z);
        for (double s = 0; s < d.length(); s += 0.4) {
            Vec3 p = from.add(d.normalize().scale(s));
            level.sendParticles(DANGER, p.x, from.y + 0.1, p.z, 1, 0.1, 0, 0.1, 0);
        }
    }

    /** Тело рассыпается на светящиеся осколки. */
    @Override
    protected void tickDeath() {
        if (++deathTime >= 8 && level() instanceof ServerLevel server && !isRemoved()) {
            server.sendParticles(DANGER, getX(), getY(0.5), getZ(), 60, 0.5, 0.8, 0.5, 0);
            server.sendParticles(ParticleTypes.END_ROD, getX(), getY(0.5), getZ(), 30, 0.2, 0.4, 0.2, 0.18);
            server.playSound(null, blockPosition(), SoundEvents.AMETHYST_CLUSTER_BREAK, SoundSource.HOSTILE, 1.4f, 0.6f);
            remove(RemovalReason.KILLED);
        }
    }
}
