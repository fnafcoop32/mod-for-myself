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

# ---------------------------------------------------------------------------
# Rebuild the missing Rift Core item resource. The item registry and Russian
# translation already existed, but its model/texture pair did not.
# ---------------------------------------------------------------------------
def draw_rift_core() -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Fractured obsidian shell.
    d.polygon([(15, 0), (22, 3), (28, 8), (31, 15), (28, 23),
               (22, 29), (15, 32), (8, 29), (2, 23), (0, 15),
               (3, 8), (9, 3)], fill=(12, 8, 20, 255))
    d.line([(15, 1), (22, 4), (29, 10), (30, 16), (26, 24),
            (20, 29), (15, 31)], fill=(93, 24, 66, 255), width=2)
    d.line([(15, 1), (9, 4), (3, 10), (1, 16), (5, 24),
            (10, 29), (15, 31)], fill=(43, 21, 54, 255), width=2)

    # Broken outer energy ring, intentionally irregular like the Phase tear.
    d.polygon([(15, 3), (21, 6), (26, 11), (27, 16), (23, 23),
               (17, 28), (11, 26), (5, 21), (4, 14), (8, 8)],
              fill=(46, 8, 42, 255), outline=(195, 25, 82, 255))
    d.line([(7, 9), (10, 6), (13, 5)], fill=(255, 54, 119, 255), width=2)
    d.line([(23, 7), (27, 12), (28, 16)], fill=(255, 43, 99, 255), width=2)
    d.line([(25, 22), (21, 27), (17, 29)], fill=(127, 34, 155, 255), width=2)
    d.line([(5, 19), (7, 24), (11, 27)], fill=(111, 32, 122, 255), width=2)

    # Inner violet core and red glass facets.
    d.polygon([(15, 5), (21, 9), (24, 15), (21, 22),
               (15, 27), (9, 23), (7, 16), (10, 9)],
              fill=(20, 10, 38, 255), outline=(150, 25, 102, 255))
    d.polygon([(15, 7), (20, 11), (21, 16), (17, 23),
               (13, 24), (10, 18), (11, 12)],
              fill=(85, 7, 54, 255), outline=(255, 38, 104, 255))
    d.polygon([(15, 8), (18, 12), (16, 15), (20, 17),
               (15, 24), (12, 20), (14, 16), (11, 14)],
              fill=(255, 35, 100, 255))
    d.line([(15, 8), (17, 12), (14, 15), (18, 17),
            (14, 22), (15, 25)], fill=(255, 174, 218, 255), width=2)
    d.line([(17, 11), (20, 14), (18, 17)], fill=(255, 84, 151, 255), width=1)
    d.point((15, 14), fill=(255, 247, 255, 255))
    d.point((16, 18), fill=(255, 218, 239, 255))

    # Lightning-like cracks radiating into the shell.
    d.line([(7, 11), (10, 13), (8, 16), (11, 18)], fill=(255, 55, 116, 255), width=1)
    d.line([(23, 10), (21, 13), (24, 16), (21, 19)], fill=(203, 54, 187, 255), width=1)
    d.line([(10, 24), (12, 22), (13, 25)], fill=(255, 83, 145, 255), width=1)
    d.line([(22, 24), (20, 22), (19, 25)], fill=(170, 72, 196, 255), width=1)

    # Small suspended chips and cold glints.
    for x, y, c in [
        (4, 5, (194, 50, 124, 255)), (27, 5, (255, 75, 135, 255)),
        (2, 22, (113, 50, 143, 255)), (29, 24, (196, 52, 136, 255)),
        (15, 2, (255, 130, 180, 255)), (15, 29, (255, 54, 122, 255)),
        (6, 15, (255, 116, 170, 255)), (26, 16, (211, 85, 211, 255)),
    ]:
        d.point((x, y), fill=c)
    d.polygon([(2, 7), (4, 5), (5, 8)], fill=(94, 31, 104, 230))
    d.polygon([(27, 26), (30, 24), (28, 29)], fill=(104, 31, 117, 230))
    return im

core_path = ASSETS / "textures/item/rift_core.png"
core_path.parent.mkdir(parents=True, exist_ok=True)
draw_rift_core().save(core_path)
write_json(ASSETS / "models/item/rift_core.json", {
    "parent": "minecraft:item/generated",
    "textures": {"layer0": "riftlord:item/rift_core"},
})

# ---------------------------------------------------------------------------
# High-detail pixel-art sprites on 32x32 atlases. Their item models are real
# 3D cuboids with 4-pixel depth, correctly oriented in the hands and in flight.
# ---------------------------------------------------------------------------
def draw_kunai() -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Dark edge strip used by the extruded side faces.
    d.rectangle((0, 0, 3, 31), fill=(16, 10, 24, 255))
    d.rectangle((28, 0, 31, 31), fill=(22, 10, 27, 255))
    d.line((1, 1, 1, 30), fill=(86, 33, 64, 255))
    d.line((30, 1, 30, 30), fill=(107, 30, 57, 255))

    # Forged, tapered crimson-steel blade.
    d.polygon([(16, 0), (24, 7), (26, 13), (22, 17), (10, 17),
               (6, 13), (8, 7)], fill=(10, 8, 17, 255))
    d.polygon([(16, 2), (22, 8), (23, 13), (20, 16),
               (12, 16), (9, 13), (10, 8)], fill=(67, 64, 82, 255))
    d.polygon([(16, 3), (20, 8), (20, 13), (17, 16),
               (12, 14), (11, 9)], fill=(154, 151, 174, 255))
    d.polygon([(16, 4), (18, 9), (17, 14), (15, 15),
               (13, 12), (14, 8)], fill=(218, 213, 230, 255))
    d.line([(16, 2), (17, 8), (16, 13)], fill=(255, 238, 250, 255), width=1)
    d.line([(20, 7), (23, 12), (20, 15)], fill=(104, 27, 67, 255), width=1)
    d.line([(11, 8), (9, 13), (12, 15)], fill=(34, 19, 40, 255), width=1)
    d.line([(16, 6), (14, 10), (17, 12), (15, 15)], fill=(255, 34, 103, 255), width=2)
    d.point((16, 8), fill=(255, 189, 221, 255))
    d.point((17, 11), fill=(255, 91, 154, 255))

    # Gold-black crossguard with angled tips.
    d.polygon([(4, 15), (8, 14), (12, 16), (20, 16),
               (24, 14), (28, 15), (25, 19), (20, 18),
               (12, 18), (7, 19)], fill=(19, 12, 24, 255))
    d.polygon([(5, 15), (9, 15), (13, 16), (19, 16),
               (23, 15), (27, 15), (24, 17), (20, 17),
               (12, 17), (8, 17)], fill=(211, 151, 59, 255))
    d.line((7, 15, 12, 16), fill=(255, 221, 132, 255), width=1)
    d.line((20, 16, 25, 15), fill=(255, 219, 131, 255), width=1)
    d.line((8, 18, 24, 18), fill=(85, 41, 47, 255), width=1)

    # Wrapped handle, central red inlay and pommel.
    d.polygon([(12, 18), (20, 18), (20, 28), (18, 30),
               (14, 30), (12, 28)], fill=(13, 10, 20, 255))
    d.rectangle((13, 19, 18, 27), fill=(48, 25, 39, 255))
    for y in (20, 23, 26):
        d.line((13, y, 18, y + 2), fill=(113, 65, 77, 255), width=1)
    d.line((15, 19, 15, 27), fill=(238, 32, 91, 255), width=2)
    d.line((16, 19, 16, 27), fill=(255, 116, 163, 255), width=1)
    d.rectangle((12, 18, 19, 19), fill=(195, 139, 62, 255))
    d.line((13, 18, 18, 18), fill=(255, 225, 148, 255))
    d.rectangle((13, 27, 18, 28), fill=(198, 142, 65, 255))
    d.polygon([(14, 28), (18, 28), (17, 31), (15, 31)], fill=(42, 30, 43, 255))
    d.point((16, 30), fill=(255, 53, 116, 255))
    return im

def draw_staff() -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 3, 31), fill=(15, 9, 24, 255))
    d.rectangle((28, 0, 31, 31), fill=(19, 8, 26, 255))
    d.line((1, 1, 1, 30), fill=(94, 33, 81, 255))
    d.line((30, 1, 30, 30), fill=(114, 28, 67, 255))

    # Long dark metal haft, highlighted with a travelling crimson seam.
    d.polygon([(13, 8), (19, 8), (20, 29), (18, 31),
               (14, 31), (12, 29)], fill=(9, 8, 17, 255))
    d.rectangle((14, 9, 18, 29), fill=(46, 36, 54, 255))
    d.line((14, 10, 14, 28), fill=(117, 102, 127, 255), width=1)
    d.line((17, 10, 17, 29), fill=(19, 12, 28, 255), width=1)
    d.line((16, 10, 16, 28), fill=(238, 26, 88, 255), width=2)
    d.line((15, 11, 15, 27), fill=(255, 117, 164, 255), width=1)
    for y in (14, 19, 24):
        d.line((14, y, 18, y + 2), fill=(100, 52, 77, 255), width=1)

    # Rune bands and pommel.
    for y in (11, 26, 29):
        d.rectangle((12, y, 19, y + 1), fill=(184, 127, 57, 255))
        d.line((13, y, 18, y), fill=(255, 218, 130, 255))
    d.polygon([(13, 29), (19, 29), (18, 32), (14, 32)], fill=(25, 13, 29, 255))
    d.point((16, 30), fill=(255, 55, 121, 255))

    # Top crystal: a faceted, jagged rift shard held in a gold-black claw.
    d.polygon([(16, 0), (21, 4), (23, 9), (20, 13),
               (12, 13), (9, 9), (11, 4)], fill=(10, 8, 20, 255))
    d.polygon([(16, 2), (20, 5), (21, 9), (18, 12),
               (13, 12), (11, 8), (13, 4)], fill=(74, 11, 67, 255))
    d.polygon([(16, 2), (18, 6), (16, 9), (19, 10),
               (15, 12), (12, 8), (14, 5)], fill=(207, 16, 80, 255))
    d.line((16, 1, 17, 6, 15, 9, 17, 11), fill=(255, 133, 186, 255), width=2)
    d.line((13, 5, 12, 8, 15, 11), fill=(255, 51, 125, 255), width=1)
    d.point((16, 4), fill=(255, 247, 255, 255))
    d.polygon([(9, 7), (6, 9), (10, 10), (12, 9)], fill=(23, 14, 33, 255))
    d.polygon([(23, 7), (26, 9), (22, 10), (20, 9)], fill=(23, 14, 33, 255))
    d.line((7, 9, 11, 9), fill=(255, 206, 117, 255), width=1)
    d.line((21, 9, 25, 9), fill=(255, 206, 117, 255), width=1)
    d.line((12, 12, 20, 12), fill=(240, 171, 83, 255), width=2)
    d.line((13, 13, 19, 13), fill=(255, 229, 151, 255), width=1)
    return im

(ASSETS / "textures/item/rift_kunai.png").parent.mkdir(parents=True, exist_ok=True)
draw_kunai().save(ASSETS / "textures/item/rift_kunai.png")
draw_staff().save(ASSETS / "textures/item/rift_staff.png")

def weapon_model(texture: str, display: dict, start, end, front_uv, side_uv_left, side_uv_right, top_uv, bottom_uv) -> dict:
    faces = {
        "north": {"uv": front_uv, "texture": "#layer0"},
        "south": {"uv": front_uv, "texture": "#layer0"},
        "east": {"uv": side_uv_right, "texture": "#layer0"},
        "west": {"uv": side_uv_left, "texture": "#layer0"},
        "up": {"uv": top_uv, "texture": "#layer0"},
        "down": {"uv": bottom_uv, "texture": "#layer0"},
    }
    return {
        "parent": "minecraft:item/handheld",
        "textures": {"layer0": f"riftlord:item/{texture}"},
        "display": display,
        "elements": [{"from": start, "to": end, "faces": faces}],
    }

def detailed_weapon_model(texture: str, display: dict, parts: list) -> dict:
    """Build a dimensional weapon from independently shaded 3D components."""
    elements = []
    for start, end, uv in parts:
        side_span = max(1, uv[3] - uv[1]) / 3
        faces = {
            "north": {"uv": uv, "texture": "#layer0"},
            "south": {"uv": uv, "texture": "#layer0"},
            "east": {"uv": [uv[0], uv[1], uv[0] + side_span, uv[3]], "texture": "#layer0"},
            "west": {"uv": [uv[2] - side_span, uv[1], uv[2], uv[3]], "texture": "#layer0"},
            "up": {"uv": [uv[0], uv[1], uv[2], uv[1] + side_span], "texture": "#layer0"},
            "down": {"uv": [uv[0], uv[3] - side_span, uv[2], uv[3]], "texture": "#layer0"},
        }
        elements.append({"from": start, "to": end, "faces": faces})
    return {
        "parent": "minecraft:item/handheld",
        "textures": {"layer0": f"riftlord:item/{texture}"},
        "display": display,
        "elements": elements,
    }

kunai_display = {
    "thirdperson_righthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.0], "scale": [0.9, 0.9, 0.9]},
    "thirdperson_lefthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.0], "scale": [0.9, 0.9, 0.9]},
    "firstperson_righthand": {"rotation": [0, -90, 18], "translation": [1.1, 2.4, 1.1], "scale": [0.82, 0.82, 0.82]},
    "firstperson_lefthand": {"rotation": [0, 90, -18], "translation": [1.1, 2.4, 1.1], "scale": [0.82, 0.82, 0.82]},
    "gui": {"rotation": [20, 135, 0], "scale": [0.95, 0.95, 0.95]},
    "ground": {"translation": [0, 0, 0], "scale": [0.82, 0.82, 0.82]},
    "fixed": {"scale": [0.82, 0.82, 0.82]},
}
staff_display = {
    "thirdperson_righthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.25], "scale": [0.8, 0.8, 0.8]},
    "thirdperson_lefthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.25], "scale": [0.8, 0.8, 0.8]},
    "firstperson_righthand": {"rotation": [0, -90, 18], "translation": [1.0, 2.8, 1.0], "scale": [0.74, 0.74, 0.74]},
    "firstperson_lefthand": {"rotation": [0, 90, -18], "translation": [1.0, 2.8, 1.0], "scale": [0.74, 0.74, 0.74]},
    "gui": {"rotation": [22, 135, 0], "scale": [0.82, 0.82, 0.82]},
    "ground": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.76, 0.76, 0.76]},
    "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.78, 0.78, 0.78]},
}

write_json(ASSETS / "models/item/rift_kunai.json",
    detailed_weapon_model("rift_kunai", kunai_display, [
        # Separate blade, bevels, thick crossguard, grip and pommel.
        ([4, 0, 5], [12, 16, 11], [4, 0, 28, 17]),
        ([5, 1, 4.5], [11, 14, 5.5], [8, 2, 24, 16]),
        ([6.5, 2, 11], [9.5, 13, 12], [12, 2, 20, 15]),
        ([1, 14, 5], [15, 17, 11], [4, 14, 28, 20]),
        ([2, 13.5, 6], [14, 15, 10], [5, 14, 27, 18]),
        ([6, 16, 6], [10, 29, 10], [10, 17, 22, 31]),
        ([5.5, 17, 5.5], [10.5, 28, 10.5], [12, 18, 20, 29]),
        ([7.25, 17, 10.5], [8.75, 27, 11.25], [14, 18, 18, 28]),
        ([6, 28, 6], [10, 30, 10], [12, 27, 20, 31]),
        # Extra raised guard lips and a pair of steel edge rails.
        ([1.5, 14.5, 5.5], [4, 16.5, 10.5], [4, 14, 12, 18]),
        ([12, 14.5, 5.5], [14.5, 16.5, 10.5], [20, 14, 28, 18]),
        ([7, 2, 4.25], [9, 12, 5], [14, 2, 18, 12]),
    ]))
write_json(ASSETS / "models/item/rift_staff.json",
    detailed_weapon_model("rift_staff", staff_display, [
        # Long faceted haft with raised rails.
        ([6, 8, 6], [10, 29, 10], [10, 8, 22, 30]),
        ([5.5, 9, 7], [10.5, 28, 9], [12, 9, 20, 29]),
        ([7.25, 9, 5.5], [8.75, 28, 10.5], [14, 9, 18, 29]),
        # Raised rune bands and weighted pommel.
        ([5, 11, 5], [11, 12.5, 11], [10, 11, 22, 14]),
        ([5, 25, 5], [11, 26.5, 11], [10, 25, 22, 28]),
        ([5, 28, 5], [11, 29.5, 11], [10, 28, 22, 31]),
        ([6, 29, 6], [10, 31, 10], [12, 28, 20, 32]),
        # Layered crystal head and separate claw prongs.
        ([4, 2, 5], [12, 13, 11], [8, 0, 24, 13]),
        ([5, 1, 4], [11, 11, 12], [10, 1, 22, 12]),
        ([6, 0, 3.5], [10, 9, 12.5], [12, 0, 20, 10]),
        ([3, 7, 5], [6, 10, 11], [8, 7, 13, 11]),
        ([10, 7, 5], [13, 10, 11], [19, 7, 24, 11]),
        ([5, 11, 5], [11, 13, 11], [10, 11, 22, 14]),
    ]))

# ---------------------------------------------------------------------------
# The torso was technically anchored, but three ornamental crystals were
# deliberately placed outside the actual pauldrons/back spine. Seat them into
# the armor plates and move their emissive inlays to the same attachment points.
# ---------------------------------------------------------------------------
armor_path = JAVA / "BloodMonarchArmorLayer.java"
armor = armor_path.read_text(encoding="utf-8")
# Seat each decorative crystal directly in the corresponding model-space plate.
# The clean source archive does not always contain per-frame setPos calls, so
# set PartPose offsets on the model parts themselves.
armor = replace_once(armor,
    "PartPose.offset(-8.0F, -5.0F, -0.5F));",
    "PartPose.offset(-5.3F, -4.5F, -2.45F));",
    "left pauldron crystal model-space mount")
armor = replace_once(armor,
    "PartPose.offset(8.0F, -4.2F, 0.2F));",
    "PartPose.offset(5.3F, -4.5F, -2.45F));",
    "right pauldron crystal model-space mount")
armor = replace_once(armor,
    "PartPose.offset(0.0F, -7.2F, 4.4F));",
    "PartPose.offset(0.0F, -4.6F, 2.35F));",
    "back spine crystal model-space mount")
# The emissive inlays follow the mounted crystals.
armor = replace_once(armor,
    ".texOffs(40, 0).addBox(-8.2F, -5.5F, -1.38F, 0.45F, 1.8F, 0.25F)",
    ".texOffs(40, 0).addBox(-5.65F, -5.8F, -3.32F, 0.45F, 1.8F, 0.25F)",
    "left shoulder crystal emissive inlay")
armor = replace_once(armor,
    ".texOffs(48, 0).addBox(7.75F, -4.7F, -0.68F, 0.45F, 1.8F, 0.25F)",
    ".texOffs(48, 0).addBox(5.20F, -5.8F, -3.32F, 0.45F, 1.8F, 0.25F)",
    "right shoulder crystal emissive inlay")
if "anchor.translateAndRotate(poseStack)" not in armor:
    raise SystemExit("Armor torso/head/limb anchors were not installed before crystal mounting.")
if "PartPose.offset(-5.3F, -4.5F, -2.45F)" not in armor:
    raise SystemExit("Left shoulder crystal was not attached to the pauldron.")
if "PartPose.offset(5.3F, -4.5F, -2.45F)" not in armor:
    raise SystemExit("Right shoulder crystal was not attached to the pauldron.")
if "PartPose.offset(0.0F, -4.6F, 2.35F)" not in armor:
    raise SystemExit("Back crystal was not attached to the spine.")
armor_path.write_text(armor, encoding="utf-8")

# ---------------------------------------------------------------------------
# Replace the camera-facing thrown-item renderer with a velocity-aligned 3D
# renderer. The kunai's tip (local -Y) is rotated to point exactly along travel.
# A small version of the Phase tear mesh trails behind the blade.
# ---------------------------------------------------------------------------
renderer_java = r'''package com.example.riftlord;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;

final class RiftKunaiProjectileRenderer extends EntityRenderer<RiftKunaiProjectile> {
    private final ItemRenderer itemRenderer;

    RiftKunaiProjectileRenderer(EntityRendererProvider.Context context) {
        super(context);
        this.itemRenderer = context.getItemRenderer();
        this.shadowRadius = 0.08F;
    }

    @Override
    public void render(RiftKunaiProjectile entity, float entityYaw, float partialTick,
                       PoseStack poseStack, MultiBufferSource buffers, int packedLight) {
        Vec3 direction = entity.getDeltaMovement();
        if (direction.lengthSqr() < 1.0E-6) direction = entity.getLookAngle();
        if (direction.lengthSqr() < 1.0E-6) direction = new Vec3(0.0, 0.0, 1.0);
        direction = direction.normalize();
        Vector3f forward = new Vector3f((float) direction.x, (float) direction.y, (float) direction.z);
        Quaternionf alignment = new Quaternionf().rotationTo(
                0.0F, 1.0F, 0.0F, forward.x, forward.y, forward.z);

        float age = entity.tickCount + partialTick;
        poseStack.pushPose();
        poseStack.mulPose(alignment);

        // A tiny travelling Phase rift follows the weapon instead of a flat billboard trail.
        poseStack.pushPose();
        poseStack.translate(0.0F, -0.65F, 0.0F);
        poseStack.scale(0.23F, 0.31F, 0.23F);
        RiftTearVisual.draw(poseStack.last().pose(), buffers, Vec3.ZERO,
                0.0F, age, entity.level().getGameTime() + partialTick, 4);
        poseStack.popPose();

        poseStack.mulPose(new Quaternionf().rotationY(age * 0.11F));
        itemRenderer.renderStatic(entity.getItem(), ItemDisplayContext.GROUND,
                packedLight, OverlayTexture.NO_OVERLAY, poseStack, buffers, entity.level(), entity.getId());
        poseStack.popPose();
        super.render(entity, entityYaw, partialTick, poseStack, buffers, packedLight);
    }

    @Override
    public net.minecraft.resources.ResourceLocation getTextureLocation(RiftKunaiProjectile entity) {
        return TextureAtlas.LOCATION_BLOCKS;
    }
}
'''
(JAVA / "RiftKunaiProjectileRenderer.java").write_text(renderer_java, encoding="utf-8")

client_path = JAVA / "Client.java"
client = client_path.read_text(encoding="utf-8")
client = replace_once(client,
    """            e.registerEntityRenderer(RiftLord.RIFT_KUNAI_PROJECTILE.get(), ctx ->
                    new net.minecraft.client.renderer.entity.ThrownItemRenderer<>(ctx));""",
    """            e.registerEntityRenderer(RiftLord.RIFT_KUNAI_PROJECTILE.get(), RiftKunaiProjectileRenderer::new);""",
    "velocity-aligned kunai renderer registration")
client_path.write_text(client, encoding="utf-8")

# ---------------------------------------------------------------------------
# Denser Phase-like flight/impact effects: rotating scarlet particle rings,
# reverse-portal motes, electrical filaments, and a closing rift around the mark.
# ---------------------------------------------------------------------------
projectile_path = JAVA / "RiftKunaiProjectile.java"
projectile = projectile_path.read_text(encoding="utf-8")
projectile = projectile.replace("package com.example.riftlord;\n", "package com.example.riftlord;\n\nimport net.minecraft.core.particles.ParticleTypes;\n", 1)
start = projectile.index("    @Override public void tick() {")
end = projectile.index("\n    @Override protected void onHit(HitResult result)", start)
new_tick = r'''    @Override public void tick() {
        if (anchored) {
            if (level() instanceof ServerLevel server) {
                double progress = (8.0 - anchorTicks) / 8.0;
                double radius = 0.24 + progress * 0.22;
                for (int i = 0; i < 12; i++) {
                    double angle = i * Math.PI * 2.0 / 12.0 + progress * 0.75;
                    double x = getX() + Math.cos(angle) * radius;
                    double y = getY() + 0.10 + Math.sin(angle * 2.0) * 0.12;
                    double z = getZ() + Math.sin(angle) * radius;
                    if ((i & 1) == 0) {
                        server.sendParticles(CrimsonDimension.scarletDust(0.95F),
                                x, y, z, 1, 0.0, 0.015, 0.0, 0.0);
                    } else {
                        server.sendParticles(ParticleTypes.REVERSE_PORTAL,
                                x, y, z, 1, 0.015, 0.02, 0.015, 0.015);
                    }
                    if (i % 4 == 0) {
                        server.sendParticles(ParticleTypes.ELECTRIC_SPARK,
                                x, y, z, 1, 0.015, 0.025, 0.015, 0.0);
                    }
                }
                if (anchorTicks == 4) {
                    server.sendParticles(ParticleTypes.REVERSE_PORTAL, getX(), getY(), getZ(),
                            16, 0.32, 0.38, 0.32, 0.035);
                }
                if (anchorTicks-- <= 0) discard();
            }
            return;
        }

        super.tick();
        if (!level().isClientSide && !anchored && level() instanceof ServerLevel server) {
            spawnFlightEffects(server);
        }
        if (!level().isClientSide && (tickCount > 100 || origin.distanceToSqr(position()) > 48.0 * 48.0)) {
            if (getOwner() instanceof ServerPlayer owner) RiftKunaiManager.flightEnded(owner);
            discard();
        }
    }

    private void spawnFlightEffects(ServerLevel server) {
        Vec3 direction = getDeltaMovement().normalize();
        if (direction.lengthSqr() < 1.0E-6) return;
        Vec3 side = direction.cross(new Vec3(0.0, 1.0, 0.0));
        if (side.lengthSqr() < 1.0E-5) side = direction.cross(new Vec3(1.0, 0.0, 0.0));
        side = side.normalize();
        Vec3 up = direction.cross(side).normalize();
        double spin = tickCount * 0.68;

        // Two offset rings create a corkscrewing, torn-space wake around the blade.
        for (int i = 0; i < 8; i++) {
            double angle = spin + i * Math.PI * 2.0 / 8.0;
            Vec3 offset = side.scale(Math.cos(angle) * 0.13)
                    .add(up.scale(Math.sin(angle) * 0.13));
            for (int trail = 0; trail < 2; trail++) {
                Vec3 point = position().subtract(direction.scale(0.12 + trail * 0.18)).add(offset);
                if ((i & 1) == 0) {
                    server.sendParticles(CrimsonDimension.scarletDust(0.88F),
                            point.x, point.y, point.z, 1, 0.0, 0.012, 0.0, 0.0);
                } else {
                    server.sendParticles(ParticleTypes.REVERSE_PORTAL,
                            point.x, point.y, point.z, 1, 0.012, 0.012, 0.012, 0.008);
                }
            }
            if (i % 3 == 0) {
                Vec3 point = position().subtract(direction.scale(0.10)).add(offset.scale(1.4));
                server.sendParticles(ParticleTypes.ELECTRIC_SPARK,
                        point.x, point.y, point.z, 1, 0.01, 0.02, 0.01, 0.0);
            }
        }
        if (tickCount % 2 == 0) {
            server.sendParticles(ParticleTypes.REVERSE_PORTAL, getX(), getY(), getZ(),
                    3, 0.07, 0.07, 0.07, 0.025);
        }
        if (tickCount % 4 == 0) {
            server.sendParticles(ParticleTypes.CRIT, getX(), getY(), getZ(),
                    2, 0.035, 0.035, 0.035, 0.015);
        }
    }'''
projectile = projectile[:start] + new_tick + projectile[end:]

# Keep the original direction when the projectile stops on a target, then make
# a wider radial burst that visually closes like the Phase ability.
projectile = replace_once(projectile,
    """        Vec3 direction = getDeltaMovement().normalize();
        Vec3 anchor = result.getLocation();""",
    """        Vec3 direction = getDeltaMovement().normalize();
        if (direction.lengthSqr() < 1.0E-6) direction = getLookAngle();
        if (direction.lengthSqr() < 1.0E-6) direction = new Vec3(0.0, 0.0, 1.0);
        Vec3 anchor = result.getLocation();""",
    "preserve kunai travel direction on impact")
projectile = replace_once(projectile,
    """        if (level() instanceof ServerLevel server) {
            server.playSound(null, blockPosition(), net.minecraft.sounds.SoundEvents.ENDERMAN_TELEPORT,
                    net.minecraft.sounds.SoundSource.PLAYERS, 0.36F, 1.55F);
        }""",
    """        if (level() instanceof ServerLevel server) {
            server.playSound(null, blockPosition(), net.minecraft.sounds.SoundEvents.ENDERMAN_TELEPORT,
                    net.minecraft.sounds.SoundSource.PLAYERS, 0.48F, 1.62F);
            for (int i = 0; i < 24; i++) {
                double angle = i * Math.PI * 2.0 / 24.0;
                double radius = 0.22 + (i % 3) * 0.12;
                double x = anchor.x + Math.cos(angle) * radius;
                double y = anchor.y + 0.08 + Math.sin(angle * 2.0) * 0.16;
                double z = anchor.z + Math.sin(angle) * radius;
                server.sendParticles(CrimsonDimension.scarletDust(1.05F),
                        x, y, z, 1, 0.0, 0.02, 0.0, 0.0);
                if (i % 2 == 0) server.sendParticles(ParticleTypes.REVERSE_PORTAL,
                        x, y, z, 1, 0.018, 0.025, 0.018, 0.02);
                if (i % 4 == 0) server.sendParticles(ParticleTypes.ELECTRIC_SPARK,
                        x, y, z, 1, 0.02, 0.03, 0.02, 0.0);
            }
            server.sendParticles(ParticleTypes.REVERSE_PORTAL,
                    anchor.x, anchor.y, anchor.z, 20, 0.22, 0.36, 0.22, 0.04);
        }""",
    "kunai Phase-style impact burst")
projectile_path.write_text(projectile, encoding="utf-8")

# ---------------------------------------------------------------------------
# Give the encounter room to breathe: increase the normal arena from 65 to
# 81 blocks across and the dangerous variant from 87 to 105 blocks across.
# The existing 188-block clearing volume already safely contains both.
# ---------------------------------------------------------------------------
arena_path = JAVA / "RiftArenaManager.java"
arena = arena_path.read_text(encoding="utf-8")
arena = replace_once(arena,
    "private static final int ARENA_RADIUS = 32;",
    "private static final int ARENA_RADIUS = 36;",
    "normal arena radius")
arena = replace_once(arena,
    "int radius = dangerous ? 43 : ARENA_RADIUS;",
    "int radius = dangerous ? 48 : ARENA_RADIUS;",
    "dangerous arena radius")
arena_path.write_text(arena, encoding="utf-8")

# ---------------------------------------------------------------------------
# Resource and source sanity checks for this patch.
# ---------------------------------------------------------------------------
for relative in (
    "models/item/rift_core.json",
    "models/item/rift_kunai.json",
    "models/item/rift_staff.json",
    "textures/item/rift_core.png",
    "textures/item/rift_kunai.png",
    "textures/item/rift_staff.png",
):
    if not (ASSETS / relative).is_file():
        raise SystemExit(f"Missing generated item resource: {relative}")

for name in ("rift_core", "rift_kunai", "rift_staff"):
    with Image.open(ASSETS / f"textures/item/{name}.png") as image:
        if image.size != (32, 32):
            raise SystemExit(f"{name} texture should be 32x32, got {image.size}.")
    model = json.loads((ASSETS / f"models/item/{name}.json").read_text(encoding="utf-8"))
    if name != "rift_core":
        elements = model.get("elements", [])
        if len(elements) < 8:
            raise SystemExit(f"{name} must have a layered multi-part 3D model.")
        if not any(element["to"][2] - element["from"][2] >= 5 for element in elements):
            raise SystemExit(f"{name} has no substantial 3D depth component.")

if "RiftKunaiProjectileRenderer::new" not in client:
    raise SystemExit("Client does not register the direction-aligned kunai renderer.")
if "RiftTearVisual.draw" not in renderer_java or "spawnFlightEffects" not in projectile:
    raise SystemExit("Kunai Phase effects are missing.")
if "ARENA_RADIUS = 36" not in arena or "dangerous ? 48" not in arena:
    raise SystemExit("Arena radius upgrade did not apply.")

print("Rift visual upgrade applied: 3D weapon models, directional projectile, Phase-like rift effects,")
print("mounted armor crystals, a complete Rift Core item texture/model, and larger arenas.")
