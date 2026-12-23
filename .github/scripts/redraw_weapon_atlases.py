from pathlib import Path
from PIL import Image, ImageDraw
import math
import random

OUT = Path("src/main/resources/assets/riftlord/textures/item")
MATERIALS = [
    ((8, 12, 22), (87, 104, 127), (205, 221, 239)),  # forged steel
    ((7, 5, 16), (39, 25, 55), (125, 75, 151)),      # void obsidian
    ((22, 3, 15), (117, 7, 43), (255, 34, 91)),      # crimson rift
    ((23, 12, 7), (121, 76, 25), (255, 208, 112)),   # antique gold
    ((13, 5, 27), (91, 24, 103), (255, 126, 211)),   # amethyst crystal
]

def blend(a, b, t):
    return tuple(round(a[i] * (1 - t) + b[i] * t) for i in range(3))

def draw_atlas(name, seed):
    rng = random.Random(seed)
    image = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    pixels = image.load()
    lanes = []

    # Keep the five original 25/26-pixel UV material lanes intact.
    for index, (dark, mid, light) in enumerate(MATERIALS):
        left = round(index * 128 / 5)
        right = round((index + 1) * 128 / 5) - 1
        lanes.append((left, right))
        center = (left + right) / 2
        for y in range(128):
            vertical = 0.16 + 0.22 * (0.5 + 0.5 * math.sin(y * math.pi / 32 + index * 0.9))
            for x in range(left, right + 1):
                radial = 1 - abs(x - center) / max(1, (right - left) / 2)
                color = blend(dark, mid, max(0, min(1, vertical + radial * 0.38)))
                color = blend(color, light, max(0, radial) * 0.20)
                noise = rng.choice((-4, -3, -2, -1, 0, 0, 0, 1, 2, 3, 4))
                pixels[x, y] = tuple(max(0, min(255, c + noise)) for c in color) + (255,)

    draw = ImageDraw.Draw(image, "RGBA")
    for index, (left, right) in enumerate(lanes):
        draw.line((left, 0, left, 127), fill=(2, 2, 8, 255))
        draw.line((right, 0, right, 127), fill=(185, 117, 129, 90) if index == 2 else (170, 190, 218, 65))
        for y in range(4, 128, 8):
            draw.line((left + 3, y, right - 3, y), fill=(220, 205, 225, 18))
        for _ in range(34):
            x, y = rng.randint(left + 2, right - 2), rng.randrange(128)
            color = rng.choice(((210, 215, 235, 45), (255, 95, 145, 35), (5, 3, 12, 100)))
            draw.point((x, y), fill=color)

    # Silver steel: layered bevels, engraved chevrons and dark edge rails.
    left, right = lanes[0]
    center = (left + right) // 2
    for y in range(-8, 136, 32):
        draw.line((left + 4, y, left + 4, y + 30), fill=(160, 181, 207, 150))
        draw.line((right - 4, y, right - 4, y + 30), fill=(4, 7, 15, 230), width=2)
        draw.line((left + 7, y + 5, center, y + 15, right - 7, y + 5), fill=(14, 19, 32, 255), width=3)
        draw.line((left + 7, y + 5, center, y + 15, right - 7, y + 5), fill=(205, 218, 235, 235))
        draw.line((left + 7, y + 22, center, y + 29, right - 7, y + 22), fill=(90, 112, 139, 220))
        draw.rectangle((left + 2, y + 14, left + 3, y + 16), fill=(236, 241, 255, 255))
        draw.rectangle((right - 3, y + 14, right - 2, y + 16), fill=(118, 145, 173, 255))

    # Obsidian: segmented black plates, inset violet diamonds and rivets.
    left, right = lanes[1]
    center = (left + right) // 2
    for y in range(-8, 136, 32):
        draw.polygon(((center, y + 2), (right - 5, y + 10), (center, y + 22), (left + 5, y + 10)),
                     fill=(10, 6, 20, 255), outline=(125, 72, 151, 240))
        draw.polygon(((center, y + 5), (right - 8, y + 10), (center, y + 17), (left + 8, y + 10)),
                     fill=(44, 23, 61, 255), outline=(65, 44, 86, 255))
        draw.line((center, y + 5, center, y + 18), fill=(181, 107, 195, 180))
        draw.point((center, y + 10), fill=(255, 175, 229, 220))
        draw.line((left + 3, y + 25, right - 3, y + 25), fill=(85, 47, 105, 150))

    # Crimson: a bright fractured seam; each weapon gets its own cadence.
    left, right = lanes[2]
    center = (left + right) // 2
    for y in range(0, 128, 32):
        if name == "rift_kunai":
            points = ((center - 2, y), (center + 2, y + 6), (center - 4, y + 12),
                      (center + 3, y + 19), (center - 1, y + 25), (center + 2, y + 32))
        elif name == "rift_staff":
            points = ((center, y), (center - 2, y + 7), (center + 3, y + 12),
                      (center - 3, y + 18), (center + 2, y + 25), (center, y + 32))
        else:
            points = ((center + 5, y), (center + 3, y + 5), (center - 2, y + 10),
                      (center - 5, y + 16), (center - 1, y + 21), (center - 6, y + 27),
                      (center - 8, y + 32))
        draw.line(points, fill=(62, 2, 23, 255), width=7)
        draw.line(points, fill=(210, 7, 61, 255), width=4)
        draw.line(points, fill=(255, 36, 101, 255), width=2)
        draw.line(points, fill=(255, 190, 219, 255), width=1)
        for j, (x, yy) in enumerate(points[1:-1:2]):
            sign = -1 if (j + y // 32) % 2 == 0 else 1
            draw.line((x, yy, x + sign * 5, yy - 3, x + sign * 8, yy - 7),
                      fill=(255, 55, 120, 230))
        draw.polygon(((center, y + 13), (center + 3, y + 16), (center, y + 19), (center - 3, y + 16)),
                     fill=(19, 5, 21, 255), outline=(255, 175, 209, 255))

    # Gold: antique rails, filigree lozenges and recessed dark lines.
    left, right = lanes[3]
    center = (left + right) // 2
    draw.line((left + 5, 0, left + 5, 127), fill=(71, 39, 13, 255), width=3)
    draw.line((left + 6, 0, left + 6, 127), fill=(255, 210, 119, 255))
    draw.line((right - 5, 0, right - 5, 127), fill=(71, 39, 13, 255), width=3)
    draw.line((right - 6, 0, right - 6, 127), fill=(201, 139, 55, 255))
    for y in range(-4, 132, 32):
        shape = ((center, y + 1), (center + 4, y + 8), (center, y + 15),
                 (center - 4, y + 8), (center, y + 1))
        draw.line(shape, fill=(42, 20, 9, 255), width=3)
        draw.line(shape, fill=(255, 213, 122, 255))
        draw.point((center, y + 8), fill=(255, 247, 205, 255))
        draw.line((left + 8, y + 18, center - 4, y + 23, center, y + 27,
                   center + 4, y + 23, right - 8, y + 18), fill=(194, 132, 52, 170))
        for x in (left + 3, right - 3):
            draw.rectangle((x, y + 7, x + 1, y + 9), fill=(255, 226, 147, 255))

    # Crystal: faceted garnet/amethyst shards with a luminous pink edge.
    left, right = lanes[4]
    center = (left + right) // 2
    for y in range(-4, 132, 32):
        draw.polygon(((center, y + 1), (right - 4, y + 10), (center + 2, y + 27),
                      (center - 2, y + 27), (left + 4, y + 10)),
                     fill=(29, 7, 42, 255), outline=(223, 81, 184, 255))
        draw.polygon(((center, y + 4), (right - 7, y + 10), (center, y + 23), (left + 7, y + 10)),
                     fill=(106, 20, 107, 255), outline=(255, 143, 218, 255))
        draw.polygon(((center, y + 4), (center, y + 23), (left + 7, y + 10)), fill=(51, 14, 78, 255))
        draw.polygon(((center, y + 4), (right - 7, y + 10), (center, y + 23)), fill=(196, 38, 141, 255))
        draw.line((center, y + 4, center, y + 23), fill=(255, 197, 237, 240))
        draw.line((left + 7, y + 10, center, y + 4, right - 7, y + 10), fill=(255, 232, 251, 245))
        draw.point((center, y + 8), fill=(255, 255, 255, 255))

    if name == "rift_kunai":
        for y in range(8, 128, 32):
            draw.polygon(((center, y), (center + 3, y + 4), (center, y + 8), (center - 3, y + 4)),
                         fill=(255, 218, 234, 170))
    elif name == "rift_staff":
        left, right = lanes[3]
        for y in range(0, 128, 32):
            draw.ellipse((left + 8, y + 10, right - 8, y + 22), outline=(255, 229, 158, 235))
            draw.line((left + 8, y + 16, right - 8, y + 16), fill=(255, 239, 181, 210))
    else:
        left, right = lanes[4]
        for y in range(0, 128, 32):
            draw.arc((left - 2, y - 2, right + 4, y + 31), 200, 345, fill=(255, 181, 226, 220), width=2)
            draw.arc((left + 1, y + 2, right - 1, y + 28), 20, 160, fill=(111, 28, 119, 220))

    for left, right in lanes:
        draw.line((left + 1, 0, left + 1, 127), fill=(230, 209, 232, 35))
        draw.line((right - 1, 0, right - 1, 127), fill=(0, 0, 0, 90))

    OUT.mkdir(parents=True, exist_ok=True)
    image.save(OUT / f"{name}.png")

for index, weapon in enumerate(("rift_kunai", "rift_staff", "rift_scythe")):
    draw_atlas(weapon, 100 + index)
    print(f"Redrawn {weapon}: 128x128 five-material UV atlas.")
