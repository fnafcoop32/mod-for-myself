#!/usr/bin/env python3
"""Replace the Rift Staff, Rift Kunai and Rift Scythe assets with native JSON cuboid models and fresh pixel atlases."""
from pathlib import Path
import json
from PIL import Image, ImageDraw

ASSETS = Path("src/main/resources/assets/riftlord")
MODELS = ASSETS / "models/item"
TEXTURES = ASSETS / "textures/item"
ITEMS = ASSETS / "items"
NAMES = ("rift_staff", "rift_kunai", "rift_scythe")

for folder in (MODELS, TEXTURES):
    folder.mkdir(parents=True, exist_ok=True)
    for path in list(folder.iterdir()):
        if path.is_file() and any(path.stem == name or path.stem.startswith(name + "_") for name in NAMES):
            path.unlink()

def draw_tile(draw, x0, base, tile):
    x1 = x0 + 31
    draw.rectangle((x0, 0, x1, 127), fill=base)
    if tile == "obsidian":
        for y in range(5, 128, 13):
            draw.line((x0 + 2, y, x0 + 11, y + 4, x0 + 20, y - 2, x1 - 2, y + 2),
                      fill=(76, 35, 57, 255), width=2)
            draw.line((x0 + 5, y + 3, x1 - 4, y + 3), fill=(18, 12, 25, 255), width=1)
        draw.line((x0 + 15, 0, x0 + 15, 127), fill=(125, 35, 63, 255), width=2)
    elif tile == "steel":
        draw.polygon([(x0 + 2, 0), (x1 - 5, 0), (x1 - 10, 127), (x0 + 8, 127)],
                     fill=(78, 89, 111, 255))
        draw.line((x0 + 5, 0, x0 + 5, 127), fill=(20, 25, 38, 255), width=3)
        draw.line((x0 + 13, 0, x0 + 13, 127), fill=(210, 221, 238, 255), width=3)
        draw.line((x0 + 19, 0, x0 + 19, 127), fill=(128, 144, 169, 255), width=2)
        draw.line((x0 + 25, 0, x0 + 25, 127), fill=(31, 35, 49, 255), width=2)
        for y in (18, 51, 84, 117):
            draw.line((x0 + 3, y, x1 - 3, y + 3), fill=(239, 244, 255, 170), width=1)
    elif tile == "crimson":
        draw.rectangle((x0 + 8, 0, x0 + 23, 127), fill=(80, 5, 28, 255))
        draw.line((x0 + 15, 0, x0 + 11, 24, x0 + 19, 46, x0 + 12, 74,
                   x0 + 19, 98, x0 + 15, 127), fill=(255, 48, 94, 255), width=4)
        draw.line((x0 + 16, 0, x0 + 14, 127), fill=(255, 190, 202, 255), width=1)
        for y in (14, 43, 73, 103):
            draw.polygon([(x0 + 15, y - 5), (x0 + 21, y), (x0 + 15, y + 5),
                          (x0 + 9, y)], fill=(185, 16, 61, 255), outline=(255, 120, 146, 255))
    elif tile == "gold":
        draw.rectangle((x0 + 3, 0, x0 + 28, 127), fill=(87, 47, 21, 255))
        draw.line((x0 + 5, 0, x0 + 5, 127), fill=(248, 198, 112, 255), width=2)
        draw.line((x0 + 12, 0, x0 + 12, 127), fill=(255, 231, 167, 255), width=2)
        draw.line((x0 + 21, 0, x0 + 21, 127), fill=(174, 106, 49, 255), width=3)
        for y in (8, 34, 60, 86, 112):
            draw.line((x0 + 2, y, x0 + 29, y), fill=(255, 218, 147, 255), width=2)
            draw.line((x0 + 2, y + 3, x0 + 29, y + 3), fill=(40, 22, 18, 255), width=1)

def make_texture(name):
    image = Image.new("RGBA", (128, 128), (12, 8, 17, 255))
    draw = ImageDraw.Draw(image)
    palettes = {
        "rift_staff": [
            ((12, 8, 18, 255), "obsidian"),
            ((43, 48, 64, 255), "steel"),
            ((45, 4, 22, 255), "crimson"),
            ((75, 43, 18, 255), "gold"),
        ],
        "rift_kunai": [
            ((14, 9, 20, 255), "obsidian"),
            ((51, 60, 77, 255), "steel"),
            ((63, 5, 25, 255), "crimson"),
            ((76, 45, 20, 255), "gold"),
        ],
        "rift_scythe": [
            ((10, 7, 17, 255), "obsidian"),
            ((48, 57, 75, 255), "steel"),
            ((69, 4, 27, 255), "crimson"),
            ((80, 44, 18, 255), "gold"),
        ],
    }
    for i, (base, tile) in enumerate(palettes[name]):
        draw_tile(draw, i * 32, base, tile)
    # Weapon-specific engraving marks, deliberately kept inside their tile.
    if name == "rift_staff":
        for y in (17, 49, 81, 113):
            draw.polygon([(72, y), (80, y - 7), (88, y), (80, y + 7)],
                         fill=(245, 33, 79, 255), outline=(255, 184, 197, 255))
        draw.line((111, 0, 111, 127), fill=(255, 229, 163, 255), width=2)
    elif name == "rift_kunai":
        draw.line((46, 2, 58, 25, 49, 49, 59, 76, 48, 104, 57, 126),
                  fill=(245, 248, 255, 255), width=3)
        draw.line((78, 0, 77, 127), fill=(255, 58, 101, 255), width=3)
        draw.line((105, 12, 116, 22, 105, 32), fill=(255, 226, 155, 255), width=3)
    else:
        draw.arc((80, 7, 125, 61), 15, 330, fill=(255, 67, 117, 255), width=5)
        draw.line((82, 19, 100, 26, 120, 20), fill=(238, 243, 255, 255), width=3)
        for y in (23, 62, 101):
            draw.polygon([(80, y - 6), (86, y), (80, y + 6), (74, y)],
                         fill=(245, 31, 76, 255), outline=(255, 184, 199, 255))
    path = TEXTURES / f"{name}.png"
    image.save(path)
    with Image.open(path) as check:
        if check.size != (128, 128) or check.mode != "RGBA":
            raise SystemExit(f"{name}: invalid fresh texture atlas")

def cube(start, end, tile, rotation=None):
    # Minecraft block-model UVs are measured on a 16x16 model grid,
    # even when the PNG itself is 128x128. Each 32px atlas tile is 4 UV units.
    u0 = tile * 4.0
    uv = {
        "north": [u0, 0, u0 + 4, 16],
        "south": [u0, 0, u0 + 4, 16],
        "east": [u0 + 1, 0, u0 + 3, 16],
        "west": [u0 + 1, 0, u0 + 3, 16],
        "up": [u0, 6.75, u0 + 4, 9.25],
        "down": [u0, 6.75, u0 + 4, 9.25],
    }
    faces = {face: {"uv": coords, "texture": "#layer0"} for face, coords in uv.items()}
    element = {"from": start, "to": end, "faces": faces, "shade": True}
    if rotation:
        element["rotation"] = rotation
    return element

def display(kind):
    if kind == "rift_staff":
        return {
            "thirdperson_righthand": {"rotation": [-90, 0, 0], "translation": [0, 1.5, -2.4], "scale": [0.82, 0.82, 0.82]},
            "thirdperson_lefthand": {"rotation": [-90, 0, 0], "translation": [0, 1.5, -2.4], "scale": [0.82, 0.82, 0.82]},
            "firstperson_righthand": {"rotation": [0, -90, 18], "translation": [1.0, 2.4, 1.0], "scale": [0.78, 0.78, 0.78]},
            "firstperson_lefthand": {"rotation": [0, 90, -18], "translation": [1.0, 2.4, 1.0], "scale": [0.78, 0.78, 0.78]},
            "gui": {"rotation": [20, 135, 0], "scale": [0.9, 0.9, 0.9]},
            "ground": {"scale": [0.8, 0.8, 0.8]},
            "fixed": {"scale": [0.85, 0.85, 0.85]},
        }
    if kind == "rift_kunai":
        return {
            "thirdperson_righthand": {"rotation": [-90, 0, 0], "translation": [0, 1.5, -2.0], "scale": [0.9, 0.9, 0.9]},
            "thirdperson_lefthand": {"rotation": [-90, 0, 0], "translation": [0, 1.5, -2.0], "scale": [0.9, 0.9, 0.9]},
            "firstperson_righthand": {"rotation": [0, -90, 22], "translation": [1.1, 2.3, 1.0], "scale": [0.85, 0.85, 0.85]},
            "firstperson_lefthand": {"rotation": [0, 90, -22], "translation": [1.1, 2.3, 1.0], "scale": [0.85, 0.85, 0.85]},
            "gui": {"rotation": [20, 135, 0], "scale": [0.95, 0.95, 0.95]},
            "ground": {"scale": [0.85, 0.85, 0.85]},
            "fixed": {"scale": [0.85, 0.85, 0.85]},
        }
    return {
        "thirdperson_righthand": {"rotation": [-90, 0, -35], "translation": [0, 1.5, -2.4], "scale": [0.82, 0.82, 0.82]},
        "thirdperson_lefthand": {"rotation": [-90, 0, 35], "translation": [0, 1.5, -2.4], "scale": [0.82, 0.82, 0.82]},
        "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.0, 2.2, 1.0], "scale": [0.78, 0.78, 0.78]},
        "firstperson_lefthand": {"rotation": [0, 90, -25], "translation": [1.0, 2.2, 1.0], "scale": [0.78, 0.78, 0.78]},
        "gui": {"rotation": [18, 135, 0], "scale": [0.88, 0.88, 0.88]},
        "ground": {"scale": [0.82, 0.82, 0.82]},
        "fixed": {"scale": [0.82, 0.82, 0.82]},
    }

MODELS_DATA = {
    "rift_staff": [
        cube([6.7, 1, 6.7], [9.3, 14.5, 9.3], 0),
        cube([7.25, 1.6, 6.15], [8.75, 14.0, 6.7], 2),
        cube([5.9, 11.8, 5.9], [10.1, 13.4, 10.1], 3),
        cube([6.1, 2.1, 6.1], [9.9, 3.0, 9.9], 3),
        cube([6.1, 12.8, 6.1], [9.9, 13.7, 9.9], 3),
        cube([5.1, 13.0, 5.1], [10.9, 14.6, 10.9], 3),
        cube([5.9, 14.0, 5.9], [10.1, 16.0, 10.1], 2),
        cube([6.8, 14.5, 4.5], [9.2, 16.0, 6.0], 1),
        cube([6.8, 14.5, 10.0], [9.2, 16.0, 11.5], 1),
        cube([5.0, 14.0, 7.0], [6.5, 15.5, 9.0], 3),
        cube([9.5, 14.0, 7.0], [11.0, 15.5, 9.0], 3),
        cube([7.4, 4.0, 6.0], [8.6, 11.0, 6.45], 2),
    ],
    "rift_kunai": [
        cube([6.0, 1.0, 7.0], [10.0, 8.8, 9.0], 1),
        cube([6.7, 1.2, 6.5], [9.3, 8.2, 7.2], 1),
        cube([7.0, 1.2, 9.0], [9.0, 8.4, 9.5], 0),
        cube([5.3, 7.0, 6.7], [10.7, 9.2, 9.3], 1),
        cube([2.0, 8.8, 5.8], [14.0, 10.4, 10.2], 3),
        cube([3.0, 9.2, 6.2], [13.0, 10.0, 9.8], 0),
        cube([6.0, 10.2, 6.0], [10.0, 14.5, 10.0], 0),
        cube([7.1, 10.7, 5.75], [8.9, 14.0, 6.25], 2),
        cube([5.8, 14.0, 5.8], [10.2, 15.2, 10.2], 3),
        cube([6.6, 15.0, 6.6], [9.4, 16.0, 9.4], 2),
    ],
    "rift_scythe": [
        cube([7.0, 4.0, 7.0], [9.0, 16.0, 9.0], 0),
        cube([7.2, 7.0, 6.15], [8.8, 14.5, 6.65], 2),
        cube([5.9, 4.0, 5.9], [10.1, 5.6, 10.1], 3),
        cube([6.7, 2.5, 6.5], [9.3, 4.5, 9.5], 1),
        cube([2.0, 1.2, 6.3], [8.0, 3.0, 9.7], 1,
             {"origin": [8, 4, 8], "axis": "z", "angle": -25}),
        cube([4.5, 2.6, 6.0], [12.5, 5.0, 10.0], 1,
             {"origin": [8, 5, 8], "axis": "z", "angle": 18}),
        cube([8.5, 4.1, 6.0], [15.2, 6.1, 10.0], 1,
             {"origin": [8, 6, 8], "axis": "z", "angle": 40}),
        cube([1.5, 1.7, 6.1], [10.5, 2.2, 9.9], 2,
             {"origin": [8, 4, 8], "axis": "z", "angle": -25}),
        cube([5.5, 3.9, 5.9], [13.5, 4.4, 10.1], 2,
             {"origin": [8, 5, 8], "axis": "z", "angle": 18}),
        cube([9.0, 5.3, 5.9], [15.5, 5.8, 10.1], 2,
             {"origin": [8, 6, 8], "axis": "z", "angle": 40}),
        cube([5.5, 10.5, 5.5], [10.5, 12.0, 10.5], 3),
        cube([6.6, 14.8, 6.6], [9.4, 16.0, 9.4], 3),
    ],
}

for name in NAMES:
    make_texture(name)
    model = {
        "parent": "minecraft:item/handheld",
        "textures": {"layer0": f"riftlord:item/{name}"},
        "display": display(name),
        "elements": MODELS_DATA[name],
    }
    model_path = MODELS / f"{name}.json"
    model_path.parent.mkdir(parents=True, exist_ok=True)
    model_path.write_text(json.dumps(model, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    item_path = ITEMS / f"{name}.json"
    item_path.parent.mkdir(parents=True, exist_ok=True)
    item_path.write_text(json.dumps({
        "model": {"type": "minecraft:model", "model": f"riftlord:item/{name}"}
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Assertions: no OBJ loader references or stale meshes/textures remain.
for name in NAMES:
    model_path = MODELS / f"{name}.json"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    if model.get("parent") != "minecraft:item/handheld" or len(model.get("elements", [])) < 8:
        raise SystemExit(f"{name}: fresh native 3D cuboid model was not written.")
    for element in model["elements"]:
        for face in element.get("faces", {}).values():
            if face.get("texture") != "#layer0":
                raise SystemExit(f"{name}: a face references a missing texture slot.")
            uv = face.get("uv", [])
            if len(uv) != 4 or min(uv) < 0 or max(uv) > 16:
                raise SystemExit(f"{name}: invalid UV coordinates {uv}.")
    texture = TEXTURES / f"{name}.png"
    with Image.open(texture) as image:
        if image.size != (128, 128) or image.mode != "RGBA":
            raise SystemExit(f"{name}: texture must be a new 128x128 RGBA image.")
    for extension in (".obj", ".mtl"):
        if (MODELS / f"{name}{extension}").exists():
            raise SystemExit(f"{name}: old {extension} asset is still present.")
    if not (ITEMS / f"{name}.json").is_file():
        raise SystemExit(f"{name}: native 1.21 item model definition is missing.")

print("Rebuilt Rift Staff, Rift Kunai and Rift Scythe from scratch: new 3D JSON geometry and 128x128 textures with valid 0..16 model UVs; OBJ/MTL assets removed; abilities untouched.")
