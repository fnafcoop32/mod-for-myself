from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path("src/main/resources/assets/riftlord/textures/item")
# The OBJ files use five explicit UV strips, one per material:
# steel 0-.2, obsidian .2-.4, crimson .4-.6, gold .6-.8, crystal .8-1.
# Keep the atlas layout exact; use restrained, readable pixel-art surfaces.
PALETTES = {
    "rift_kunai": [
        ((22, 27, 38), (111, 126, 145), (220, 229, 239)),
        ((8, 8, 15), (35, 29, 43), (83, 68, 96)),
        ((31, 5, 16), (133, 13, 43), (244, 45, 77)),
        ((37, 23, 12), (139, 94, 38), (226, 184, 104)),
        ((23, 8, 30), (99, 34, 91), (222, 105, 166)),
    ],
    "rift_staff": [
        ((25, 30, 40), (105, 120, 139), (207, 220, 232)),
        ((7, 7, 13), (31, 26, 39), (73, 62, 86)),
        ((29, 4, 14), (120, 10, 39), (225, 34, 69)),
        ((33, 22, 12), (127, 86, 35), (213, 171, 91)),
        ((20, 8, 28), (85, 29, 83), (196, 81, 151)),
    ],
    "rift_scythe": [
        ((20, 27, 39), (100, 119, 142), (224, 232, 241)),
        ((6, 7, 14), (29, 25, 40), (80, 68, 99)),
        ((34, 3, 15), (145, 8, 43), (255, 43, 82)),
        ((35, 21, 11), (132, 87, 34), (224, 177, 88)),
        ((24, 7, 31), (99, 29, 91), (222, 90, 173)),
    ],
}

def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))

def make_atlas(name, palette):
    im = Image.new("RGBA", (128, 128), (12, 10, 16, 255))
    d = ImageDraw.Draw(im)
    for idx, (dark, mid, light) in enumerate(palette):
        x0 = round(idx * 128 / 5)
        x1 = round((idx + 1) * 128 / 5) - 1
        # Flat metal base with a narrow, consistent highlight.
        for y in range(128):
            t = 0.48 + 0.42 * (y % 32) / 31
            row = mix(dark, mid, t)
            for x in range(x0, x1 + 1):
                edge = min(x - x0, x1 - x)
                if edge == 0:
                    c = tuple(max(0, v - 10) for v in dark)
                elif edge == 1:
                    c = mid
                elif edge == 2:
                    c = mix(mid, light, 0.25)
                else:
                    c = row
                im.putpixel((x, y), c + (255,))
        # Very restrained material markers; all remain inside their UV strip.
        cx = (x0 + x1) // 2
        if idx == 0:  # steel edge / bevel
            d.line((x0 + 4, 0, x0 + 4, 127), fill=light + (255,), width=1)
            d.line((x1 - 4, 0, x1 - 4, 127), fill=dark + (255,), width=2)
            for y in range(8, 128, 32):
                d.line((x0 + 6, y, cx, y + 4, x1 - 6, y), fill=light + (180,), width=1)
        elif idx == 1:  # matte obsidian
            for y in range(0, 128, 16):
                d.line((x0 + 4, y, x1 - 4, y), fill=light + (170,), width=1)
            d.line((cx - 2, 0, cx - 2, 127), fill=mid + (255,), width=2)
        elif idx == 2:  # single crimson inlay
            d.line((cx, 0, cx, 127), fill=dark + (255,), width=5)
            d.line((cx, 0, cx, 127), fill=mid + (255,), width=5)
            d.line((cx, 0, cx, 127), fill=light + (255,), width=2)
            for y in range(12, 128, 32):
                d.rectangle((cx - 2, y, cx + 2, y + 3), fill=light + (255,))
        elif idx == 3:  # simple antique-gold trim
            d.line((x0 + 4, 0, x0 + 4, 127), fill=light + (255,), width=1)
            d.line((x1 - 4, 0, x1 - 4, 127), fill=dark + (255,), width=1)
            for y in range(8, 128, 32):
                d.rectangle((cx - 2, y, cx + 2, y + 5), fill=light + (255,))
        else:  # crystal: clean facets, not noisy runes
            for y in range(0, 128, 16):
                d.line((x0 + 5, y + 8, cx, y + 2, x1 - 5, y + 8), fill=light + (210,), width=1)
                d.line((cx, y + 2, cx, y + 14), fill=mid + (255,), width=1)
    OUT.mkdir(parents=True, exist_ok=True)
    im.save(OUT / (name + ".png"))

for weapon, palette in PALETTES.items():
    make_atlas(weapon, palette)
    print("Wrote simple UV-safe 128x128 atlas:", weapon)
