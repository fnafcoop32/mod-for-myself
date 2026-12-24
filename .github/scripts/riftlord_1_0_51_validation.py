from pathlib import Path
import json

JAVA = Path("src/main/java/com/example/riftlord")
RES = Path("src/main/resources")

checks = {
    "RiftLord.java": ["RiftWorldgen.register(bus)"],
    "RiftWorldgen.java": ["RIFT_CITADEL", "PIECE_TYPES.register(modEventBus)", "net.minecraft.world.level.levelgen.structure.pieces.StructurePieceType"],
    "worldgen/RiftCitadelStructure.java": ["return Optional.of(new GenerationStub"],

    "worldgen/RiftCitadelPiece.java": ["import com.example.riftlord.RiftWorldgen;"],
    "RiftMobs.java": ["private long despawnAtGameTime", 'tag.putLong("RiftDespawnAt", despawnAtGameTime)', "server.getGameTime() >= despawnAtGameTime"],
    "RiftStalkerManager.java": ["APPEAR_CHANCE = 0.12F", "CORE_DROP_CHANCE = 0.33F", "READY_AT.remove(id)"],
    "RiftKunaiManager.java": ["player.getServer().overworld().getGameTime() + 300L", "now >= mark.expiresAt()"],
    "SpatialInstability.java": ["static void riftClosed(ServerLevel level)", "riftClosed(level);"],
    "RiftWolfRift.java": ["SpatialInstability.riftClosed(serverLevel)"],
    "Abilities.java": ["READY.remove(id)", "SCYTHE_PULL_READY.remove(id)", "SCYTHE_SLASH_READY.remove(id)", "private static final int[] COOLDOWN = {20, 60, 300, 1200, 0, 12, 900}", "static void useCollapse(Player p)", "BlockParticleOption(ParticleTypes.BLOCK, state)", "tickCollapse(p, collapse, now)", "detonateCollapse(owner, level, center)"],
    "Phase.java": ["READY.remove(player.getUUID())"],
    "AbyssalAbilityManager.java": ["READY_AT.remove(id)", "Abilities.useCollapse(owner);"],
    "RiftArenaManager.java": ["ARENA_SLOTS.remove(playerId)", "ARENA_SLOT_OWNERS.remove(slot, playerId)", "processPendingTransfers(server)", "PENDING_TRANSFERS.clear()", "BlockPos playerSpawn = center.offset(0, 0, -10)"],
    "SpatialInstability.java": ["static void riftClosed(ServerLevel level)", "riftClosed(level);", "witherSpawned", "EntityType.WITHER.create(overworld)", "data.spawnWither(level)"],
    "Client.java": ["МИРОВОЙ СЛЭШ", "int filled = charge * 20 / CHARGE", "worldSlashCooldownPrompt", "new RiftWolfJumpPayload(1)", 'key("rift_ability", InputConstants.KEY_R)', 'key("collapse", InputConstants.KEY_C)', "ABYSSAL_ECHO_KEY = KEYS[0]", "AbyssalAbilityManager.fullSet(mc.player)", "Abilities.fullSet(mc.player)", "new AbyssalAbilityPayload(2, -1)", "new UsePayload(0)", "animation() == 9", "case 9 -> 42"],
    "WorldSlashCooldownPayload.java": ["world_slash_cooldown", "remainingTicks"],
    "RiftWolfJumpPayload.java": ["rift_wolf_jump", "press"],
    "RiftWolf.java": ["handleJumpRequest", "groundedForRiderJump", "performRuneJump"],
}
errors = []
for filename, markers in checks.items():
    path = JAVA / filename
    if not path.is_file():
        errors.append(f"missing Java file: {path}")
        continue
    source = path.read_text(encoding="utf-8")
    for marker in markers:
        if marker not in source:
            errors.append(f"{filename}: missing {marker!r}")

# Collapse must have localized key/HUD labels in both supported languages.
for locale, expected_key, expected_hud in (
    ("ru_ru.json", "Коллапс пространства", "коллапс"),
    ("en_us.json", "Spatial Collapse", "collapse"),
):
    try:
        lang = json.loads((RES / "assets/riftlord/lang" / locale).read_text(encoding="utf-8"))
        if lang.get("key.riftlord.collapse") != expected_key:
            errors.append(f"{locale}: Collapse key label is missing")
        if lang.get("hud.riftlord.collapse") != expected_hud:
            errors.append(f"{locale}: Collapse HUD label is missing")
    except Exception as exc:
        errors.append(f"{locale}: {exc}")

citadel_structure = (JAVA / "worldgen/RiftCitadelStructure.java").read_text(encoding="utf-8")
citadel_piece = (JAVA / "worldgen/RiftCitadelPiece.java").read_text(encoding="utf-8")
postprocess_start = citadel_piece.find("public void postProcess(")
postprocess_body = citadel_piece[postprocess_start:postprocess_start + 4000] if postprocess_start >= 0 else ""
if postprocess_start < 0 or "island(context(" not in postprocess_body or "keep(context(" not in postprocess_body:
    errors.append("Citadel chunk-sliced feature generation is missing")
for marker in ("firstK = Math.max(0, -depth - c.ly1)", "c.minX(-13)", "c.minY(-11)",
               "dxMin = Math.max(-radius, c.lx0 - tx)", "c.containsY(y)", "c.ly1 - baseY"):
    if marker not in citadel_piece:
        errors.append(f"Citadel per-chunk generation optimization is missing: {marker}")
if "MIN_SPAWN_DISTANCE_CHUNKS" not in citadel_structure or "Optional.empty()" not in citadel_structure:
    errors.append("Citadel spawn-safety guard is missing")
if "return Optional.of(new GenerationStub" not in citadel_structure:
    errors.append("Citadel generation is disabled")

stalker = (JAVA / "RiftStalkerManager.java").read_text(encoding="utf-8")
if "MIN_RIFT_STAY" in stalker or "stayTicks <" in stalker:
    errors.append("obsolete minimum arena-stay restriction remains")

for relative in (
    "worldgen/structure/rift_citadel.json",
    "worldgen/structure_set/rift_citadel.json",
):
    path = RES / "data/riftlord" / relative
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if relative.endswith("structure/rift_citadel.json"):
            if data.get("type") != "riftlord:rift_citadel":
                errors.append("Rift Citadel structure type mismatch")
        else:
            placement = data.get("placement", {})
            if placement.get("type") != "minecraft:random_spread" or placement.get("spacing", 0) <= placement.get("separation", 0):
                errors.append("Rift Citadel structure-set placement is invalid")
            if placement.get("spacing") != 48 or placement.get("separation") != 16:
                errors.append("Rift Citadel placement should use safe spacing 48 / separation 16")
    except Exception as exc:
        errors.append(f"{relative}: {exc}")

parts = Path(".github/scripts/integration-gzip-parts")
if len(list(parts.glob("v3_part_*.b64"))) != 13:
    errors.append("Riftkeep source archive parts are incomplete")

# Weapon resources are rebuilt in a final isolated pass using only vanilla item models.
from PIL import Image
weapon_assets = RES / "assets/riftlord"
for name in ("rift_staff", "rift_kunai", "rift_scythe"):
    model_path = weapon_assets / "models/item" / f"{name}.json"
    texture_path = weapon_assets / "textures/item" / f"{name}.png"
    item_path = weapon_assets / "items" / f"{name}.json"
    try:
        model = json.loads(model_path.read_text(encoding="utf-8"))
        item = json.loads(item_path.read_text(encoding="utf-8"))
        if model.get("parent") != "minecraft:item/handheld" or len(model.get("elements", [])) < 8:
            errors.append(f"{name}: native 3D cuboid model is missing or incomplete")
        if item.get("model", {}).get("model") != f"riftlord:item/{name}":
            errors.append(f"{name}: 1.21 item definition does not point to the fresh model")
        for element in model.get("elements", []):
            rotation = element.get("rotation")
            if rotation and float(rotation.get("angle", 0.0)) not in (-45.0, -22.5, 0.0, 22.5, 45.0):
                errors.append(f"{name}: unsupported element rotation angle {rotation.get('angle')}")
            for face in element.get("faces", {}).values():
                uv = face.get("uv", [])
                if len(uv) != 4 or min(uv) < 0 or max(uv) > 16:
                    errors.append(f"{name}: invalid Minecraft model UV coordinates {uv}")
                if face.get("texture") != "#layer0":
                    errors.append(f"{name}: model face references an undefined texture key")
        with Image.open(texture_path) as image:
            if image.size != (128, 128) or image.mode != "RGBA":
                errors.append(f"{name}: fresh texture atlas is not 128x128 RGBA")
        for ext in (".obj", ".mtl"):
            if (weapon_assets / "models/item" / f"{name}{ext}").exists():
                errors.append(f"{name}: stale {ext} mesh remains")
    except Exception as exc:
        errors.append(f"{name}: weapon asset validation failed: {exc}")

if errors:
    raise SystemExit("\n".join(errors))
print("Rift Lord 1.0.61 post-integration audit passed.")
