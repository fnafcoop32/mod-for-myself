package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponentMap;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.WitherSkeleton;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.level.BlockEvent;

import java.util.*;

/** Natural crimson rifts, private pocket arenas, their mobs and rewards. */
final class RiftArenaManager {
    private static final ResourceKey<Level> ARENA_KEY = ResourceKey.create(
            Registries.DIMENSION, ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "rift_arena"));
    private static final String BOSS_TAG = "riftlord_crimson_harbinger";
    private static final int RIFT_LIFETIME = 18_000; // 15 минут
    private static final int MAX_OPEN_RIFTS = 3;
    private static final Map<Long, PortalRecord> PORTAL_BLOCKS = new HashMap<>();
    private static final Map<UUID, ArenaRun> RUNS = new HashMap<>();
    private static final Map<UUID, Integer> ARENA_SLOTS = new HashMap<>();
    private static final Map<Integer, UUID> ARENA_SLOT_OWNERS = new HashMap<>();
    private static final Map<UUID, Long> PORTAL_COOLDOWN = new HashMap<>();
    private static long serverTick;

    private static final class PortalRecord {
        final ServerLevel level;
        final BlockPos base;
        final long expiresAt;
        final Set<Long> blockKeys = new HashSet<>();

        PortalRecord(ServerLevel level, BlockPos base, long expiresAt) {
            this.level = level;
            this.base = base.immutable();
            this.expiresAt = expiresAt;
        }
    }

    private static final class ArenaRun {
        final UUID playerId;
        final ServerLevel arena;
        final BlockPos center;
        final BlockPos returnPos;
        final float returnYaw;
        final float returnPitch;
        final Set<UUID> enemies = new HashSet<>();
        UUID bossId;
        boolean bossRift;
        boolean chestSpawned;
        long nextBossPower;
        BlockPos chestPos;
        BlockPos exitPortalBase;

        ArenaRun(ServerPlayer player, ServerLevel arena, BlockPos center,
                 BlockPos returnPos, float returnYaw, float returnPitch) {
            this.playerId = player.getUUID();
            this.arena = arena;
            this.center = center;
            this.returnPos = returnPos;
            this.returnYaw = returnYaw;
            this.returnPitch = returnPitch;
        }
    }

    private RiftArenaManager() {}

    static void init() {
        NeoForge.EVENT_BUS.addListener((LivingDropsEvent event) -> addBossHeart(event));
        NeoForge.EVENT_BUS.addListener((BlockEvent.BreakEvent event) -> maybeDropRuby(event));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent event) -> recoverFromArena(event.getEntity()));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent event) -> cleanupOnLogout(event.getEntity()));
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.entity.living.LivingDeathEvent event) -> {
            if (event.getEntity() instanceof Player player
                    && player.level().dimension().equals(ARENA_KEY)) cleanupOnLogout(player);
        });
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerRespawnEvent event) -> {
            if (event.getEntity() instanceof ServerPlayer player
                    && player.serverLevel().dimension().equals(ARENA_KEY)) returnFromArena(player);
        });
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.server.ServerStartedEvent event) -> resetState());
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.server.ServerStoppingEvent event) -> resetState());
    }

    private static void resetState() {
        PORTAL_BLOCKS.clear();
        RUNS.clear();
        ARENA_SLOTS.clear();
        ARENA_SLOT_OWNERS.clear();
        PORTAL_COOLDOWN.clear();
        serverTick = 0L;
    }

    static void serverTick(MinecraftServer server) {
        serverTick++;
        if (serverTick % 20L == 0L) {
            expireRifts(server.overworld());
            updateArenaRuns(server);
        }
        // Попытка появления проходит каждые 5 минут с вероятностью 50%.
        if (serverTick > 0 && serverTick % 6_000L == 0L) trySpawnNaturalRift(server);
    }

    static void portalContact(ServerPlayer player, BlockPos touchedPos) {
        if (player.isSpectator() || !player.isAlive()) return;
        if (serverTick < PORTAL_COOLDOWN.getOrDefault(player.getUUID(), 0L)) return;
        PORTAL_COOLDOWN.put(player.getUUID(), serverTick + 40L);

        if (player.serverLevel().dimension().equals(ARENA_KEY)) {
            returnFromArena(player);
            return;
        }
        if (!player.serverLevel().dimension().equals(Level.OVERWORLD)) return;

        PortalRecord record = PORTAL_BLOCKS.get(touchedPos.asLong());
        // A server restart clears the in-memory registry, but the portal blocks may
        // still be saved in the world. Rebuild a small record from the touched portal.
        if (record == null && player.serverLevel().getBlockState(touchedPos).is(RiftLord.RIFT_PORTAL.get())) {
            record = recoverPortalRecord(player.serverLevel(), touchedPos);
        }
        if (record == null || record.level != player.serverLevel()) {
            player.displayClientMessage(Component.translatable("message.riftlord.rift_unstable"), true);
            return;
        }
        enterArena(player, record);
    }

    private static void trySpawnNaturalRift(MinecraftServer server) {
        ServerLevel overworld = server.overworld();
        Set<PortalRecord> active = new HashSet<>(PORTAL_BLOCKS.values());
        if (active.size() >= MAX_OPEN_RIFTS || overworld.getRandom().nextInt(2) != 0) return;

        List<ServerPlayer> candidates = server.getPlayerList().getPlayers().stream()
                .filter(p -> p.isAlive() && !p.isSpectator() && p.serverLevel() == overworld)
                .toList();
        if (candidates.isEmpty()) return;
        ServerPlayer target = candidates.get(overworld.getRandom().nextInt(candidates.size()));

        for (int attempt = 0; attempt < 28; attempt++) {
            double angle = overworld.getRandom().nextDouble() * Math.PI * 2.0;
            int distance = 28 + overworld.getRandom().nextInt(49);
            int x = (int) Math.floor(target.getX() + Math.cos(angle) * distance);
            int z = (int) Math.floor(target.getZ() + Math.sin(angle) * distance);
            int y = overworld.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
            if (y <= overworld.getMinBuildHeight() + 2 || y + 3 >= overworld.getMaxBuildHeight()) continue;

            BlockPos base = new BlockPos(x, y, z);
            BlockPos ground = base.below();
            if (!overworld.getFluidState(ground).isEmpty()
                    || !overworld.getBlockState(ground).isFaceSturdy(overworld, ground, Direction.UP)) continue;
            boolean clear = true;
            for (int dx = -1; dx <= 1 && clear; dx++) {
                for (int dy = 0; dy <= 2 && clear; dy++) {
                    BlockPos portalPos = base.offset(dx, dy, 0);
                    if (!overworld.getBlockState(portalPos).canBeReplaced()
                            || !overworld.getFluidState(portalPos).isEmpty()) clear = false;
                }
            }
            if (!clear) continue;
            PortalRecord record = createPortal(overworld, base);
            for (ServerPlayer p : candidates) {
                if (p.distanceToSqr(Vec3.atCenterOf(base)) < 128.0 * 128.0) {
                    p.displayClientMessage(Component.translatable("message.riftlord.rift_appeared"), true);
                    overworld.playSound(null, base, SoundEvents.PORTAL_AMBIENT, SoundSource.BLOCKS, 0.9f, 0.65f);
                }
            }
            return;
        }
    }

    private static PortalRecord createPortal(ServerLevel level, BlockPos base) {
        PortalRecord record = new PortalRecord(level, base, level.getGameTime() + RIFT_LIFETIME);
        for (int dx = -1; dx <= 1; dx++) {
            for (int dy = 0; dy <= 2; dy++) {
                BlockPos pos = base.offset(dx, dy, 0);
                level.setBlock(pos, RiftLord.RIFT_PORTAL.get().defaultBlockState(), 3);
                record.blockKeys.add(pos.asLong());
                PORTAL_BLOCKS.put(pos.asLong(), record);
            }
        }
        return record;
    }

    private static void expireRifts(ServerLevel overworld) {
        Set<PortalRecord> records = new HashSet<>(PORTAL_BLOCKS.values());
        for (PortalRecord record : records) {
            if (record.level == overworld && overworld.getGameTime() >= record.expiresAt) clearPortal(record);
        }
    }

    private static PortalRecord recoverPortalRecord(ServerLevel level, BlockPos touchedPos) {
        // Find the original bottom-left cell even when the player touched the top row.
        BlockPos bestBase = touchedPos;
        int bestCount = 0;
        for (int baseDx = -1; baseDx <= 1; baseDx++) {
            for (int baseDy = 0; baseDy <= 2; baseDy++) {
                BlockPos candidate = touchedPos.offset(baseDx, -baseDy, 0);
                int count = 0;
                for (int dx = -1; dx <= 1; dx++) {
                    for (int dy = 0; dy <= 2; dy++) {
                        if (level.getBlockState(candidate.offset(dx, dy, 0)).is(RiftLord.RIFT_PORTAL.get())) count++;
                    }
                }
                if (count > bestCount) {
                    bestCount = count;
                    bestBase = candidate;
                }
            }
        }
        if (bestCount == 0) return null;
        PortalRecord record = new PortalRecord(level, bestBase, level.getGameTime() + RIFT_LIFETIME);
        for (int dx = -1; dx <= 1; dx++) {
            for (int dy = 0; dy <= 2; dy++) {
                BlockPos pos = bestBase.offset(dx, dy, 0);
                if (level.getBlockState(pos).is(RiftLord.RIFT_PORTAL.get())) {
                    record.blockKeys.add(pos.asLong());
                    PORTAL_BLOCKS.put(pos.asLong(), record);
                }
            }
        }
        return record;
    }

    private static void clearPortal(PortalRecord record) {
        for (long key : record.blockKeys) {
            BlockPos pos = BlockPos.of(key);
            PORTAL_BLOCKS.remove(key);
            if (record.level.getBlockState(pos).is(RiftLord.RIFT_PORTAL.get())) {
                record.level.setBlock(pos, Blocks.AIR.defaultBlockState(), 3);
            }
        }
    }

    private static void enterArena(ServerPlayer player, PortalRecord source) {
        MinecraftServer server = player.serverLevel().getServer();
        ServerLevel arena = server.getLevel(ARENA_KEY);
        if (arena == null) {
            player.displayClientMessage(Component.translatable("message.riftlord.rift_dimension_missing"), true);
            return;
        }

        clearPortal(source);
        BlockPos center = arenaCenter(player.getUUID());
        BlockPos exitBase = buildArena(arena, center);
        BlockPos returnPos = source.level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                source.base.offset(0, 0, 3));
        ArenaRun run = new ArenaRun(player, arena, center,
                returnPos, player.getYRot(), player.getXRot());
        run.exitPortalBase = exitBase;
        RUNS.put(player.getUUID(), run);
        player.teleportTo(arena, center.getX() + 0.5, center.getY() + 1.0, center.getZ() + 0.5,
                Set.of(), player.getYRot(), player.getXRot());
        player.displayClientMessage(Component.translatable("message.riftlord.arena_entered"), true);
        arena.playSound(null, center, SoundEvents.WITHER_SPAWN, SoundSource.AMBIENT, 0.65f, 1.4f);
        spawnArenaEnemies(player, run);
    }

    private static BlockPos arenaCenter(UUID playerId) {
        // Allocate a stable, unique cell for each player during this server session.
        int slot = ARENA_SLOTS.computeIfAbsent(playerId, id -> {
            int candidate = Math.floorMod(id.hashCode(), 65_536);
            while (ARENA_SLOT_OWNERS.containsKey(candidate)
                    && !ARENA_SLOT_OWNERS.get(candidate).equals(id)) {
                candidate = (candidate + 1) & 65_535;
            }
            ARENA_SLOT_OWNERS.put(candidate, id);
            return candidate;
        });
        int x = (slot % 256) * 128 + 64;
        int z = (slot / 256) * 128 + 64;
        return new BlockPos(x, 64, z);
    }

    private static BlockPos buildArena(ServerLevel level, BlockPos center) {
        // Remove leftovers from an interrupted previous run before rebuilding the cell.
        net.minecraft.world.phys.AABB cell = new net.minecraft.world.phys.AABB(
                center.getX() - 20, center.getY() - 2, center.getZ() - 20,
                center.getX() + 20, center.getY() + 12, center.getZ() + 20);
        for (Mob mob : level.getEntitiesOfClass(Mob.class, cell, mob -> true)) mob.discard();
        for (ItemEntity item : level.getEntitiesOfClass(ItemEntity.class, cell, item -> true)) item.discard();

        // Clear only the player's reserved cell above the platform, then build a 37x37 arena.
        for (int dx = -18; dx <= 18; dx++) {
            for (int dz = -18; dz <= 18; dz++) {
                for (int y = center.getY(); y <= center.getY() + 9; y++) {
                    level.setBlock(new BlockPos(center.getX() + dx, y, center.getZ() + dz),
                            Blocks.AIR.defaultBlockState(), 3);
                }
                BlockPos floor = new BlockPos(center.getX() + dx, center.getY() - 1, center.getZ() + dz);
                BlockState floorState;
                if (Math.abs(dx) == 18 || Math.abs(dz) == 18) {
                    floorState = Blocks.CRYING_OBSIDIAN.defaultBlockState();
                } else if (Math.abs(dx) == 17 || Math.abs(dz) == 17
                        || (Math.abs(dx) % 8 == 0 && Math.abs(dz) % 8 == 0)) {
                    floorState = Blocks.POLISHED_BLACKSTONE.defaultBlockState();
                } else {
                    floorState = ((dx + dz) & 1) == 0
                            ? Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState()
                            : Blocks.BLACKSTONE.defaultBlockState();
                }
                level.setBlock(floor, floorState, 3);
            }
        }

        // A low dark perimeter keeps the fight on the platform without hiding the arena.
        for (int offset = -18; offset <= 18; offset++) {
            for (int h = 0; h <= 3; h++) {
                BlockState edge = (h == 0 || Math.floorMod(offset, 5) == 0)
                        ? Blocks.CRYING_OBSIDIAN.defaultBlockState()
                        : Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState();
                level.setBlock(center.offset(offset, h, -18), edge, 3);
                level.setBlock(center.offset(offset, h, 18), edge, 3);
                level.setBlock(center.offset(-18, h, offset), edge, 3);
                level.setBlock(center.offset(18, h, offset), edge, 3);
            }
        }

        // Four broken black pillars and crimson corner marks make each pocket arena readable.
        for (int sx : new int[]{-14, 14}) {
            for (int sz : new int[]{-14, 14}) {
                for (int h = 0; h < 6; h++) {
                    Block block = h == 2 ? Blocks.CRYING_OBSIDIAN : Blocks.POLISHED_BLACKSTONE_BRICKS;
                    level.setBlock(center.offset(sx, h, sz), block.defaultBlockState(), 3);
                }
                level.setBlock(center.offset(sx, 6, sz), Blocks.REDSTONE_BLOCK.defaultBlockState(), 3);
            }
        }

        // Remove the previous run's chest and place a fresh return portal at the south edge.
        BlockPos chestPos = center.offset(0, 0, -10);
        if (!level.getBlockState(chestPos).isAir()) level.setBlock(chestPos, Blocks.AIR.defaultBlockState(), 3);
        BlockPos exitBase = center.offset(0, 0, 15);
        for (int dx = -1; dx <= 1; dx++) {
            for (int dy = 0; dy <= 2; dy++) {
                level.setBlock(exitBase.offset(dx, dy, 0), RiftLord.RIFT_PORTAL.get().defaultBlockState(), 3);
            }
        }
        return exitBase;
    }

    private static void spawnArenaEnemies(ServerPlayer player, ArenaRun run) {
        List<EntityType<? extends Mob>> enemyTypes = List.of(
                EntityType.VINDICATOR, EntityType.PILLAGER, EntityType.WITHER_SKELETON,
                EntityType.PIGLIN_BRUTE, EntityType.HOGLIN);
        int normalCount = 4 + run.arena.getRandom().nextInt(2);
        int[][] offsets = {{-8, -8}, {8, -8}, {-8, 8}, {8, 8}, {0, -12}};
        for (int i = 0; i < normalCount; i++) {
            EntityType<? extends Mob> type = enemyTypes.get(run.arena.getRandom().nextInt(enemyTypes.size()));
            Mob mob = type.create(run.arena);
            if (mob == null) continue;
            int[] offset = offsets[i % offsets.length];
            mob.moveTo(run.center.getX() + offset[0] + 0.5, run.center.getY(),
                    run.center.getZ() + offset[1] + 0.5, run.arena.getRandom().nextFloat() * 360.0f, 0.0f);
            mob.setPersistenceRequired();
            mob.setTarget(player);
            mob.addTag("riftlord_rift_guardian");
            if (run.arena.addFreshEntity(mob)) run.enemies.add(mob.getUUID());
        }

        // About one in five rifts is a boss rift. The boss always drops the Heart when defeated.
        run.bossRift = run.arena.getRandom().nextInt(5) == 0;
        if (run.bossRift) {
            WitherSkeleton boss = EntityType.WITHER_SKELETON.create(run.arena);
            if (boss != null) {
                boss.moveTo(run.center.getX() + 0.5, run.center.getY(), run.center.getZ() - 13.5,
                        run.arena.getRandom().nextFloat() * 360.0f, 0.0f);
                boss.setPersistenceRequired();
                boss.setTarget(player);
                boss.setCustomName(Component.translatable("entity.riftlord.crimson_harbinger"));
                boss.setCustomNameVisible(true);
                boss.setGlowingTag(true);
                boss.addTag(BOSS_TAG);
                boss.setItemSlot(EquipmentSlot.HEAD, new ItemStack(Items.NETHERITE_HELMET));
                boss.setItemSlot(EquipmentSlot.CHEST, new ItemStack(Items.NETHERITE_CHESTPLATE));
                boss.setItemSlot(EquipmentSlot.LEGS, new ItemStack(Items.NETHERITE_LEGGINGS));
                boss.setItemSlot(EquipmentSlot.FEET, new ItemStack(Items.NETHERITE_BOOTS));
                boss.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.NETHERITE_SWORD));
                boss.setDropChance(EquipmentSlot.HEAD, 0.0f);
                boss.setDropChance(EquipmentSlot.CHEST, 0.0f);
                boss.setDropChance(EquipmentSlot.LEGS, 0.0f);
                boss.setDropChance(EquipmentSlot.FEET, 0.0f);
                boss.setDropChance(EquipmentSlot.MAINHAND, 0.0f);
                setAttribute(boss, Attributes.MAX_HEALTH, 180.0);
                setAttribute(boss, Attributes.ATTACK_DAMAGE, 17.0);
                setAttribute(boss, Attributes.MOVEMENT_SPEED, 0.34);
                setAttribute(boss, Attributes.ARMOR, 14.0);
                setAttribute(boss, Attributes.KNOCKBACK_RESISTANCE, 0.7);
                boss.setHealth(180.0f);
                if (run.arena.addFreshEntity(boss)) {
                    run.bossId = boss.getUUID();
                    run.enemies.add(boss.getUUID());
                    run.nextBossPower = serverTick + 100L;
                    player.displayClientMessage(Component.translatable("message.riftlord.boss_rift"), true);
                    run.arena.playSound(null, boss.blockPosition(), SoundEvents.WITHER_SPAWN,
                            SoundSource.HOSTILE, 1.2f, 0.75f);
                }
            }
        }
    }

    private static void setAttribute(LivingEntity entity, net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> key,
                                     double value) {
        AttributeInstance attribute = entity.getAttribute(key);
        if (attribute != null) attribute.setBaseValue(value);
    }

    private static void updateArenaRuns(MinecraftServer server) {
        Iterator<ArenaRun> iterator = RUNS.values().iterator();
        while (iterator.hasNext()) {
            ArenaRun run = iterator.next();
            boolean allDead = true;
            for (UUID enemyId : run.enemies) {
                Entity enemy = run.arena.getEntity(enemyId);
                if (enemy != null && enemy.isAlive()) {
                    allDead = false;
                    break;
                }
            }
            if (allDead && !run.chestSpawned) spawnRewardChest(run);

            if (run.bossId != null && serverTick >= run.nextBossPower) {
                Entity entity = run.arena.getEntity(run.bossId);
                ServerPlayer owner = server.getPlayerList().getPlayer(run.playerId);
                if (entity instanceof WitherSkeleton boss && boss.isAlive()
                        && owner != null && owner.serverLevel() == run.arena && owner.isAlive()) {
                    Vec3 behind = owner.position().subtract(owner.getLookAngle().scale(3.2));
                    double targetX = Math.max(run.center.getX() - 12.0,
                            Math.min(run.center.getX() + 12.0, behind.x));
                    double targetZ = Math.max(run.center.getZ() - 12.0,
                            Math.min(run.center.getZ() + 12.0, behind.z));
                    BlockPos landing = run.arena.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                            BlockPos.containing(targetX, run.center.getY(), targetZ));
                    boss.teleportTo(landing.getX() + 0.5, landing.getY(), landing.getZ() + 0.5);
                    owner.addEffect(new MobEffectInstance(MobEffects.WITHER, 50, 0), boss);
                    run.arena.sendParticles(ParticleTypes.CRIMSON_SPORE, boss.getX(), boss.getY() + 1.0,
                            boss.getZ(), 28, 0.8, 1.0, 0.8, 0.035);
                    run.arena.playSound(null, boss.blockPosition(), SoundEvents.ENDERMAN_TELEPORT,
                            SoundSource.HOSTILE, 0.9f, 0.55f);
                }
                run.nextBossPower = serverTick + 120L;
            }
        }
    }

    private static void spawnRewardChest(ArenaRun run) {
        run.chestSpawned = true;
        BlockPos pos = run.center.offset(0, 0, -10);
        run.chestPos = pos;
        run.arena.setBlock(pos, Blocks.TRAPPED_CHEST.defaultBlockState(), 3);
        if (run.arena.getBlockEntity(pos) instanceof ChestBlockEntity chest) {
            chest.setComponents(DataComponentMap.builder()
                    .set(DataComponents.CUSTOM_NAME, Component.translatable("container.riftlord.crimson_cache"))
                    .build());
            RandomSource random = run.arena.getRandom();
            if (random.nextFloat() < 0.55f) chest.setItem(13, new ItemStack(RiftLord.CRIMSON_SHARD.get()));
            if (random.nextFloat() < 0.60f) chest.setItem(11, new ItemStack(RiftLord.RUBY.get(), 1 + random.nextInt(3)));
            if (random.nextFloat() < 0.22f) chest.setItem(15, new ItemStack(RiftLord.CRIMSON_SHARD.get()));
            chest.setChanged();
        }
        run.arena.playSound(null, pos, SoundEvents.ENDER_CHEST_OPEN, SoundSource.BLOCKS, 1.0f, 0.65f);
        run.arena.sendParticles(ParticleTypes.CRIMSON_SPORE, pos.getX() + 0.5, pos.getY() + 1.0,
                pos.getZ() + 0.5, 65, 1.1, 0.9, 1.1, 0.035);
        ServerPlayer player = run.arena.getServer().getPlayerList().getPlayer(run.playerId);
        if (player != null && player.serverLevel() == run.arena) {
            player.displayClientMessage(Component.translatable("message.riftlord.cache_unlocked"), true);
        }
    }

    private static void returnFromArena(ServerPlayer player) {
        ArenaRun run = RUNS.remove(player.getUUID());
        ServerLevel overworld = player.serverLevel().getServer().overworld();
        BlockPos destination;
        float yaw = player.getYRot();
        float pitch = player.getXRot();
        if (run != null) {
            destination = run.returnPos;
            yaw = run.returnYaw;
            pitch = run.returnPitch;
            for (UUID enemyId : run.enemies) {
                Entity enemy = run.arena.getEntity(enemyId);
                if (enemy != null) enemy.discard();
            }
            if (run.exitPortalBase != null) {
                for (int dx = -1; dx <= 1; dx++) for (int dy = 0; dy <= 2; dy++) {
                    BlockPos pos = run.exitPortalBase.offset(dx, dy, 0);
                    if (run.arena.getBlockState(pos).is(RiftLord.RIFT_PORTAL.get()))
                        run.arena.setBlock(pos, Blocks.AIR.defaultBlockState(), 3);
                }
            }
        } else {
            destination = overworld.getSharedSpawnPos();
        }
        player.teleportTo(overworld, destination.getX() + 0.5, destination.getY(), destination.getZ() + 0.5,
                Set.of(), yaw, pitch);
        player.displayClientMessage(Component.translatable("message.riftlord.arena_returned"), true);
        overworld.playSound(null, destination, SoundEvents.PORTAL_TRAVEL, SoundSource.PLAYERS, 0.8f, 0.85f);
    }

    private static void recoverFromArena(Player player) {
        if (player instanceof ServerPlayer serverPlayer && serverPlayer.serverLevel().dimension().equals(ARENA_KEY)) {
            // Session state is intentionally not persisted: never leave a rejoining
            // player stranded in the pocket dimension after a restart.
            returnFromArena(serverPlayer);
        }
    }

    private static void cleanupOnLogout(Player player) {
        PORTAL_COOLDOWN.remove(player.getUUID());
        ArenaRun run = RUNS.remove(player.getUUID());
        if (run == null) return;
        for (UUID enemyId : run.enemies) {
            Entity enemy = run.arena.getEntity(enemyId);
            if (enemy != null) enemy.discard();
        }
        if (run.exitPortalBase != null) {
            for (int dx = -1; dx <= 1; dx++) for (int dy = 0; dy <= 2; dy++) {
                BlockPos pos = run.exitPortalBase.offset(dx, dy, 0);
                if (run.arena.getBlockState(pos).is(RiftLord.RIFT_PORTAL.get())) {
                    run.arena.setBlock(pos, Blocks.AIR.defaultBlockState(), 3);
                }
            }
        }
    }

    private static void addBossHeart(LivingDropsEvent event) {
        LivingEntity entity = event.getEntity();
        if (!entity.getTags().contains(BOSS_TAG)) return;
        ItemEntity heart = new ItemEntity(entity.level(), entity.getX(), entity.getY() + 0.4,
                entity.getZ(), new ItemStack(RiftLord.BLOOD_HEART.get()));
        heart.setDefaultPickUpDelay();
        event.getDrops().add(heart);
    }

    private static void maybeDropRuby(BlockEvent.BreakEvent event) {
        if (event.isCanceled() || event.getPlayer().getAbilities().instabuild) return;
        if (!(event.getLevel() instanceof ServerLevel level) || !level.dimension().equals(Level.OVERWORLD)) return;
        if (event.getPos().getY() > 16) return;
        Block block = event.getState().getBlock();
        boolean deepOre = block == Blocks.DEEPSLATE_DIAMOND_ORE
                || block == Blocks.DEEPSLATE_REDSTONE_ORE
                || block == Blocks.DEEPSLATE_EMERALD_ORE
                || block == Blocks.DEEPSLATE_GOLD_ORE
                || block == Blocks.DEEPSLATE_IRON_ORE
                || block == Blocks.DEEPSLATE_COPPER_ORE;
        if (!deepOre || level.getRandom().nextInt(800) != 0) return;
        BlockPos pos = event.getPos();
        ItemEntity ruby = new ItemEntity(level, pos.getX() + 0.5, pos.getY() + 0.5,
                pos.getZ() + 0.5, new ItemStack(RiftLord.RUBY.get()));
        level.addFreshEntity(ruby);
    }
}
