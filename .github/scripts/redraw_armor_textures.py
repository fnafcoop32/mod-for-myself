#!/usr/bin/env python3
"""Redraw Rift armor atlases and Blood Monarch armor maps as finished pixel art."""
from pathlib import Path
from PIL import Image, ImageDraw
import math
import random

RES = Path("src/main/resources/assets/riftlord")
ARMOR_TEX = RES / "textures/models/armor"
ITEM_TEX = RES / "textures/item"

INK = (11, 8, 17, 255)
OBSIDIAN = (22, 16, 29, 255)
STEEL = (48, 48, 62, 255)
STEEL_HI = (111, 106, 125, 255)
CRIMSON = (116, 7, 42, 255)
RED = (206, 16, 64, 255)
HOT = (255, 58, 112, 255)
PINK = (255, 174, 207, 255)
GOLD = (169, 112, 48, 255)
GOLD_HI = (255, 211, 126, 255)

def shade(c, amount):
    return tuple(max(0, min(255, int(v * amount))) for v in c[:3]) + (255,)

def upscale(im, size):
    return im.resize(size, Image.Resampling.NEAREST)

def metallic_atlas(size, seed, glow=False):
    """Opaque forged-metal base, or a transparent emissive overlay."""
    w, h = size
    im = Image.new("RGBA", size, (0, 0, 0, 0) if glow else INK)
    d = ImageDraw.Draw(im)
    if glow:
        return im
    rng = random.Random(seed)
    px = im.load()
    for y in range(h):
        for x in range(w):
            wave = (math.sin((x * 0.29) + (y * 0.17) + seed) * 5.0
                    + math.sin((x * 0.11) - (y * 0.37) + seed * 0.7) * 3.0)
            grain = rng.randint(-7, 7)
            base = int(16 + 13 * (1 - y / max(1, h - 1)) + wave + grain)
            blue_noise = rng.randint(-4, 4)
            px[x, y] = (max(7, base), max(5, base - 4 + blue_noise), max(10, base + 7 - blue_noise), 255)
    # Subtle forged striations and chipped metal, deliberately low contrast.
    for y in range(2, h, 7):
        d.line((1, y, w - 2, y + (seed % 3) - 1), fill=(66, 52, 69, 255), width=1)
    for x in range(3, w, 9):
        d.line((x, 1, x + 2, h - 2), fill=(36, 31, 45, 255), width=1)
    return im

def rune(d, cx, cy, scale=1, color=HOT, bright=PINK):
    s = scale
    d.line((cx, cy - 4*s, cx, cy + 4*s), fill=color, width=max(1, s))
    d.line((cx - 3*s, cy - 2*s, cx, cy - 4*s, cx + 3*s, cy - 2*s), fill=bright, width=max(1, s))
    d.line((cx - 2*s, cy + 1*s, cx, cy + 3*s, cx + 2*s, cy + 1*s), fill=color, width=max(1, s))
    d.point((cx, cy - 5*s), fill=bright)

def plate(d, box, inset=1, base=OBSIDIAN, edge=STEEL_HI, core=STEEL):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=base, outline=edge)
    if x1 - x0 > inset*2 and y1 - y0 > inset*2:
        d.rectangle((x0+inset, y0+inset, x1-inset, y1-inset), fill=core, outline=shade(edge, .75))
    if x1 - x0 > 4 and y1 - y0 > 4:
        d.line((x0+2, y0+2, x1-2, y0+2), fill=shade(edge, 1.15))
        d.line((x0+2, y1-2, x1-2, y1-2), fill=INK)

def draw_rift_layer(layer, path):
    im = metallic_atlas((64, 32), 17 if layer == 1 else 29)
    d = ImageDraw.Draw(im)
    # Main UV islands receive matched dark plate panels and layered seams.
    # Layer 1 is the torso/arms/boots atlas; layer 2 is the legs atlas.
    if layer == 1:
        panels = [(20, 1, 28, 15), (16, 9, 20, 21), (28, 9, 32, 21),
                  (0, 1, 8, 15), (8, 1, 16, 15), (40, 1, 48, 15),
                  (48, 1, 56, 15), (32, 17, 40, 30), (40, 17, 48, 30)]
    else:
        panels = [(0, 1, 8, 15), (8, 1, 16, 15), (16, 1, 24, 15),
                  (24, 1, 32, 15), (32, 1, 40, 15), (40, 1, 48, 15),
                  (48, 1, 56, 15), (0, 17, 8, 30), (8, 17, 16, 30),
                  (16, 17, 24, 30), (24, 17, 32, 30)]
    for i, b in enumerate(panels):
        plate(d, b, base=(18, 12, 24, 255), edge=GOLD if i % 4 == 0 else STEEL_HI,
              core=(43, 35, 51, 255))
        x0, y0, x1, y1 = b
        # segmented plate seams
        if y1 - y0 >= 9:
            for yy in range(y0 + 5, y1 - 1, 5):
                d.line((x0+2, yy, x1-2, yy), fill=(91, 26, 51, 255), width=1)
        if x1 - x0 >= 8:
            d.line((x0+2, y0+2, x1-2, y0+2), fill=GOLD_HI if i % 4 == 0 else (141, 72, 96, 255), width=1)
        if (x1-x0) >= 7 and (y1-y0) >= 8:
            rune(d, (x0+x1)//2, (y0+y1)//2, 1, color=HOT if i % 2 == 0 else RED)
    # Fine crimson seams run between major plate sections.
    for points in [
        [(19, 0), (19, 7), (17, 9), (17, 15)],
        [(29, 0), (29, 7), (31, 9), (31, 15)],
        [(0, 16), (12, 16), (16, 19), (20, 19)],
        [(44, 16), (52, 16), (56, 19), (63, 19)],
    ]:
        d.line(points, fill=CRIMSON, width=1)
    # Bright pin-runes and gold rivets.
    for x, y in ((22, 5), (26, 10), (18, 18), (30, 20), (5, 6), (45, 7), (53, 24)):
        d.rectangle((x, y, x+1, y+1), fill=GOLD_HI)
        d.point((x, y+2), fill=HOT)
    if layer == 2:
        # Distinct thigh-to-greave banding on the leg atlas.
        for x in (4, 12, 20, 28, 36, 44, 52):
            d.line((x, 2, x, 14), fill=GOLD, width=1)
            d.line((x+1, 3, x+1, 13), fill=HOT, width=1)
    path.parent.mkdir(parents=True, exist_ok=True)
    upscale(im, (128, 64)).save(path)

    # Glow atlas uses alpha as the emissive mask; its background stays clear.
    glow = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    if layer == 1:
        for x, y in ((22, 6), (26, 11), (18, 18), (30, 20), (45, 7), (53, 24), (10, 8)):
            rune(gd, x, y, 1, color=HOT, bright=PINK)
        gd.line((20, 2, 20, 12), fill=(255, 40, 100, 220), width=1)
        gd.line((28, 17, 28, 28), fill=(255, 40, 100, 220), width=1)
    else:
        for x, y in ((4, 7), (12, 8), (20, 7), (28, 8), (36, 7), (44, 8), (52, 7),
                     (4, 22), (12, 23), (20, 22), (28, 23)):
            rune(gd, x, y, 1, color=HOT, bright=PINK)
        for x in (4, 12, 20, 28, 36, 44, 52):
            gd.line((x, 3, x, 13), fill=(255, 35, 91, 210), width=1)
    upscale(glow, (128, 64)).save(ARMOR_TEX / f"rift_layer_{layer}_e.png")

def draw_blood_monarch_base():
    im = metallic_atlas((64, 64), 43)
    d = ImageDraw.Draw(im)
    # Tile the exact logical UV regions used by BloodMonarchArmorLayer additions.
    regions = [
        (0, 0, 15, 15), (16, 0, 31, 15), (32, 0, 47, 15), (48, 0, 63, 15),
        (0, 16, 15, 31), (16, 16, 31, 31), (32, 16, 47, 31), (48, 16, 63, 31),
        (0, 32, 15, 47), (16, 32, 31, 47), (32, 32, 47, 47), (48, 32, 63, 47),
        (0, 48, 15, 63), (16, 48, 31, 63), (32, 48, 47, 63), (48, 48, 63, 63),
    ]
    for i, b in enumerate(regions):
        plate(d, b, base=(19, 13, 26, 255), edge=GOLD if i in (0, 3, 5, 10, 15) else STEEL_HI,
              core=(43 + (i % 3)*3, 34, 51 + (i % 2)*4, 255))
        x0, y0, x1, y1 = b
        # Fine engraved arcs / plate segmentation.
        d.line((x0+3, y0+4, x1-3, y0+4), fill=(111, 29, 58, 255), width=1)
        d.line((x0+3, y1-4, x1-3, y1-4), fill=(24, 14, 24, 255), width=1)
        d.line((x0+4, y0+5, x0+4, y1-5), fill=(79, 65, 80, 255), width=1)
        if i % 3 == 0:
            rune(d, (x0+x1)//2, (y0+y1)//2, 1, color=RED, bright=GOLD_HI)
        else:
            d.line((x0+5, y0+7, (x0+x1)//2, (y0+y1)//2, x1-5, y1-7),
                   fill=(136, 23, 58, 255), width=1)
    # Blood-red cracks and polished gold rivets.
    d.line((3, 1, 10, 8, 6, 14, 13, 21, 9, 28), fill=HOT, width=1)
    d.line((34, 1, 39, 8, 35, 14, 43, 22, 39, 30), fill=RED, width=1)
    d.line((4, 35, 12, 42, 8, 48, 15, 62), fill=HOT, width=1)
    for x, y in ((2, 2), (13, 2), (18, 18), (29, 18), (34, 34), (45, 34), (50, 50), (61, 61)):
        d.rectangle((x, y, x+1, y+1), fill=GOLD_HI)
    # Pixel-scale forged grain and scratches sit above the plate tiles. This
    # prevents large flat fills while retaining a crisp 16x16 logical UV atlas.
    rng = __import__("random").Random(9043)
    for _ in range(1700):
        x, y = rng.randrange(64), rng.randrange(64)
        base = im.getpixel((x, y))
        delta = rng.choice((-15, -9, -5, 5, 9, 14))
        if rng.random() < 0.13:
            color = (min(255, base[0] + 35), min(255, base[1] + 8), min(255, base[2] + 24), 255)
        else:
            color = (max(0, min(255, base[0] + delta)),
                     max(0, min(255, base[1] + int(delta * 0.75))),
                     max(0, min(255, base[2] + int(delta * 1.15))), 255)
        d.point((x, y), fill=color)
    upscale(im, (128, 128)).save(ARMOR_TEX / "blood_monarch_geometry.png")

def draw_blood_monarch_glow():
    glow = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(glow)
    # Every custom UV tile receives a deliberate emissive glyph/vein.
    for i, (x, y) in enumerate(((4, 4), (20, 4), (36, 4), (52, 4),
                                  (4, 20), (20, 20), (36, 20), (52, 20),
                                  (4, 36), (20, 36), (36, 36), (52, 36),
                                  (4, 52), (20, 52), (36, 52), (52, 52))):
        rune(d, x, y, 1, color=HOT, bright=PINK if i % 2 == 0 else GOLD_HI)
        if i % 2 == 0:
            d.line((x-2, y+5, x, y+7, x+2, y+5), fill=(255, 35, 98, 220), width=1)
    # Existing custom geometry uses these positions for the eye/mouth,
    # chest sigils, spine, elbow, knee and toe channels.
    d.line((7, 25, 7, 39), fill=(255, 45, 103, 220), width=1)
    d.line((24, 24, 24, 37), fill=(255, 45, 103, 220), width=1)
    d.line((40, 24, 40, 39), fill=(255, 45, 103, 220), width=1)
    d.line((56, 24, 56, 37), fill=(255, 45, 103, 220), width=1)
    upscale(glow, (128, 128)).save(ARMOR_TEX / "blood_monarch_geometry_glow.png")

def armor_icon(name):
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    outline = (7, 5, 13, 255)
    metal = (48, 42, 58, 255)
    light = (122, 113, 132, 255)
    red = (177, 8, 54, 255)
    glow = (255, 50, 112, 255)
    gold = (223, 170, 82, 255)
    if name == "rift_helmet":
        d.polygon([(19, 48), (15, 40), (13, 23), (18, 12), (31, 6), (46, 12), (51, 24), (49, 40), (44, 48), (36, 45), (28, 45)], fill=metal, outline=outline)
        d.polygon([(18, 24), (23, 13), (31, 9), (31, 39), (21, 36)], fill=light)
        d.polygon([(32, 9), (44, 14), (48, 25), (44, 39), (33, 43)], fill=(31, 23, 38, 255))
        d.rectangle((21, 29, 29, 32), fill=glow)
        d.rectangle((35, 29, 43, 32), fill=glow)
        d.polygon([(28, 35), (32, 31), (36, 35), (32, 42)], fill=red, outline=gold)
        d.polygon([(31, 9), (32, 0), (35, 10), (32, 14)], fill=gold, outline=outline)
        d.line((18, 40, 28, 46, 32, 47, 37, 46, 47, 40), fill=gold, width=2)
    elif name == "rift_chestplate":
        d.polygon([(12, 16), (22, 10), (29, 14), (35, 14), (42, 10), (53, 16), (48, 29), (46, 52), (35, 56), (29, 56), (18, 52), (17, 29)], fill=metal, outline=outline)
        d.polygon([(13, 17), (22, 13), (28, 17), (24, 31), (20, 43), (17, 28)], fill=light, outline=outline)
        d.polygon([(51, 17), (42, 13), (36, 17), (40, 31), (44, 43), (47, 28)], fill=(31, 22, 39, 255), outline=outline)
        d.polygon([(29, 17), (35, 17), (39, 34), (32, 48), (25, 34)], fill=red, outline=gold)
        d.line((32, 19, 32, 43), fill=glow, width=3)
        for y in (35, 41, 47):
            d.line((20, y, 29, y+2), fill=gold, width=1)
            d.line((35, y+2, 44, y), fill=gold, width=1)
    elif name == "rift_leggings":
        d.polygon([(14, 8), (50, 8), (48, 25), (42, 29), (40, 56), (30, 58), (27, 31), (24, 58), (14, 55), (18, 29), (13, 24)], fill=metal, outline=outline)
        d.polygon([(17, 13), (28, 15), (25, 29), (22, 53), (17, 52), (20, 28)], fill=light)
        d.polygon([(36, 15), (47, 13), (43, 28), (46, 52), (40, 54), (35, 29)], fill=(28, 20, 35, 255))
        d.line((29, 17, 31, 26, 28, 35, 31, 48), fill=glow, width=2)
        d.line((35, 18, 38, 25, 36, 30), fill=gold, width=2)
        d.rectangle((14, 7, 50, 12), fill=(22, 15, 28, 255), outline=gold)
    else:
        d.polygon([(17, 13), (44, 13), (48, 27), (45, 46), (51, 51), (49, 57), (12, 57), (10, 51), (16, 46), (13, 27)], fill=metal, outline=outline)
        d.polygon([(18, 17), (28, 17), (27, 43), (19, 47), (15, 42)], fill=light)
        d.polygon([(36, 17), (44, 17), (47, 42), (42, 47), (36, 43)], fill=(29, 21, 38, 255))
        d.line((32, 17, 32, 42), fill=glow, width=3)
        d.line((17, 49, 47, 49), fill=gold, width=2)
        d.polygon([(23, 21), (32, 16), (41, 21), (32, 31)], fill=red, outline=gold)
    # Subtle forged chips and etched highlights within the silhouette.
    rng = random.Random(sum(ord(ch) for ch in name) + 71)
    offsets = (-28, -17, -9, 8, 15, 24)
    for _ in range(110):
        x, y = rng.randrange(8, 56), rng.randrange(5, 59)
        base = im.getpixel((x, y))
        if base[3] == 0:
            continue
        d.point((x, y), fill=(
            max(0, min(255, base[0] + rng.choice(offsets))),
            max(0, min(255, base[1] + rng.choice(offsets))),
            max(0, min(255, base[2] + rng.choice(offsets))),
            255,
        ))
    # Highlighted silhouette edges and rivets.
    d.point((17, 18), fill=gold)
    d.point((46, 18), fill=gold)
    d.point((32, 53), fill=glow)
    return im

def verify_png(path, size, opaque=False, min_colors=32, alpha_min=0.0, alpha_max=1.0):
    with Image.open(path) as check:
        check.verify()
    with Image.open(path) as im:
        if im.format != "PNG" or im.mode != "RGBA" or im.size != size:
            raise SystemExit(f"{path}: expected RGBA PNG {size}, got {im.format} {im.mode} {im.size}")
        colors = im.convert("RGB").getcolors(maxcolors=1_000_000) or []
        if len(colors) < min_colors:
            raise SystemExit(f"{path}: texture is too flat ({len(colors)} unique RGB values)")
        alpha = im.getchannel("A")
        hist = alpha.histogram()
        covered = sum(hist[1:]) / (im.width * im.height)
        if not alpha_min <= covered <= alpha_max:
            raise SystemExit(f"{path}: alpha coverage {covered:.3f} outside [{alpha_min}, {alpha_max}]")
        if opaque and (hist[255] != im.width * im.height):
            raise SystemExit(f"{path}: base color atlas must be fully opaque")
        if not opaque and covered == 0:
            raise SystemExit(f"{path}: emissive/transparent texture is empty")

def main():
    ARMOR_TEX.mkdir(parents=True, exist_ok=True)
    ITEM_TEX.mkdir(parents=True, exist_ok=True)

    draw_rift_layer(1, ARMOR_TEX / "rift_layer_1.png")
    draw_rift_layer(2, ARMOR_TEX / "rift_layer_2.png")
    draw_blood_monarch_base()
    draw_blood_monarch_glow()

    for name in ("rift_helmet", "rift_chestplate", "rift_leggings", "rift_boots"):
        armor_icon(name).save(ITEM_TEX / f"{name}.png")

    for layer in (1, 2):
        verify_png(ARMOR_TEX / f"rift_layer_{layer}.png", (128, 64), opaque=True, min_colors=50)
        verify_png(ARMOR_TEX / f"rift_layer_{layer}_e.png", (128, 64), min_colors=3, alpha_min=0.003, alpha_max=0.45)
    verify_png(ARMOR_TEX / "blood_monarch_geometry.png", (128, 128), opaque=True, min_colors=70)
    verify_png(ARMOR_TEX / "blood_monarch_geometry_glow.png", (128, 128), min_colors=3, alpha_min=0.003, alpha_max=0.45)
    for name in ("rift_helmet", "rift_chestplate", "rift_leggings", "rift_boots"):
        verify_png(ITEM_TEX / f"{name}.png", (64, 64), min_colors=12, alpha_min=0.05, alpha_max=0.95)

    print("Armor texture audit passed: 2 complete layer atlases, 2 emissive maps, Blood Monarch atlases and 4 item icons.")
    
if __name__ == "__main__":
    main()
