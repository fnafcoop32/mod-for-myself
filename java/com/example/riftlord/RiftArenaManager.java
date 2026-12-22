package com.example.riftlord;

import net.minecraft.core.BlockPos;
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
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Block;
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
    private static final String BOSS_TAG = "riftlord_rift_executioner";
    private static final int RIFT_LIFETIME = 24_000; // 20 минут
    private static final int MAX_OPEN_RIFTS = 3;
    private static final int ARENA_RADIUS = 32;
    private static final float NATURAL_RIFT_CHANCE = 0.28F;
    private static final float DANGEROUS_RIFT_CHANCE = 0.13F;
    private static final int ARENA_CELL_SIZE = 224;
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
        final Direction facing;
        final boolean dangerous;

        PortalRecord(ServerLevel level, BlockPos base, Direction facing, long expiresAt, boolean dangerous) {
            this.level = level;
            this.base = base.immutable();
            this.facing = facing;
            this.expiresAt = expiresAt;
            this.dangerous = dangerous;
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
        final boolean dangerous;
        boolean chestSpawned;
        BlockPos chestPos;
        BlockPos exitPortalBase;
        Direction exitFacing = Direction.NORTH;

        ArenaRun(ServerPlayer player, ServerLevel arena, BlockPos center,
                 BlockPos returnPos, float returnYaw, float returnPitch, boolean dangerous) {
            this.playerId = player.getUUID();
            this.arena = arena;
            this.center = center;
            this.returnPos = returnPos;
            this.returnYaw = returnYaw;
            this.returnPitch = returnPitch;
            this.dangerous = dangerous;
        }
    }

    private RiftArenaManager() {}

    static void init() {
        NeoForge.EVENT_BUS.addListener((LivingDropsEvent event) -> addBossHeart(event));
        NeoForge.EVENT_BUS.addListener((BlockEvent.BreakEvent event) -> maybeDropRuby(event));
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.level.ExplosionEvent.Detonate event) -> {
            if (event.getLevel() instanceof ServerLevel level && level.dimension().equals(ARENA_KEY)) {
                event.getAffectedBlocks().clear();
            }
        });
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
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent event) -> {
            if (!(event.getEntity() instanceof Mob mob)) return;
            if (!mob.getTags().contains("riftlord_rift_guardian")) return;
            var about = event.getNewAboutToBeSetTarget();
            if (about != null && !(about instanceof Player)) {
                event.setNewAboutToBeSetTarget(null);
            }
        });
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent event) -> {
            if (!(event.getEntity() instanceof Mob victim)) return;
            if (!victim.getTags().contains("riftlord_rift_guardian")) return;
            var src = event.getSource().getEntity();
            if (src instanceof Mob attacker && attacker.getTags().contains("riftlord_rift_guardian")) {
                event.setCanceled(true);
            }
        });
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
        // Natural appearance is intentionally uncommon; rifts whisper every few seconds nearby.
        if (serverTick > 0 && serverTick % 2_400L == 0L) trySpawnNaturalRift(server);
        if (serverTick > 0 && serverTick % 160L == 0L) playRiftAmbience(server.overworld());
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
        if (active.size() >= MAX_OPEN_RIFTS || overworld.getRandom().nextFloat() >= NATURAL_RIFT_CHANCE) return;
        boolean dangerous = overworld.getRandom().nextFloat() < DANGEROUS_RIFT_CHANCE;

        List<ServerPlayer> candidates = server.getPlayerList().getPlayers().stream()
                .filter(p -> p.isAlive() && !p.isSpectator() && p.serverLevel() == overworld)
                .toList();
        if (candidates.isEmpty()) return;
        ServerPlayer target = candidates.get(overworld.getRandom().nextInt(candidates.size()));

        Direction[] facings = {Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST};
        for (int attempt = 0; attempt < 36; attempt++) {
            double angle = overworld.getRandom().nextDouble() * Math.PI * 2.0;
            int distance = 36 + overworld.getRandom().nextInt(57);
            int x = (int) Math.floor(target.getX() + Math.cos(angle) * distance);
            int z = (int) Math.floor(target.getZ() + Math.sin(angle) * distance);
            int y = overworld.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
            if (y <= overworld.getMinBuildHeight() + 2 || y + 4 >= overworld.getMaxBuildHeight()) continue;

            BlockPos base = new BlockPos(x, y, z);
            Direction facing = facings[overworld.getRandom().nextInt(facings.length)];
            Direction right = facing.getClockWise();
            boolean clear = true;
            for (int dx = -1; dx <= 1 && clear; dx++) {
                for (int dy = 0; dy <= 2 && clear; dy++) {
                    BlockPos portalPos = base.relative(right, dx).above(dy);
                    if (!overworld.getBlockState(portalPos).canBeReplaced()
                            || !overworld.getFluidState(portalPos).isEmpty()) {
                        clear = false;
                    }
                    if (dy == 0) {
                        BlockPos ground = portalPos.below();
                        if (!overworld.getFluidState(ground).isEmpty()
                                || !overworld.getBlockState(ground).isFaceSturdy(overworld, ground, Direction.UP)) {
                            clear = false;
                        }
                    }
                }
            }
            if (!clear) continue;
            createPortal(overworld, base, facing, dangerous);
            for (ServerPlayer p : candidates) {
                if (p.distanceToSqr(Vec3.atCenterOf(base)) < 160.0 * 160.0) {
                    p.displayClientMessage(Component.translatable(dangerous
                            ? "message.riftlord.dangerous_rift_appeared"
                            : "message.riftlord.rift_appeared"), true);
                }
            }
            overworld.playSound(null, base, SoundEvents.PORTAL_AMBIENT, SoundSource.AMBIENT,
                    dangerous ? 0.13F : 0.10F, dangerous ? 0.48F : 0.62F);
            return;
        }
    }

    private static PortalRecord createPortal(ServerLevel level, BlockPos base, Direction facing, boolean dangerous) {
        PortalRecord record = new PortalRecord(level, base, facing, level.getGameTime() + RIFT_LIFETIME, dangerous);
        placePortalCells(level, base, facing, dangerous);
        Direction right = facing.getClockWise();
        for (int dx = -1; dx <= 1; dx++) {
            for (int dy = 0; dy <= 2; dy++) {
                BlockPos pos = base.relative(right, dx).above(dy);
                record.blockKeys.add(pos.asLong());
                PORTAL_BLOCKS.put(pos.asLong(), record);
            }
        }
        return record;
    }

    private static void placePortalCells(ServerLevel level, BlockPos base, Direction facing, boolean dangerous) {
        Direction right = facing.getClockWise();
        for (int dx = -1; dx <= 1; dx++) {
            for (int dy = 0; dy <= 2; dy++) {
                BlockPos pos = base.relative(right, dx).above(dy);
                boolean core = dx == 0 && dy == 1;
                level.setBlock(pos, RiftLord.RIFT_PORTAL.get().defaultBlockState()
                        .setValue(RiftPortalBlock.FACING, facing)
                        .setValue(RiftPortalBlock.CORE, core)
                        .setValue(RiftPortalBlock.DANGEROUS, dangerous), 3);
            }
        }
    }

    private static void clearPortalCells(ServerLevel level, BlockPos base, Direction facing) {
        Direction right = facing.getClockWise();
        for (int dx = -1; dx <= 1; dx++) {
            for (int dy = 0; dy <= 2; dy++) {
                BlockPos pos = base.relative(right, dx).above(dy);
                if (level.getBlockState(pos).is(RiftLord.RIFT_PORTAL.get())) {
                    level.setBlock(pos, Blocks.AIR.defaultBlockState(), 3);
                }
            }
        }
    }

    private static void expireRifts(ServerLevel overworld) {
        Set<PortalRecord> records = new HashSet<>(PORTAL_BLOCKS.values());
        for (PortalRecord record : records) {
            if (record.level == overworld && overworld.getGameTime() >= record.expiresAt) clearPortal(record);
        }
    }

    private static PortalRecord recoverPortalRecord(ServerLevel level, BlockPos touchedPos) {
        BlockPos bestBase = touchedPos;
        Direction bestFacing = Direction.NORTH;
        int bestCount = 0;
        boolean bestDangerous = false;
        for (Direction facing : new Direction[]{Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST}) {
            Direction right = facing.getClockWise();
            for (int baseDx = -1; baseDx <= 1; baseDx++) {
                for (int baseDy = 0; baseDy <= 2; baseDy++) {
                    BlockPos candidate = touchedPos.relative(right, -baseDx).below(baseDy);
                    int count = 0;
                    for (int dx = -1; dx <= 1; dx++) {
                        for (int dy = 0; dy <= 2; dy++) {
                            BlockState state = level.getBlockState(candidate.relative(right, dx).above(dy));
                            if (state.is(RiftLord.RIFT_PORTAL.get())
                                    && state.getValue(RiftPortalBlock.FACING) == facing) count++;
                        }
                    }
                    if (count > bestCount) {
                        bestCount = count;
                        bestBase = candidate;
                        bestFacing = facing;
                        BlockState coreState = level.getBlockState(candidate.above(1));
                        bestDangerous = coreState.is(RiftLord.RIFT_PORTAL.get())
                                && coreState.getValue(RiftPortalBlock.DANGEROUS);
                    }
                }
            }
        }
        if (bestCount == 0) return null;
        PortalRecord record = new PortalRecord(level, bestBase, bestFacing,
                level.getGameTime() + RIFT_LIFETIME, bestDangerous);
        Direction right = bestFacing.getClockWise();
        for (int dx = -1; dx <= 1; dx++) {
            for (int dy = 0; dy <= 2; dy++) {
                BlockPos pos = bestBase.relative(right, dx).above(dy);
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
        BlockPos exitBase = buildArena(arena, center, source.dangerous);
        BlockPos returnPos = source.level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                source.base.offset(0, 0, 3));
        ArenaRun run = new ArenaRun(player, arena, center,
                returnPos, player.getYRot(), player.getXRot(), source.dangerous);
        run.exitPortalBase = exitBase;
        run.exitFacing = Direction.NORTH;
        RUNS.put(player.getUUID(), run);
        player.teleportTo(arena, center.getX() + 0.5, center.getY() + 1.0, center.getZ() + 0.5,
                Set.of(), player.getYRot(), player.getXRot());
        player.displayClientMessage(Component.translatable("message.riftlord.arena_entered"), true);
        arena.playSound(null, center, SoundEvents.WITHER_SPAWN, SoundSource.AMBIENT,
                source.dangerous ? 0.24F : 0.16F, source.dangerous ? 0.72F : 1.0F);
        spawnArenaEnemies(player, run);
    }

    private static BlockPos arenaCenter(UUID playerId) {
        // 128 private cells; each cell is 224 blocks wide to leave room for the arena and outer islands.
        int slot = ARENA_SLOTS.computeIfAbsent(playerId, id -> {
            int candidate = Math.floorMod(id.hashCode(), 16_384);
            while (ARENA_SLOT_OWNERS.containsKey(candidate)
                    && !ARENA_SLOT_OWNERS.get(candidate).equals(id)) {
                candidate = (candidate + 1) & 16_383;
            }
            ARENA_SLOT_OWNERS.put(candidate, id);
            return candidate;
        });
        int x = (slot % 128) * ARENA_CELL_SIZE + ARENA_CELL_SIZE / 2;
        int z = (slot / 128) * ARENA_CELL_SIZE + ARENA_CELL_SIZE / 2;
        return new BlockPos(x, 80, z);
    }

    private static BlockPos buildArena(ServerLevel level, BlockPos center, boolean dangerous) {
        int radius = dangerous ? 43 : ARENA_RADIUS;
        int clearRadius = 94;
        net.minecraft.world.phys.AABB cell = new net.minecraft.world.phys.AABB(
                center.getX() - clearRadius, center.getY() - 3, center.getZ() - clearRadius,
                center.getX() + clearRadius, center.getY() + 58, center.getZ() + clearRadius);
        for (Mob mob : level.getEntitiesOfClass(Mob.class, cell, mob -> true)) mob.discard();
        for (ItemEntity item : level.getEntitiesOfClass(ItemEntity.class, cell, item -> true)) item.discard();

        // The combat platform grows from 37x37 to a broad 65x65 circular arena.
        for (int dx = -radius - 1; dx <= radius + 1; dx++) {
            for (int dz = -radius - 1; dz <= radius + 1; dz++) {
                for (int y = center.getY(); y <= center.getY() + 23; y++) {
                    level.setBlock(center.offset(dx, y - center.getY(), dz), Blocks.AIR.defaultBlockState(), 3);
                }
                int r2 = dx * dx + dz * dz;
                if (r2 > (radius + 1) * (radius + 1)) continue;
                int ringRadius = (int) Math.round(Math.sqrt(r2));
                BlockState floor;
                if (ringRadius >= radius - 1) {
                    floor = ((dx + dz) & 1) == 0
                            ? RiftLord.RIFT_BRICK.get().defaultBlockState()
                            : Blocks.CRYING_OBSIDIAN.defaultBlockState();
                } else if (ringRadius == radius - 5 || ringRadius == radius - 12 || ringRadius == radius - 19 || ringRadius == 7) {
                    floor = RiftLord.RIFT_RUNE.get().defaultBlockState();
                } else if (ringRadius <= 4) {
                    floor = ((dx + dz) & 1) == 0
                            ? Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState()
                            : RiftLord.RIFT_BRICK.get().defaultBlockState();
                } else {
                    floor = ((dx + dz) & 1) == 0
                            ? Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState()
                            : Blocks.POLISHED_BASALT.defaultBlockState();
                }
                level.setBlock(center.offset(dx, -1, dz), floor, 3);
                level.setBlock(center.offset(dx, -2, dz), Blocks.BLACKSTONE.defaultBlockState(), 3);
            }
        }

        // Concentric rune spokes make the entire floor read as one designed ritual arena.
        for (int i = 0; i < 24; i++) {
            double angle = i * Math.PI / 12.0;
            for (int r = 9; r <= radius - 7; r++) {
                int x = (int) Math.round(Math.cos(angle) * r);
                int z = (int) Math.round(Math.sin(angle) * r);
                if (Math.floorMod(r, 4) == 0) {
                    level.setBlock(center.offset(x, -1, z), RiftLord.RIFT_RUNE.get().defaultBlockState(), 3);
                }
            }
        }

        // A slightly raised central dais with a dark rim and a glowing red core motif.
        for (int dx = -5; dx <= 5; dx++) {
            for (int dz = -5; dz <= 5; dz++) {
                if (dx * dx + dz * dz > 25) continue;
                level.setBlock(center.offset(dx, 0, dz), Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState(), 3);
                if (Math.abs(dx) == 5 || Math.abs(dz) == 5)
                    level.setBlock(center.offset(dx, 1, dz), RiftLord.RIFT_BRICK.get().defaultBlockState(), 3);
            }
        }
        for (int dx = -2; dx <= 2; dx++) {
            for (int dz = -2; dz <= 2; dz++) {
                if (Math.abs(dx) == 2 || Math.abs(dz) == 2)
                    level.setBlock(center.offset(dx, 0, dz), RiftLord.RIFT_RUNE.get().defaultBlockState(), 3);
            }
        }
        for (int h = 0; h <= 4; h++) {
            level.setBlock(center.above(h), (h % 2 == 0)
                    ? RiftLord.RIFT_BRICK.get().defaultBlockState()
                    : RiftLord.RIFT_RUNE.get().defaultBlockState(), 3);
        }
        level.setBlock(center.above(5), RiftLord.RIFT_CRYSTAL.get().defaultBlockState(), 3);
        level.setBlock(center.above(6), RiftLord.RIFT_CRYSTAL.get().defaultBlockState(), 3);

        // Сплошная толстая кольцевая стена без дыр (2 блока толщины, 8 высоты).
        int wallSamples = Math.max(360, radius * 12);
        for (int i = 0; i < wallSamples; i++) {
            double angle = (Math.PI * 2.0 * i) / wallSamples;
            for (int thick = 0; thick <= 1; thick++) {
                int rr = radius - thick;
                int x = (int) Math.round(Math.cos(angle) * rr);
                int z = (int) Math.round(Math.sin(angle) * rr);
                for (int h = 0; h <= 7; h++) {
                    BlockState wall = (h == 0 || h == 7 || thick == 1)
                            ? RiftLord.RIFT_BRICK.get().defaultBlockState()
                            : Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState();
                    if (h == 3 || h == 5) wall = RiftLord.RIFT_RUNE.get().defaultBlockState();
                    level.setBlock(center.offset(x, h, z), wall, 3);
                }
            }
        }
        for (int i = 0; i < 8; i++) {
            double angle = i * Math.PI / 4.0 + Math.PI / 8.0;
            int towerRing = radius - 8;
            int x = (int) Math.round(Math.cos(angle) * towerRing);
            int z = (int) Math.round(Math.sin(angle) * towerRing);
            buildArenaTower(level, center.offset(x, 0, z), i);
        }

        // Broken arches and rune pylons break up the outer ring without sealing the arena.
        buildArenaArch(level, center, 0, radius - 3);
        buildArenaArch(level, center, 1, radius - 3);
        buildArenaArch(level, center, 2, radius - 3);
        buildArenaArch(level, center, 3, radius - 3);

        // Floating ruins hang outside the arena in the void: each has a pointed underside,
        // a broken shrine, red crystal lamps and long chains descending into darkness.
        for (int i = 0; i < (dangerous ? 4 : 2); i++) buildFloatingArenaIsland(level, center, i, radius);

        decorateArena(level, center, radius);

        BlockPos exitBase = center.offset(0, 0, radius - 3);
        clearPortalCells(level, exitBase, Direction.NORTH);
        placePortalCells(level, exitBase, Direction.NORTH, dangerous);
        return exitBase;
    }

    /** Жаровни, обломки колонн, свечи на помосте и друзы кристаллов. */
    private static void decorateArena(ServerLevel level, BlockPos center, int radius) {
        for (int i = 0; i < 16; i++) { // жаровни на цепях вдоль стены
            double a = i * Math.PI / 8 + Math.PI / 16;
            BlockPos p = center.offset((int) Math.round(Math.cos(a) * (radius - 3)), 0, (int) Math.round(Math.sin(a) * (radius - 3)));
            for (int h = 0; h < 3; h++) level.setBlock(p.above(h), Blocks.POLISHED_BLACKSTONE_WALL.defaultBlockState(), 3);
            level.setBlock(p.above(3), Blocks.SOUL_CAMPFIRE.defaultBlockState(), 3);
        }
        for (int i = 0; i < 12; i++) { // сломанные колонны разной высоты
            double a = i * Math.PI / 6;
            BlockPos p = center.offset((int) Math.round(Math.cos(a) * radius * 0.55), 0, (int) Math.round(Math.sin(a) * radius * 0.55));
            int height = 1 + (i * 5) % 4;
            for (int h = 0; h < height; h++)
                level.setBlock(p.above(h), Blocks.POLISHED_BASALT.defaultBlockState(), 3);
            level.setBlock(p.above(height), Blocks.POLISHED_BLACKSTONE_SLAB.defaultBlockState(), 3);
            level.setBlock(p.east(), Blocks.BLACKSTONE_STAIRS.defaultBlockState(), 3);
            level.setBlock(p.south(), RiftLord.RIFT_CRYSTAL.get().defaultBlockState(), 3);
        }
        for (int i = 0; i < 8; i++) {
            double a = i * Math.PI / 4;
            BlockPos p = center.offset((int) Math.round(Math.cos(a) * 4), 1, (int) Math.round(Math.sin(a) * 4));
            level.setBlock(p, Blocks.RED_CANDLE.defaultBlockState()
                    .setValue(net.minecraft.world.level.block.CandleBlock.CANDLES, 3)
                    .setValue(net.minecraft.world.level.block.CandleBlock.LIT, true), 3);
        }
    }

    private static void buildArenaTower(ServerLevel level, BlockPos base, int variant) {
        for (int dx = -2; dx <= 2; dx++) {
            for (int dz = -2; dz <= 2; dz++) {
                if (Math.abs(dx) == 2 || Math.abs(dz) == 2)
                    level.setBlock(base.offset(dx, 0, dz), RiftLord.RIFT_BRICK.get().defaultBlockState(), 3);
            }
        }
        int height = 11 + (variant % 3) * 3;
        for (int h = 1; h <= height; h++) {
            BlockState pillar = h % 4 == 0
                    ? RiftLord.RIFT_RUNE.get().defaultBlockState()
                    : (h % 2 == 0 ? Blocks.POLISHED_BASALT.defaultBlockState()
                    : Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState());
            level.setBlock(base.above(h).offset(-1, 0, -1), pillar, 3);
            level.setBlock(base.above(h).offset(1, 0, -1), pillar, 3);
            level.setBlock(base.above(h).offset(-1, 0, 1), pillar, 3);
            level.setBlock(base.above(h).offset(1, 0, 1), pillar, 3);
        }
        for (int dx = -2; dx <= 2; dx++) {
            for (int dz = -2; dz <= 2; dz++) {
                if (Math.abs(dx) == 2 || Math.abs(dz) == 2)
                    level.setBlock(base.above(height + 1).offset(dx, 0, dz), RiftLord.RIFT_BRICK.get().defaultBlockState(), 3);
            }
        }
        level.setBlock(base.above(height + 2), RiftLord.RIFT_CRYSTAL.get().defaultBlockState(), 3);
        level.setBlock(base.above(height + 3), RiftLord.RIFT_CRYSTAL.get().defaultBlockState(), 3);
        // Four scarlet slits at different heights act like runic windows.
        for (int h = 3; h < height; h += 4) {
            level.setBlock(base.above(h), RiftLord.RIFT_RUNE.get().defaultBlockState(), 3);
        }
    }

    private static void buildArenaArch(ServerLevel level, BlockPos center, int side, int distance) {
        Direction dir = Direction.from2DDataValue(side);
        Direction right = dir.getClockWise();
        BlockPos base = center.relative(dir, distance);
        for (int dx : new int[]{-5, 5}) {
            for (int h = 0; h <= 8; h++) {
                BlockPos pos = base.relative(right, dx).above(h);
                BlockState state = (h == 4 || h == 7)
                        ? RiftLord.RIFT_RUNE.get().defaultBlockState()
                        : RiftLord.RIFT_BRICK.get().defaultBlockState();
                level.setBlock(pos, state, 3);
            }
        }
        for (int dx = -5; dx <= 5; dx++) {
            int h = 8 - (Math.abs(dx) / 2);
            level.setBlock(base.relative(right, dx).above(h),
                    dx % 2 == 0 ? RiftLord.RIFT_BRICK.get().defaultBlockState()
                            : Blocks.CRYING_OBSIDIAN.defaultBlockState(), 3);
        }
        level.setBlock(base.above(2), RiftLord.RIFT_CRYSTAL.get().defaultBlockState(), 3);
        level.setBlock(base.above(3), RiftLord.RIFT_CRYSTAL.get().defaultBlockState(), 3);
    }

    private static void buildFloatingArenaIsland(ServerLevel level, BlockPos center, int index, int arenaRadius) {
        int islandCount = arenaRadius > ARENA_RADIUS ? 12 : 8;
        double angle = index * (Math.PI * 2.0 / islandCount) + Math.PI / 8.0;
        int radius = arenaRadius + 21 + (index % 3) * 7;
        int cx = center.getX() + (int) Math.round(Math.cos(angle) * radius);
        int cz = center.getZ() + (int) Math.round(Math.sin(angle) * radius);
        int topY = center.getY() + 22 + (index % 4) * 5;
        int islandRadius = 5 + (index % 3);

        for (int layer = 0; layer < 7; layer++) {
            int r = Math.max(1, islandRadius - layer / 2);
            for (int dx = -r; dx <= r; dx++) {
                for (int dz = -r; dz <= r; dz++) {
                    double shape = dx * dx * 0.95 + dz * dz * 1.05;
                    if (shape > r * r + 1.5) continue;
                    int y = topY - layer;
                    BlockState state;
                    if (layer == 0) {
                        state = ((dx + dz + index) & 3) == 0
                                ? RiftLord.RIFT_BRICK.get().defaultBlockState()
                                : Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState();
                    } else if (layer < 3) {
                        state = ((dx * 3 + dz + layer) & 3) == 0
                                ? Blocks.POLISHED_BASALT.defaultBlockState()
                                : Blocks.BLACKSTONE.defaultBlockState();
                    } else {
                        state = Blocks.OBSIDIAN.defaultBlockState();
                    }
                    level.setBlock(new BlockPos(cx + dx, y, cz + dz), state, 3);
                }
            }
        }

        // Raised ruined shrine: four broken columns, rune lintels and a red heart of crystal.
        for (int dx : new int[]{-2, 2}) {
            for (int dz : new int[]{-2, 2}) {
                int columnHeight = 4 + Math.floorMod(index + dx - dz, 4);
                for (int h = 1; h <= columnHeight; h++) {
                    BlockState state = h == 3
                            ? RiftLord.RIFT_RUNE.get().defaultBlockState()
                            : RiftLord.RIFT_BRICK.get().defaultBlockState();
                    level.setBlock(new BlockPos(cx + dx, topY + h, cz + dz), state, 3);
                }
                level.setBlock(new BlockPos(cx + dx, topY + columnHeight + 1, cz + dz),
                        Blocks.CRYING_OBSIDIAN.defaultBlockState(), 3);
            }
        }
        for (int dx = -2; dx <= 2; dx++) {
            level.setBlock(new BlockPos(cx + dx, topY + 5, cz), RiftLord.RIFT_BRICK.get().defaultBlockState(), 3);
        }
        level.setBlock(new BlockPos(cx, topY + 1, cz), RiftLord.RIFT_CRYSTAL.get().defaultBlockState(), 3);
        level.setBlock(new BlockPos(cx, topY + 2, cz), RiftLord.RIFT_CRYSTAL.get().defaultBlockState(), 3);
        level.setBlock(new BlockPos(cx + 1, topY + 1, cz), RiftLord.RIFT_RUNE.get().defaultBlockState(), 3);
        level.setBlock(new BlockPos(cx - 1, topY + 1, cz), RiftLord.RIFT_RUNE.get().defaultBlockState(), 3);

        // Hanging jagged chains and a tapered obsidian spike under every island.
        int chainLength = 9 + (index % 4) * 3;
        for (int h = 1; h <= chainLength; h++) {
            if (h % 2 == 0) {
                level.setBlock(new BlockPos(cx + 2, topY - 7 - h, cz), Blocks.CHAIN.defaultBlockState(), 3);
                level.setBlock(new BlockPos(cx - 2, topY - 7 - h, cz), Blocks.CHAIN.defaultBlockState(), 3);
            }
        }
        for (int h = 1; h <= 5; h++) {
            level.setBlock(new BlockPos(cx, topY - 7 - h, cz),
                    h == 5 ? RiftLord.RIFT_CRYSTAL.get().defaultBlockState() : Blocks.OBSIDIAN.defaultBlockState(), 3);
        }
    }

    private static void spawnArenaEnemies(ServerPlayer player, ArenaRun run) {
        List<EntityType<? extends Mob>> enemyTypes = List.of(
                EntityType.VINDICATOR, EntityType.PILLAGER, EntityType.WITHER_SKELETON);
        RandomSource random = run.arena.getRandom();
        int guardianCount = run.dangerous ? 8 + random.nextInt(3) : 4 + random.nextInt(3);
        int innerRing = run.dangerous ? 20 : 13;
        int outerRing = run.dangerous ? 27 : 20;
        for (int i = 0; i < guardianCount; i++) {
            EntityType<? extends Mob> type = enemyTypes.get(random.nextInt(enemyTypes.size()));
            Mob mob = type.create(run.arena);
            if (mob == null) continue;
            double angle = (Math.PI * 2.0 * i / guardianCount) + random.nextDouble() * 0.24;
            double radius = innerRing + random.nextInt(outerRing - innerRing + 1);
            mob.moveTo(run.center.getX() + Math.cos(angle) * radius,
                    run.center.getY(), run.center.getZ() + Math.sin(angle) * radius,
                    random.nextFloat() * 360.0F, 0.0F);
            mob.setPersistenceRequired();
            mob.setTarget(player);
            mob.addTag("riftlord_rift_guardian");
            if (run.arena.addFreshEntity(mob)) run.enemies.add(mob.getUUID());
        }

        int mageCount = run.dangerous ? 2 + random.nextInt(2) : 2 + random.nextInt(3);
        for (int i = 0; i < mageCount; i++) {
            RiftMobs.RiftMage mage = RiftLord.RIFT_MAGE.get().create(run.arena);
            if (mage == null) continue;
            double angle = (Math.PI * 2.0 * i / Math.max(1, mageCount)) + 0.4;
            double radius = run.dangerous ? 16.0 + random.nextDouble() * 4.0 : 12.0 + random.nextDouble() * 4.0;
            mage.moveTo(run.center.getX() + Math.cos(angle) * radius, run.center.getY(),
                    run.center.getZ() + Math.sin(angle) * radius, random.nextFloat() * 360.0F, 0.0F);
            mage.setPersistenceRequired();
            mage.setTarget(player);
            mage.setCustomName(Component.translatable("entity.riftlord.rift_mage"));
            mage.setCustomNameVisible(true);
            mage.addTag("riftlord_rift_guardian");
            if (run.arena.addFreshEntity(mage)) run.enemies.add(mage.getUUID());
        }

        int sentinelCount = run.dangerous ? 2 : 1;
        for (int i = 0; i < sentinelCount; i++) {
            RiftMobs.RiftSentinel sentinel = RiftLord.RIFT_SENTINEL.get().create(run.arena);
            if (sentinel == null) continue;
            double angle = Math.PI * 0.5 * i + 1.1;
            double radius = run.dangerous ? 15.0 : 11.0;
            sentinel.moveTo(run.center.getX() + Math.cos(angle) * radius, run.center.getY(),
                    run.center.getZ() + Math.sin(angle) * radius, random.nextFloat() * 360.0F, 0.0F);
            sentinel.setPersistenceRequired();
            sentinel.setTarget(player);
            sentinel.setCustomName(Component.translatable("entity.riftlord.rift_sentinel"));
            sentinel.setCustomNameVisible(true);
            sentinel.addTag("riftlord_rift_guardian");
            if (run.arena.addFreshEntity(sentinel)) run.enemies.add(sentinel.getUUID());
        }

        int bladeCount = run.dangerous ? 3 + random.nextInt(2) : 2 + random.nextInt(2);
        for (int i = 0; i < bladeCount; i++) {
            RiftMobs.FallenBlade blade = RiftLord.FALLEN_BLADE.get().create(run.arena);
            if (blade == null) continue;
            double angle = (Math.PI * 2.0 * i / Math.max(1, bladeCount)) + 0.2;
            double radius = run.dangerous ? 18.0 + random.nextDouble() * 5.0 : 14.0 + random.nextDouble() * 4.0;
            blade.moveTo(run.center.getX() + Math.cos(angle) * radius, run.center.getY(),
                    run.center.getZ() + Math.sin(angle) * radius, random.nextFloat() * 360.0F, 0.0F);
            blade.setPersistenceRequired();
            blade.setTarget(player);
            blade.setCustomName(Component.translatable("entity.riftlord.fallen_blade"));
            blade.setCustomNameVisible(true);
            blade.addTag("riftlord_rift_guardian");
            if (run.arena.addFreshEntity(blade)) run.enemies.add(blade.getUUID());
        }

        if (run.dangerous) {
            RiftMobs.RiftExecutioner executioner = RiftLord.RIFT_EXECUTIONER.get().create(run.arena);
            if (executioner != null) {
                executioner.moveTo(run.center.getX() + 0.5, run.center.getY(), run.center.getZ() - 15.5,
                        random.nextFloat() * 360.0F, 0.0F);
                executioner.setPersistenceRequired();
                executioner.setTarget(player);
                executioner.setCustomName(Component.translatable("entity.riftlord.rift_executioner"));
                executioner.setCustomNameVisible(true);
                executioner.setGlowingTag(true);
                executioner.addTag(BOSS_TAG);
                executioner.addTag("riftlord_rift_guardian");
                if (run.arena.addFreshEntity(executioner)) {
                    run.bossId = executioner.getUUID();
                    run.enemies.add(executioner.getUUID());
                    player.displayClientMessage(Component.translatable("message.riftlord.executioner_rift"), true);
                    run.arena.playSound(null, executioner.blockPosition(), SoundEvents.RAVAGER_ROAR,
                            SoundSource.HOSTILE, 0.65F, 0.72F);
                }
            }
        }
    }

    private static void updateArenaRuns(MinecraftServer server) {
        for (ArenaRun run : RUNS.values()) {
            boolean allDead = true;
            for (UUID enemyId : run.enemies) {
                Entity enemy = run.arena.getEntity(enemyId);
                if (enemy != null && enemy.isAlive()) {
                    allDead = false;
                    break;
                }
            }
            if (allDead && !run.chestSpawned) spawnRewardChest(run);
        }
    }

    private static void spawnRewardChest(ArenaRun run) {
        run.chestSpawned = true;
        BlockPos pos = run.center.offset(0, 0, -20);
        run.chestPos = pos;
        run.arena.setBlock(pos.below(), RiftLord.RIFT_BRICK.get().defaultBlockState(), 3);
        run.arena.setBlock(pos.below().north(), RiftLord.RIFT_RUNE.get().defaultBlockState(), 3);
        run.arena.setBlock(pos.below().south(), RiftLord.RIFT_RUNE.get().defaultBlockState(), 3);
        run.arena.setBlock(pos, RiftLord.RIFT_CACHE.get().defaultBlockState(), 3);
        if (run.arena.getBlockEntity(pos) instanceof RiftCacheBlockEntity cache) {
            RandomSource random = run.arena.getRandom();
            Item[] junk = {
                    Items.ROTTEN_FLESH, Items.BONE, Items.STRING, Items.SPIDER_EYE,
                    Items.GUNPOWDER, Items.COAL, Items.ARROW, Items.IRON_NUGGET,
                    Items.FLINT, Items.LEATHER, Items.CHARCOAL, Items.GRAVEL,
                    Items.POISONOUS_POTATO, Items.BROWN_MUSHROOM, Items.RED_MUSHROOM
            };
            int junkCount = run.dangerous ? 11 + random.nextInt(3) : 7 + random.nextInt(3);
            for (int i = 0; i < junkCount; i++) {
                Item item = junk[random.nextInt(junk.length)];
                int count = 1 + random.nextInt(item == Items.ARROW || item == Items.ROTTEN_FLESH
                        ? 7 : 4);
                putRandomSlot(cache, random, new ItemStack(item, count));
            }
            if (random.nextFloat() < (run.dangerous ? 0.84F : 0.55F)) {
                putRandomSlot(cache, random, new ItemStack(RiftLord.CRIMSON_SHARD.get(),
                        run.dangerous ? 1 + random.nextInt(2) : 1));
            }
            if (random.nextFloat() < (run.dangerous ? 0.88F : 0.60F)) {
                putRandomSlot(cache, random, new ItemStack(RiftLord.RUBY.get(),
                        run.dangerous ? 2 + random.nextInt(3) : 1 + random.nextInt(3)));
            }
            if (!run.dangerous && random.nextFloat() < 0.22F) {
                putRandomSlot(cache, random, new ItemStack(RiftLord.CRIMSON_SHARD.get()));
            }
            // High-risk rifts have a small bonus chance to contain 1-2 Netherite Ingots.
            if (run.dangerous && random.nextFloat() < 0.04F) {
                putRandomSlot(cache, random, new ItemStack(Items.NETHERITE_INGOT, 1 + random.nextInt(2)));
            }
            cache.setChanged();
        }
        run.arena.playSound(null, pos, SoundEvents.ENDER_CHEST_OPEN, SoundSource.BLOCKS, 0.34F, 0.72F);
        run.arena.sendParticles(ParticleTypes.CRIMSON_SPORE, pos.getX() + 0.5, pos.getY() + 1.0,
                pos.getZ() + 0.5, run.dangerous ? 90 : 65, 1.1, 0.9, 1.1, 0.035);
        ServerPlayer player = run.arena.getServer().getPlayerList().getPlayer(run.playerId);
        if (player != null && player.serverLevel() == run.arena) {
            player.displayClientMessage(Component.translatable(run.dangerous
                    ? "message.riftlord.dangerous_cache_unlocked"
                    : "message.riftlord.cache_unlocked"), true);
        }
    }

    private static void putRandomSlot(RiftCacheBlockEntity cache, RandomSource random, ItemStack stack) {
        for (int attempt = 0; attempt < 36; attempt++) {
            int slot = random.nextInt(cache.getContainerSize());
            if (cache.getItem(slot).isEmpty()) {
                cache.setItem(slot, stack);
                return;
            }
        }
    }

    private static void playRiftAmbience(ServerLevel overworld) {
        Set<PortalRecord> records = new HashSet<>(PORTAL_BLOCKS.values());
        for (PortalRecord record : records) {
            if (record.level != overworld || !overworld.hasChunkAt(record.base)) continue;
            boolean listenerNearby = overworld.players().stream().anyMatch(player ->
                    player.distanceToSqr(Vec3.atCenterOf(record.base)) <= 32.0 * 32.0);
            if (!listenerNearby) continue;
            float volume = record.dangerous ? 0.16F : 0.11F;
            float pitch = record.dangerous ? 0.46F : 0.62F;
            overworld.playSound(null, record.base, SoundEvents.PORTAL_AMBIENT,
                    SoundSource.AMBIENT, volume, pitch + overworld.getRandom().nextFloat() * 0.08F);
            if (record.dangerous && overworld.getRandom().nextInt(3) == 0) {
                overworld.playSound(null, record.base, SoundEvents.SCULK_CLICKING,
                        SoundSource.AMBIENT, 0.08F, 0.52F);
            }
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
            if (run.exitPortalBase != null) clearPortalCells(run.arena, run.exitPortalBase, run.exitFacing);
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
        if (run.exitPortalBase != null) clearPortalCells(run.arena, run.exitPortalBase, run.exitFacing);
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
        if (event.getLevel() instanceof ServerLevel arenaLevel && arenaLevel.dimension().equals(ARENA_KEY)) {
            event.setCanceled(true);
            return;
        }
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
