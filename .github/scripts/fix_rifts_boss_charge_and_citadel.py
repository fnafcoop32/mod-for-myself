from pathlib import Path
import json

ROOT = Path("src/main")
JAVA = ROOT / "java/com/example/riftlord"


def replace_once(path: Path, old: str, new: str) -> None:
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected one anchor, found {count}: {old[:140]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


def replace_method(path: Path, signature: str, body: str) -> None:
    source = path.read_text(encoding="utf-8")
    start = source.find(signature)
    if start < 0:
        raise SystemExit(f"{path}: cannot find method {signature!r}")
    brace = source.find("{", start)
    if brace < 0:
        raise SystemExit(f"{path}: cannot find method body {signature!r}")
    depth = 0
    end = -1
    for i in range(brace, len(source)):
        if source[i] == "{":
            depth += 1
        elif source[i] == "}":
            depth -= 1
            if depth == 0:
                end = i
                break
    if end < 0:
        raise SystemExit(f"{path}: unterminated method {signature!r}")
    updated = source[:brace + 1] + "\n" + body.rstrip() + "\n    " + source[end:]
    path.write_text(updated, encoding="utf-8")


# 1. Re-enable the Citadel and make its chunk generation vertically aware.
worldgen = JAVA / "worldgen"
structure_path = worldgen / "RiftCitadelStructure.java"
piece_path = worldgen / "RiftCitadelPiece.java"
structure = structure_path.read_text(encoding="utf-8")
if "Optional.of(new GenerationStub" not in structure:
    raise SystemExit("Citadel generation is still disabled or its generation method changed unexpectedly.")
if "Optional.empty()" in structure and "MIN_SPAWN_DISTANCE_CHUNKS" not in structure:
    raise SystemExit("Citadel generation is disabled without an explicit spawn-safety guard.")

# A 77x103x97-block structure is deliberately kept away from the initial spawn
# chunks. It still generates normally in explored terrain beyond this safety ring.
if "MIN_SPAWN_DISTANCE_CHUNKS" not in structure:
    class_anchor = "public class RiftCitadelStructure extends Structure {\n"
    if structure.count(class_anchor) != 1:
        raise SystemExit("Cannot add Citadel spawn-safety constant.")
    structure = structure.replace(class_anchor, class_anchor +
            "    private static final int MIN_SPAWN_DISTANCE_CHUNKS = 24;\n\n", 1)
    chunk_anchor = "        ChunkPos cp = context.chunkPos();\n"
    if structure.count(chunk_anchor) != 1:
        raise SystemExit("Cannot add Citadel spawn-safety check.")
    guard = """        long chunkX = Math.floorDiv(cp.getMiddleBlockX(), 16);
        long chunkZ = Math.floorDiv(cp.getMiddleBlockZ(), 16);
        long safeRadius = MIN_SPAWN_DISTANCE_CHUNKS;
        if (chunkX * chunkX + chunkZ * chunkZ < safeRadius * safeRadius) {
            return Optional.empty();
        }
"""
    structure = structure.replace(chunk_anchor, chunk_anchor + guard, 1)
    structure_path.write_text(structure, encoding="utf-8")

replace_method(
    piece_path,
    "public void postProcess(WorldGenLevel level, StructureManager structureManager, ChunkGenerator generator,",
    """        int cx = this.boundingBox.minX() + HALF_X;
        int baseY = this.boundingBox.minY() + DEPTH;
        int cz = this.boundingBox.minZ() + FRONT;

        // Each feature gets an independent deterministic random stream. This keeps
        // vertical chunk slices consistent when features outside that slice are skipped.
        if (cTouches(box, cx, baseY, cz, -36, 36, -30, 30)
                && box.maxY() >= baseY - 30 && box.minY() <= baseY) {
            island(context(level, box, cx, baseY, cz, 0x11L));
        }
        if (cTouches(box, cx, baseY, cz, -32, 32, -28, 28)
                && box.maxY() >= baseY - 1 && box.minY() <= baseY) {
            cracks(context(level, box, cx, baseY, cz, 0x22L));
        }
        if (cTouches(box, cx, baseY, cz, -33, 33, -29, 29)
                && box.maxY() >= baseY - 40 && box.minY() <= baseY - 1) {
            stalactites(context(level, box, cx, baseY, cz, 0x33L));
        }
        if (cTouches(box, cx, baseY, cz, -38, 38, -34, 34)
                && box.maxY() >= baseY - 19 && box.minY() <= baseY + 22) {
            debris(context(level, box, cx, baseY, cz, 0x44L));
        }
        if (box.maxY() >= baseY - 11 && box.minY() <= baseY - 2) {
            prison(context(level, box, cx, baseY, cz, 0x55L));
        }
        if (box.maxY() >= baseY - 10 && box.minY() <= baseY + 1) {
            stairwell(context(level, box, cx, baseY, cz, 0x66L));
        }
        if (box.maxY() >= baseY - 1 && box.minY() <= baseY + 4) {
            bridge(context(level, box, cx, baseY, cz, 0x77L));
            entryPlatform(context(level, box, cx, baseY, cz, 0x88L));
        }
        if (box.maxY() >= baseY && box.minY() <= baseY + 13) {
            gatehouse(context(level, box, cx, baseY, cz, 0x99L));
        }
        if (box.maxY() >= baseY && box.minY() <= baseY + 52) {
            tower(context(level, box, cx, baseY, cz, 0xA1L), -16, -16, 5, 34, false);
            tower(context(level, box, cx, baseY, cz, 0xA2L), 16, -16, 5, 34, true);
        }
        if (box.maxY() >= baseY && box.minY() <= baseY + 11) {
            courtyard(context(level, box, cx, baseY, cz, 0xB1L));
        }
        if (box.maxY() >= baseY + 1 && box.minY() <= baseY + 18) {
            obelisk(context(level, box, cx, baseY, cz, 0xC1L));
        }
        if (box.maxY() >= baseY && box.minY() <= baseY + 60) {
            keep(context(level, box, cx, baseY, cz, 0xD1L));
        }"""
)
# The piece source uses local coordinates for its feature bounding checks.
piece_source = piece_path.read_text(encoding="utf-8")
helper_anchor = "    // =============================================================== остров"
helper = """    private Ctx context(WorldGenLevel level, BoundingBox box, int cx, int baseY, int cz, long salt) {
        return new Ctx(level, box, RandomSource.create(this.seed ^ salt), cx, baseY, cz);
    }

    private static boolean cTouches(BoundingBox box, int cx, int baseY, int cz,
                                    int minX, int maxX, int minZ, int maxZ) {
        int lx0 = box.minX() - cx;
        int lx1 = box.maxX() - cx;
        int lz0 = box.minZ() - cz;
        int lz1 = box.maxZ() - cz;
        return maxX >= lx0 && minX <= lx1 && maxZ >= lz0 && minZ <= lz1;
    }

"""
if piece_source.count(helper_anchor) != 1:
    raise SystemExit("Citadel feature helper insertion anchor not found exactly once.")
piece_path.write_text(piece_source.replace(helper_anchor, helper + helper_anchor, 1), encoding="utf-8")

set_path = ROOT / "resources/data/riftlord/worldgen/structure_set/rift_citadel.json"
placement = json.loads(set_path.read_text(encoding="utf-8"))
placement["placement"]["spacing"] = 48
placement["placement"]["separation"] = 16
set_path.write_text(json.dumps(placement, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# 2. Defer dimension transfers until ServerTickEvent.Post. The old code teleported
# the player from inside Block#entityInside, while the entity collision loop was active.
arena_path = JAVA / "RiftArenaManager.java"
arena = arena_path.read_text(encoding="utf-8")
map_anchor = "    private static final Map<Long, PortalRecord> PORTAL_BLOCKS = new HashMap<>();"
replace_once(
    arena_path,
    map_anchor,
    map_anchor + "\n    private static final Map<UUID, PendingTransfer> PENDING_TRANSFERS = new HashMap<>();"
)
class_anchor = "    private static final class ArenaRun {"
pending_class = """    private static final class PendingTransfer {
        final PortalRecord portal;
        final boolean returning;

        private PendingTransfer(PortalRecord portal, boolean returning) {
            this.portal = portal;
            this.returning = returning;
        }

        static PendingTransfer enter(PortalRecord portal) {
            return new PendingTransfer(portal, false);
        }

        static PendingTransfer exit() {
            return new PendingTransfer(null, true);
        }
    }

"""
arena = arena_path.read_text(encoding="utf-8")
if arena.count(class_anchor) != 1:
    raise SystemExit("ArenaRun declaration anchor not found.")
arena_path.write_text(arena.replace(class_anchor, pending_class + class_anchor, 1), encoding="utf-8")

replace_method(
    arena_path,
    "static void resetState()",
    """        PORTAL_BLOCKS.clear();
        RUNS.clear();
        ARENA_SLOTS.clear();
        ARENA_SLOT_OWNERS.clear();
        PORTAL_COOLDOWN.clear();
        PENDING_TRANSFERS.clear();
        serverTick = 0L;"""
)
replace_method(
    arena_path,
    "static void serverTick(MinecraftServer server)",
    """        serverTick++;
        processPendingTransfers(server);
        if (serverTick % 20L == 0L) {
            expireRifts(server.overworld());
            updateArenaRuns(server);
        }
        if (serverTick > 0 && serverTick % 2_400L == 0L) trySpawnNaturalRift(server);
        if (serverTick > 0 && serverTick % 160L == 0L) playRiftAmbience(server.overworld());"""
)
replace_method(
    arena_path,
    "static void portalContact(ServerPlayer player, BlockPos touchedPos)",
    """        if (player.isSpectator() || !player.isAlive()) return;
        UUID playerId = player.getUUID();
        if (PENDING_TRANSFERS.containsKey(playerId)) return;
        if (serverTick < PORTAL_COOLDOWN.getOrDefault(playerId, 0L)) return;
        PORTAL_COOLDOWN.put(playerId, serverTick + 40L);

        if (player.serverLevel().dimension().equals(ARENA_KEY)) {
            PENDING_TRANSFERS.put(playerId, PendingTransfer.exit());
            return;
        }
        if (!player.serverLevel().dimension().equals(Level.OVERWORLD)) return;

        PortalRecord record = PORTAL_BLOCKS.get(touchedPos.asLong());
        if (record == null && player.serverLevel().getBlockState(touchedPos).is(RiftLord.RIFT_PORTAL.get())) {
            record = recoverPortalRecord(player.serverLevel(), touchedPos);
        }
        if (record == null || record.level != player.serverLevel()) {
            player.displayClientMessage(Component.translatable("message.riftlord.rift_unstable"), true);
            return;
        }
        PENDING_TRANSFERS.put(playerId, PendingTransfer.enter(record));"""
)
process_anchor = "    private static void trySpawnNaturalRift(MinecraftServer server) {"
process_method = """    private static void processPendingTransfers(MinecraftServer server) {
        if (PENDING_TRANSFERS.isEmpty()) return;
        for (Map.Entry<UUID, PendingTransfer> entry : new ArrayList<>(PENDING_TRANSFERS.entrySet())) {
            UUID playerId = entry.getKey();
            PendingTransfer pending = entry.getValue();
            PENDING_TRANSFERS.remove(playerId);
            ServerPlayer player = server.getPlayerList().getPlayer(playerId);
            if (player == null || !player.isAlive() || player.isSpectator()) continue;

            if (pending.returning) {
                if (player.serverLevel().dimension().equals(ARENA_KEY)) returnFromArena(player);
                continue;
            }

            PortalRecord source = pending.portal;
            if (source != null && player.serverLevel() == source.level
                    && source.level.getBlockState(source.base).is(RiftLord.RIFT_PORTAL.get())
                    && !RUNS.containsKey(playerId)) {
                enterArena(player, source);
            }
        }
    }

"""
arena = arena_path.read_text(encoding="utf-8")
if arena.count(process_anchor) != 1:
    raise SystemExit("Natural rift method anchor not found.")
arena_path.write_text(arena.replace(process_anchor, process_method + process_anchor, 1), encoding="utf-8")

# Reuse an already-built private arena rather than rebuilding thousands of blocks
# on every visit; still clear leftover mobs/items and recreate its exit portal.
arena = arena_path.read_text(encoding="utf-8")
old_begin = """        int radius = dangerous ? 48 : ARENA_RADIUS;
        int clearRadius = 94;
        net.minecraft.world.phys.AABB cell = new net.minecraft.world.phys.AABB(
                center.getX() - clearRadius, center.getY() - 3, center.getZ() - clearRadius,
                center.getX() + clearRadius, center.getY() + 58, center.getZ() + clearRadius);
        for (Mob mob : level.getEntitiesOfClass(Mob.class, cell, mob -> true)) mob.discard();
        for (ItemEntity item : level.getEntitiesOfClass(ItemEntity.class, cell, item -> true)) item.discard();"""
new_begin = """        int radius = dangerous ? 48 : ARENA_RADIUS;
        int clearRadius = 94;
        net.minecraft.world.phys.AABB cell = new net.minecraft.world.phys.AABB(
                center.getX() - clearRadius, center.getY() - 3, center.getZ() - clearRadius,
                center.getX() + clearRadius, center.getY() + 58, center.getZ() + clearRadius);
        for (Mob mob : level.getEntitiesOfClass(Mob.class, cell, mob -> true)) mob.discard();
        for (ItemEntity item : level.getEntitiesOfClass(ItemEntity.class, cell, item -> true)) item.discard();

        boolean alreadyBuilt = level.getBlockState(center.above(5)).is(RiftLord.RIFT_CRYSTAL.get())
                && level.getBlockState(center.above(6)).is(RiftLord.RIFT_CRYSTAL.get());
        if (alreadyBuilt) {
            int builtRadius = level.getBlockState(center.offset(48, 0, 0)).is(RiftLord.RIFT_BRICK.get())
                    ? 48 : ARENA_RADIUS;
            BlockPos existingExit = center.offset(0, 0, builtRadius - 3);
            clearPortalCells(level, existingExit, Direction.NORTH);
            placePortalCells(level, existingExit, Direction.NORTH, dangerous);
            return existingExit;
        }"""
if arena.count(old_begin) != 1:
    raise SystemExit("Arena builder setup did not match exactly once.")
arena = arena.replace(old_begin, new_begin, 1)
old_clear = """                for (int y = center.getY(); y <= center.getY() + 23; y++) {
                    level.setBlock(center.offset(dx, y - center.getY(), dz), Blocks.AIR.defaultBlockState(), 3);
                }
                int r2 = dx * dx + dz * dz;"""
new_clear = """                // The rift dimension is a clean void world; there is no terrain volume
                // to clear here. Repeated entries reuse the finished arena above.
                int r2 = dx * dx + dz * dz;"""
if arena.count(old_clear) != 1:
    raise SystemExit("Arena volume-clear loop did not match exactly once.")
arena = arena.replace(old_clear, new_clear, 1)
arena_path.write_text(arena, encoding="utf-8")

# The altar occupies the arena centre (Y=80..86). Spawn the player on the floor
# at its edge, not inside the solid altar.
replace_once(
    arena_path,
    """        player.teleportTo(arena, center.getX() + 0.5, center.getY() + 1.0, center.getZ() + 0.5,
                Set.of(), player.getYRot(), player.getXRot());""",
    """        BlockPos playerSpawn = center.offset(0, 0, -10);
        player.teleportTo(arena, playerSpawn.getX() + 0.5, center.getY(),
                playerSpawn.getZ() + 0.5, Set.of(), player.getYRot(), player.getXRot());"""
)
arena = arena_path.read_text(encoding="utf-8")
cleanup_marker = "private static void cleanupOnLogout(Player player)"
cleanup_pos = arena.find(cleanup_marker)
if cleanup_pos < 0:
    raise SystemExit("Cannot find RiftArenaManager.cleanupOnLogout")
cleanup_brace = arena.find("{", cleanup_pos)
if cleanup_brace < 0:
    raise SystemExit("Cannot find cleanupOnLogout body")
cleanup_end = arena.find("\n    }", cleanup_brace)
if cleanup_end < 0:
    raise SystemExit("Cannot find end of cleanupOnLogout")
cleanup_body = arena[cleanup_brace:cleanup_end]
if "PENDING_TRANSFERS.remove(player.getUUID())" not in cleanup_body:
    arena = arena[:cleanup_brace + 1] + "\n        PENDING_TRANSFERS.remove(player.getUUID());" + arena[cleanup_brace + 1:]
arena_path.write_text(arena, encoding="utf-8")


# 3. Spawn a vanilla Wither when the save-wide instability reaches its cap.
instability_path = JAVA / "SpatialInstability.java"
replace_once(instability_path, "    private int value;\n", "    private int value;\n    private boolean witherSpawned;\n")
replace_once(
    instability_path,
    '        data.value = Math.max(0, Math.min(MAX, tag.getInt("value")));',
    '        data.value = Math.max(0, Math.min(MAX, tag.getInt("value")));\n'
    '        data.witherSpawned = tag.getBoolean("witherSpawned");'
)
replace_once(
    instability_path,
    '        tag.putInt("value", value);\n        return tag;',
    '        tag.putInt("value", value);\n        tag.putBoolean("witherSpawned", witherSpawned);\n        return tag;'
)
replace_once(
    instability_path,
    """        if (next == data.value) return;
        data.value = next;
        data.setDirty();""",
    """        if (next == data.value) {
            if (next >= MAX) data.spawnWither(level);
            return;
        }
        data.value = next;
        data.setDirty();
        if (next >= MAX) data.spawnWither(level);"""
)
wither_method = """    private void spawnWither(ServerLevel source) {
        if (witherSpawned || value < MAX) return;
        ServerLevel overworld = source.getServer().overworld();
        ServerPlayer target = null;
        for (ServerPlayer candidate : overworld.players()) {
            if (candidate.isAlive() && !candidate.isSpectator()) {
                target = candidate;
                break;
            }
        }

        BlockPos spawnAnchor = target == null ? overworld.getSharedSpawnPos() : target.blockPosition();
        int x = spawnAnchor.getX() + 14;
        int z = spawnAnchor.getZ() + 14;
        int y = overworld.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z) + 4;

        var wither = net.minecraft.world.entity.EntityType.WITHER.create(overworld);
        if (wither == null) return;
        wither.moveTo(x + 0.5, y, z + 0.5, overworld.random.nextFloat() * 360.0F, 0.0F);
        wither.setCustomName(net.minecraft.network.chat.Component.literal("Вестник разлома"));
        wither.setCustomNameVisible(true);
        wither.addTag("riftlord_world_instability_boss");
        if (!overworld.addFreshEntity(wither)) return;

        witherSpawned = true;
        setDirty();
        overworld.playSound(null, BlockPos.containing(wither.position()), SoundEvents.WITHER_SPAWN,
                SoundSource.HOSTILE, 3.0F, 0.72F);
        net.minecraft.network.chat.Component warning =
                net.minecraft.network.chat.Component.literal("Реальность достигла предела. Вестник разлома пробудился!");
        for (ServerPlayer online : source.getServer().getPlayerList().getPlayers()) {
            online.displayClientMessage(warning, false);
        }
    }

"""
instability = instability_path.read_text(encoding="utf-8")
if "private void spawnWither(ServerLevel source)" not in instability:
    class_end = instability.rfind("}")
    if class_end < 0:
        raise SystemExit("Cannot locate SpatialInstability class closing brace.")
    instability = instability[:class_end] + chr(10) + wither_method + chr(10) + instability[class_end:]
    instability_path.write_text(instability, encoding="utf-8")


# 4. Replace the literal pipe characters in the World Slash action bar with a
# compact crimson segmented meter, drawn as part of the mod HUD.
client_path = JAVA / "Client.java"
client_source = client_path.read_text(encoding="utf-8")
hud_signature = "private static void hud(GuiGraphics g, DeltaTracker delta)"
hud_start = client_source.find(hud_signature)
if hud_start < 0:
    raise SystemExit("Cannot find Client.hud method")
hud_brace = client_source.find("{", hud_start)
if hud_brace < 0:
    raise SystemExit("Cannot find Client.hud body")
depth = 0
hud_end = -1
for i in range(hud_brace, len(client_source)):
    if client_source[i] == "{":
        depth += 1
    elif client_source[i] == "}":
        depth -= 1
        if depth == 0:
            hud_end = i
            break
if hud_end < 0:
    raise SystemExit("Cannot find end of Client.hud method")
charge_hud = """        if (held > 0) {
            int charge = Math.min(CHARGE, held);
            int centerX = g.guiWidth() / 2;
            int panelX = centerX - 85;
            int panelY = g.guiHeight() - 58;
            g.fill(panelX, panelY, panelX + 170, panelY + 34, 0xC80A050B);
            g.fill(panelX, panelY, panelX + 170, panelY + 1, 0xFF8D1830);
            g.fill(panelX, panelY + 33, panelX + 170, panelY + 34, 0xFF501020);
            g.drawCenteredString(mc.font, Component.literal("МИРОВОЙ СЛЭШ"),
                    centerX, panelY + 3, 0xFFFF7188);

            int filled = charge * 20 / CHARGE;
            int barX = panelX + 6;
            int barY = panelY + 14;
            for (int i = 0; i < 20; i++) {
                int x = barX + i * 8;
                int color = i < filled ? 0xFFED294B : 0xFF35111D;
                if (i == filled - 1 && charge == CHARGE && mc.player.tickCount % 10 < 5) {
                    color = 0xFFFFA0B0;
                }
                g.fill(x, barY, x + 7, barY + 6, color);
                if (i < filled) g.fill(x, barY, x + 7, barY + 1, 0xFFFF8496);
            }
            String status = charge == CHARGE ? "ГОТОВО" : (charge * 100 / CHARGE) + "%";
            g.drawCenteredString(mc.font, Component.literal(status),
                    centerX, panelY + 23, charge == CHARGE ? 0xFFFFA0B0 : 0xFFD95A70);
        }
"""
client_source = client_source[:hud_end] + chr(10) + charge_hud + client_source[hud_end:]
client_path.write_text(client_source, encoding="utf-8")
replace_once(
    client_path,
    """        int bars = held * 10 / CHARGE;
        player.displayClientMessage(Component.literal("|".repeat(bars) + ".".repeat(10 - bars)), true);
""",
    ""
)


# Safety assertions for the edited generated sources.
structure = structure_path.read_text(encoding="utf-8")
piece = piece_path.read_text(encoding="utf-8")
arena = arena_path.read_text(encoding="utf-8")
instability = instability_path.read_text(encoding="utf-8")
client = client_path.read_text(encoding="utf-8")
if "Optional.of(new GenerationStub" not in structure:
    raise SystemExit("Citadel generation is disabled.")
if "Optional.empty()" in structure and "MIN_SPAWN_DISTANCE_CHUNKS" not in structure:
    raise SystemExit("Citadel spawn-safety guard is missing.")
if "island(context(" not in piece or "keep(context(" not in piece:
    raise SystemExit("Citadel vertical-slice generation calls are missing.")
portal_start = arena.find("static void portalContact(ServerPlayer player, BlockPos touchedPos)")
portal_brace = arena.find("{", portal_start)
if portal_start < 0 or portal_brace < 0:
    raise SystemExit("Cannot inspect RiftArenaManager.portalContact")
portal_depth = 0
portal_end = -1
for i in range(portal_brace, len(arena)):
    if arena[i] == "{":
        portal_depth += 1
    elif arena[i] == "}":
        portal_depth -= 1
        if portal_depth == 0:
            portal_end = i
            break
if portal_end < 0:
    raise SystemExit("Cannot find end of portalContact")
portal_body = arena[portal_brace:portal_end + 1]
if "returnFromArena(player);" in portal_body or "enterArena(player," in portal_body:
    raise SystemExit("A synchronous portal collision transfer remains.")
if "processPendingTransfers(server);" not in arena or "PENDING_TRANSFERS" not in arena:
    raise SystemExit("Deferred rift transfer queue is missing.")
if "playerSpawn.getX()" not in arena or "center.getY() + 1.0" in arena:
    raise SystemExit("Arena player spawn still intersects the central altar.")
if "for (int y = center.getY(); y <= center.getY() + 23; y++)" in arena:
    raise SystemExit("The expensive empty-volume clearing loop remains.")
if "witherSpawned" not in instability or "EntityType.WITHER.create" not in instability:
    raise SystemExit("World instability Wither trigger is missing.")
if 'displayClientMessage(Component.literal("|".repeat' in client:
    raise SystemExit("Old World Slash text meter remains.")
if "МИРОВОЙ СЛЭШ" not in client:
    raise SystemExit("Custom World Slash HUD is missing.")

print("Rift Lord 1.0.53: Citadel optimized and enabled; rift transfers deferred; arena spawn fixed; capped instability summons a Wither; World Slash HUD redesigned.")
