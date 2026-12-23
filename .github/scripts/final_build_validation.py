from pathlib import Path
import json

JAVA = Path("src/main/java/com/example/riftlord")
RES = Path("src/main/resources")
ASSETS = RES / "assets/riftlord"

checks = {
    "RiftLord.java": [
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
        "anchorTicks = 300",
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
        "surfacePoint(storm, victim.getX(), victim.getZ())",
    ],
    "Abilities.java": [
        "BlockStateProperties.WATERLOGGED",
        "active.collapsing = true",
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
]
for filename in required_files:
    if not (JAVA / filename).is_file():
        errors.append(f"{JAVA / filename}: file is missing")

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
    "assets/riftlord/textures/models/armor/blood_monarch_geometry.png",
    "assets/riftlord/textures/models/armor/blood_monarch_geometry_glow.png",
]
for relative in required_resources:
    if not (RES / relative).is_file():
        errors.append(f"{RES / relative}: resource is missing")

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

# KubeJS Rift Scythe resources are part of the full install pack.
kube_assets = Path("kubejs/assets/kubejs")
for relative in (
    "items/rift_scythe.json",
    "models/item/rift_scythe.json",
    "models/item/rift_scythe.obj",
    "models/item/rift_scythe.mtl",
    "textures/item/rift_scythe.png",
    "lang/ru_ru.json",
    "lang/en_us.json",
):
    if not (kube_assets / relative).is_file():
        errors.append(f"{kube_assets / relative}: KubeJS scythe asset is missing")
try:
    item_definition = json.loads((kube_assets / "items/rift_scythe.json").read_text(encoding="utf-8"))
    if item_definition.get("model", {}).get("model") != "kubejs:item/rift_scythe":
        errors.append("KubeJS Rift Scythe item definition points to the wrong model")
except Exception as exc:
    errors.append(f"KubeJS Rift Scythe item definition is invalid: {exc}")

if errors:
    for error in errors:
        print("BUILD AUDIT ERROR: " + error)
    raise SystemExit(1)

print(f"Final source audit passed: {len(checks)} Java files and {len(required_resources)} resources checked.")
