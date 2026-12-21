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
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.neoforged.neoforge.network.PacketDistributor;
import net.minecraft.core.BlockPos;
import net.minecraft.core.BlockPos.MutableBlockPos;
import net.minecraft.world.InteractionHand;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.level.BlockEvent;
import java.util.*;

final class Abilities {
    // Порядок: разрез, двойной, пространственный, территория (в тиках)
    private static final int[] COOLDOWN = {20, 60, 300, 1200};
    private static final Map<UUID, long[]> READY = new HashMap<>();
    private static final Map<UUID, Domain> DOMAINS = new HashMap<>();
    private static final Map<UUID, Activation> ACTIVATIONS = new HashMap<>();
    private static final double DOMAIN_RADIUS = CrimsonDimension.RADIUS;
    private static final int DOMAIN_ACTIVATION_TICKS = 80; // 4 секунды
    private static final int DOMAIN_DURATION_TICKS = 600;  // 30 секунд после активации

    private static final class Activation {
        final ServerLevel level;
        final Vec3 center;
        final long started;
        final List<Entity> visuals = new ArrayList<>();
        int lastShellBand = -1;
        boolean floorCreated;
        boolean islandsCreated;
        boolean pillarsCreated;
        boolean rimCreated;

        Activation(ServerLevel level, Vec3 center, long started) {
            this.level = level;
            this.center = center;
            this.started = started;
        }
    }

    private static final class BlockSnapshot {
        final BlockPos pos;
        final net.minecraft.world.level.block.state.BlockState state;
        BlockSnapshot(BlockPos pos, net.minecraft.world.level.block.state.BlockState state) {
            this.pos = pos;
            this.state = state;
        }
    }

    private static final class Domain {
        final ServerLevel level;
        final Vec3 center;
        final long end;
        final UUID ownerId;
        final List<Entity> visuals = new ArrayList<>();
        final Set<UUID> contained = new HashSet<>();
        final List<BlockSnapshot> removedBlocks = new ArrayList<>();
        long lastDamageTick;
        boolean collapsing;
        long collapseStarted;
        int scanX = -50;
        int scanZ = -50;
        int scanHeight;
        boolean scanComplete;

        Domain(ServerLevel level, Vec3 center, long end, Player owner) {
            this.level = level;
            this.center = center;
            this.end = end;
            this.ownerId = owner.getUUID();
            this.lastDamageTick = level.getGameTime();
            this.contained.add(owner.getUUID());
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

        if (id == 3 && overlapsExistingDomain(level, p.position(), p.getUUID())) {
            p.displayClientMessage(Component.literal("Алая территория рядом уже активна."), true);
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
                Activation old = ACTIVATIONS.remove(p.getUUID());
                if (old != null) discardVisuals(old.visuals);
                Activation activation = new Activation(level, p.position(), now);
                ACTIVATIONS.put(p.getUUID(), activation);
                PacketDistributor.sendToPlayersTrackingEntityAndSelf(p,
                        new DomainFxPayload(p.getId(), 0, p.getX(), p.getY(), p.getZ()));
            }
        }
        level.playSound(null, p.blockPosition(),
                id == 3 ? SoundEvents.WITHER_SPAWN : SoundEvents.PLAYER_ATTACK_SWEEP,
                SoundSource.PLAYERS, 1f, id == 2 ? 0.5f : 1f);
    }

    private static boolean overlapsExistingDomain(ServerLevel level, Vec3 center, UUID sameOwner) {
        double minDistance = DOMAIN_RADIUS * 2.0;
        for (Domain domain : DOMAINS.values()) {
            if (domain.level == level && !domain.ownerId.equals(sameOwner)
                    && domain.center.distanceTo(center) < minDistance) return true;
        }
        for (Map.Entry<UUID, Activation> entry : ACTIVATIONS.entrySet()) {
            Activation activation = entry.getValue();
            if (!entry.getKey().equals(sameOwner) && activation.level == level
                    && activation.center.distanceTo(center) < minDistance) return true;
        }
        return false;
    }

    private static void discardVisuals(List<Entity> visuals) {
        for (Entity entity : visuals) {
            if (entity != null && !entity.isRemoved()) entity.discard();
        }
        visuals.clear();
    }

    private static void tickActivation(Player p, Activation activation, long now) {
        int elapsed = (int) Math.max(0, now - activation.started);
        if (!activation.floorCreated) {
            CrimsonDimension.createFloor(activation.level, activation.center, activation.visuals);
            activation.floorCreated = true;
        }

        // The shell rises only in phase 3 (seconds 2–4), rather than appearing during the hand charge.
        int desiredBand = elapsed < 40 ? -1 : Math.min(8, (elapsed - 40) / 5);
        while (activation.lastShellBand < desiredBand) {
            activation.lastShellBand++;
            CrimsonDimension.createShellBand(activation.level, activation.center,
                    activation.visuals, activation.lastShellBand);
            double latitude = Math.toRadians(5.0 + activation.lastShellBand * 10.0);
            activation.level.sendParticles(CrimsonDimension.scarletDust(2.0f),
                    activation.center.x, activation.center.y + DOMAIN_RADIUS * Math.sin(latitude),
                    activation.center.z, 32, 4.0, 0.6, 4.0, 0.025);
        }
        if (elapsed >= 45 && !activation.islandsCreated) {
            CrimsonDimension.createFloatingIslands(activation.level, activation.center, activation.visuals);
            activation.islandsCreated = true;
        }
        if (elapsed >= 50 && !activation.pillarsCreated) {
            CrimsonDimension.createPillars(activation.level, activation.center, activation.visuals);
            activation.pillarsCreated = true;
        }
        if (elapsed >= 68 && !activation.rimCreated) {
            CrimsonDimension.createRim(activation.level, activation.center, activation.visuals);
            activation.rimCreated = true;
        }

        // Four-second hand charge and an expanding ground fracture ring.
        Vec3 hand = p.getEyePosition().add(p.getLookAngle().scale(0.55)).add(0, -0.28, 0);
        var red = CrimsonDimension.scarletDust(1.25f + elapsed / 160.0f);
        for (int i = 0; i < 5; i++) {
            double a = i * Math.PI * 2.0 / 5.0 + elapsed * 0.16;
            double r = 0.18 + elapsed * 0.008;
            activation.level.sendParticles(red, hand.x + Math.cos(a) * r,
                    hand.y + Math.sin(a) * r, hand.z + Math.sin(a * 1.7) * r,
                    2, 0.03, 0.03, 0.03, 0.006);
        }
        if (elapsed >= 20 && elapsed % 2 == 0) {
            double ring = DOMAIN_RADIUS * Math.min(1.0,
                    (elapsed - 20) / (double) (DOMAIN_ACTIVATION_TICKS - 20));
            for (int i = 0; i < 24; i++) {
                double a = i * Math.PI * 2.0 / 24.0 + elapsed * 0.015;
                double x = activation.center.x + Math.cos(a) * ring;
                double z = activation.center.z + Math.sin(a) * ring;
                activation.level.sendParticles(red, x, activation.center.y + 0.12, z,
                        2, 0.05, 0.12, 0.05, 0.008);
                if (i % 4 == 0) activation.level.sendParticles(ParticleTypes.ELECTRIC_SPARK,
                        x, activation.center.y + 0.18, z, 1, 0.08, 0.1, 0.08, 0.005);
            }
        }

        if (elapsed >= DOMAIN_ACTIVATION_TICKS) {
            ACTIVATIONS.remove(p.getUUID());
            Domain domain = new Domain(activation.level, activation.center,
                    now + DOMAIN_DURATION_TICKS, p);
            domain.visuals.addAll(activation.visuals);
            activation.visuals.clear();
            DOMAINS.put(p.getUUID(), domain);
            PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new DomainFxPayload(p.getId(), 2,
                    activation.center.x, activation.center.y, activation.center.z));
            activation.level.playSound(null, BlockPos.containing(activation.center),
                    SoundEvents.LIGHTNING_BOLT_THUNDER, SoundSource.PLAYERS, 1.2f, 0.75f);
            activation.level.sendParticles(ParticleTypes.FLASH, activation.center.x,
                    activation.center.y + 3.0, activation.center.z, 1, 0, 0, 0, 0);
            activation.level.sendParticles(CrimsonDimension.scarletDust(3.0f),
                    activation.center.x, activation.center.y + 4.0, activation.center.z,
                    120, 8.0, 5.0, 8.0, 0.06);
        }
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

        Activation activation = ACTIVATIONS.get(p.getUUID());
        if (activation != null) {
            if (activation.level != level || !p.isAlive() || !fullSet(p)) {
                ACTIVATIONS.remove(p.getUUID());
                PacketDistributor.sendToPlayersTrackingEntityAndSelf(p,
                        new DomainFxPayload(p.getId(), 1, activation.center.x, activation.center.y, activation.center.z));
                discardVisuals(activation.visuals);
            } else {
                tickActivation(p, activation, now);
            }
        }

        Domain d = DOMAINS.get(p.getUUID());
        if (d == null) return;
        if (d.level != level || !p.isAlive() || !fullSet(p)) {
            PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new DomainFxPayload(p.getId(), 3,
                    d.center.x, d.center.y, d.center.z));
            DOMAINS.remove(p.getUUID());
            clearDomain(d);
            return;
        }
        if (now >= d.end && !d.collapsing) {
            d.collapsing = true;
            d.collapseStarted = now;
            CrimsonDimension.collapse(level, d.center);
        }
        if (d.collapsing) {
            double progress = Math.min(1.0, (now - d.collapseStarted) / 12.0);
            double remaining = 1.0 - progress;
            for (Entity visual : d.visuals) {
                if (visual == null || visual.isRemoved()) continue;
                Vec3 contracted = d.center.add(visual.position().subtract(d.center).scale(remaining));
                visual.setPos(contracted.x, contracted.y, contracted.z);
            }
            if (now % 2 == 0) {
                level.sendParticles(CrimsonDimension.scarletDust(1.7f), d.center.x,
                        d.center.y + 2.0 + progress * 18.0, d.center.z,
                        18, 1.0 + progress * 3.0, 0.8, 1.0 + progress * 3.0, 0.018);
                level.sendParticles(ParticleTypes.ASH, d.center.x, d.center.y + 5.0,
                        d.center.z, 12, 1.5, 1.2, 1.5, 0.012);
            }
            if (progress >= 1.0) {
                PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new DomainFxPayload(p.getId(), 3,
                        d.center.x, d.center.y, d.center.z));
                DOMAINS.remove(p.getUUID());
                clearDomain(d);
            }
            return;
        }

        if (now % 40 == 0) {
            PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new DomainFxPayload(p.getId(), 2,
                    d.center.x, d.center.y, d.center.z));
        }
        scanAndHideBlocks(d, p, 1500);
        CrimsonDimension.tickEffects(level, d.center, now);

        // Captured entities cannot cross the rim of the hemispherical arena.
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class,
                new net.minecraft.world.phys.AABB(d.center.x - DOMAIN_RADIUS - 8,
                        d.center.y - 2, d.center.z - DOMAIN_RADIUS - 8,
                        d.center.x + DOMAIN_RADIUS + 8, d.center.y + DOMAIN_RADIUS + 8,
                        d.center.z + DOMAIN_RADIUS + 8), LivingEntity::isAlive)) {
            boolean captured = d.contained.contains(e.getUUID());

            // The dark floor is visual; keep captured entities above its lower seal.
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

        // 4 HP every second for every living target in the territory, except its owner.
        // No ally/team filter: other players, pets and allied mobs are affected as requested.
        if (now - d.lastDamageTick >= 20) {
            d.lastDamageTick = now;
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class,
                    new net.minecraft.world.phys.AABB(d.center.x - DOMAIN_RADIUS,
                            d.center.y - 1, d.center.z - DOMAIN_RADIUS,
                            d.center.x + DOMAIN_RADIUS, d.center.y + DOMAIN_RADIUS + 1,
                            d.center.z + DOMAIN_RADIUS),
                    e -> e != p && e.isAlive() && e.getY() >= d.center.y - 0.25
                            && e.position().distanceTo(d.center) <= DOMAIN_RADIUS)) {
                e.invulnerableTime = 0;
                e.hurt(level.damageSources().magic(), 4.0f);
                level.sendParticles(CrimsonDimension.scarletDust(1.6f),
                        e.getX(), e.getY(0.5), e.getZ(), 16, 0.32, 0.48, 0.32, 0.035);
                level.sendParticles(ParticleTypes.SWEEP_ATTACK,
                        e.getX(), e.getY(0.5), e.getZ(), 2, 0.16, 0.25, 0.16, 0.01);
                level.sendParticles(ParticleTypes.ASH,
                        e.getX(), e.getY(0.5), e.getZ(), 5, 0.2, 0.3, 0.2, 0.008);
            }
        }
    }

    /** Incrementally removes ordinary blocks inside the upper hemisphere. */
    private static void scanAndHideBlocks(Domain d, Player owner, int budget) {
        if (d.scanComplete || !owner.mayBuild()) return;
        MutableBlockPos cursor = new MutableBlockPos();
        int centerX = BlockPos.containing(d.center).getX();
        int centerZ = BlockPos.containing(d.center).getZ();
        int floorY = BlockPos.containing(d.center).getY() - 1;

        while (budget > 0 && !d.scanComplete) {
            int radialSq = d.scanX * d.scanX + d.scanZ * d.scanZ;
            if (radialSq > DOMAIN_RADIUS * DOMAIN_RADIUS) {
                advanceScan(d);
                continue;
            }
            int maxHeight = (int) Math.sqrt(DOMAIN_RADIUS * DOMAIN_RADIUS - radialSq);
            if (d.scanHeight > maxHeight) {
                advanceScan(d);
                continue;
            }

            cursor.set(centerX + d.scanX, floorY + d.scanHeight, centerZ + d.scanZ);
            d.scanHeight++;
            budget--;
            if (!d.level.isLoaded(cursor) || !d.level.mayInteract(owner, cursor)) continue;

            var state = d.level.getBlockState(cursor);
            if (state.isAir() || isProtectedBlock(state) || state.hasBlockEntity()
                    || !state.getFluidState().isEmpty()) continue;
            if (state.getDestroySpeed(d.level, cursor) < 0) continue;
            BlockPos savedPos = cursor.immutable();
            if (NeoForge.EVENT_BUS.post(new BlockEvent.BreakEvent(d.level, savedPos, state, owner)).isCanceled()) continue;
            // An event listener may have replaced the block while handling the break event.
            if (d.level.getBlockState(savedPos) != state) continue;

            // Client-only update avoids neighbour physics dropping attached blocks mid-scan.
            if (d.level.setBlock(savedPos, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS)) {
                d.removedBlocks.add(new BlockSnapshot(savedPos, state));
            }
        }
    }

    private static boolean isProtectedBlock(net.minecraft.world.level.block.state.BlockState state) {
        // Preserve common redstone machinery and interactive blocks even when a mod
        // implements them without a BlockEntity. BE-backed machines are protected separately.
        String type = state.getBlock().getClass().getSimpleName().toLowerCase(Locale.ROOT);
        String id = state.getBlock().getDescriptionId().toLowerCase(Locale.ROOT);
        String combined = type + " " + id;
        String[] protectedKinds = {
                "redstone", "repeater", "comparator", "piston", "observer", "dispenser",
                "dropper", "hopper", "crafter", "door", "trapdoor", "button", "pressureplate",
                "pressure_plate", "rail", "lever", "tripwire", "daylightdetector", "daylight_detector",
                "sculk", "tnt", "noteblock", "note_block", "jukebox", "bell", "lectern",
                "machine", "mechanism", "generator", "controller", "workbench", "crafting"
        };
        for (String token : protectedKinds) if (combined.contains(token)) return true;
        // Signal-producing blocks are machinery too; don't remove an active circuit element.
        return state.isSignalSource() || state.hasAnalogOutputSignal();
    }

    private static void advanceScan(Domain d) {
        d.scanHeight = 0;
        d.scanZ++;
        if (d.scanZ > 50) {
            d.scanZ = -50;
            d.scanX++;
        }
        if (d.scanX > 50) d.scanComplete = true;
    }

    private static void restoreBlocks(Domain d) {
        // Restore only positions that are still air, so player edits made during the
        // territory are never overwritten. Containers, block entities and fluids were skipped.
        for (BlockSnapshot snapshot : d.removedBlocks) {
            if (!d.level.isLoaded(snapshot.pos)) continue;
            if (d.level.getBlockState(snapshot.pos).isAir()) {
                d.level.setBlock(snapshot.pos, snapshot.state, Block.UPDATE_CLIENTS);
            }
        }
        d.removedBlocks.clear();
    }

    private static void clearDomain(Domain domain) {
        discardVisuals(domain.visuals);
        restoreBlocks(domain);
    }

    static void forget(Player p) {
        Activation activation = ACTIVATIONS.remove(p.getUUID());
        if (activation != null) discardVisuals(activation.visuals);
        Domain domain = DOMAINS.remove(p.getUUID());
        if (domain != null) {
            PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new DomainFxPayload(p.getId(), 3,
                    domain.center.x, domain.center.y, domain.center.z));
            clearDomain(domain);
        }
    }

    static void clearLevel(ServerLevel level) {
        Iterator<Map.Entry<UUID, Activation>> activations = ACTIVATIONS.entrySet().iterator();
        while (activations.hasNext()) {
            Activation activation = activations.next().getValue();
            if (activation.level == level) {
                discardVisuals(activation.visuals);
                activations.remove();
            }
        }
        Iterator<Map.Entry<UUID, Domain>> domains = DOMAINS.entrySet().iterator();
        while (domains.hasNext()) {
            Domain domain = domains.next().getValue();
            if (domain.level == level) {
                clearDomain(domain);
                domains.remove();
            }
        }
    }

    static void clearAllDomains() {
        for (Activation activation : ACTIVATIONS.values()) discardVisuals(activation.visuals);
        ACTIVATIONS.clear();
        for (Domain domain : DOMAINS.values()) clearDomain(domain);
        DOMAINS.clear();
    }

    static void serverTick() {
        fly();
    }

}
