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
import net.minecraft.world.InteractionHand;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.level.BlockEvent;
import java.util.*;
import java.util.concurrent.ThreadLocalRandom;

final class Abilities {
    // Порядок: разрез, двойной, пространственный, территория (в тиках)
    private static final int[] COOLDOWN = {20, 60, 300, 1200, 0, 12}; // 5-я способность — цепная резня
    private static final Map<UUID, long[]> READY = new HashMap<>();
    private static final Map<UUID, Domain> DOMAINS = new HashMap<>();
    private static final Map<UUID, Activation> ACTIVATIONS = new HashMap<>();
    private static final double DOMAIN_RADIUS = CrimsonDimension.RADIUS;
    private static final Map<UUID, Long> MELEE_READY = new HashMap<>();
    private record MiniHit(ServerLevel level, UUID owner, int targetId, long dueTick) {}
    private static final List<MiniHit> MINI_HITS = new ArrayList<>();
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

    private static final class Domain {
        final ServerLevel level;
        final Vec3 center;
        final long end;
        final UUID ownerId;
        final List<Entity> visuals = new ArrayList<>();
        final Set<UUID> contained = new HashSet<>();
        final List<Long> changed = new ArrayList<>();
        final Set<Long> floorPositions = new HashSet<>();
        int column;
        long lastDamageTick;
        boolean collapsing;
        long collapseStarted;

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
        if (!p.getItemBySlot(EquipmentSlot.HEAD).is(RiftLord.HELMET.get())) return false;
        EquipmentSlot[] slots = {EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};
        for (int i = 0; i < slots.length; i++)
            if (!p.getItemBySlot(slots[i]).is(RiftLord.ARMOR.get(i).get())) return false;
        return true;
    }

    static void init() {
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.entity.player.AttackEntityEvent e) -> miniSlash(e));
        // Пол арены принадлежит территории: игроки не могут разрушать его вручную.
        NeoForge.EVENT_BUS.addListener((BlockEvent.BreakEvent e) -> {
            long key = e.getPos().asLong();
            for (Domain domain : DOMAINS.values()) {
                if (domain.level == e.getLevel() && domain.floorPositions.contains(key)) {
                    e.setCanceled(true);
                    return;
                }
            }
        });
        // Не даём взрывам удалять созданный территорией пол.
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.level.ExplosionEvent.Detonate e) -> {
            e.getAffectedBlocks().removeIf(pos -> {
                long key = pos.asLong();
                for (Domain domain : DOMAINS.values()) {
                    if (domain.level == e.getLevel() && domain.floorPositions.contains(key)) return true;
                }
                return false;
            });
        });
    }

    /** Распространяем анимацию на всех игроков, которые видят владельца способности. */
    static void playPose(Player player, int animation) {
        if (!(player.level() instanceof ServerLevel level)) return;
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player,
                new PosePayload(player.getId(), animation, level.getGameTime()));
    }

    private static void miniSlash(net.neoforged.neoforge.event.entity.player.AttackEntityEvent event) {
        Player player = event.getEntity();
        if (!(player.level() instanceof ServerLevel level) || !player.isAlive()
                || !fullSet(player) || Phase.active(player) || !player.getMainHandItem().isEmpty()) return;
        if (!(event.getTarget() instanceof LivingEntity target) || target == player || !target.isAlive()) return;
        long now = level.getGameTime();
        if (now < MELEE_READY.getOrDefault(player.getUUID(), 0L)) return;
        MELEE_READY.put(player.getUUID(), now + 6L);

        Vec3 center = target.getBoundingBox().getCenter();
        Vec3 direction = player.getLookAngle().normalize();
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player,
                new MeleeSlashPayload(center, direction));
        playPose(player, 0); // короткий удар кулаком
        MINI_HITS.add(new MiniHit(level, player.getUUID(), target.getId(), now + 1L));
    }

    static void use(Player p, int id) {
        if (id == 4) { Phase.use(p); return; }
        if (Phase.active(p)) return;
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
        if (id == 0) playPose(p, 1);
        else if (id == 1) playPose(p, 2);
        else if (id == 2) playPose(p, 3);
        switch (id) {
            case 0 -> {
                // Обычный разрез строго в прицел (без рандомного наклона).
                launch(level, p, 22, 3.6, 2.4, 0, 12f, true, false);
            }
            case 1 -> {
                // Двойной разрез: два параллельных луча чуть в стороны от прицела.
                launch(level, p, 26, 3.6, 2.8, -10, 10f, true, false);
                launch(level, p, 26, 3.6, 2.8, 10, 10f, true, false);
            }
            case 2 -> {
                // Мировой разрез: мощный луч строго в прицел, больше разрушения вверх/вниз.
                launch(level, p, 160, 8.0, 12.0, 0, 100f, true, true, 0);
            }
            case 3 -> {
                Activation old = ACTIVATIONS.remove(p.getUUID());
                if (old != null) discardVisuals(old.visuals);
                Activation activation = new Activation(level, p.position(), now);
                ACTIVATIONS.put(p.getUUID(), activation);
                PacketDistributor.sendToPlayersTrackingEntityAndSelf(p,
                        new DomainFxPayload(p.getId(), 0, p.getX(), p.getY(), p.getZ(), now));
            }
            case 5 -> {
                // Отдельная цепная резня: серия небольших разрезов с короткими интервалами.
                for (int i = 0; i < 7; i++) {
                    int tilt = ThreadLocalRandom.current().nextInt(-22, 23);
                    launch(level, p, 19 + ThreadLocalRandom.current().nextDouble(-2, 2),
                            5.2, 0.95 + ThreadLocalRandom.current().nextDouble(0.0, 0.45),
                            tilt, 3.5f, false, false, i * 2);
                }
                playPose(p, 1);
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
            // Clear the arena in one pass as the four-second reveal completes.
            // The real terrain surface is deliberately retained as the walkable floor.
            DOMAINS.put(p.getUUID(), domain);
            PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new DomainFxPayload(p.getId(), 2,
                    activation.center.x, activation.center.y, activation.center.z, activation.level.getGameTime()));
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
        long startTick;
        final Set<UUID> hit = new HashSet<>();
    }

    private static void launch(ServerLevel level, Player p, double range, double speed, double width,
                               int tilt, float damage, boolean breaks, boolean big) {
        launch(level, p, range, speed, width, tilt, damage, breaks, big, 0);
    }

    private static void launch(ServerLevel level, Player p, double range, double speed, double width,
                               int tilt, float damage, boolean breaks, boolean big, int delay) {
        Vec3 eye = p.getEyePosition(), look = p.getLookAngle().normalize();
        Vec3 right = Vec3.directionFromRotation(0, p.getYRot() + 90).normalize();
        // Без случайного разброса: луч идёт от глаза строго по прицелу (tilt только для двойного).
        Vec3 shotLook = tilt != 0
                ? look.yRot((float) Math.toRadians(tilt)).normalize() : look;
        Vec3 hand = eye.add(shotLook.scale(0.55)).add(right.scale(tilt == 0 ? 0.0 : Math.signum(tilt) * 0.25));
        Vec3 aim = eye.add(shotLook.scale(range));
        Flying f = new Flying();
        f.level = level; f.owner = p; f.start = hand; f.dir = aim.subtract(hand).normalize();
        f.range = range; f.speed = speed; f.width = width;
        f.damage = damage; f.breaks = breaks; f.big = big; f.startTick = level.getGameTime() + delay;
        Vec3 side = f.dir.cross(new Vec3(0, 1, 0));
        side = side.lengthSqr() < 1e-4 ? right : side.normalize();
        // across — горизонтальная ось «лезвия»; для big добавим вертикальный размах в fly()
        f.across = side;
        FLYING.add(f);
        p.swing(InteractionHand.MAIN_HAND, true);
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(p,
                new FxPayload(hand, f.dir, (float) f.range, tilt, big));
    }

    static void fly() {
        FLYING.removeIf(f -> {
            if (!f.owner.isAlive() || f.owner.level() != f.level) return true;
            if (f.level.getGameTime() < f.startTick) return false;
            double next = Math.min(f.range, f.done + f.speed);
            for (double s = f.done; s <= next; s += 0.5) {
                double w = f.width * Math.min(1, 0.25 + s / 5);
                for (double t = -1; t <= 1; t += 0.5 / Math.max(1, w)) {
                    Vec3 at = f.start.add(f.dir.scale(s - t * t * w * 0.6)).add(f.across.scale(t * w));
                    // не режем то, что позади руки
                    if (at.subtract(f.start).dot(f.dir) < 0) continue;
                    strike(f, at);
                    if (f.breaks) {
                        // Режем блоки вдоль траектории. Для мирового разреза — шире и выше/ниже.
                        cut(f, BlockPos.containing(at));
                        if (f.big) {
                            // горизонтальный размах
                            cut(f, BlockPos.containing(at.add(f.across.scale(0.7))));
                            cut(f, BlockPos.containing(at.subtract(f.across.scale(0.7))));
                            cut(f, BlockPos.containing(at.add(f.across.scale(1.3))));
                            cut(f, BlockPos.containing(at.subtract(f.across.scale(1.3))));
                            // вверх и вниз (масштабнее)
                            for (int dy = 1; dy <= 3; dy++) {
                                cut(f, BlockPos.containing(at.add(0, dy, 0)));
                                cut(f, BlockPos.containing(at.add(0, -dy, 0)));
                                cut(f, BlockPos.containing(at.add(f.across.scale(0.7)).add(0, dy, 0)));
                                cut(f, BlockPos.containing(at.subtract(f.across.scale(0.7)).add(0, dy, 0)));
                                cut(f, BlockPos.containing(at.add(f.across.scale(0.7)).add(0, -dy, 0)));
                                cut(f, BlockPos.containing(at.subtract(f.across.scale(0.7)).add(0, -dy, 0)));
                            }
                        } else {
                            // обычный слэш — чуть выше/ниже для ощущения толщины лезвия
                            cut(f, BlockPos.containing(at.add(0, 1, 0)));
                            cut(f, BlockPos.containing(at.add(0, -1, 0)));
                        }
                    }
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
                        new DomainFxPayload(p.getId(), 1, activation.center.x, activation.center.y, activation.center.z, level.getGameTime()));
                discardVisuals(activation.visuals);
            } else {
                tickActivation(p, activation, now);
            }
        }

        Domain d = DOMAINS.get(p.getUUID());
        if (d == null) return;
        if (d.level != level || !p.isAlive() || !fullSet(p)) {
            PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new DomainFxPayload(p.getId(), 3,
                    d.center.x, d.center.y, d.center.z, d.level.getGameTime()));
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
                        d.center.x, d.center.y, d.center.z, level.getGameTime()));
                DOMAINS.remove(p.getUUID());
                clearDomain(d);
            }
            return;
        }

        if (now % 40 == 0) {
            PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new DomainFxPayload(p.getId(), 2,
                    d.center.x, d.center.y, d.center.z, now));
        }
        clearStep(d, p);
        if (now % 40 == 0) level.playSound(null, BlockPos.containing(d.center),
                SoundEvents.WARDEN_HEARTBEAT, SoundSource.PLAYERS, 3f, 0.7f);

        // Captured entities cannot cross the rim of the hemispherical arena.
        if (now % 2 == 0) for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class,
                new net.minecraft.world.phys.AABB(d.center.x - DOMAIN_RADIUS - 8,
                        d.center.y - 10, d.center.z - DOMAIN_RADIUS - 8,
                        d.center.x + DOMAIN_RADIUS + 8, d.center.y + DOMAIN_RADIUS + 8,
                        d.center.z + DOMAIN_RADIUS + 8), LivingEntity::isAlive)) {
            boolean captured = d.contained.contains(e.getUUID());

            // Keep the walkable terrain as the floor. The wall is measured horizontally
            // and by the dome roof, so a player walking over a hill is not pushed upward.
            Vec3 entityPos = e.position();
            double dx = entityPos.x - d.center.x;
            double dz = entityPos.z - d.center.z;
            double dy = entityPos.y - d.center.y;
            double horizontal = Math.sqrt(dx * dx + dz * dz);
            if (dy < -8.0) continue;

            // Наблюдатели могут свободно вылететь за пределы арены; граница их не удерживает.
            if (e instanceof Player spectator && spectator.isSpectator()) {
                d.contained.remove(e.getUUID());
                continue;
            }
            if (isInsideDomain(d.center, entityPos)) {
                d.contained.add(e.getUUID());
            } else if (captured) {
                double maxHorizontal = dy <= 0.0 ? DOMAIN_RADIUS
                        : Math.sqrt(Math.max(0.0, DOMAIN_RADIUS * DOMAIN_RADIUS - dy * dy));
                double safeRadius = Math.max(0.0, maxHorizontal - 0.8);
                Vec3 outward = new Vec3(dx, 0.0, dz).normalize();
                if (dy > DOMAIN_RADIUS - 0.8 || horizontal > safeRadius + 1.0) {
                    double scale = horizontal > 1.0e-5 ? Math.min(1.0, safeRadius / horizontal) : 1.0;
                    e.teleportTo(d.center.x + dx * scale, Math.min(e.getY(), d.center.y + DOMAIN_RADIUS - 0.8),
                            d.center.z + dz * scale);
                } else if (horizontal > safeRadius - 1.0) {
                    e.setDeltaMovement(e.getDeltaMovement().scale(0.4).subtract(outward.scale(0.3)));
                    e.hurtMarked = true;
                }
            }
        }

        // 4 HP every second for every living target in the territory, except its owner.
        // No ally/team filter: other players, pets and allied mobs are affected as requested.
        if (now - d.lastDamageTick >= 20) {
            d.lastDamageTick = now;
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class,
                    new net.minecraft.world.phys.AABB(d.center.x - DOMAIN_RADIUS,
                            d.center.y - 8, d.center.z - DOMAIN_RADIUS,
                            d.center.x + DOMAIN_RADIUS, d.center.y + DOMAIN_RADIUS + 1,
                            d.center.z + DOMAIN_RADIUS),
                    e -> e != p && e.isAlive() && isInsideDomain(d.center, e.position()))) {
                e.invulnerableTime = 0;
                e.hurt(level.damageSources().magic(), 4.0f);
                e.addEffect(new MobEffectInstance(MobEffects.GLOWING, 30, 0, true, false));
                level.sendParticles(CrimsonDimension.scarletDust(1.6f),
                        e.getX(), e.getY(0.5), e.getZ(), 16, 0.32, 0.48, 0.32, 0.035);
                level.sendParticles(ParticleTypes.SWEEP_ATTACK,
                        e.getX(), e.getY(0.5), e.getZ(), 2, 0.16, 0.25, 0.16, 0.01);
                level.sendParticles(ParticleTypes.ASH,
                        e.getX(), e.getY(0.5), e.getZ(), 5, 0.2, 0.3, 0.2, 0.008);
            }
        }
    }

    private static boolean isInsideDomain(Vec3 center, Vec3 position) {
        double dx = position.x - center.x;
        double dz = position.z - center.z;
        double horizontalSq = dx * dx + dz * dz;
        if (horizontalSq > DOMAIN_RADIUS * DOMAIN_RADIUS) return false;
        double dy = position.y - center.y;
        if (dy < -8.0 || dy > DOMAIN_RADIUS) return false;
        double roof = Math.sqrt(Math.max(0.0, DOMAIN_RADIUS * DOMAIN_RADIUS - horizontalSq));
        return dy <= roof + 1.0;
    }

    // Колонки от центра к краю: очистка идёт волной
    private static final List<int[]> COLUMNS = new ArrayList<>();
    static {
        int r = (int) DOMAIN_RADIUS;
        for (int x = -r; x <= r; x++)
            for (int z = -r; z <= r; z++)
                if (x * x + z * z <= r * r) COLUMNS.add(new int[]{x, z});
        COLUMNS.sort(Comparator.comparingInt(c -> c[0] * c[0] + c[1] * c[1]));
    }

    private static void clearStep(Domain d, Player owner) {
        if (!owner.mayBuild()) return;
        BlockPos center = BlockPos.containing(d.center);
        int floorY = center.getY() - 1;
        int checks = 12000, changes = 2500;
        while (d.column < COLUMNS.size() && checks > 0 && changes > 0) {
            int[] c = COLUMNS.get(d.column++);
            int top = (int) Math.sqrt(DOMAIN_RADIUS * DOMAIN_RADIUS - c[0] * c[0] - c[1] * c[1]);
            for (int dy = 0; dy <= top; dy++) {
                checks--;
                BlockPos pos = new BlockPos(center.getX() + c[0], floorY + dy, center.getZ() + c[1]);
                var to = dy == 0 ? floorBlock(c[0], c[1]) : Blocks.AIR.defaultBlockState();
                boolean changed = replace(d, owner, pos, to, dy == 0);
                if (changed) changes--;
                if (dy == 0 && d.level.getBlockState(pos).is(to.getBlock()))
                    d.floorPositions.add(pos.asLong());
            }
        }
    }

    private static net.minecraft.world.level.block.state.BlockState floorBlock(int x, int z) {
        int n = Math.floorMod(x * 734287 ^ z * 912271, 10);
        return (n < 5 ? Blocks.BLACKSTONE : n < 7 ? Blocks.CRACKED_POLISHED_BLACKSTONE_BRICKS
                : n < 9 ? Blocks.SMOOTH_BASALT : Blocks.RED_NETHER_BRICKS).defaultBlockState();
    }

    private static boolean replace(Domain d, Player owner, BlockPos pos,
                                   net.minecraft.world.level.block.state.BlockState to, boolean floor) {
        if (!d.level.isLoaded(pos) || !d.level.mayInteract(owner, pos)) return false;
        var state = d.level.getBlockState(pos);
        if (state == to || (!floor && state.isAir()) || state.hasBlockEntity() || !state.getFluidState().isEmpty()) return false;
        if (!state.isAir() && (isProtectedBlock(state) || state.getDestroySpeed(d.level, pos) < 0)) return false;
        Journal journal = Journal.of(d.level);
        if (journal.contains(pos)) return false;
        if (!state.isAir() && NeoForge.EVENT_BUS.post(new BlockEvent.BreakEvent(d.level, pos, state, owner)).isCanceled()) return false;
        if (d.level.getBlockState(pos) != state || !d.level.setBlock(pos, to, Block.UPDATE_CLIENTS)) return false;
        journal.record(pos, state, to);
        d.changed.add(pos.asLong());
        return true;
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

    private static void clearDomain(Domain domain) {
        discardVisuals(domain.visuals);
        Journal.of(domain.level).restoreLater(domain.changed);
        domain.changed.clear();
    }

    static void forget(Player p) {
        MELEE_READY.remove(p.getUUID());
        MINI_HITS.removeIf(hit -> hit.owner().equals(p.getUUID()));
        Activation activation = ACTIVATIONS.remove(p.getUUID());
        if (activation != null) discardVisuals(activation.visuals);
        Domain domain = DOMAINS.remove(p.getUUID());
        if (domain != null) {
            PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new DomainFxPayload(p.getId(), 3,
                    domain.center.x, domain.center.y, domain.center.z, domain.level.getGameTime()));
            clearDomain(domain);
        }
    }

    static void clearLevel(ServerLevel level) {
        MINI_HITS.removeIf(hit -> hit.level() == level);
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
                Journal.of(level).restoreAll(level);
                domains.remove();
            }
        }
    }

    static void clearAllDomains() {
        for (Activation activation : ACTIVATIONS.values()) discardVisuals(activation.visuals);
        ACTIVATIONS.clear();
        for (Domain domain : DOMAINS.values()) {
            clearDomain(domain);
            Journal.of(domain.level).restoreAll(domain.level);
        }
        DOMAINS.clear();
    }

    static void serverTick(net.minecraft.server.MinecraftServer server) {
        fly();
        Iterator<MiniHit> hits = MINI_HITS.iterator();
        while (hits.hasNext()) {
            MiniHit hit = hits.next();
            if (hit.level().getGameTime() < hit.dueTick()) continue;
            hits.remove();
            Player owner = hit.level().getPlayerByUUID(hit.owner());
            Entity entity = hit.level().getEntity(hit.targetId());
            if (owner == null || !owner.isAlive() || !fullSet(owner) || Phase.active(owner)
                    || !(entity instanceof LivingEntity target) || !target.isAlive()) continue;
            // Половина сердца дополнительного урона: мини-разрез заметен, но не заменяет основные атаки.
            target.invulnerableTime = 0;
            target.hurt(hit.level().damageSources().playerAttack(owner), 1.0f);
        }
        for (ServerLevel level : server.getAllLevels()) Journal.of(level).restoreStep(level, 4000);
    }

}
