from pathlib import Path
import json
import re
from PIL import Image, ImageDraw

JAVA = Path("src/main/java/com/example/riftlord")
RES = Path("src/main/resources")
ASSETS = RES / "assets/riftlord"

def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one matching block, found {count}.")
    return source.replace(old, new, 1)

def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def pixel_art():
    return Image.new("RGBA", (16, 16), (0, 0, 0, 0))

# ---------------------------------------------------------------------------
# Rebuild the kunai and staff as simple shallow 3D extrusions. The front and
# rear faces use a full 16x16 sprite, while the thin edges use 2-pixel strips.
# This removes the old atlas/UV scale mismatch that cropped most of the art.
# ---------------------------------------------------------------------------
im = pixel_art()
d = ImageDraw.Draw(im)
black = (16, 13, 22, 255)
steel = (63, 61, 76, 255)
steel_hi = (171, 157, 177, 255)
red = (146, 8, 39, 255)
red_hi = (255, 40, 82, 255)
gold = (213, 159, 72, 255)
gold_hi = (255, 221, 139, 255)
d.polygon([(8, 0), (11, 4), (10, 8), (9, 9), (7, 9), (6, 8), (5, 4)], fill=steel)
d.line([(8, 1), (10, 4), (9, 7)], fill=steel_hi, width=1)
d.line([(8, 2), (8, 7)], fill=red_hi, width=1)
d.point((8, 3), fill=(255, 180, 193, 255))
d.line((6, 7, 7, 9), fill=black)
d.line((10, 7, 9, 9), fill=black)
d.polygon([(3, 8), (13, 8), (12, 10), (4, 10)], fill=black)
d.line((3, 8, 13, 8), fill=gold_hi)
d.line((4, 9, 12, 9), fill=gold)
d.rectangle((7, 10, 9, 13), fill=black)
d.line((7, 10, 7, 13), fill=steel_hi)
d.line((8, 10, 8, 13), fill=red_hi)
d.line((9, 10, 9, 13), fill=steel)
d.line((7, 11, 9, 11), fill=gold)
d.line((7, 13, 9, 13), fill=gold_hi)
d.rectangle((7, 14, 9, 14), fill=gold)
d.point((8, 14), fill=red_hi)
d.point((8, 15), fill=steel_hi)
path = ASSETS / "textures/item/rift_kunai.png"
path.parent.mkdir(parents=True, exist_ok=True)
im.save(path)

im = pixel_art()
d = ImageDraw.Draw(im)
black = (17, 12, 23, 255)
iron = (54, 45, 59, 255)
iron_hi = (134, 108, 121, 255)
gold = (218, 164, 77, 255)
gold_hi = (255, 226, 145, 255)
red = (155, 7, 43, 255)
red_hi = (255, 39, 83, 255)
hot = (255, 157, 177, 255)
d.rectangle((7, 4, 9, 15), fill=black)
d.line((7, 5, 7, 14), fill=iron_hi)
d.line((8, 5, 8, 14), fill=red_hi)
d.line((9, 5, 9, 14), fill=iron)
d.rectangle((6, 12, 10, 13), fill=gold)
d.line((6, 12, 10, 12), fill=gold_hi)
d.rectangle((7, 8, 9, 9), fill=iron)
d.line((7, 8, 9, 8), fill=gold_hi)
d.rectangle((7, 14, 9, 15), fill=iron)
d.line((7, 14, 9, 14), fill=gold)
d.polygon([(8, 0), (11, 2), (10, 5), (8, 7), (6, 5), (5, 2)], fill=iron)
d.line((8, 0, 8, 6), fill=iron_hi)
d.polygon([(8, 1), (10, 2), (9, 5), (8, 6), (7, 5), (6, 2)], fill=red)
d.line((8, 1, 8, 5), fill=hot)
d.line((6, 2, 4, 4), fill=gold)
d.line((10, 2, 12, 4), fill=gold)
d.line((4, 4, 6, 5), fill=gold_hi)
d.line((12, 4, 10, 5), fill=gold_hi)
d.point((8, 2), fill=(255, 226, 230, 255))
(ASSETS / "textures/item/rift_staff.png").parent.mkdir(parents=True, exist_ok=True)
im.save(ASSETS / "textures/item/rift_staff.png")

def sprite_model(texture_id: str, display: dict, start, end) -> dict:
    faces = {
        "north": {"uv": [0, 0, 16, 16], "texture": "#layer0"},
        "south": {"uv": [0, 0, 16, 16], "texture": "#layer0"},
        "east":  {"uv": [0, 0, 2, 16], "texture": "#layer0"},
        "west":  {"uv": [0, 0, 2, 16], "texture": "#layer0"},
        "up":    {"uv": [0, 0, 16, 2], "texture": "#layer0"},
        "down":  {"uv": [0, 0, 16, 2], "texture": "#layer0"},
    }
    return {
        "parent": "minecraft:item/handheld",
        "textures": {"layer0": f"riftlord:item/{texture_id}"},
        "display": display,
        "elements": [{"from": start, "to": end, "faces": faces}],
    }

kunai_display = {
    "thirdperson_righthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.0], "scale": [0.85, 0.85, 0.85]},
    "thirdperson_lefthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.0], "scale": [0.85, 0.85, 0.85]},
    "firstperson_righthand": {"rotation": [0, -90, 18], "translation": [1.1, 2.4, 1.1], "scale": [0.78, 0.78, 0.78]},
    "firstperson_lefthand": {"rotation": [0, 90, -18], "translation": [1.1, 2.4, 1.1], "scale": [0.78, 0.78, 0.78]},
    "gui": {"rotation": [20, 135, 0], "scale": [0.95, 0.95, 0.95]},
    "ground": {"translation": [0, 2, 0], "scale": [0.72, 0.72, 0.72]},
    "fixed": {"scale": [0.72, 0.72, 0.72]},
}
staff_display = {
    "thirdperson_righthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.25], "scale": [0.72, 0.72, 0.72]},
    "thirdperson_lefthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.25], "scale": [0.72, 0.72, 0.72]},
    "firstperson_righthand": {"rotation": [0, -90, 18], "translation": [1.0, 2.8, 1.0], "scale": [0.66, 0.66, 0.66]},
    "firstperson_lefthand": {"rotation": [0, 90, -18], "translation": [1.0, 2.8, 1.0], "scale": [0.66, 0.66, 0.66]},
    "gui": {"rotation": [22, 135, 0], "translation": [0, 0, 0], "scale": [0.78, 0.78, 0.78]},
    "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.58, 0.58, 0.58]},
    "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.7, 0.7, 0.7]},
}
write_json(ASSETS / "models/item/rift_kunai.json",
           sprite_model("rift_kunai", kunai_display, [2, 0, 7], [14, 16, 9]))
write_json(ASSETS / "models/item/rift_staff.json",
           sprite_model("rift_staff", staff_display, [2, -3, 7], [14, 19, 9]))

# ---------------------------------------------------------------------------
# Furnace textures and blockstate orientation. The old state rotations were
# exactly the reverse of the vanilla FurnaceBlock/orientable convention.
# ---------------------------------------------------------------------------
def draw_refinery_front(lit: bool) -> Image.Image:
    im = pixel_art()
    d = ImageDraw.Draw(im)
    iron0 = (13, 12, 19, 255)
    iron1 = (31, 26, 36, 255)
    iron2 = (65, 53, 65, 255)
    iron3 = (110, 93, 102, 255)
    red0 = (62, 5, 26, 255)
    red1 = (147, 8, 43, 255)
    red2 = (232, 21, 64, 255)
    hot = (255, 76, 108, 255)
    ember = (255, 173, 100, 255) if lit else (202, 59, 66, 255)
    d.rectangle((0, 0, 15, 15), fill=iron0)
    d.rectangle((1, 1, 14, 14), fill=iron2)
    d.rectangle((2, 2, 13, 13), fill=iron0, outline=iron3)
    d.rectangle((3, 3, 12, 12), fill=iron1)
    for x, y in ((2, 2), (13, 2), (2, 13), (13, 13)):
        d.point((x, y), fill=(205, 184, 171, 255))
    d.rectangle((4, 4, 11, 11), fill=red0)
    d.rectangle((5, 5, 10, 10), outline=red1, fill=iron0)
    d.rectangle((6, 6, 9, 9), fill=red0 if not lit else red1)
    d.line((7, 6, 7, 9), fill=red2 if lit else red1)
    d.line((8, 6, 8, 9), fill=hot if lit else red2)
    d.line((9, 6, 9, 9), fill=red2 if lit else red1)
    d.line((6, 8, 9, 8), fill=ember)
    if lit:
        d.point((8, 7), fill=(255, 232, 177, 255))
        d.line((5, 5, 10, 5), fill=hot)
    else:
        d.point((8, 7), fill=red2)
    d.line((4, 11, 11, 11), fill=iron3)
    d.rectangle((7, 12, 8, 13), fill=(208, 153, 72, 255))
    d.line((5, 1, 10, 1), fill=iron3)
    d.point((4, 2), fill=iron3)
    d.point((11, 2), fill=iron3)
    d.line((5, 14, 10, 14), fill=iron3)
    return im

def draw_refinery_side() -> Image.Image:
    im = pixel_art()
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 15, 15), fill=(18, 14, 23, 255))
    d.rectangle((1, 1, 14, 14), fill=(38, 31, 42, 255))
    d.rectangle((2, 2, 13, 13), fill=(22, 17, 27, 255))
    d.rectangle((3, 2, 12, 13), fill=(53, 36, 48, 255))
    d.line((1, 1, 14, 1), fill=(121, 102, 111, 255))
    d.line((1, 14, 14, 14), fill=(8, 7, 12, 255))
    d.rectangle((5, 3, 10, 12), fill=(22, 15, 24, 255))
    d.line((6, 4, 6, 11), fill=(151, 9, 47, 255))
    d.line((9, 4, 9, 11), fill=(88, 8, 37, 255))
    d.line((7, 5, 8, 10), fill=(225, 22, 64, 255))
    d.line((4, 4, 4, 11), fill=(104, 85, 95, 255))
    d.line((11, 4, 11, 11), fill=(104, 85, 95, 255))
    for x, y in ((2, 3), (13, 3), (2, 12), (13, 12)):
        d.point((x, y), fill=(190, 160, 108, 255))
    return im

def draw_refinery_top() -> Image.Image:
    im = pixel_art()
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 15, 15), fill=(15, 12, 20, 255))
    d.rectangle((1, 1, 14, 14), fill=(58, 47, 60, 255))
    d.rectangle((2, 2, 13, 13), fill=(24, 18, 28, 255))
    d.rectangle((3, 3, 12, 12), outline=(111, 91, 103, 255))
    d.rectangle((5, 5, 10, 10), fill=(54, 6, 28, 255))
    d.rectangle((6, 6, 9, 9), fill=(149, 7, 42, 255))
    d.line((7, 6, 7, 9), fill=(255, 47, 88, 255))
    d.line((8, 6, 8, 9), fill=(255, 111, 132, 255))
    d.line((9, 6, 9, 9), fill=(255, 47, 88, 255))
    d.line((4, 7, 4, 8), fill=(131, 109, 119, 255))
    d.line((11, 7, 11, 8), fill=(131, 109, 119, 255))
    for x, y in ((2, 2), (13, 2), (2, 13), (13, 13)):
        d.point((x, y), fill=(201, 168, 105, 255))
    return im

for name, image in (
    ("netherite_refinery_front.png", draw_refinery_front(False)),
    ("netherite_refinery_front_on.png", draw_refinery_front(True)),
    ("netherite_refinery_side.png", draw_refinery_side()),
    ("netherite_refinery_top.png", draw_refinery_top()),
):
    out = ASSETS / "textures/block" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    image.save(out)

variants = {}
for facing, rotation in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
    for lit in (False, True):
        key = f"facing={facing},lit={str(lit).lower()}"
        entry = {"model": "riftlord:block/netherite_refinery_on" if lit
                 else "riftlord:block/netherite_refinery"}
        if rotation:
            entry["y"] = rotation
        variants[key] = entry
write_json(ASSETS / "blockstates/netherite_refinery.json", {"variants": variants})
write_json(ASSETS / "models/block/netherite_refinery.json", {
    "parent": "minecraft:block/orientable",
    "textures": {
        "top": "riftlord:block/netherite_refinery_top",
        "side": "riftlord:block/netherite_refinery_side",
        "front": "riftlord:block/netherite_refinery_front",
        "particle": "riftlord:block/netherite_refinery_side",
    },
})
write_json(ASSETS / "models/block/netherite_refinery_on.json", {
    "parent": "minecraft:block/orientable",
    "textures": {
        "top": "riftlord:block/netherite_refinery_top",
        "side": "riftlord:block/netherite_refinery_side",
        "front": "riftlord:block/netherite_refinery_front_on",
        "particle": "riftlord:block/netherite_refinery_side",
    },
})
write_json(ASSETS / "models/item/netherite_refinery.json", {
    "parent": "riftlord:block/netherite_refinery",
})

# ---------------------------------------------------------------------------
# Armor: attach each custom mesh by applying the animated player's part matrix
# directly, rather than copying the matrix into an otherwise detached model.
# ---------------------------------------------------------------------------
armor_path = JAVA / "BloodMonarchArmorLayer.java"
armor = armor_path.read_text(encoding="utf-8")
old_bind = """    private static void bindTo(ModelPart custom, ModelPart playerPart) {
        custom.copyFrom(playerPart);
        custom.getAllParts().forEach(child -> {
            if (child != custom) {
                child.xRot = 0.0F;
                child.yRot = 0.0F;
                child.zRot = 0.0F;
            }
        });
    }"""
new_bind = """    private static void renderAttached(PoseStack poseStack, MultiBufferSource buffer, int packedLight,
                                       ModelPart anchor, ModelPart geometry, ModelPart glow) {
        poseStack.pushPose();
        anchor.translateAndRotate(poseStack);
        geometry.render(poseStack, buffer.getBuffer(RenderType.entityCutoutNoCull(GEOMETRY_TEXTURE)),
                packedLight, OverlayTexture.NO_OVERLAY);
        glow.render(poseStack, buffer.getBuffer(RenderType.eyes(GLOW_TEXTURE)),
                0x00F000F0, OverlayTexture.NO_OVERLAY);
        poseStack.popPose();
    }"""
armor = replace_once(armor, old_bind, new_bind, "armor parent transform helper")
armor = replace_once(armor,
    """            bindTo(headGeometry, getParentModel().head);
            bindTo(headGlow, getParentModel().head);
            headGeometry.render(poseStack, buffer.getBuffer(RenderType.entityCutoutNoCull(GEOMETRY_TEXTURE)),
                    packedLight, OverlayTexture.NO_OVERLAY);
            headGlow.render(poseStack, buffer.getBuffer(RenderType.eyes(GLOW_TEXTURE)),
                    0x00F000F0, OverlayTexture.NO_OVERLAY);""",
    "            renderAttached(poseStack, buffer, packedLight, getParentModel().head, headGeometry, headGlow);",
    "helmet attachment render")
armor = replace_once(armor,
    """            bindTo(bodyGeometry, getParentModel().body);
            bindTo(bodyGlow, getParentModel().body);
            bodyGeometry.render(poseStack, buffer.getBuffer(RenderType.entityCutoutNoCull(GEOMETRY_TEXTURE)),
                    packedLight, OverlayTexture.NO_OVERLAY);
            bodyGlow.render(poseStack, buffer.getBuffer(RenderType.eyes(GLOW_TEXTURE)),
                    0x00F000F0, OverlayTexture.NO_OVERLAY);""",
    "            renderAttached(poseStack, buffer, packedLight, getParentModel().body, bodyGeometry, bodyGlow);",
    "chest attachment render")
armor = replace_once(armor,
    """        bindTo(armGeometry, playerArm);
        bindTo(armGlow, playerArm);
        armGeometry.render(poseStack, buffer.getBuffer(RenderType.entityCutoutNoCull(GEOMETRY_TEXTURE)),
                packedLight, OverlayTexture.NO_OVERLAY);
        armGlow.render(poseStack, buffer.getBuffer(RenderType.eyes(GLOW_TEXTURE)),
                0x00F000F0, OverlayTexture.NO_OVERLAY);""",
    "        renderAttached(poseStack, buffer, packedLight, playerArm, armGeometry, armGlow);",
    "arm attachment render")
armor = replace_once(armor,
    """        bindTo(legGeometry, playerLeg);
        bindTo(legGlow, playerLeg);
        legGeometry.render(poseStack, buffer.getBuffer(RenderType.entityCutoutNoCull(GEOMETRY_TEXTURE)),
                packedLight, OverlayTexture.NO_OVERLAY);
        legGlow.render(poseStack, buffer.getBuffer(RenderType.eyes(GLOW_TEXTURE)),
                0x00F000F0, OverlayTexture.NO_OVERLAY);""",
    "        renderAttached(poseStack, buffer, packedLight, playerLeg, legGeometry, legGlow);",
    "leg attachment render")
armor = replace_once(armor,
    """        bindTo(bootGeometry, playerLeg);
        bindTo(bootGlow, playerLeg);
        bootGeometry.render(poseStack, buffer.getBuffer(RenderType.entityCutoutNoCull(GEOMETRY_TEXTURE)),
                packedLight, OverlayTexture.NO_OVERLAY);
        bootGlow.render(poseStack, buffer.getBuffer(RenderType.eyes(GLOW_TEXTURE)),
                0x00F000F0, OverlayTexture.NO_OVERLAY);""",
    "        renderAttached(poseStack, buffer, packedLight, playerLeg, bootGeometry, bootGlow);",
    "boot attachment render")
if "bindTo(" in armor:
    raise SystemExit("Armor renderer still contains detached bindTo calls.")
armor_path.write_text(armor, encoding="utf-8")

# Correct cave/structure kunai returns: search around the hit point's Y,
# not the overworld surface height.
manager_path = JAVA / "RiftKunaiManager.java"
manager = manager_path.read_text(encoding="utf-8")
manager = replace_once(manager,
    """                    int surfaceY = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, column).getY();
                    for (int dy : heights) {
                        BlockPos feet = new BlockPos(column.getX(), surfaceY + dy, column.getZ());""",
    """                    int targetY = origin.getY();
                    for (int dy : heights) {
                        BlockPos feet = new BlockPos(column.getX(), targetY + dy, column.getZ());""",
    "kunai destination height search")
manager = manager.replace("import net.minecraft.world.level.levelgen.Heightmap;\n", "")
manager_path.write_text(manager, encoding="utf-8")

# Keep spawn-egg Stalkers until their own 4–5 minute expiry, even at distance.
mobs_path = JAVA / "RiftMobs.java"
mobs = mobs_path.read_text(encoding="utf-8")
stalker_start = mobs.index("    static final class RiftStalker extends Monster {")
stalker_ai = mobs.index("        @Override public void aiStep() {", stalker_start)
if "removeWhenFarAway" not in mobs[stalker_start:stalker_ai]:
    mobs = mobs[:stalker_ai] + """        @Override public boolean removeWhenFarAway(double distanceToClosestPlayer) {
            return false;
        }

""" + mobs[stalker_ai:]
mobs_path.write_text(mobs, encoding="utf-8")

# ---------------------------------------------------------------------------
# Spawn egg for the Stalker (registry + creative tab + standard egg model).
# ---------------------------------------------------------------------------
rift_lord_path = JAVA / "RiftLord.java"
rift_lord = rift_lord_path.read_text(encoding="utf-8")
if "RIFT_STALKER_SPAWN_EGG" not in rift_lord:
    egg_pattern = re.compile(
        r'(    static final DeferredHolder<Item, Item> FALLEN_BLADE_SPAWN_EGG = ITEMS\.register\("fallen_blade_spawn_egg",\s*\n'
        r'\s*\(\) -> new SpawnEggItem\(FALLEN_BLADE\.get\(\),[^;]+;\s*\n)'
    )
    match = egg_pattern.search(rift_lord)
    if not match:
        raise SystemExit("Could not locate Fallen Blade spawn egg declaration.")
    stalker_egg = (
        match.group(1)
        + '    static final DeferredHolder<Item, Item> RIFT_STALKER_SPAWN_EGG = ITEMS.register("rift_stalker_spawn_egg",\n'
        + '            () -> new SpawnEggItem(RIFT_STALKER.get(), 0x160D20, 0xF32B68, new Item.Properties()));\n'
    )
    rift_lord = rift_lord[:match.start()] + stalker_egg + rift_lord[match.end():]
if "out.accept(RIFT_STALKER_SPAWN_EGG.get());" not in rift_lord:
    rift_lord = replace_once(rift_lord,
        "                    out.accept(FALLEN_BLADE_SPAWN_EGG.get());",
        "                    out.accept(FALLEN_BLADE_SPAWN_EGG.get());\n"
        "                    out.accept(RIFT_STALKER_SPAWN_EGG.get());",
        "Stalker spawn egg creative tab entry")
rift_lord_path.write_text(rift_lord, encoding="utf-8")
write_json(ASSETS / "models/item/rift_stalker_spawn_egg.json", {
    "parent": "minecraft:item/template_spawn_egg",
})
for locale, name in (("ru_ru.json", "Яйцо призыва Искажённого скитальца"),
                     ("en_us.json", "Twisted Stalker Spawn Egg")):
    lang = ASSETS / "lang" / locale
    data = json.loads(lang.read_text(encoding="utf-8"))
    data["item.riftlord.rift_stalker_spawn_egg"] = name
    lang.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# ---------------------------------------------------------------------------
# Static audit: every mod model and blockstate reference must resolve to an
# actual file; every JSON must parse; UVs must fit the matching sprite atlases.
# ---------------------------------------------------------------------------
for path in ASSETS.rglob("*.json"):
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise SystemExit(f"Invalid JSON resource {path}: {exc}")

def resolve_model(model_id: str, owner: Path) -> None:
    namespace, separator, location = model_id.partition(":")
    if not separator:
        namespace, location = "minecraft", model_id
    if namespace != "riftlord":
        return
    candidate = ASSETS / "models" / (location + ".json")
    if not candidate.exists():
        raise SystemExit(f"{owner}: missing model reference {model_id} ({candidate}).")

def resolve_texture(texture_id: str, owner: Path) -> None:
    if texture_id.startswith("#"):
        return
    namespace, separator, location = texture_id.partition(":")
    if not separator:
        namespace, location = "minecraft", texture_id
    if namespace != "riftlord":
        return
    candidate = ASSETS / "textures" / (location + ".png")
    if not candidate.exists():
        raise SystemExit(f"{owner}: missing texture reference {texture_id} ({candidate}).")

def walk_blockstate(value, owner: Path) -> None:
    if isinstance(value, dict):
        model_id = value.get("model")
        if isinstance(model_id, str):
            resolve_model(model_id, owner)
        for child in value.values():
            walk_blockstate(child, owner)
    elif isinstance(value, list):
        for child in value:
            walk_blockstate(child, owner)

for path in (ASSETS / "models").rglob("*.json"):
    model = json.loads(path.read_text(encoding="utf-8"))
    parent = model.get("parent")
    if isinstance(parent, str):
        resolve_model(parent, path)
    for texture_id in model.get("textures", {}).values():
        if isinstance(texture_id, str):
            resolve_texture(texture_id, path)

for path in (ASSETS / "blockstates").rglob("*.json"):
    walk_blockstate(json.loads(path.read_text(encoding="utf-8")), path)

for path in (RES / "data/riftlord").rglob("*.json"):
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise SystemExit(f"Invalid mod data JSON {path}: {exc}")

for model_name in ("rift_kunai", "rift_staff"):
    model_path = ASSETS / f"models/item/{model_name}.json"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    texture_path = ASSETS / f"textures/item/{model_name}.png"
    with Image.open(texture_path) as atlas:
        width, height = atlas.size
    if (width, height) != (16, 16):
        raise SystemExit(f"{texture_path}: expected 16x16, found {width}x{height}.")
    if len(model.get("elements", [])) != 1:
        raise SystemExit(f"{model_path}: expected one extruded sprite element.")
    for face_name, face in model["elements"][0]["faces"].items():
        uv = face.get("uv")
        if not uv or min(uv) < 0 or max(uv[0], uv[2]) > width or max(uv[1], uv[3]) > height:
            raise SystemExit(f"{model_path}: invalid {face_name} UV {uv} for {width}x{height} atlas.")

blockstate = json.loads((ASSETS / "blockstates/netherite_refinery.json").read_text(encoding="utf-8"))
expected = {f"facing={facing},lit={str(lit).lower()}"
            for facing in ("north", "east", "south", "west") for lit in (False, True)}
if set(blockstate.get("variants", {})) != expected:
    raise SystemExit("Crimson Furnace blockstate lacks a facing/lit combination.")
expected_rotations = {"north": 0, "east": 90, "south": 180, "west": 270}
for facing, rotation in expected_rotations.items():
    state = blockstate["variants"][f"facing={facing},lit=false"]
    if state.get("y", 0) != rotation:
        raise SystemExit(f"Crimson Furnace {facing} rotation should be {rotation} degrees.")

checks = {
    "RiftLord.java": ["RIFT_STALKER_SPAWN_EGG", "out.accept(RIFT_STALKER_SPAWN_EGG.get())"],
    "Client.java": ["StalkerRenderer::new", "StalkerModel.LAYER"],
    "RiftStalkerManager.java": ["APPEAR_CHANCE = 0.12F", "CORE_DROP_CHANCE = 0.33F"],
    "RiftMobs.java": ["LIFETIME_MIN_TICKS = 4 * 60 * 20", "remainingLifetime <= 0", "removeWhenFarAway"],
    "RiftKunaiManager.java": ["targetY = origin.getY()", "COOLDOWN_UNTIL.put(id, now + 100L)"],
    "BloodMonarchArmorLayer.java": ["anchor.translateAndRotate(poseStack)", "renderAttached(poseStack"],
    "RiftRefineryBlock.java": ["extends FurnaceBlock"],
    "RiftRefineryBlockEntity.java": ["return new FurnaceMenu(id, inventory, this, dataAccess);"],
}
for filename, required in checks.items():
    source = (JAVA / filename).read_text(encoding="utf-8")
    for marker in required:
        if marker not in source:
            raise SystemExit(f"Code audit: {filename} missing {marker!r}.")

ru = json.loads((ASSETS / "lang/ru_ru.json").read_text(encoding="utf-8"))
if "item.riftlord.rift_stalker_spawn_egg" not in ru:
    raise SystemExit("Stalker spawn egg translation is missing.")
if not (ASSETS / "models/item/rift_stalker_spawn_egg.json").exists():
    raise SystemExit("Stalker spawn egg model is missing.")

print("Asset/code audit passed: model and texture references resolve, JSON parses, UVs fit atlases,")
print("Furnace facing is correct, armor parts inherit animated player transforms, and Stalker egg is registered.")
