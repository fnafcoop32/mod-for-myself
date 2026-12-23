#!/usr/bin/env python3
"""Finalize 3D weapon textures without replacing the real native OBJ OBJ models."""
from pathlib import Path
from PIL import Image, ImageDraw
import json
import math

RES = Path("src/main/resources/assets/riftlord")
MODELS = RES / "models/item"
TEXTURES = RES / "textures/item"
STAGE = Path("build-assets/scythe")
STAGE_MODELS = STAGE / "models/item"
STAGE_TEXTURES = STAGE / "textures/item"
STAGE_ITEMS = STAGE / "items"

MATERIALS = {
    "steel": (0.00, 0.20),
    "obsidian": (0.20, 0.40),
    "crimson": (0.40, 0.60),
    "gold": (0.60, 0.80),
    "crystal": (0.80, 1.00),
}
PALETTES = {
    "steel": ((19, 24, 38), (203, 213, 230)),
    "obsidian": ((7, 5, 15), (82, 49, 91)),
    "crimson": ((42, 3, 20), (231, 22, 75)),
    "gold": ((52, 27, 14), (243, 188, 91)),
    "crystal": ((25, 5, 34), (248, 158, 207)),
}

def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def material_atlas(name):
    im = Image.new("RGBA", (128, 128), (8, 5, 14, 255))
    d = ImageDraw.Draw(im)
    for mat, (u0, u1) in MATERIALS.items():
        x0, x1 = int(u0 * 128), int(u1 * 128) - 1
        low, high = PALETTES[mat]
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            for y in range(128):
                v = y / 127.0
                wave = 0.10 * math.sin(v * math.pi * 6 + t * 5) + 0.035 * math.sin(v * math.pi * 19 + t * 13)
                rgb = []
                for k in range(3):
                    value = low[k] * (1-v) + high[k] * v
                    value += wave * high[k]
                    rgb.append(max(0, min(255, int(value))))
                im.putpixel((x, y), (*rgb, 255))
        if mat == "steel":
            d.line((x0+3, 8, x1-3, 27, x0+5, 47, x1-4, 68, x0+4, 91, x1-3, 119),
                   fill=(236, 238, 249, 235), width=2)
            for y in (18, 54, 91, 116):
                d.line((x0+2, y, x1-2, y), fill=(255, 255, 255, 80), width=1)
        elif mat == "obsidian":
            for y in (13, 38, 64, 91, 116):
                d.polygon([(x0+2, y), (x0+8, y-5), (x1-3, y+3), (x1-7, y+8)],
                          fill=(13, 7, 22, 190), outline=(139, 77, 134, 220))
        elif mat == "crimson":
            mid = (x0+x1)//2
            d.line((mid, 3, mid-5, 27, mid+4, 48, mid-4, 72, mid+5, 96, mid, 124),
                   fill=(255, 198, 222, 255), width=3)
            d.line((x0+4, 22, mid, 32, x1-4, 48), fill=(255, 45, 101, 255), width=2)
            d.line((x0+5, 89, mid, 78, x1-4, 66), fill=(255, 45, 101, 220), width=2)
        elif mat == "gold":
            for y in (12, 38, 64, 90, 116):
                d.line((x0+3, y, x1-3, y), fill=(255, 224, 147, 245), width=2)
                d.line((x0+3, y+3, x1-3, y+3), fill=(84, 42, 19, 230), width=1)
            for x in range(x0+5, x1-3, 7):
                d.point((x, 23), fill=(255, 237, 177, 255))
                d.point((x, 102), fill=(255, 237, 177, 255))
        else:
            mid = (x0+x1)//2
            for y in (17, 48, 79, 110):
                d.polygon([(mid, y-9), (x1-3, y), (mid, y+9), (x0+3, y)],
                          fill=(112, 14, 78, 105), outline=(255, 208, 235, 230))
                d.line((mid, y-7, mid, y+7), fill=(255, 247, 255, 250), width=2)
    # Each weapon receives a distinct mark in its own material bands.
    if name == "rift_staff":
        for y in (24, 61, 98):
            d.line((66, y, 72, y-8, 77, y+6, 83, y-5, 88, y+3),
                   fill=(255, 193, 221, 255), width=3)
            d.point((77, y), fill=(255, 255, 255, 255))
    elif name == "rift_kunai":
        d.line((65, 5, 76, 35, 69, 65, 84, 97, 77, 123),
               fill=(255, 236, 247, 255), width=3)
        d.line((70, 32, 85, 43, 73, 52), fill=(255, 45, 109, 255), width=2)
    else:
        d.arc((80, 7, 124, 54), start=15, end=318, fill=(255, 82, 142, 255), width=4)
        d.line((82, 14, 105, 25, 121, 21), fill=(255, 222, 239, 255), width=2)
        d.polygon([(80, 100), (95, 88), (111, 91), (123, 108), (106, 103), (91, 114)],
                  fill=(96, 5, 38, 180), outline=(255, 80, 147, 255))
    # OBJ material atlases must stay opaque; decorative highlight alpha is
    # composited into the colors, not exported as partially transparent pixels.
    im.putalpha(255)
    return im

def validate_obj(path, mtl_path, expected_name):
    if not path.is_file() or not mtl_path.is_file():
        raise SystemExit(f"{expected_name}: real OBJ/MTL mesh files are missing.")
    lines = path.read_text(encoding="utf-8").splitlines()
    mtl = mtl_path.read_text(encoding="utf-8")
    if f"mtllib {expected_name}.mtl" not in lines:
        raise SystemExit(f"{expected_name}: OBJ does not reference its matching MTL.")
    vertices = [ln for ln in lines if ln.startswith("v ")]
    uvs = [ln for ln in lines if ln.startswith("vt ")]
    faces = [ln for ln in lines if ln.startswith("f ")]
    used = {ln.split(maxsplit=1)[1] for ln in lines if ln.startswith("usemtl ")}
    if len(vertices) < 30 or len(uvs) < 30 or len(faces) < 40:
        raise SystemExit(f"{expected_name}: actual mesh has insufficient geometry or UV coordinates.")
    if not used or not used.issubset(MATERIALS):
        raise SystemExit(f"{expected_name}: OBJ uses unknown material(s): {sorted(used - set(MATERIALS))}")
    for face in faces:
        parts = face.split()[1:]
        if len(parts) != 3:
            raise SystemExit(f"{expected_name}: expected triangulated UV faces.")
        for part in parts:
            pair = part.split("/")
            if len(pair) < 2 or not pair[0] or not pair[1]:
                raise SystemExit(f"{expected_name}: face without vertex/UV indices.")
            vi, ui = int(pair[0]), int(pair[1])
            if not (1 <= vi <= len(vertices) and 1 <= ui <= len(uvs)):
                raise SystemExit(f"{expected_name}: out-of-range OBJ index.")
    for ln in uvs:
        _, u, v = ln.split()[:3]
        if not (0.0 <= float(u) <= 1.0 and 0.0 <= float(v) <= 1.0):
            raise SystemExit(f"{expected_name}: UV coordinates must stay inside the texture atlas.")
    for material in used:
        if f"newmtl {material}" not in mtl or "map_Kd #texture0" not in mtl:
            raise SystemExit(f"{expected_name}: MTL doesn't bind material {material} to texture0.")

def verify_atlas(path):
    with Image.open(path) as im:
        im.verify()
    with Image.open(path) as im:
        if im.format != "PNG" or im.mode != "RGBA" or im.size != (128, 128):
            raise SystemExit(f"{path}: expected 128x128 RGBA PNG, got {im.format} {im.mode} {im.size}.")
        alpha = im.getchannel("A").histogram()
        if alpha[255] != 128 * 128:
            raise SystemExit(f"{path}: weapon atlas must be fully opaque.")
        colors = im.convert("RGB").getcolors(maxcolors=1_000_000) or []
        if len(colors) < 180:
            raise SystemExit(f"{path}: weapon atlas is not sufficiently detailed ({len(colors)} colors).")

def prepare_weapon(directory, texture_dir, name, model_ref, texture_ref):
    model_path = directory / f"{name}.json"
    if not model_path.is_file():
        raise SystemExit(f"{name}: OBJ item model JSON is missing.")
    model = json.loads(model_path.read_text(encoding="utf-8"))
    # Keep authored native OBJ mesh and per-context display transforms; only ensure
    # the standard NeoForge OBJ resource binding is complete and unambiguous.
    if model.get("loader") != "neoforge:obj":
        raise SystemExit(f"{name}: expected the real NeoForge OBJ loader; sprite fallback is not accepted.")
    if model.get("model") != model_ref:
        raise SystemExit(f"{name}: model reference mismatch ({model.get('model')!r}).")
    textures = model.get("textures", {})
    if textures.get("texture0") != texture_ref:
        raise SystemExit(f"{name}: texture0 must reference {texture_ref}.")
    display = model.get("display", {})
    for key in ("gui", "firstperson_righthand", "thirdperson_righthand"):
        if key not in display:
            raise SystemExit(f"{name}: display transform {key} is missing.")
    obj_path = directory / f"{name}.obj"
    mtl_path = directory / f"{name}.mtl"
    validate_obj(obj_path, mtl_path, name)
    texture_dir.mkdir(parents=True, exist_ok=True)
    image = material_atlas(name)
    image.save(texture_dir / f"{name}.png")
    verify_atlas(texture_dir / f"{name}.png")

def main():
    prepare_weapon(MODELS, TEXTURES, "rift_kunai",
                   "riftlord:models/item/rift_kunai.obj", "riftlord:item/rift_kunai")
    prepare_weapon(MODELS, TEXTURES, "rift_staff",
                   "riftlord:models/item/rift_staff.obj", "riftlord:item/rift_staff")
    prepare_weapon(STAGE_MODELS, STAGE_TEXTURES, "rift_scythe",
                   "riftlord:models/item/rift_scythe.obj", "riftlord:item/rift_scythe")

    item_path = STAGE_ITEMS / "rift_scythe.json"
    if not item_path.is_file():
        raise SystemExit("native scythe Rift Scythe item definition is missing.")
    item = json.loads(item_path.read_text(encoding="utf-8"))
    if item.get("model", {}).get("model") != "riftlord:item/rift_scythe":
        raise SystemExit("native scythe Rift Scythe item definition points to the wrong model.")

    # Verify native OBJ sources exist and are nontrivial, rather than leaving dummy mesh files.
    for directory, name in ((MODELS, "rift_kunai"), (MODELS, "rift_staff"), (STAGE_MODELS, "rift_scythe")):
        validate_obj(directory / f"{name}.obj", directory / f"{name}.mtl", name)
    print("Weapon audit passed: three real OBJ meshes, UVs, MTL bindings and 128x128 atlases are connected to the active item models.")

if __name__ == "__main__":
    main()
