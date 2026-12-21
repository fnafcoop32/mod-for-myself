package com.example.riftlord;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import java.util.*;

final class Abilities {
    // Порядок: разрез, двойной, пространственный, территория (в тиках)
    private static final int[] COOLDOWN = {20, 60, 300, 1200};
    private static final Map<UUID, long[]> READY = new HashMap<>();
    private static final Map<UUID, Domain> DOMAINS = new HashMap<>();
    private record Domain(ResourceKey<Level> dim, Vec3 center, long end) {}

    static boolean fullSet(Player p) {
        EquipmentSlot[] slots = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};
        for (int i = 0; i < 4; i++)
            if (!p.getItemBySlot(slots[i]).is(RiftLord.ARMOR.get(i).get())) return false;
        return true;
    }

    static void use(Player p, int id) {
        if (id < 0 || id >= COOLDOWN.length || !p.isAlive() || p.isSpectator()) return;
        if (!(p.level() instanceof ServerLevel level) || !fullSet(p)) return;
        long now = level.getGameTime();
        long[] ready = READY.computeIfAbsent(p.getUUID(), u -> new long[COOLDOWN.length]);
        if (now < ready[id]) {
            p.displayClientMessage(Component.translatable("msg.riftlord.cooldown",
                    (ready[id] - now + 19) / 20), true);
            return;
        }
        ready[id] = now + COOLDOWN[id];
        DamageSource melee = level.damageSources().playerAttack(p);
        switch (id) {
            case 0 -> slash(level, p, melee, 8, 10f, 0, true);
            case 1 -> {
                slash(level, p, melee, 10, 8f, 1, true);
                slash(level, p, melee, 10, 8f, -1, true);
            }
            // магический урон игнорирует броню, разрез проходит сквозь стены
            case 2 -> slash(level, p, level.damageSources().indirectMagic(p, p), 24, 40f, 0, false);
            case 3 -> DOMAINS.put(p.getUUID(), new Domain(level.dimension(), p.position(), now + 200));
        }
        level.playSound(null, p.blockPosition(),
                id == 3 ? SoundEvents.WITHER_SPAWN : SoundEvents.PLAYER_ATTACK_SWEEP,
                SoundSource.PLAYERS, 1f, id == 2 ? 0.5f : 1f);
    }

    private static void slash(ServerLevel level, Player p, DamageSource src,
                              double range, float damage, int tilt, boolean stopAtWalls) {
        Vec3 eye = p.getEyePosition(), look = p.getLookAngle();
        if (stopAtWalls) range = p.pick(range, 1f, false).getLocation().distanceTo(eye);
        Vec3 side = Vec3.directionFromRotation(0, p.getYRot() + 90);
        Set<LivingEntity> hit = new HashSet<>();
        for (double d = 1; d <= range; d++) {
            Vec3 c = eye.add(look.scale(d));
            hit.addAll(level.getEntitiesOfClass(LivingEntity.class,
                    new net.minecraft.world.phys.AABB(c, c).inflate(1.2),
                    e -> e != p && e.isAlive() && !e.isAlliedTo(p)));
        }
        Vec3 mid = eye.add(look.scale(Math.min(3, range)));
        for (double t = -1.5; t <= 1.5; t += 0.5) {
            Vec3 at = mid.add(side.scale(t)).add(0, t * tilt * 0.6, 0);
            level.sendParticles(ParticleTypes.SWEEP_ATTACK, at.x, at.y, at.z, 1, 0, 0, 0, 0);
        }
        for (LivingEntity e : hit) {
            e.invulnerableTime = 0; // чтобы второй разрез тоже наносил урон
            e.hurt(src, damage);
        }
    }

    static void tick(Player p) {
        if (!(p.level() instanceof ServerLevel level)) return;
        long now = level.getGameTime();
        if (now % 20 == 0 && fullSet(p)) {
            var effects = List.of(MobEffects.DAMAGE_BOOST, MobEffects.MOVEMENT_SPEED,
                    MobEffects.JUMP, MobEffects.DAMAGE_RESISTANCE, MobEffects.HEALTH_BOOST);
            int[] power = {1, 1, 1, 0, 4};
            for (int i = 0; i < power.length; i++)
                p.addEffect(new MobEffectInstance(effects.get(i), 60, power[i], true, false));
        }
        Domain d = DOMAINS.get(p.getUUID());
        if (d == null) return;
        if (now >= d.end || !d.dim.equals(level.dimension()) || !p.isAlive() || !fullSet(p)) {
            DOMAINS.remove(p.getUUID());
            return;
        }
        if (now % 10 != 0) return;
        for (int i = 0; i < 64; i++) {
            double a = i * Math.PI / 32;
            level.sendParticles(ParticleTypes.SOUL_FIRE_FLAME,
                    d.center.x + 10 * Math.cos(a), d.center.y + 0.2, d.center.z + 10 * Math.sin(a),
                    3, 0, 1, 0, 0);
        }
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class,
                new net.minecraft.world.phys.AABB(d.center, d.center).inflate(10),
                e -> e != p && e.isAlive() && !e.isAlliedTo(p) && e.position().distanceTo(d.center) <= 10)) {
            e.invulnerableTime = 0;
            e.hurt(level.damageSources().indirectMagic(p, p), 4f);
            level.sendParticles(ParticleTypes.SWEEP_ATTACK, e.getX(), e.getY(0.5), e.getZ(), 1, 0, 0, 0, 0);
        }
    }

    static void forget(Player p) { DOMAINS.remove(p.getUUID()); }
}
