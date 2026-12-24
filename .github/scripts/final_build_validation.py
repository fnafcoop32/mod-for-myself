from pathlib import Path
import json
import re

JAVA = Path("src/main/java/com/example/riftlord")
RES = Path("src/main/resources")
ASSETS = RES / "assets/riftlord"

checks = {
    "RiftSounds.java": [
        "DeferredRegister.create(Registries.SOUND_EVENT, RiftLord.ID)",
        'register("rift_open")',
        "static final DeferredHolder<SoundEvent, SoundEvent> SCYTHE_SLASH",
        "static final DeferredHolder<SoundEvent, SoundEvent> DOMAIN_HEARTBEAT",
        "static final DeferredHolder<SoundEvent, SoundEvent> STALKER_AMBIENT",
        "static void play(Level level, BlockPos pos",
    ],
    "RiftLord.java": [
        "RIFT_SCYTHE = ITEMS.register",
        "out.accept(RIFT_SCYTHE.get())",
        "ScytheRiftPayload.TYPE",
        "ABYSSAL_HELMET",
        "RIFT_STALKER = ENTITY_TYPES.register",
        "RIFT_STALKER_SPAWN_EGG",
        "out.accept(RIFT_STALKER_SPAWN_EGG.get())",
        "e.put(RIFT_STALKER.get(),",
        "ctx.enqueueWork",
    ],
    "Client.java": [
        "StalkerRenderer::new",
        "StalkerModel.LAYER",
        "RiftKunaiProjectileRenderer::new",
        "StormClient.render(event)",
        "ScytheRiftClient.init()",
        "new AbyssalArmorLayer(playerRenderer)",
    ],
    "RiftArenaManager.java": [
        "ARENA_RADIUS = 36",
        "dangerous ? 48 : ARENA_RADIUS",
    ],
    "RiftMobs.java": [
        "LIFETIME_MIN_TICKS = 4 * 60 * 20",
        "remainingLifetime <= 0",
        "removeWhenFarAway",
    ],
    "RiftStalkerManager.java": [
        "APPEAR_CHANCE = 0.12F",
        "CORE_DROP_CHANCE = 0.33F",
        "stayTicks < MIN_RIFT_STAY",
    ],
    "RiftKunaiProjectile.java": [
        "anchorTicks = 60",
        "tickCount > 200",
        "spawnFlightEffects",
        "ParticleTypes.REVERSE_PORTAL",
    ],
    "RiftKunaiProjectileRenderer.java": [
        "RiftTearVisual.draw",
        "rotationTo",
        "0.0F, 1.0F, 0.0F, forward.x",
        "ItemDisplayContext.GROUND",
        "boolean embedded",
    ],
    "StormClient.java": [
        "diagonalA",
        "BEAM_SCALE = 2.5",
    ],
    "RiftKunaiManager.java": [
        "MARK_TARGETS",
        "Long.MAX_VALUE",
        "behindPoint(LivingEntity target)",
        "player.getServer().overworld().getGameTime()",
        "long now = server.overworld().getGameTime()",
        "now >= entry.getValue()",
    ],
    "BloodMonarchArmorLayer.java": [
        "anchor.translateAndRotate(poseStack)",
        "getParentModel().head, headGeometry",
        "getParentModel().body, bodyGeometry",
        "playerArm, armGeometry, armGlow",
        "playerLeg, legGeometry, legGlow",
        "PartPose.offset(-5.3F, -4.5F, -2.45F)",
        "PartPose.offset(5.3F, -4.5F, -2.45F)",
        "PartPose.offset(0.0F, -4.6F, 2.35F)",
    ],
    "AbyssalArmorLayer.java": [
        'private final ModelPart tabard, tabardGlow, cape, capeGlow',
        'bodyBase.getChild("body_tabard")',
        'bodyBase.getChild("body_cape")',
        'cape.xRot = 0.10F + wind + drift * 0.85F',
        'renderAttached(poseStack, buffers, packedLight, model.head, headBase, headGlow)',
        "EquipmentSlot.HEAD",
        "LayerDefinition.create(mesh, 128, 128)",
    ],
    "RiftMobClientModels.java": [
        'private final ModelPart root, head, body, leftArm, rightArm, leftLeg, rightLeg, mantle, robe',
        'this.robe = root.getChild("robe")',
        'this.addLayer(RiftMobClientModels.glow(this, "rift_stalker"));',
        'poseStack.scale(0.889F, 0.889F, 0.889F)',
    ],
    "SpatialInstability.java": [
        "extends SavedData",
        "getServer().overworld()",
        "static final int MAX = 100",
        "void riftClosed(Player player)",
        "Heightmap.Types.MOTION_BLOCKING",
        "ParticleTypes.REVERSE_PORTAL",
    ],
    "RiftRefineryBlock.java": [
        "extends FurnaceBlock",
        "openRefineryMenu(level, pos, player)",
        "useItemOn(",
    ],
    "RiftRefineryBlockEntity.java": [
        "return new FurnaceMenu(id, inventory, this, dataAccess);",
    ],
    "RiftStaff.java": [
        "DURATION = 480, FALL = 24",
        "IMPACT_RADIUS = 4.5",
        "TARGET_RADIUS = 36.0",
        "randomCrossPoint(storm)",
    ],
    "Abilities.java": [
        "BlockStateProperties.WATERLOGGED",
        "active.collapsing = true",
                "chaoticSlashPoint(f, s)",
        "openRifts",
        "setInvisible(true)",
    ],
}

errors = []
for filename, required in checks.items():
    path = JAVA / filename
    if not path.exists():
        errors.append(f"{path}: file is missing")
        continue
    source = path.read_text(encoding="utf-8")
    for marker in required:
        if marker not in source:
            errors.append(f"{path}: missing required marker {marker!r}")

required_files = [
    "RiftKunaiProjectile.java",
    "RiftKunaiProjectileRenderer.java",
    "StormClient.java",
    "RiftKunaiManager.java",
    "RiftStalkerManager.java",
    "RiftStaff.java",
    "RiftRefineryBlock.java",
    "RiftRefineryBlockEntity.java",
    "RiftScytheItem.java",
    "ScytheRiftPayload.java",
    "ScytheRiftClient.java",
    "AbyssalArmorLayer.java",
    "RiftMobClientModels.java",
    "SpatialInstability.java",
]
for filename in required_files:
    if not (JAVA / filename).is_file():
        errors.append(f"{JAVA / filename}: file is missing")

spatial_source = (JAVA / "SpatialInstability.java").read_text(encoding="utf-8")
if "getPersistentData()" in spatial_source or "extends SavedData" not in spatial_source:
    errors.append("Spatial instability must be stored as world SavedData, not player persistent data")
client_source = (JAVA / "Client.java").read_text(encoding="utf-8")
if "НЕСТАБИЛЬНОСТЬ" in client_source or "acceptSpatialInstability" in client_source:
    errors.append("The player HUD instability counter must be removed")
if (JAVA / "SpatialInstabilityPayload.java").exists():
    errors.append("Obsolete player instability network payload must not be present")
abilities_source = (JAVA / "Abilities.java").read_text(encoding="utf-8")
if "if (id == 3) SpatialInstability.add(p);" not in abilities_source:
    errors.append("Slash abilities must not add spatial instability; only territory activation adds from this handler")
if "FLYING.add(slash);\n        SpatialInstability.add(player);" in abilities_source:
    errors.append("Scythe air slash must not add spatial instability")
abyssal_source = (JAVA / "AbyssalAbilityManager.java").read_text(encoding="utf-8")
if "firstPortal" in abyssal_source or "launchBlade(state, index)" not in abyssal_source:
    errors.append("Abyssal sword must launch from one selected portal without choosing a second")

required_resources = [
    "data/riftlord/recipe/rift_kunai.json",
    "data/riftlord/recipe/netherite_refinery.json",
    "data/riftlord/recipe/refining_raw_iron.json",
    "data/riftlord/recipe/refining_ancient_debris.json",
    "assets/riftlord/models/item/rift_core.json",
    "assets/riftlord/models/item/rift_kunai.json",
    "assets/riftlord/models/item/rift_staff.json",
    "assets/riftlord/models/item/rift_stalker_spawn_egg.json",
    "assets/riftlord/models/block/netherite_refinery.json",
    "assets/riftlord/textures/item/rift_core.png",
    "assets/riftlord/textures/item/rift_core.png.mcmeta",
    "assets/riftlord/textures/item/rift_kunai.png",
    "assets/riftlord/textures/item/rift_staff.png",
    "assets/riftlord/models/item/rift_staff.obj",
    "assets/riftlord/models/item/rift_staff.mtl",
    "assets/riftlord/models/item/rift_kunai.obj",
    "assets/riftlord/models/item/rift_kunai.mtl",
    "assets/riftlord/textures/block/netherite_refinery_front.png",
    "assets/riftlord/textures/block/netherite_refinery_front_on.png",
    "assets/riftlord/textures/block/netherite_refinery_side.png",
    "assets/riftlord/textures/block/netherite_refinery_top.png",
    "assets/riftlord/textures/entity/rift_stalker.png",
    "assets/riftlord/textures/entity/rift_stalker_glow.png",
    "assets/riftlord/textures/item/abyssal_helmet.png",
    "assets/riftlord/textures/item/abyssal_chestplate.png",
    "assets/riftlord/textures/item/abyssal_leggings.png",
    "assets/riftlord/textures/item/abyssal_boots.png",
    "assets/riftlord/textures/models/armor/blood_monarch_geometry.png",
    "assets/riftlord/textures/models/armor/blood_monarch_geometry_glow.png",
    "assets/riftlord/textures/models/armor/abyssal_geometry.png",
    "assets/riftlord/textures/models/armor/abyssal_geometry_glow.png",
    "assets/riftlord/textures/models/armor/abyssal_layer_1.png",
    "assets/riftlord/textures/models/armor/abyssal_layer_2.png",
    "assets/riftlord/items/rift_scythe.json",
    "assets/riftlord/models/item/rift_scythe.json",
    "assets/riftlord/models/item/rift_scythe.obj",
    "assets/riftlord/models/item/rift_scythe.mtl",
    "assets/riftlord/textures/item/rift_scythe.png",
    "data/riftlord/recipe/rift_scythe.json",
    "assets/riftlord/sounds.json",
]
for relative in required_resources:
    if not (RES / relative).is_file():
        errors.append(f"{RES / relative}: resource is missing")

# Riftlord soundscape: every registered event must resolve to a valid OGG file and
# have a translated subtitle. This catches JSON typos and silent/missing resources.
try:
    sound_manifest = json.loads((ASSETS / "sounds.json").read_text(encoding="utf-8"))
    if len(sound_manifest) < 50:
        errors.append(f"Expected at least 50 original Riftlord sound events, found {len(sound_manifest)}")
    registered = set(re.findall(r'register\("([a-z0-9_]+)"\)',
                                (JAVA / "RiftSounds.java").read_text(encoding="utf-8")))
    if registered != set(sound_manifest):
        errors.append(f"Sound registry/manifest mismatch: registry={len(registered)}, manifest={len(sound_manifest)}")
    for event_name, event in sound_manifest.items():
        subtitle = event.get("subtitle")
        if not subtitle:
            errors.append(f"{event_name}: missing subtitle")
        for entry in event.get("sounds", []):
            sound_id = entry.get("name", "")
            if not sound_id.startswith("riftlord:"):
                errors.append(f"{event_name}: invalid sound resource id {sound_id!r}")
                continue
            sound_file = ASSETS / "sounds" / (sound_id.split(":", 1)[1] + ".ogg")
            if not sound_file.is_file():
                errors.append(f"{event_name}: sound file missing: {sound_file}")
            elif sound_file.read_bytes()[:4] != b"OggS":
                errors.append(f"{event_name}: malformed OGG container: {sound_file}")
    for locale in ("ru_ru.json", "en_us.json"):
        locale_data = json.loads((ASSETS / "lang" / locale).read_text(encoding="utf-8"))
        for event_name in sound_manifest:
            key = f"subtitles.riftlord.{event_name}"
            if key not in locale_data:
                errors.append(f"{locale}: missing subtitle translation {key}")
    registered_fields = set(re.findall(
        r"DeferredHolder<SoundEvent, SoundEvent>\s+([A-Z0-9_]+)\s*=\s*register",
        (JAVA / "RiftSounds.java").read_text(encoding="utf-8")))
    used_fields = set()
    for java_file in JAVA.glob("*.java"):
        used_fields.update(re.findall(r"RiftSounds\.([A-Z][A-Z0-9_]*)", java_file.read_text(encoding="utf-8")))
    used_fields.discard("REGISTER")
    if used_fields - registered_fields:
        errors.append(f"Unregistered sound fields used in Java: {sorted(used_fields - registered_fields)}")
    if "RIFT_OPEN" not in used_fields or "SCYTHE_SLASH" not in used_fields or "DOMAIN_HEARTBEAT" not in used_fields:
        errors.append("Core sound events are not wired into the effects which should play them")
except Exception as exc:
    errors.append(f"Riftlord soundscape validation failed: {exc}")

try:
    from PIL import Image
    for atlas_name in ("abyssal_geometry.png", "abyssal_geometry_glow.png"):
        with Image.open(ASSETS / "textures/models/armor" / atlas_name) as atlas:
            if atlas.size != (128, 128) or atlas.mode != "RGBA":
                errors.append(f"{atlas_name}: expected a 128x128 RGBA 3D geometry atlas")
except Exception as exc:
    errors.append(f"Abyssal armor geometry atlas validation failed: {exc}")

for filename in ("rift_kunai.json", "rift_staff.json"):
    path = ASSETS / "models/item" / filename
    if path.exists():
        try:
            model = json.loads(path.read_text(encoding="utf-8"))
            if len(model.get("elements", [])) < 12:
                errors.append(f"{path}: expected at least 12 separate 3D geometry parts")
        except Exception as exc:
            errors.append(f"{path}: invalid JSON ({exc})")

try:
    from PIL import Image
    with Image.open(ASSETS / "textures/item/rift_core.png") as core:
        if core.size != (32, 256):
            errors.append("Animated Rift Core texture has unexpected size")
    animation = json.loads((ASSETS / "textures/item/rift_core.png.mcmeta").read_text(encoding="utf-8"))
    if len(animation.get("animation", {}).get("frames", [])) != 8:
        errors.append("Rift Core must have eight animation frames")
except Exception as exc:
    errors.append(f"Rift Core animation is invalid: {exc}")

try:
    recipe = json.loads((RES / "data/riftlord/recipe/netherite_refinery.json").read_text(encoding="utf-8"))
    if recipe.get("pattern") != ["ANA", "CBC", "GRG"]:
        errors.append("Crimson Furnace crafting recipe pattern changed unexpectedly")
except Exception as exc:
    errors.append(f"Crimson Furnace recipe is invalid: {exc}")

if errors:
    for error in errors:
        print("BUILD AUDIT ERROR: " + error)
    raise SystemExit(1)

# Native Rift Scythe: no script registry or external loader is required.
try:
    item_definition = json.loads((ASSETS / "items/rift_scythe.json").read_text(encoding="utf-8"))
    model_definition = json.loads((ASSETS / "models/item/rift_scythe.json").read_text(encoding="utf-8"))
    recipe = json.loads((RES / "data/riftlord/recipe/rift_scythe.json").read_text(encoding="utf-8"))
    if item_definition.get("model", {}).get("model") != "riftlord:item/rift_scythe":
        errors.append("Native Rift Scythe item definition points to the wrong model")
    if model_definition.get("loader") != "neoforge:obj":
        errors.append("Native Rift Scythe must use the NeoForge OBJ loader")
    if model_definition.get("model") != "riftlord:models/item/rift_scythe.obj":
        errors.append("Native Rift Scythe model path is incorrect")
    if model_definition.get("textures", {}).get("texture0") != "riftlord:item/rift_scythe":
        errors.append("Native Rift Scythe texture path is incorrect")
    if recipe.get("result", {}).get("id") != "riftlord:rift_scythe":
        errors.append("Native Rift Scythe crafting recipe produces the wrong item")
    if recipe.get("key", {}).get("I", {}).get("item") != "riftlord:rift_core":
        errors.append("Native Rift Scythe recipe must use a Rift Core instead of iron")
    if any(entry.get("item") == "minecraft:iron_ingot"
           for entry in recipe.get("key", {}).values()):
        errors.append("Native Rift Scythe recipe still contains iron")
    obj = (ASSETS / "models/item/rift_scythe.obj").read_text(encoding="utf-8")
    mtl = (ASSETS / "models/item/rift_scythe.mtl").read_text(encoding="utf-8")
    if obj.count("\nf ") < 40 or obj.count("\nvt ") != obj.count("\nf ") * 3:
        errors.append("Native Rift Scythe OBJ mesh is missing geometry or UV coordinates")
    if "mtllib rift_scythe.mtl" not in obj or "map_Kd #texture0" not in mtl:
        errors.append("Native Rift Scythe OBJ/MTL texture linkage is incomplete")
    with Image.open(ASSETS / "textures/item/rift_scythe.png") as scythe:
        if scythe.format != "PNG" or scythe.mode != "RGBA" or scythe.size != (128, 128):
            errors.append("Native Rift Scythe atlas must be a 128x128 RGBA PNG")
except Exception as exc:
    errors.append(f"Native Rift Scythe resources are invalid: {exc}")

if errors:
    for error in errors:
        print("BUILD AUDIT ERROR: " + error)
    raise SystemExit(1)

print(f"Final source audit passed: {len(checks)} Java files and {len(required_resources)} resources checked. No external item loader is required.")
