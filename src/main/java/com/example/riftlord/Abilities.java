package com.example.riftlord;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.network.PacketDistributor;
import net.minecraft.core.BlockPos;
import net.minecraft.world.InteractionHand;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.level.BlockEvent;
import java.util.*;

final class Abilities {
    // Порядок: разрез, двойной, пространственный, территория (в тиках)
    private static final int[] COOLDOWN = {20, 60, 300, 1200};
    private static final Map<UUID, long[]> READY = new HashMap<>();
    private static final Map<UUID, Domain> DOMAINS = new HashMap<>();
    private static final double DOMAIN_RADIUS = CrimsonDimension.RADIUS;

    private static final class Domain {
        final ServerLevel level;
        final Vec3 center;
        final long end;
        final List<Entity> visuals = new ArrayList<>();
        final Set<UUID> contained = new HashSet<>();
        long lastDamageTick;

        Domain(ServerLevel level, Vec3 center, long end) {
            this.level = level;
            this.center = center;
            this.end = end;
            this.lastDamageTick = level.getGameTime() - 20;
        }
    }

    static boolean fullSet(Player p) {
        EquipmentSlot[] slots = {EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};
        for (int i = 0; i < slots.length; i++)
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
        switch (id) {
            case 0 -> launch(level, p, 20, 3, 2.6, 0, 10f, true, false);
            case 1 -> {
                launch(level, p, 24, 3, 3.2, 1, 8f, true, false);
                launch(level, p, 24, 3, 3.2, -1, 8f, true, false);
            }
            case 2 -> launch(level, p, 128, 6, 14, 0, 40f, true, true);
            case 3 -> {
                Domain previous = DOMAINS.remove(p.getUUID());
                if (previous != null) clearDomain(previous);
                Domain domain = new Domain(level, p.position(), now + 600);
                domain.contained.add(p.getUUID());
                domain.visuals.addAll(CrimsonDimension.create(level, domain.center));
                DOMAINS.put(p.getUUID(), domain);
            }
        }
        level.playSound(null, p.blockPosition(),
                id == 3 ? SoundEvents.WITHER_SPAWN : SoundEvents.PLAYER_ATTACK_SWEEP,
                SoundSource.PLAYERS, 1f, id == 2 ? 0.5f : 1f);
    }

    private static final List<Flying> FLYING = new ArrayList<>();

    private static final class Flying {
        ServerLevel level; Player owner; Vec3 start, dir, across;
        double done, range, speed, width; float damage; boolean breaks, big;
        final Set<UUID> hit = new HashSet<>();
    }

    private static void launch(ServerLevel level, Player p, double range, double speed, double width,
                               int tilt, float damage, boolean breaks, boolean big) {
        Vec3 eye = p.getEyePosition(), look = p.getLookAngle();
        Vec3 right = Vec3.directionFromRotation(0, p.getYRot() + 90);
        Vec3 hand = eye.add(look.scale(0.5)).add(right.scale(0.35)).add(0, -0.35, 0);
        Vec3 aim = breaks ? eye.add(look.scale(range)) : p.pick(range, 1f, false).getLocation();
        Flying f = new Flying();
        f.level = level; f.owner = p; f.start = hand; f.dir = aim.subtract(hand).normalize();
        f.range = aim.distanceTo(hand); f.speed = speed; f.width = width;
        f.damage = damage; f.breaks = breaks; f.big = big;
        Vec3 side = f.dir.cross(new Vec3(0, 1, 0));
        side = side.lengthSqr() < 1e-4 ? right : side.normalize();
        double roll = tilt == 0 ? 0.25 : tilt * 0.8;
        f.across = side.scale(Math.cos(roll)).add(side.cross(f.dir).scale(Math.sin(roll)));
        FLYING.add(f);
        p.swing(InteractionHand.MAIN_HAND, true);
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(p,
                new FxPayload(hand, f.dir, (float) f.range, tilt, big));
    }

    static void fly() {
        FLYING.removeIf(f -> {
            if (!f.owner.isAlive() || f.owner.level() != f.level) return true;
            double next = Math.min(f.range, f.done + f.speed);
            for (double s = f.done; s <= next; s += 0.5) {
                double w = f.width * Math.min(1, 0.25 + s / 5);
                for (double t = -1; t <= 1; t += 0.5 / Math.max(1, w)) {
                    Vec3 at = f.start.add(f.dir.scale(s - t * t * w * 0.6)).add(f.across.scale(t * w));
                    // не режем то, что позади руки
                    if (at.subtract(f.start).dot(f.dir) < 0) continue;
                    strike(f, at);
                    if (f.breaks) cut(f, BlockPos.containing(at));
                    if (f.big && ((int) (s * 2)) % 4 == 0 && Math.abs(t) < 0.8) {
                        f.level.sendParticles(CrimsonDimension.scarletDust(1.3f), at.x, at.y, at.z, 4, 0.18, 0.18, 0.18, 0.012);
                    } else if (!f.big && ((int) (s * 2)) % 6 == 0 && Math.abs(t) < 0.7) {
                        f.level.sendParticles(ParticleTypes.CRIT, at.x, at.y, at.z, 2, 0.12, 0.12, 0.12, 0.12);
                    }
                }
            }
            f.done = next;
            return next >= f.range;
        });
    }

    private static void strike(Flying f, Vec3 at) {
        for (LivingEntity e : f.level.getEntitiesOfClass(LivingEntity.class,
                new net.minecraft.world.phys.AABB(at, at).inflate(0.6),
                e -> e != f.owner && e.isAlive() && !e.isAlliedTo(f.owner))) {
            if (!f.hit.add(e.getUUID())) continue;
            e.invulnerableTime = 0;
            e.hurt(f.big ? f.level.damageSources().indirectMagic(f.owner, f.owner)
                    : f.level.damageSources().playerAttack(f.owner), f.damage);
            f.level.sendParticles(ParticleTypes.CRIT, e.getX(), e.getY(0.5), e.getZ(), 28, 0.45, 0.55, 0.45, 0.35);
            f.level.sendParticles(CrimsonDimension.scarletDust(1.5f), e.getX(), e.getY(0.5), e.getZ(), 12, 0.35, 0.45, 0.35, 0.018);
        }
    }

    private static void cut(Flying f, BlockPos pos) {
        if (!f.level.isLoaded(pos) || !f.owner.mayBuild() || !f.level.mayInteract(f.owner, pos)) return;
        var state = f.level.getBlockState(pos);
        float hardness = state.getDestroySpeed(f.level, pos);
        // бедрок, обсидиан и блоки с содержимым (сундуки и т.п.) остаются целыми
        if (state.isAir() || hardness < 0 || hardness >= 50 || state.hasBlockEntity()) return;
        if (NeoForge.EVENT_BUS.post(new BlockEvent.BreakEvent(f.level, pos, state, f.owner)).isCanceled()) return;
        f.level.destroyBlock(pos, false, f.owner);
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
        if (now >= d.end || d.level != level || !p.isAlive() || !fullSet(p)) {
            DOMAINS.remove(p.getUUID());
            clearDomain(d);
            return;
        }

        // Capture entities when they enter the dome; captured entities cannot cross the rim.
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class,
                new net.minecraft.world.phys.AABB(d.center.x - DOMAIN_RADIUS - 8, d.center.y - 8, d.center.z - DOMAIN_RADIUS - 8,
                        d.center.x + DOMAIN_RADIUS + 8, d.center.y + DOMAIN_RADIUS + 30, d.center.z + DOMAIN_RADIUS + 8),
                LivingEntity::isAlive)) {
            boolean captured = d.contained.contains(e.getUUID());

            // The visual floor is non-colliding, so this scripted lower seal keeps
            // already captured entities from falling through the bottom of the dome.
            if (captured && e.getY() < d.center.y - 0.25) {
                e.teleportTo(e.getX(), d.center.y + 0.15, e.getZ());
                Vec3 velocity = e.getDeltaMovement();
                if (velocity.y < 0) e.setDeltaMovement(velocity.x, 0.0, velocity.z);
                e.hurtMarked = true;
                continue;
            }

            if (e.getY() < d.center.y - 0.25) continue;
            double distance = e.position().distanceTo(d.center);
            if (distance <= DOMAIN_RADIUS) {
                d.contained.add(e.getUUID());
            } else if (captured) {
                Vec3 outward = e.position().subtract(d.center).normalize();
                Vec3 inside = d.center.add(outward.scale(DOMAIN_RADIUS - 0.8));
                e.teleportTo(inside.x, inside.y, inside.z);
                Vec3 velocity = e.getDeltaMovement();
                double outwardSpeed = velocity.dot(outward);
                if (outwardSpeed > 0) e.setDeltaMovement(velocity.subtract(outward.scale(outwardSpeed)));
                e.hurtMarked = true;
            }
        }

        // Red-black atmosphere: scarlet motes and ash drift through the otherwise black interior.
        if (now % 5 == 0) {
            var red = CrimsonDimension.scarletDust(1.25f);
            for (int i = 0; i < 44; i++) {
                double angle = (i * 2.399963229728653) + now * 0.018;
                double radius = 5.0 + (i % 8) * 5.0;
                double y = d.center.y + 2.0 + ((i * 7 + now / 5) % 28);
                double x = d.center.x + Math.cos(angle) * radius;
                double z = d.center.z + Math.sin(angle) * radius;
                level.sendParticles(red, x, y, z, 1, 0.12, 0.18, 0.12, 0.005);
                if (i % 4 == 0)
                    level.sendParticles(ParticleTypes.ASH, x, y, z, 1, 0.16, 0.22, 0.16, 0.002);
            }

            // A red pulse runs around the 50-block perimeter.
            for (int i = 0; i < 48; i++) {
                double angle = i * Math.PI / 24.0;
                double x = d.center.x + DOMAIN_RADIUS * Math.cos(angle);
                double z = d.center.z + DOMAIN_RADIUS * Math.sin(angle);
                level.sendParticles(red, x, d.center.y + 0.25, z, 2, 0.06, 0.22, 0.06, 0.01);
            }
            if (now % 20 == 0) {
                level.sendParticles(ParticleTypes.SMOKE, d.center.x, d.center.y + 2.0, d.center.z,
                        18, 3.0, 5.0, 3.0, 0.012);
            }
        }

        // The domain itself attacks every living target except its owner once per second.
        // Use environmental magic damage so team/PvP attribution does not spare allies.
        if (now - d.lastDamageTick >= 20) {
            d.lastDamageTick = now;
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class,
                    new net.minecraft.world.phys.AABB(d.center.x - DOMAIN_RADIUS, d.center.y - 2, d.center.z - DOMAIN_RADIUS,
                            d.center.x + DOMAIN_RADIUS, d.center.y + DOMAIN_RADIUS, d.center.z + DOMAIN_RADIUS),
                    e -> e != p && e.isAlive() && e.getY() >= d.center.y - 2
                            && e.getY() >= d.center.y - 0.25
                            && e.position().distanceTo(d.center) <= DOMAIN_RADIUS)) {
                e.invulnerableTime = 0;
                e.hurt(level.damageSources().magic(), 4.0f);
                level.sendParticles(CrimsonDimension.scarletDust(1.6f),
                        e.getX(), e.getY(0.5), e.getZ(), 16, 0.32, 0.48, 0.32, 0.035);
                level.sendParticles(ParticleTypes.SWEEP_ATTACK,
                        e.getX(), e.getY(0.5), e.getZ(), 2, 0.16, 0.25, 0.16, 0.01);
                level.sendParticles(ParticleTypes.SMOKE,
                        e.getX(), e.getY(0.5), e.getZ(), 5, 0.2, 0.3, 0.2, 0.008);
            }
        }
    }

    private static void clearDomain(Domain domain) {
        for (Entity entity : domain.visuals) {
            if (entity != null && !entity.isRemoved()) entity.discard();
        }
        domain.visuals.clear();
    }

    static void forget(Player p) {
        Domain domain = DOMAINS.remove(p.getUUID());
        if (domain != null) clearDomain(domain);
    }

    static void clearAllDomains() {
        for (Domain domain : DOMAINS.values()) clearDomain(domain);
        DOMAINS.clear();
    }
}
