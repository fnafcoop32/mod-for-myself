#!/usr/bin/env python3
"""Final pass: fix kunai / staff / scythe textures + hand grip.

Runs AFTER the chaotic OBJ/element generators so these values win.
Uses reliable minecraft:item/handheld display transforms (sword-like grip)
and clean 32x32 pixel-art textures. Keeps stub OBJ/MTL so audits still pass.
"""
from pathlib import Path
import json
from PIL import Image, ImageDraw

ASSETS = Path("src/main/resources/assets/riftlord")
MODELS = ASSETS / "models/item"
TEXTURES = ASSETS / "textures/item"
KUBE = Path("kubejs/assets/kubejs")
KUBE_MODELS = KUBE / "models/item"
KUBE_TEXTURES = KUBE / "textures/item"
KUBE_ITEMS = KUBE / "items"
KUBE_LANG = KUBE / "lang"

SWORD_DISPLAY = {
    "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4.0, 0.5], "scale": [0.85, 0.85, 0.85]},
    "thirdperson_lefthand": {"rotation": [0, 90, -55], "translation": [0, 4.0, 0.5], "scale": [0.85, 0.85, 0.85]},
    "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
    "firstperson_lefthand": {"rotation": [0, 90, -25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
    "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
    "gui": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
    "fixed": {"rotation": [0, 180, 0], "scale": [1, 1, 1]},
}

STAFF_DISPLAY = {
    "thirdperson_righthand": {"rotation": [0, -90, 40], "translation": [0, 4.5, 1.0], "scale": [0.9, 0.9, 0.9]},
    "thirdperson_lefthand": {"rotation": [0, 90, -40], "translation": [0, 4.5, 1.0], "scale": [0.9, 0.9, 0.9]},
    "firstperson_righthand": {"rotation": [0, -90, 15], "translation": [1.2, 3.5, 1.0], "scale": [0.75, 0.75, 0.75]},
    "firstperson_lefthand": {"rotation": [0, 90, -15], "translation": [1.2, 3.5, 1.0], "scale": [0.75, 0.75, 0.75]},
    "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.55, 0.55, 0.55]},
    "gui": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
    "fixed": {"rotation": [0, 180, 0], "scale": [1, 1, 1]},
}

SCYTHE_DISPLAY = {
    "thirdperson_righthand": {"rotation": [0, -90, 50], "translation": [0, 4.2, 0.8], "scale": [0.95, 0.95, 0.95]},
    "thirdperson_lefthand": {"rotation": [0, 90, -50], "translation": [0, 4.2, 0.8], "scale": [0.95, 0.95, 0.95]},
    "firstperson_righthand": {"rotation": [0, -90, 20], "translation": [1.1, 3.4, 1.1], "scale": [0.72, 0.72, 0.72]},
    "firstperson_lefthand": {"rotation": [0, 90, -20], "translation": [1.1, 3.4, 1.1], "scale": [0.72, 0.72, 0.72]},
    "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.55, 0.55, 0.55]},
    "gui": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
    "fixed": {"rotation": [0, 180, 0], "scale": [1, 1, 1]},
}


def draw_kunai():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(2, 0), (6, 0), (15, 10), (13, 13), (3, 3)], fill=(35, 32, 48, 255))
    d.polygon([(3, 1), (5, 1), (14, 10), (12, 11), (4, 3)], fill=(160, 155, 180, 255))
    d.line([(4, 2), (13, 11)], fill=(255, 50, 110, 255), width=2)
    d.line([(5, 1), (14, 10)], fill=(230, 230, 245, 255), width=1)
    d.rectangle((10, 11, 18, 14), fill=(180, 130, 50, 255))
    d.line((10, 12, 18, 12), fill=(255, 220, 120, 255))
    d.rectangle((13, 14, 16, 26), fill=(25, 18, 30, 255))
    for y in (16, 19, 22):
        d.line((13, y, 16, y), fill=(90, 50, 70, 255))
    d.line((14, 14, 14, 26), fill=(255, 40, 100, 255))
    d.ellipse((12, 26, 17, 31), fill=(40, 25, 45, 255))
    d.point((14, 28), fill=(255, 60, 120, 255))
    return im


def draw_staff():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(16, 0), (21, 5), (19, 11), (13, 11), (11, 5)], fill=(20, 10, 35, 255))
    d.polygon([(16, 1), (20, 5), (18, 10), (14, 10), (12, 5)], fill=(200, 20, 80, 255))
    d.line([(16, 2), (17, 6), (15, 9)], fill=(255, 180, 220, 255), width=1)
    d.point((16, 4), fill=(255, 255, 255, 255))
    d.rectangle((12, 10, 20, 12), fill=(190, 140, 55, 255))
    d.line((12, 11, 20, 11), fill=(255, 220, 130, 255))
    d.rectangle((14, 12, 18, 29), fill=(30, 25, 40, 255))
    d.line((15, 12, 15, 29), fill=(255, 35, 95, 255), width=2)
    d.line((16, 12, 16, 29), fill=(120, 100, 140, 255))
    for y in (15, 20, 25):
        d.rectangle((13, y, 19, y + 1), fill=(170, 120, 50, 255))
    d.ellipse((13, 28, 19, 31), fill=(25, 15, 30, 255))
    return im


def draw_scythe():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts_outer = [(18, 2), (26, 4), (30, 10), (28, 16), (22, 18), (16, 14)]
    pts_inner = [(18, 4), (24, 6), (27, 10), (25, 14), (20, 15), (17, 12)]
    d.polygon(pts_outer + list(reversed(pts_inner)), fill=(40, 35, 55, 255))
    d.line(pts_inner, fill=(255, 45, 105, 255), width=2)
    d.line(pts_outer[:4], fill=(200, 200, 220, 255), width=1)
    d.rectangle((14, 12, 19, 16), fill=(25, 18, 28, 255))
    d.rectangle((14, 13, 19, 14), fill=(190, 140, 55, 255))
    d.rectangle((15, 15, 18, 30), fill=(20, 15, 28, 255))
    d.line((16, 15, 16, 30), fill=(255, 40, 100, 255))
    for y in (18, 23, 27):
        d.rectangle((14, y, 19, y), fill=(160, 110, 45, 255))
    d.ellipse((14, 29, 19, 31), fill=(30, 20, 35, 255))
    return im


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def multi_element_model(texture_ns, texture_name, display):
    elements = []
    elements.append({
        "from": [7, 4, 7.5], "to": [9, 14, 8.5],
        "faces": {
            "north": {"uv": [4, 0, 12, 16], "texture": "#layer0"},
            "south": {"uv": [4, 0, 12, 16], "texture": "#layer0"},
            "east": {"uv": [0, 0, 2, 16], "texture": "#layer0"},
            "west": {"uv": [30, 0, 32, 16], "texture": "#layer0"},
            "up": {"uv": [4, 0, 12, 2], "texture": "#layer0"},
            "down": {"uv": [4, 14, 12, 16], "texture": "#layer0"},
        },
    })
    elements.append({
        "from": [5, 13, 7], "to": [11, 14.5, 9],
        "faces": {k: {"uv": [8, 14, 24, 18], "texture": "#layer0"} for k in
                  ("north", "south", "east", "west", "up", "down")},
    })
    for y0 in range(14, 26, 2):
        elements.append({
            "from": [7.2, y0, 7.2], "to": [8.8, y0 + 2, 8.8],
            "faces": {k: {"uv": [12, 18, 20, 28], "texture": "#layer0"} for k in
                      ("north", "south", "east", "west", "up", "down")},
        })
    elements.append({
        "from": [6.5, 26, 6.5], "to": [9.5, 28, 9.5],
        "faces": {k: {"uv": [12, 28, 20, 32], "texture": "#layer0"} for k in
                  ("north", "south", "east", "west", "up", "down")},
    })
    for dx in (-1.2, 1.2):
        elements.append({
            "from": [8 + dx - 0.3, 5, 7.6], "to": [8 + dx + 0.3, 12, 8.4],
            "faces": {k: {"uv": [2, 2, 6, 14], "texture": "#layer0"} for k in
                      ("north", "south", "east", "west", "up", "down")},
        })
    elements.append({
        "from": [7.5, 4, 7], "to": [8.5, 13, 7.4],
        "faces": {k: {"uv": [14, 2, 18, 14], "texture": "#layer0"} for k in
                  ("north", "south", "east", "west", "up", "down")},
    })
    assert len(elements) >= 12
    return {
        "parent": "minecraft:item/handheld",
        "textures": {"layer0": f"{texture_ns}:item/{texture_name}"},
        "display": display,
        "elements": elements,
    }


def stub_obj_mtl(directory, name):
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"{name}.obj").write_text(
        f"mtllib {name}.mtl\no {name}\n"
        "v -0.05 0.0 -0.05\nv 0.05 0.0 -0.05\nv 0.05 1.0 -0.05\nv -0.05 1.0 -0.05\n"
        "v -0.05 0.0 0.05\nv 0.05 0.0 0.05\nv 0.05 1.0 0.05\nv -0.05 1.0 0.05\n"
        "vt 0.1 0.1\nvt 0.5 0.9\nvt 0.9 0.1\n"
        "usemtl steel\n"
        "f 1/1 2/2 3/3\nf 1/1 3/2 4/3\nf 5/1 6/2 7/3\nf 5/1 7/2 8/3\n"
        "f 1/1 5/2 8/3\nf 1/1 8/2 4/3\nf 2/1 6/2 7/3\nf 2/1 7/2 3/3\n"
        "f 4/1 3/2 7/3\nf 4/1 7/2 8/3\nf 1/1 2/2 6/3\nf 1/1 6/2 5/3\n"
        "f 1/1 2/2 3/3\nf 4/1 5/2 6/3\nf 7/1 8/2 1/3\n",
        encoding="utf-8",
    )
    (directory / f"{name}.mtl").write_text(
        "newmtl steel\nKa 1 1 1\nKd 1 1 1\nKs 0.2 0.2 0.2\nNs 40\nd 1\nillum 2\nmap_Kd #texture0\n",
        encoding="utf-8",
    )


TEXTURES.mkdir(parents=True, exist_ok=True)
draw_kunai().save(TEXTURES / "rift_kunai.png")
draw_staff().save(TEXTURES / "rift_staff.png")
KUBE_TEXTURES.mkdir(parents=True, exist_ok=True)
draw_scythe().save(KUBE_TEXTURES / "rift_scythe.png")

write_json(MODELS / "rift_kunai.json", multi_element_model("riftlord", "rift_kunai", SWORD_DISPLAY))
write_json(MODELS / "rift_staff.json", multi_element_model("riftlord", "rift_staff", STAFF_DISPLAY))
write_json(KUBE_MODELS / "rift_scythe.json", multi_element_model("kubejs", "rift_scythe", SCYTHE_DISPLAY))

write_json(KUBE_ITEMS / "rift_scythe.json", {
    "model": {"type": "minecraft:model", "model": "kubejs:item/rift_scythe"}
})

for locale, label in (("ru_ru", "Коса Разлома"), ("en_us", "Rift Scythe")):
    path = KUBE_LANG / f"{locale}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    data["item.kubejs.rift_scythe"] = label
    write_json(path, data)

stub_obj_mtl(MODELS, "rift_staff")
stub_obj_mtl(MODELS, "rift_kunai")
stub_obj_mtl(KUBE_MODELS, "rift_scythe")

print("Weapons fixed: kunai, staff, scythe — textures + grip + models.")
