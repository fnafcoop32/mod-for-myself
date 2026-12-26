package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.AxeItem;
import net.minecraft.world.item.BowItem;
import net.minecraft.world.item.CrossbowItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.TridentItem;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ThreadLocalRandom;

/**
 * Server-authoritative implementation of the Master Armorer set.
 * Temporary weapons are tagged with CustomData and removed safely when their
 * trial or territory ends; the player's previous main-hand stack is restored.
 */
final class MasterArmorerAbilityManager {
    private static final int WEAPON_TRIAL_TICKS = 20 * 20;
    private static final int CRATE_COOLDOWN_TICKS = 15 * 20;
    private static final int STRIKE_COOLDOWN_TICKS = 10;
    private static final int BURST_COOLDOWN_TICKS = 20 * 20;
    private static final int DOMAIN_DURATION_TICKS = 30 * 20;
    private static final int DOMAIN_COOLDOWN_TICKS = 60 * 20;
    private static final double DOMAIN_RADIUS = 14.0;
    private static final String TEMP_TOKEN = "riftlord_master_armorer_token";
    private static final ResourceLocation DOMAIN_HEALTH_MODIFIER =
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "master_armorer_domain_health");

    private static final Map<UUID, CrateState> CRATES = new HashMap<>();
    private static final Map<UUID, TrialState> TRIALS = new HashMap<>();
    private static final Map<UUID, Long> CRATE_READY = new HashMap<>();
    private static final Map<UUID, Long> STRIKE_READY = new HashMap<>();
    private static final Map<UUID, Long> BURST_READY = new HashMap<>();
    private static final Map<UUID, Long> DOMAIN_READY = new HashMap<>();
    private static final Map<UUID, StrikeState> STRIKES = new HashMap<>();
    private static final Map<UUID, BurstState> BURSTS = new HashMap<>();
    private static final Map<UUID, DomainState> DOMAINS = new HashMap<>();

    private MasterArmorerAbilityManager() {}

    private static final class CrateState {
        final ServerLevel level;
        final long started;
        final int session;
        final ItemStack[] choices;
        final Vec3 portalPos;
        final List<Entity> visuals = new ArrayList<>();
        boolean menuSent;

        CrateState(ServerLevel level, long started, int session, ItemStack[] choices, Vec3 portalPos) {
            this.level = level;
            this.started = started;
            this.session = session;
            this.choices = choices;
            this.portalPos = portalPos;
        }
    }

    private static final class TrialState {
        final ServerLevel level;
        final ItemStack restore;
        final UUID token;
        final long endAt;
        final boolean startsCrateCooldown;
        final boolean belongsToDomain;
        final int trait;

        TrialState(ServerLevel level, ItemStack restore, UUID token, long endAt,
                   boolean startsCrateCooldown, boolean belongsToDomain, int trait) {
            this.level = level;
            this.restore = restore;
            this.token = token;
            this.endAt = endAt;
            this.startsCrateCooldown = startsCrateCooldown;
            this.belongsToDomain = belongsToDomain;
            this.trait = trait;
        }
    }

    private static final class StrikeState {
        final ServerLevel level;
        final Vec3 target;
        final RiftWolfRift portal;
        final ArmorerWeaponDisplay hand;
        final long started;

        StrikeState(ServerLevel level, Vec3 target, RiftWolfRift portal, ArmorerWeaponDisplay hand, long started) {
            this.level = level;
            this.target = target;
            this.portal = portal;
            this.hand = hand;
            this.started = started;
        }
    }

    private static final class Projectile {
        final ArmorerWeaponDisplay display;
        final Set<UUID> hit = new HashSet<>();
        Vec3 position;
        Vec3 velocity;
        final int index;
        int age;

        Projectile(ArmorerWeaponDisplay display, Vec3 position, Vec3 velocity, int index) {
            this.display = display;
            this.position = position;
            this.velocity = velocity;
            this.index = index;
        }
    }

    private static final class BurstState {
        final ServerLevel level;
        final boolean previousNoGravity;
        final List<RiftWolfRift> portals = new ArrayList<>();
        final List<Projectile> projectiles = new ArrayList<>();
        int age;

        BurstState(ServerLevel level, boolean previousNoGravity) {
            this.level = level;
            this.previousNoGravity = previousNoGravity;
        }
    }

    private static final class WeaponSlot {
        final ArmorerWeaponDisplay display;
        final ItemStack stack;
        final int hiddenTrait;

        WeaponSlot(ArmorerWeaponDisplay display, ItemStack stack, int hiddenTrait) {
            this.display = display;
            this.stack = stack;
            this.hiddenTrait = hiddenTrait;
        }
    }

    private static final class DomainState {
        final ServerLevel level;
        final Vec3 center;
        final long endsAt;
        final List<Entity> visuals = new ArrayList<>();
        final List<WeaponSlot> weapons = new ArrayList<>();
        final Map<UUID, LivingEntity> affected = new HashMap<>();
        long lastMessageTick;

        DomainState(ServerLevel level, Vec3 center, long endsAt) {
            this.level = level;
            this.center = center;
            this.endsAt = endsAt;
        }
    }

    static boolean fullSet(LivingEntity player) {
        return player.getItemBySlot(EquipmentSlot.HEAD).is(RiftLord.MASTER_ARMORER_HELMET.get())
                && player.getItemBySlot(EquipmentSlot.CHEST).is(RiftLord.MASTER_ARMORER_ARMOR.get(0).get())
                && player.getItemBySlot(EquipmentSlot.LEGS).is(RiftLord.MASTER_ARMORER_ARMOR.get(1).get())
                && player.getItemBySlot(EquipmentSlot.FEET).is(RiftLord.MASTER_ARMORER_ARMOR.get(2).get());
    }

    static boolean territoryActive(net.minecraft.world.entity.player.Player player) {
        return DOMAINS.containsKey(player.getUUID());
    }

    static void init() {
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(
                (LivingIncomingDamageEvent event) -> applyHiddenWeaponTrait(event));
    }

    static void handle(net.minecraft.world.entity.player.Player player, int action, int slot, int session) {
        if (!(player instanceof ServerPlayer owner) || !(owner.level() instanceof ServerLevel level)
                || !owner.isAlive() || owner.isSpectator() || !fullSet(owner) || Phase.active(owner)) return;

        if (action == 0) {
            DomainState domain = DOMAINS.get(owner.getUUID());
            if (domain != null) pickWeaponFromTerritory(owner, domain);
            else openCrate(owner, level);
        } else if (action == 1) {
            chooseCrateWeapon(owner, slot, session);
        } else if (action == 2) {
            castRiftHand(owner, level);
        } else if (action == 3) {
            castWeaponBurst(owner, level);
        } else if (action == 4) {
            toggleTerritory(owner, level);
        }
    }

    static void tick(net.minecraft.world.entity.player.Player player) {
        if (player.level().isClientSide) return;
        UUID id = player.getUUID();
        if (!(player instanceof ServerPlayer owner) || !(player.level() instanceof ServerLevel level)) return;

        CrateState crate = CRATES.get(id);
        if (crate != null) tickCrate(owner, crate);

        TrialState trial = TRIALS.get(id);
        if (trial != null) {
            if (trial.level != level || !owner.isAlive()
                    || (!trial.belongsToDomain && !fullSet(owner))) {
                finishTrial(owner, trial, true);
            } else if (level.getGameTime() >= trial.endAt) {
                finishTrial(owner, trial, true);
            }
        }

        StrikeState strike = STRIKES.get(id);
        if (strike != null) tickStrike(owner, strike);

        BurstState burst = BURSTS.get(id);
        if (burst != null) tickBurst(owner, burst);

        DomainState domain = DOMAINS.get(id);
        if (domain != null) tickTerritory(owner, domain);
    }

    private static void openCrate(ServerPlayer owner, ServerLevel level) {
        long now = level.getGameTime();
        long ready = CRATE_READY.getOrDefault(owner.getUUID(), 0L);
        if (now < ready) {
            owner.displayClientMessage(Component.literal("Оружейный ящик восстановится через "
                    + Math.max(1, (ready - now + 19) / 20) + " сек."), true);
            return;
        }
        if (CRATES.containsKey(owner.getUUID())) return;
        if (TRIALS.containsKey(owner.getUUID())) {
            owner.displayClientMessage(Component.literal("Сначала закончится текущий выбор оружия."), true);
            return;
        }

        List<Item> pool = weaponPool();
        if (pool.size() < 4) {
            owner.displayClientMessage(Component.literal("Арсенал пока не смог найти четыре вида оружия."), true);
            return;
        }
        Collections.shuffle(pool, ThreadLocalRandom.current());
        ItemStack[] choices = new ItemStack[4];
        for (int i = 0; i < 4; i++) choices[i] = new ItemStack(pool.get(i));

        Vec3 forward = horizontal(owner.getLookAngle());
        Vec3 left = new Vec3(0, 1, 0).cross(forward).normalize();
        Vec3 portalPos = owner.position().add(left.scale(1.65)).add(0.0, owner.getBbHeight() + 0.75, 0.0);
        RiftWolfRift portal = spawnRift(level, portalPos, owner.getYRot(), 240);
        ArmorerWeaponDisplay hand = spawnDisplay(level, new ItemStack(RiftLord.ARMORER_HAND.get()),
                portalPos.add(0, -0.05, 0), owner.getYRot(), 0, ArmorerWeaponDisplay.MODE_PROP);
        ArmorerWeaponDisplay box = spawnDisplay(level, new ItemStack(RiftLord.ARMORER_CRATE.get()),
                portalPos.add(0, 0.48, 0), owner.getYRot(), 0, ArmorerWeaponDisplay.MODE_PROP);
        CrateState state = new CrateState(level, now, ThreadLocalRandom.current().nextInt(),
                choices, portalPos);
        if (portal != null) state.visuals.add(portal);
        if (hand != null) state.visuals.add(hand);
        if (box != null) state.visuals.add(box);
        CRATES.put(owner.getUUID(), state);

        level.playSound(null, BlockPos.containing(portalPos), SoundEvents.END_PORTAL_SPAWN,
                SoundSource.PLAYERS, 0.8F, 0.72F);
        level.sendParticles(net.minecraft.core.particles.ParticleTypes.REVERSE_PORTAL,
                portalPos.x, portalPos.y, portalPos.z, 42, 0.5, 0.45, 0.5, 0.08);
        owner.displayClientMessage(Component.literal("Из разлома выходит рука с ящиком. Выбери одно из четырёх оружий."), true);
    }

    private static void tickCrate(ServerPlayer owner, CrateState state) {
        if (state.level != owner.level() || !owner.isAlive() || !fullSet(owner)) {
            discard(state.visuals);
            CRATES.remove(owner.getUUID());
            return;
        }
        long elapsed = state.level.getGameTime() - state.started;
        if (elapsed >= 20 && !state.menuSent) {
            state.menuSent = true;
            String[] ids = new String[4];
            for (int i = 0; i < 4; i++) ids[i] = BuiltInRegistries.ITEM.getKey(state.choices[i].getItem()).toString();
            PacketDistributor.sendToPlayer(owner,
                    new MasterArmorerChoicesPayload(state.session, ids[0], ids[1], ids[2], ids[3]));
            state.level.playSound(null, BlockPos.containing(state.portalPos), SoundEvents.CHEST_OPEN,
                    SoundSource.PLAYERS, 0.9F, 0.85F);
        }
        if (elapsed > 20 * 20) {
            discard(state.visuals);
            CRATES.remove(owner.getUUID());
            owner.displayClientMessage(Component.literal("Ящик закрылся — оружие не было выбрано."), true);
        }
    }

    private static void chooseCrateWeapon(ServerPlayer owner, int slot, int session) {
        CrateState state = CRATES.get(owner.getUUID());
        if (state == null || !state.menuSent || state.session != session || slot < 0 || slot >= 4
                || state.level != owner.level() || !fullSet(owner)) return;
        CRATES.remove(owner.getUUID());
        discard(state.visuals);
        giveTemporaryWeapon(owner, state.choices[slot], state.level.getGameTime() + WEAPON_TRIAL_TICKS,
                true, false, -1, null);
        state.level.playSound(null, owner.blockPosition(), SoundEvents.ITEM_PICKUP,
                SoundSource.PLAYERS, 1.0F, 0.75F);
        state.level.sendParticles(net.minecraft.core.particles.ParticleTypes.REVERSE_PORTAL,
                owner.getX(), owner.getY() + 1.0, owner.getZ(), 24, 0.35, 0.55, 0.35, 0.07);
        owner.displayClientMessage(Component.literal("Оружие в твоих руках на 20 секунд. После оно вернётся в разлом."), true);
    }

    private static void castRiftHand(ServerPlayer owner, ServerLevel level) {
        long now = level.getGameTime();
        long ready = STRIKE_READY.getOrDefault(owner.getUUID(), 0L);
        if (now < ready) return;
        STRIKE_READY.put(owner.getUUID(), now + STRIKE_COOLDOWN_TICKS);

        Vec3 eye = owner.getEyePosition();
        Vec3 look = owner.getLookAngle().normalize();
        Vec3 end = eye.add(look.scale(28.0));
        BlockHitResult hit = level.clip(new ClipContext(eye, end,
                ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, owner));
        Vec3 target = hit.getType() == HitResult.Type.MISS ? eye.add(look.scale(18.0))
                : hit.getLocation();
        target = new Vec3(target.x, Math.max(level.getMinBuildHeight() + 1, target.y), target.z);
        RiftWolfRift portal = spawnRift(level, target.add(0, 3.2, 0), owner.getYRot(), 28);
        ArmorerWeaponDisplay hand = spawnDisplay(level, new ItemStack(RiftLord.ARMORER_HAND.get()),
                target.add(0, 3.0, 0), owner.getYRot(), 0, ArmorerWeaponDisplay.MODE_PROP);
        STRIKES.put(owner.getUUID(), new StrikeState(level, target, portal, hand, now));
        level.playSound(null, BlockPos.containing(target), SoundEvents.RESPAWN_ANCHOR_CHARGE,
                SoundSource.PLAYERS, 0.95F, 0.7F);
    }

    private static void tickStrike(ServerPlayer owner, StrikeState state) {
        if (state.level != owner.level() || !owner.isAlive() || !fullSet(owner)) {
            discardStrike(state);
            STRIKES.remove(owner.getUUID());
            return;
        }
        long age = state.level.getGameTime() - state.started;
        if (state.hand != null && !state.hand.isRemoved()) {
            double progress = Math.min(1.0, age / 8.0);
            Vec3 p = state.target.add(0, 3.0 - progress * 2.45, 0);
            state.hand.moveTo(p.x, p.y, p.z, owner.getYRot(), 0);
        }
        if (age == 8) {
            state.level.sendParticles(net.minecraft.core.particles.ParticleTypes.REVERSE_PORTAL,
                    state.target.x, state.target.y + 0.25, state.target.z, 65, 1.8, 0.25, 1.8, 0.10);
            state.level.sendParticles(net.minecraft.core.particles.ParticleTypes.CRIT,
                    state.target.x, state.target.y + 0.2, state.target.z, 35, 1.2, 0.35, 1.2, 0.2);
            AABB area = new AABB(state.target, state.target).inflate(4.5, 2.8, 4.5);
            for (LivingEntity victim : state.level.getEntitiesOfClass(LivingEntity.class, area,
                    e -> e != owner && e.isAlive() && !e.isAlliedTo(owner))) {
                victim.invulnerableTime = 0;
                victim.hurt(state.level.damageSources().playerAttack(owner), 12.0F);
                Vec3 push = victim.position().subtract(state.target).normalize().scale(0.42).add(0, 0.18, 0);
                victim.setDeltaMovement(victim.getDeltaMovement().add(push));
                victim.hurtMarked = true;
            }
            state.level.playSound(null, BlockPos.containing(state.target), SoundEvents.GENERIC_EXPLODE.value(),
                    SoundSource.PLAYERS, 0.65F, 0.82F);
        }
        if (age >= 18) {
            discardStrike(state);
            STRIKES.remove(owner.getUUID());
        }
    }

    private static void discardStrike(StrikeState state) {
        if (state.portal != null && !state.portal.isRemoved()) state.portal.discard();
        if (state.hand != null && !state.hand.isRemoved()) state.hand.discard();
    }

    private static void castWeaponBurst(ServerPlayer owner, ServerLevel level) {
        long now = level.getGameTime();
        long ready = BURST_READY.getOrDefault(owner.getUUID(), 0L);
        if (now < ready) {
            owner.displayClientMessage(Component.literal("Оружейный бурст восстанавливается: "
                    + Math.max(1, (ready - now + 19) / 20) + " сек."), true);
            return;
        }
        if (BURSTS.containsKey(owner.getUUID())) return;
        BURST_READY.put(owner.getUUID(), now + BURST_COOLDOWN_TICKS);

        BurstState state = new BurstState(level, owner.isNoGravity());
        BURSTS.put(owner.getUUID(), state);
        owner.setNoGravity(true);
        owner.setDeltaMovement(owner.getDeltaMovement().x, 0.62, owner.getDeltaMovement().z);
        owner.hurtMarked = true;
        owner.resetFallDistance();

        Vec3 look = owner.getLookAngle().normalize();
        Vec3 back = new Vec3(-look.x, 0, -look.z).normalize();
        Vec3 right = new Vec3(0, 1, 0).cross(back).normalize();
        List<Item> pool = weaponPool();
        for (int i = 0; i < 14; i++) {
            double angle = (Math.PI * 2.0 * i) / 14.0;
            Vec3 offset = right.scale(Math.cos(angle) * 2.25)
                    .add(0, 1.2 + Math.sin(angle) * 1.55, 0)
                    .add(back.scale(1.7));
            Vec3 start = owner.position().add(offset);
            RiftWolfRift portal = spawnRift(level, start, owner.getYRot() + (float)(i * (360.0 / 14.0)), 90);
            if (portal != null) state.portals.add(portal);
            Item item = pool.get(ThreadLocalRandom.current().nextInt(pool.size()));
            Vec3 aim = owner.getEyePosition().add(look.scale(28.0));
            Vec3 direction = aim.subtract(start).normalize();
            if ((i % 3) == 0) direction = direction.add(
                    right.scale((ThreadLocalRandom.current().nextDouble() - 0.5) * 0.26)
                            .add(0, (ThreadLocalRandom.current().nextDouble() - 0.5) * 0.18, 0)).normalize();
            ArmorerWeaponDisplay display = spawnDisplay(level, new ItemStack(item), start,
                    owner.getYRot(), 0, ArmorerWeaponDisplay.MODE_FLYING);
            if (display != null) state.projectiles.add(new Projectile(display, start,
                    direction.scale(0.9), i));
        }
        level.playSound(null, owner.blockPosition(), SoundEvents.ENDER_DRAGON_FLAP,
                SoundSource.PLAYERS, 0.8F, 1.25F);
        level.sendParticles(net.minecraft.core.particles.ParticleTypes.REVERSE_PORTAL,
                owner.getX(), owner.getY() + 1.6, owner.getZ(), 36, 0.8, 0.8, 0.8, 0.08);
    }

    private static void tickBurst(ServerPlayer owner, BurstState state) {
        if (state.level != owner.level() || !owner.isAlive() || !fullSet(owner)) {
            finishBurst(owner, state);
            BURSTS.remove(owner.getUUID());
            return;
        }
        state.age++;
        if (state.age <= 16) {
            owner.setDeltaMovement(owner.getDeltaMovement().x * 0.7, 0.04, owner.getDeltaMovement().z * 0.7);
            owner.hurtMarked = true;
        }
        Vec3 look = owner.getLookAngle().normalize();
        Vec3 aim = owner.getEyePosition().add(look.scale(30.0));
        for (Projectile projectile : state.projectiles) {
            if (projectile.display.isRemoved()) continue;
            projectile.age++;
            Vec3 desired = aim.subtract(projectile.position).normalize();
            double bend = (projectile.index % 3 == 0) ? 0.12 : 0.22;
            Vec3 direction = projectile.velocity.normalize().lerp(desired, bend).normalize();
            if ((projectile.index % 3) == 0) {
                double curve = Math.sin((projectile.age + projectile.index * 4) * 0.16) * 0.025;
                direction = direction.add(curve, Math.cos(projectile.age * 0.13 + projectile.index) * 0.012, -curve).normalize();
            }
            projectile.velocity = direction.scale(0.92);
            Vec3 next = projectile.position.add(projectile.velocity);
            AABB swept = new AABB(projectile.position, next).inflate(0.55);
            for (LivingEntity victim : state.level.getEntitiesOfClass(LivingEntity.class, swept,
                    e -> e != owner && e.isAlive() && !e.isAlliedTo(owner))) {
                if (!projectile.hit.add(victim.getUUID())) continue;
                victim.invulnerableTime = 0;
                victim.hurt(state.level.damageSources().playerAttack(owner), 4.5F);
                victim.setDeltaMovement(victim.getDeltaMovement().add(direction.scale(0.28)));
                victim.hurtMarked = true;
                state.level.sendParticles(net.minecraft.core.particles.ParticleTypes.CRIT,
                        victim.getX(), victim.getY(0.6), victim.getZ(), 9, 0.2, 0.25, 0.2, 0.12);
            }
            projectile.position = next;
            projectile.display.moveTo(next.x, next.y, next.z,
                    (float)Math.toDegrees(Math.atan2(-direction.x, direction.z)),
                    (float)-Math.toDegrees(Math.atan2(direction.y,
                            Math.sqrt(direction.x * direction.x + direction.z * direction.z))));
            if (projectile.age >= 52 || projectile.position.distanceTo(owner.position()) > 44.0) {
                projectile.display.discard();
            }
        }
        if (state.age >= 64 || state.projectiles.stream().allMatch(p -> p.display.isRemoved())) {
            finishBurst(owner, state);
            BURSTS.remove(owner.getUUID());
        }
    }

    private static void finishBurst(ServerPlayer owner, BurstState state) {
        owner.setNoGravity(state.previousNoGravity);
        for (RiftWolfRift portal : state.portals) if (!portal.isRemoved()) portal.discard();
        for (Projectile p : state.projectiles) if (!p.display.isRemoved()) p.display.discard();
    }

    private static void toggleTerritory(ServerPlayer owner, ServerLevel level) {
        DomainState current = DOMAINS.get(owner.getUUID());
        if (current != null) {
            finishTerritory(owner, current, true);
            return;
        }
        long now = level.getGameTime();
        long ready = DOMAIN_READY.getOrDefault(owner.getUUID(), 0L);
        if (now < ready) {
            owner.displayClientMessage(Component.literal("Территория арсенала восстановится через "
                    + Math.max(1, (ready - now + 19) / 20) + " сек."), true);
            return;
        }
        TrialState trial = TRIALS.get(owner.getUUID());
        if (trial != null && !trial.belongsToDomain) finishTrial(owner, trial, true);

        Vec3 center = owner.position();
        DomainState domain = new DomainState(level, center, now + DOMAIN_DURATION_TICKS);
        DOMAINS.put(owner.getUUID(), domain);

        // A closed ring of vertical rifts forms a boundary without replacing terrain.
        for (int i = 0; i < 24; i++) {
            double angle = (Math.PI * 2.0 * i) / 24.0;
            Vec3 p = center.add(Math.cos(angle) * DOMAIN_RADIUS, 1.35, Math.sin(angle) * DOMAIN_RADIUS);
            RiftWolfRift portal = spawnRift(level, p, (float)Math.toDegrees(angle) - 90.0F,
                    DOMAIN_DURATION_TICKS + 24);
            if (portal != null) domain.visuals.add(portal);
        }

        List<Item> pool = weaponPool();
        for (int i = 0; i < 42; i++) {
            double angle = ThreadLocalRandom.current().nextDouble(Math.PI * 2.0);
            double radius = Math.sqrt(ThreadLocalRandom.current().nextDouble()) * (DOMAIN_RADIUS - 1.8);
            int bx = BlockPos.containing(center.x + Math.cos(angle) * radius, center.y, center.z + Math.sin(angle) * radius).getX();
            int bz = BlockPos.containing(center.x + Math.cos(angle) * radius, center.y, center.z + Math.sin(angle) * radius).getZ();
            int ground = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, bx, bz);
            Vec3 p = new Vec3(bx + 0.5, ground + 0.08, bz + 0.5);
            ItemStack weapon = new ItemStack(pool.get(ThreadLocalRandom.current().nextInt(pool.size())));
            ArmorerWeaponDisplay display = spawnDisplay(level, weapon, p,
                    ThreadLocalRandom.current().nextFloat() * 360.0F, 0, ArmorerWeaponDisplay.MODE_UPRIGHT);
            if (display != null) domain.weapons.add(new WeaponSlot(display, weapon, ThreadLocalRandom.current().nextInt(8)));
        }

        level.playSound(null, owner.blockPosition(), SoundEvents.END_PORTAL_SPAWN,
                SoundSource.PLAYERS, 1.0F, 0.55F);
        level.sendParticles(net.minecraft.core.particles.ParticleTypes.REVERSE_PORTAL,
                center.x, center.y + 0.4, center.z, 130, 7.0, 0.7, 7.0, 0.1);
        owner.displayClientMessage(Component.literal("РАСШИРЕНИЕ ТЕРРИТОРИИ: выбирай оружие прямо из арсенала!"), false);
    }

    private static void pickWeaponFromTerritory(ServerPlayer owner, DomainState domain) {
        if (domain.level != owner.level() || domain.level.getGameTime() >= domain.endsAt) return;
        Vec3 eye = owner.getEyePosition();
        Vec3 look = owner.getLookAngle().normalize();
        WeaponSlot best = null;
        double bestScore = Double.MAX_VALUE;
        for (WeaponSlot slot : domain.weapons) {
            if (slot.display.isRemoved()) continue;
            Vec3 delta = slot.display.position().subtract(eye);
            double along = delta.dot(look);
            if (along < 0 || along > DOMAIN_RADIUS + 4) continue;
            double perpendicular = delta.subtract(look.scale(along)).length();
            if (perpendicular > 1.8) continue;
            double score = perpendicular * 2.0 + along * 0.02;
            if (score < bestScore) { bestScore = score; best = slot; }
        }
        if (best == null) {
            owner.displayClientMessage(Component.literal("Наведи прицел на оружие, воткнутое в землю."), true);
            return;
        }
        domain.weapons.remove(best);
        if (!best.display.isRemoved()) best.display.discard();
        TrialState old = TRIALS.get(owner.getUUID());
        ItemStack restore;
        if (old != null && old.belongsToDomain) {
            removeTaggedItems(owner, old.token, domain.center, DOMAIN_RADIUS + 6);
            restore = old.restore;
        } else {
            restore = owner.getMainHandItem().copy();
            if (!owner.getMainHandItem().isEmpty()) owner.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
        }
        UUID token = UUID.randomUUID();
        ItemStack chosen = best.stack.copyWithCount(1);
        markTemporary(chosen, token);
        owner.setItemSlot(EquipmentSlot.MAINHAND, chosen);
        TRIALS.put(owner.getUUID(), new TrialState(domain.level, restore, token,
                domain.endsAt, false, true, best.hiddenTrait));
        domain.level.playSound(null, BlockPos.containing(best.display.position()), SoundEvents.ITEM_PICKUP,
                SoundSource.PLAYERS, 1.0F, 0.6F + best.hiddenTrait * 0.035F);
        domain.level.sendParticles(net.minecraft.core.particles.ParticleTypes.REVERSE_PORTAL,
                best.display.getX(), best.display.getY() + 0.4, best.display.getZ(), 18, 0.18, 0.35, 0.18, 0.05);
        owner.displayClientMessage(Component.literal("Ты выбрал оружие. Его истинная способность скрыта."), true);
    }

    private static void tickTerritory(ServerPlayer owner, DomainState domain) {
        if (domain.level != owner.level() || !owner.isAlive() || !fullSet(owner)
                || owner.position().distanceTo(domain.center) > DOMAIN_RADIUS + 5.0
                || domain.level.getGameTime() >= domain.endsAt) {
            finishTerritory(owner, domain, true);
            return;
        }

        AABB bounds = new AABB(domain.center.add(-DOMAIN_RADIUS, -4, -DOMAIN_RADIUS),
                domain.center.add(DOMAIN_RADIUS, 10, DOMAIN_RADIUS));
        Set<UUID> nowInside = new HashSet<>();
        for (LivingEntity entity : domain.level.getEntitiesOfClass(LivingEntity.class, bounds,
                e -> e != owner && e.isAlive() && !e.isAlliedTo(owner))) {
            if (entity.distanceToSqr(domain.center) > DOMAIN_RADIUS * DOMAIN_RADIUS + 64) continue;
            nowInside.add(entity.getUUID());
            entity.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 0, true, true, true));
            AttributeInstance maxHealth = entity.getAttribute(Attributes.MAX_HEALTH);
            if (maxHealth != null) {
                maxHealth.addOrUpdateTransientModifier(new AttributeModifier(
                        DOMAIN_HEALTH_MODIFIER, -4.0, AttributeModifier.Operation.ADD_VALUE));
                double max = Math.max(1.0, maxHealth.getValue());
                if (entity.getHealth() > max) entity.setHealth((float)max);
            }
            domain.affected.put(entity.getUUID(), entity);
        }
        for (UUID id : new ArrayList<>(domain.affected.keySet())) {
            if (nowInside.contains(id)) continue;
            LivingEntity entity = domain.affected.remove(id);
            if (entity != null) removeDomainHealthPenalty(entity);
        }

        if (domain.level.getGameTime() % 10 == 0) {
            domain.level.sendParticles(net.minecraft.core.particles.ParticleTypes.REVERSE_PORTAL,
                    domain.center.x, domain.center.y + 0.15, domain.center.z, 12, 4.5, 0.18, 4.5, 0.02);
        }
        if (domain.level.getGameTime() - domain.lastMessageTick > 100) {
            domain.lastMessageTick = domain.level.getGameTime();
            int remaining = (int)Math.max(0, (domain.endsAt - domain.level.getGameTime() + 19) / 20);
            owner.displayClientMessage(Component.literal("Территория арсенала: " + remaining + " сек."), true);
        }
    }

    private static void finishTerritory(ServerPlayer owner, DomainState domain, boolean cooldown) {
        DOMAINS.remove(owner.getUUID());
        for (Entity visual : domain.visuals) if (visual != null && !visual.isRemoved()) visual.discard();
        for (WeaponSlot slot : domain.weapons) if (!slot.display.isRemoved()) slot.display.discard();
        for (LivingEntity entity : domain.affected.values()) removeDomainHealthPenalty(entity);
        TrialState trial = TRIALS.get(owner.getUUID());
        if (trial != null && trial.belongsToDomain) finishTrial(owner, trial, false);
        if (cooldown && domain.level == owner.level())
            DOMAIN_READY.put(owner.getUUID(), domain.level.getGameTime() + DOMAIN_COOLDOWN_TICKS);
        if (owner.isAlive()) owner.displayClientMessage(Component.literal("Территория арсенала схлопнулась."), true);
        domain.level.playSound(null, owner.blockPosition(), SoundEvents.RESPAWN_ANCHOR_DEPLETE.value(),
                SoundSource.PLAYERS, 0.85F, 0.72F);
    }

    private static void giveTemporaryWeapon(ServerPlayer owner, ItemStack source, long endAt,
                                            boolean startsCrateCooldown, boolean belongsToDomain,
                                            int trait, ItemStack previousRestore) {
        ItemStack restore = previousRestore == null ? owner.getMainHandItem().copy() : previousRestore;
        if (!owner.getMainHandItem().isEmpty()) owner.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
        UUID token = UUID.randomUUID();
        ItemStack chosen = source.copyWithCount(1);
        markTemporary(chosen, token);
        owner.setItemSlot(EquipmentSlot.MAINHAND, chosen);
        TrialState state = new TrialState((ServerLevel)owner.level(), restore, token, endAt,
                startsCrateCooldown, belongsToDomain, trait);
        TRIALS.put(owner.getUUID(), state);
    }

    private static void finishTrial(ServerPlayer owner, TrialState trial, boolean cooldown) {
        TRIALS.remove(owner.getUUID());
        removeTaggedItems(owner, trial.token, owner.position(), 64.0);
        if (!trial.restore.isEmpty()) {
            if (owner.getMainHandItem().isEmpty()) owner.setItemSlot(EquipmentSlot.MAINHAND, trial.restore.copy());
            else if (!owner.getInventory().add(trial.restore.copy())) owner.drop(trial.restore.copy(), false);
        }
        if (cooldown && trial.startsCrateCooldown && trial.level == owner.level()) {
            CRATE_READY.put(owner.getUUID(), trial.level.getGameTime() + CRATE_COOLDOWN_TICKS);
            owner.displayClientMessage(Component.literal("Оружие вернулось в разлом. Ящик восстановится через 15 секунд."), true);
        }
    }

    private static void applyHiddenWeaponTrait(LivingIncomingDamageEvent event) {
        if (!(event.getSource().getEntity() instanceof ServerPlayer attacker)
                || !(attacker.level() instanceof ServerLevel level)) return;
        DomainState domain = DOMAINS.get(attacker.getUUID());
        TrialState trial = TRIALS.get(attacker.getUUID());
        if (domain == null || trial == null || !trial.belongsToDomain
                || (!isTagged(attacker.getMainHandItem(), trial.token)
                    && !isTagged(attacker.getOffhandItem(), trial.token))) return;

        LivingEntity victim = event.getEntity();
        switch (Math.floorMod(trial.trait, 8)) {
            case 0 -> event.setAmount(event.getAmount() + 3.0F);
            case 1 -> attacker.heal(1.0F);
            case 2 -> victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 50, 1, true, true, true));
            case 3 -> victim.addEffect(new MobEffectInstance(MobEffects.WITHER, 40, 0, true, true, true));
            case 4 -> {
                Vec3 push = victim.position().subtract(attacker.position()).normalize().scale(0.38).add(0, 0.12, 0);
                victim.setDeltaMovement(victim.getDeltaMovement().add(push));
                victim.hurtMarked = true;
            }
            case 5 -> attacker.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 60, 0, true, true, true));
            case 6 -> {
                if (victim.getHealth() <= victim.getMaxHealth() * 0.5F) event.setAmount(event.getAmount() + 4.0F);
            }
            default -> event.setAmount(event.getAmount() + 2.0F);
        }
    }

    private static void markTemporary(ItemStack stack, UUID token) {
        CustomData.update(DataComponents.CUSTOM_DATA, stack,
                tag -> tag.putUUID(TEMP_TOKEN, token));
    }

    private static boolean isTagged(ItemStack stack, UUID token) {
        if (stack.isEmpty()) return false;
        CustomData data = stack.get(DataComponents.CUSTOM_DATA);
        if (data == null) return false;
        CompoundTag tag = data.copyTag();
        return tag.hasUUID(TEMP_TOKEN) && token.equals(tag.getUUID(TEMP_TOKEN));
    }

    private static void removeTaggedItems(ServerPlayer owner, UUID token, Vec3 center, double radius) {
        var inventory = owner.getInventory();
        for (int i = 0; i < inventory.getContainerSize(); i++) {
            if (isTagged(inventory.getItem(i), token)) inventory.setItem(i, ItemStack.EMPTY);
        }
        if (owner.level() instanceof ServerLevel level) {
            AABB area = new AABB(center, center).inflate(radius);
            for (ItemEntity entity : level.getEntitiesOfClass(ItemEntity.class, area,
                    e -> isTagged(e.getItem(), token))) entity.discard();
        }
    }

    private static void removeDomainHealthPenalty(LivingEntity entity) {
        AttributeInstance maxHealth = entity.getAttribute(Attributes.MAX_HEALTH);
        if (maxHealth != null) maxHealth.removeModifier(DOMAIN_HEALTH_MODIFIER);
    }

    private static List<Item> weaponPool() {
        LinkedHashSet<Item> pool = new LinkedHashSet<>();
        for (Item item : BuiltInRegistries.ITEM) {
            if (item == Items.AIR) continue;
            ResourceLocation id = BuiltInRegistries.ITEM.getKey(item);
            String path = id == null ? "" : id.getPath().toLowerCase(java.util.Locale.ROOT);
            boolean namedWeapon = path.contains("sword") || path.contains("blade") || path.contains("scythe")
                    || path.contains("dagger") || path.contains("katana") || path.contains("spear")
                    || path.contains("hammer") || path.contains("greatsword") || path.contains("rapier")
                    || path.contains("mace") || path.contains("knife") || path.contains("cleaver")
                    || path.contains("halberd") || path.contains("glaive") || path.contains("weapon")
                    || path.contains("crossbow") || path.contains("bow") || path.contains("staff")
                    || path.contains("wand") || path.contains("whip") || path.contains("claw")
                    || path.contains("scimitar") || path.contains("sabre") || path.contains("saber");
            if (item instanceof SwordItem || item instanceof AxeItem || item instanceof TridentItem
                    || item instanceof BowItem || item instanceof CrossbowItem
                    || (namedWeapon && item.getDefaultInstance().getMaxStackSize() == 1)) pool.add(item);
        }
        pool.add(RiftLord.RIFT_SCYTHE.get());
        pool.add(RiftLord.RIFT_KUNAI.get());
        pool.add(RiftLord.RIFT_STAFF.get());
        pool.add(RiftLord.CLEAVER.get());
        pool.add(RiftLord.DUSK_BLADE.get());
        return new ArrayList<>(pool);
    }

    private static Vec3 horizontal(Vec3 value) {
        Vec3 flat = new Vec3(value.x, 0, value.z);
        return flat.lengthSqr() < 1.0E-5 ? new Vec3(0, 0, 1) : flat.normalize();
    }

    private static RiftWolfRift spawnRift(ServerLevel level, Vec3 pos, float yaw, int life) {
        RiftWolfRift portal = RiftLord.RIFT_WOLF_RIFT.get().create(level);
        if (portal == null) return null;
        portal.setVisualType(RiftWolfRift.TYPE_RIFT);
        portal.setLifetime(life);
        portal.setNoGravity(true);
        portal.setInvulnerable(true);
        portal.moveTo(pos.x, pos.y, pos.z, yaw, 0);
        return level.addFreshEntity(portal) ? portal : null;
    }

    private static ArmorerWeaponDisplay spawnDisplay(ServerLevel level, ItemStack stack, Vec3 pos,
                                                       float yaw, float pitch, int mode) {
        ArmorerWeaponDisplay display = RiftLord.ARMORER_DISPLAY.get().create(level);
        if (display == null) return null;
        display.setDisplayStack(stack);
        display.setDisplayMode(mode);
        display.setLifetime(20 * 60);
        display.moveTo(pos.x, pos.y, pos.z, yaw, pitch);
        return level.addFreshEntity(display) ? display : null;
    }

    private static void discard(List<? extends Entity> entities) {
        for (Entity e : entities) if (e != null && !e.isRemoved()) e.discard();
    }

    static void forget(net.minecraft.world.entity.player.Player player) {
        UUID id = player.getUUID();
        CrateState crate = CRATES.remove(id);
        if (crate != null) discard(crate.visuals);
        if (player instanceof ServerPlayer owner) {
            TrialState trial = TRIALS.get(id);
            if (trial != null) finishTrial(owner, trial, false);
            StrikeState strike = STRIKES.remove(id);
            if (strike != null) discardStrike(strike);
            BurstState burst = BURSTS.remove(id);
            if (burst != null) finishBurst(owner, burst);
            DomainState domain = DOMAINS.get(id);
            if (domain != null) finishTerritory(owner, domain, false);
        }
        CRATE_READY.remove(id);
        STRIKE_READY.remove(id);
        BURST_READY.remove(id);
        DOMAIN_READY.remove(id);
    }
}
