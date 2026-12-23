from pathlib import Path
import json
import math
from PIL import Image, ImageDraw

ROOT = Path("src/main/resources/assets/riftlord")
MODELS = ROOT / "models/item"
TEXTURES = ROOT / "textures/item"
KUBE_ASSETS = Path("kubejs/assets/kubejs")
KUBE_MODELS = KUBE_ASSETS / "models/item"
KUBE_TEXTURES = KUBE_ASSETS / "textures/item"
MATERIALS = {
    "steel": (0.00, 0.20),
    "obsidian": (0.20, 0.40),
    "crimson": (0.40, 0.60),
    "gold": (0.60, 0.80),
    "crystal": (0.80, 1.00),
}
PALETTES = {
    "steel": ((25, 30, 43), (222, 230, 243)),
    "obsidian": ((7, 5, 15), (88, 47, 86)),
    "crimson": ((45, 3, 21), (255, 55, 111)),
    "gold": ((62, 33, 17), (255, 220, 126)),
    "crystal": ((28, 5, 39), (255, 184, 220)),
}


def make_atlas(name: str, target: Path) -> None:
    # Square power-of-two atlas: avoids non-square mipmap artefacts.
    im = Image.new("RGBA", (128, 128), (8, 5, 15, 255))
    draw = ImageDraw.Draw(im)
    for material, (u0, u1) in MATERIALS.items():
        x0 = int(u0 * 128)
        x1 = int(u1 * 128) - 1
        low, high = PALETTES[material]
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            for y in range(128):
                v = y / 127.0
                wave = 0.055 * math.sin(v * math.pi * 8 + t * 9)
                glint = 0.12 * math.sin(v * math.pi * 2 + t * 5)
                color = tuple(
                    max(0, min(255, int(low[k] * (1-v) + high[k] * v
                                     + glint * high[k] + wave * 60)))
                    for k in range(3)
                )
                im.putpixel((x, y), (*color, 255))

        # Subtle, material-specific forged marks, kept inside each UV strip.
        mid = (x0 + x1) // 2
        if material == "steel":
            draw.line((x0 + 3, 4, mid, 44, x1 - 4, 88, mid, 123),
                      fill=(245, 246, 255, 190), width=2)
            draw.line((x0 + 2, 20, x1 - 2, 20), fill=(255, 255, 255, 75), width=1)
        elif material == "obsidian":
            for y in (18, 54, 91):
                draw.line((x0 + 3, y, mid, y + 9, x1 - 3, y - 2),
                          fill=(138, 72, 131, 150), width=2)
        elif material == "crimson":
            draw.line((mid - 2, 4, mid + 3, 30, mid - 1, 62,
                       mid + 4, 94, mid, 124),
                      fill=(255, 188, 212, 255), width=3)
            draw.line((x0 + 5, 24, x1 - 5, 44), fill=(255, 40, 105, 230), width=2)
        elif material == "gold":
            for y in (18, 52, 86, 118):
                draw.line((x0 + 2, y, x1 - 2, y), fill=(255, 229, 153, 220), width=2)
                draw.line((x0 + 2, y + 3, x1 - 2, y + 3), fill=(86, 46, 22, 210), width=1)
        else:
            draw.polygon(
                [(mid, 5), (x1 - 4, 35), (mid + 2, 68), (x0 + 4, 96), (mid - 1, 123)],
                fill=(182, 20, 85, 115), outline=(255, 205, 235, 220)
            )
            draw.line((mid, 5, mid + 2, 68, mid - 1, 123),
                      fill=(255, 241, 255, 235), width=2)

    # Small identity marks make the three atlases distinguishable in Blockbench.
    if name == "rift_staff":
        for y in (28, 62, 96):
            draw.line((66, y, 77, y - 8, 88, y + 5), fill=(255, 111, 163, 230), width=3)
    elif name == "rift_kunai":
        draw.line((65, 8, 79, 37, 70, 67, 87, 116), fill=(255, 229, 242, 245), width=3)
    else:
        draw.arc((80, 8, 124, 58), start=25, end=310, fill=(255, 74, 128, 255), width=3)
    target.parent.mkdir(parents=True, exist_ok=True)
    im.save(target)


def write_mtl(path: Path) -> None:
    with path.open("w", encoding="utf-8") as f:
        for material in MATERIALS:
            f.write(
                f"newmtl {material}\n"
                "Ka 1.0 1.0 1.0\n"
                "Kd 1.0 1.0 1.0\n"
                "Ks 0.18 0.18 0.18\n"
                "Ns 48.0\n"
                "d 1.0\n"
                "illum 2\n"
                "map_Kd #texture0\n\n"
            )


def remap_existing_obj(name: str) -> None:
    path = MODELS / f"{name}.obj"
    if not path.is_file():
        raise SystemExit(f"Missing generated OBJ mesh: {path}")
    # Rebuild texture coordinates deterministically per active material. This
    # avoids carrying UVs from the old 128x64 atlas into the corrected 128x128 one.
    lines = path.read_text(encoding="utf-8").splitlines()
    current = None
    uv_slot = 0
    out = []
    for line in lines:
        if line.startswith("usemtl "):
            current = line.split(maxsplit=1)[1]
            uv_slot = 0
            out.append(line)
        elif line.startswith("vt "):
            if current not in MATERIALS:
                raise SystemExit(f"{name}: OBJ references unknown material {current!r}")
            u0, u1 = MATERIALS[current]
            coords = (
                (u0 + 0.02, 0.08),
                ((u0 + u1) / 2.0, 0.92),
                (u1 - 0.02, 0.08),
            )
            u, v = coords[uv_slot % 3]
            out.append(f"vt {u:.6f} {v:.6f}")
            uv_slot += 1
        else:
            out.append(line)
    if sum(line.startswith("f ") for line in out) < 40:
        raise SystemExit(f"{name}: generated OBJ has too few faces")
    if sum(line.startswith("vt ") for line in out) != 3 * sum(line.startswith("f ") for line in out):
        raise SystemExit(f"{name}: OBJ face/UV counts do not match")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    write_mtl(MODELS / f"{name}.mtl")


class ObjBuilder:
    def __init__(self, name: str):
        self.name = name
        self.vertices = []
        self.face_lines = []
        self.vertex_index = 0
        self.uv_index = 0

    @staticmethod
    def norm(v):
        length = math.sqrt(sum(x * x for x in v))
        return tuple(x / length for x in v) if length > 1e-8 else (0.0, 1.0, 0.0)

    @staticmethod
    def cross(a, b):
        return (a[1]*b[2] - a[2]*b[1],
                a[2]*b[0] - a[0]*b[2],
                a[0]*b[1] - a[1]*b[0])

    @staticmethod
    def add(a, b):
        return tuple(a[i] + b[i] for i in range(3))

    @staticmethod
    def mul(a, s):
        return tuple(x * s for x in a)

    def tri(self, a, b, c, material):
        self.face_lines.append(f"usemtl {material}")
        u0, u1 = MATERIALS[material]
        uv_coords = (
            (u0 + 0.02, 0.08),
            ((u0 + u1) / 2.0, 0.92),
            (u1 - 0.02, 0.08),
        )
        ids = []
        for point, uv in zip((a, b, c), uv_coords):
            self.vertices.append(point)
            self.vertex_index += 1
            self.uv_index += 1
            ids.append((self.vertex_index, self.uv_index))
            self.face_lines.append(f"vt {uv[0]:.6f} {uv[1]:.6f}")
        self.face_lines.append("f " + " ".join(f"{v}/{t}" for v, t in ids))

    def quad(self, a, b, c, d, material):
        self.tri(a, b, c, material)
        self.tri(a, c, d, material)

    def beam(self, a, b, radius, material, sides=8):
        axis = self.norm(tuple(b[i] - a[i] for i in range(3)))
        reference = (0.0, 1.0, 0.0) if abs(axis[1]) < 0.90 else (1.0, 0.0, 0.0)
        u = self.norm(self.cross(axis, reference))
        v = self.norm(self.cross(axis, u))
        rings = []
        for point in (a, b):
            ring = []
            for i in range(sides):
                angle = 2.0 * math.pi * i / sides
                offset = self.add(self.mul(u, math.cos(angle) * radius),
                                  self.mul(v, math.sin(angle) * radius))
                ring.append(self.add(point, offset))
            rings.append(ring)
        for i in range(sides):
            j = (i + 1) % sides
            self.quad(rings[0][i], rings[0][j], rings[1][j], rings[1][i], material)
            self.tri(a, rings[0][j], rings[0][i], material)
            self.tri(b, rings[1][i], rings[1][j], material)

    def cylinder_y(self, y0, y1, radius, material, sides=10, radius_top=None):
        rt = radius if radius_top is None else radius_top
        lo, hi = [], []
        for i in range(sides):
            angle = 2.0 * math.pi * i / sides
            lo.append((math.cos(angle) * radius, y0, math.sin(angle) * radius))
            hi.append((math.cos(angle) * rt, y1, math.sin(angle) * rt))
        for i in range(sides):
            j = (i + 1) % sides
            self.quad(lo[i], lo[j], hi[j], hi[i], material)
            self.tri((0, y0, 0), lo[j], lo[i], material)
            self.tri((0, y1, 0), hi[i], hi[j], material)

    def gem_y(self, levels, material="crystal", bevel_material="steel", sides=8):
        rings = []
        for y, rx, rz in levels:
            if rx <= 1e-5 or rz <= 1e-5:
                rings.append([(0.0, y, 0.0)])
            else:
                rings.append([
                    (math.cos(2.0 * math.pi * i / sides + math.pi / 8.0) * rx,
                     y,
                     math.sin(2.0 * math.pi * i / sides + math.pi / 8.0) * rz)
                    for i in range(sides)
                ])
        for r in range(len(rings) - 1):
            lower, upper = rings[r], rings[r + 1]
            if len(lower) == 1:
                for i in range(sides):
                    j = (i + 1) % sides
                    self.tri(lower[0], upper[j], upper[i],
                             material if i % 2 else bevel_material)
            elif len(upper) == 1:
                for i in range(sides):
                    j = (i + 1) % sides
                    self.tri(lower[i], lower[j], upper[0],
                             material if i % 2 else bevel_material)
            else:
                for i in range(sides):
                    j = (i + 1) % sides
                    self.quad(lower[i], lower[j], upper[j], upper[i],
                              material if i % 3 else bevel_material)

    def ribbon_blade(self, outer, inner, half_depth=0.026):
        zf, zb = half_depth, -half_depth
        for i in range(len(outer) - 1):
            of0 = (outer[i][0], outer[i][1], zf)
            of1 = (outer[i + 1][0], outer[i + 1][1], zf)
            inf0 = (inner[i][0], inner[i][1], zf)
            inf1 = (inner[i + 1][0], inner[i + 1][1], zf)
            ob0 = (outer[i][0], outer[i][1], zb)
            ob1 = (outer[i + 1][0], outer[i + 1][1], zb)
            inb0 = (inner[i][0], inner[i][1], zb)
            inb1 = (inner[i + 1][0], inner[i + 1][1], zb)

            # Broad front face and dark back face of the crescent blade.
            self.quad(of0, of1, inf1, inf0, "steel")
            self.quad(ob0, inb0, inb1, ob1, "obsidian")
            # Real thickness along both curved edges.
            self.quad(of0, ob0, ob1, of1, "obsidian")
            self.quad(inf0, inf1, inb1, inb0, "crimson")

            # A narrow crimson cutting line and a raised steel ridge.
            self.beam((inner[i][0], inner[i][1], zf + 0.006),
                      (inner[i + 1][0], inner[i + 1][1], zf + 0.006),
                      0.008, "crimson", 6)
            mid0 = ((outer[i][0] + inner[i][0]) * 0.5,
                    (outer[i][1] + inner[i][1]) * 0.5, zf + 0.004)
            mid1 = ((outer[i + 1][0] + inner[i + 1][0]) * 0.5,
                    (outer[i + 1][1] + inner[i + 1][1]) * 0.5, zf + 0.004)
            self.beam(mid0, mid1, 0.0045, "crimson", 5)

    def save(self, directory: Path) -> tuple[Path, Path]:
        directory.mkdir(parents=True, exist_ok=True)
        obj = directory / f"{self.name}.obj"
        mtl = directory / f"{self.name}.mtl"
        with obj.open("w", encoding="utf-8") as f:
            f.write(f"mtllib {self.name}.mtl\no {self.name}\n")
            for x, y, z in self.vertices:
                f.write(f"v {x:.6f} {y:.6f} {z:.6f}\n")
            for line in self.face_lines:
                f.write(line + "\n")
        write_mtl(mtl)
        return obj, mtl


def make_scythe() -> ObjBuilder:
    b = ObjBuilder("rift_scythe")
    # Long dark pole with separate metal rings and a spiral crimson grip.
    b.cylinder_y(-0.50, 0.34, 0.027, "obsidian", 12)
    b.cylinder_y(-0.48, 0.31, 0.012, "steel", 8)
    b.cylinder_y(-0.50, -0.46, 0.048, "gold", 10)
    b.cylinder_y(0.28, 0.34, 0.060, "gold", 10)
    b.gem_y([(-0.54, 0.0, 0.0), (-0.51, 0.045, 0.045),
             (-0.47, 0.025, 0.025), (-0.45, 0.0, 0.0)], "crystal", "gold")
    b.gem_y([(0.27, 0.0, 0.0), (0.31, 0.060, 0.050),
             (0.39, 0.050, 0.043), (0.45, 0.0, 0.0)], "crystal", "crimson")
    for y in (-0.39, -0.20, -0.02, 0.15):
        b.cylinder_y(y, y + 0.014, 0.043, "gold", 10)
    for step in range(30):
        t0, t1 = step / 30.0, (step + 1) / 30.0
        y0, y1 = -0.36 + t0 * 0.48, -0.36 + t1 * 0.48
        a0, a1 = t0 * math.pi * 6.5, t1 * math.pi * 6.5
        p0 = (0.031 * math.cos(a0), y0, 0.031 * math.sin(a0))
        p1 = (0.031 * math.cos(a1), y1, 0.031 * math.sin(a1))
        b.beam(p0, p1, 0.0055, "crimson", 5)

    # Black-metal socket and short arm attach the curved blade to the pole.
    b.beam((0.0, 0.24, 0.0), (0.15, 0.38, 0.0), 0.044, "obsidian", 10)
    b.beam((0.02, 0.26, 0.018), (0.16, 0.39, 0.018), 0.012, "gold", 8)

    # Large crescent: outer spine and inner cutting arc converge at both tips.
    outer = [
        (0.055, 0.25), (0.16, 0.45), (0.34, 0.65),
        (0.56, 0.80), (0.79, 0.87)
    ]
    inner = [
        (0.055, 0.25), (0.18, 0.34), (0.33, 0.47),
        (0.52, 0.63), (0.79, 0.87)
    ]
    b.ribbon_blade(outer, inner, 0.030)

    # Additional obsidian edge spine and two crimson fracture filaments.
    for i in range(len(outer) - 1):
        p0 = (outer[i][0], outer[i][1], -0.004)
        p1 = (outer[i + 1][0], outer[i + 1][1], -0.004)
        b.beam(p0, p1, 0.010, "obsidian", 6)
    b.beam((0.22, 0.38, 0.038), (0.34, 0.52, 0.038), 0.0045, "crimson", 5)
    b.beam((0.40, 0.56, 0.038), (0.53, 0.69, 0.038), 0.0045, "crimson", 5)

    # A final small obsidian hook and gold pin lock the blade into the head.
    b.beam((0.06, 0.25, 0.0), (0.11, 0.32, 0.0), 0.024, "obsidian", 8)
    b.gem_y([(0.22, 0.0, 0.0), (0.25, 0.04, 0.035),
             (0.30, 0.0, 0.0)], "crystal", "gold")
    return b


# Repair the two existing item textures without replacing their 3D geometry.
for name in ("rift_staff", "rift_kunai"):
    model_path = MODELS / f"{name}.json"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    if model.get("loader") != "neoforge:obj":
        raise SystemExit(f"{name}: expected the NeoForge OBJ loader")
    remap_existing_obj(name)
    make_atlas(name, TEXTURES / f"{name}.png")

# Generate the Blockbench scythe assets in KubeJS's resource namespace.
KUBE_MODELS.mkdir(parents=True, exist_ok=True)
KUBE_TEXTURES.mkdir(parents=True, exist_ok=True)
scythe_builder = make_scythe()
scythe_builder.save(KUBE_MODELS)
make_atlas("rift_scythe", KUBE_TEXTURES / "rift_scythe.png")
scythe_display = {
    "thirdperson_righthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.35], "scale": [0.78, 0.78, 0.78]},
    "thirdperson_lefthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.35], "scale": [0.78, 0.78, 0.78]},
    "firstperson_righthand": {"rotation": [0, -90, 12], "translation": [1.0, 2.6, 1.0], "scale": [0.72, 0.72, 0.72]},
    "firstperson_lefthand": {"rotation": [0, 90, -12], "translation": [1.0, 2.6, 1.0], "scale": [0.72, 0.72, 0.72]},
    "gui": {"rotation": [20, 135, 0], "scale": [0.88, 0.88, 0.88]},
    "ground": {"translation": [0, 1.5, 0], "scale": [0.70, 0.70, 0.70]},
    "fixed": {"scale": [0.74, 0.74, 0.74]},
}
scythe_model = {
    "loader": "neoforge:obj",
    "model": "kubejs:models/item/rift_scythe.obj",
    "textures": {
        "texture0": "kubejs:item/rift_scythe",
        "particle": "kubejs:item/rift_scythe",
    },
    "display": scythe_display,
    "automatic_culling": False,
    "shade_quads": True,
    "flip_v": True,
    "emissive_ambient": False,
}
(KUBE_MODELS / "rift_scythe.json").write_text(
    json.dumps(scythe_model, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)

# Minecraft 1.21+ item definition points the registered KubeJS item at its
# custom model resource. Keep the model itself in models/item/.
item_def_dir = KUBE_ASSETS / "items"
item_def_dir.mkdir(parents=True, exist_ok=True)
(item_def_dir / "rift_scythe.json").write_text(
    json.dumps({
        "model": {
            "type": "minecraft:model",
            "model": "kubejs:item/rift_scythe"
        }
    }, ensure_ascii=False, indent=2) + "\\n",
    encoding="utf-8"
)

# Localized KubeJS item name.
lang_dir = KUBE_ASSETS / "lang"
lang_dir.mkdir(parents=True, exist_ok=True)
for locale, label in (("ru_ru", "Коса Разлома"), ("en_us", "Rift Scythe")):
    path = lang_dir / f"{locale}.json"
    data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    data["item.kubejs.rift_scythe"] = label
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Fail the build rather than package a model with missing, non-square, or unbound textures.
for directory, namespace in ((MODELS, "riftlord"), (KUBE_MODELS, "kubejs")):
    for name in (("rift_staff", "rift_kunai") if namespace == "riftlord" else ("rift_scythe",)):
        model = json.loads((directory / f"{name}.json").read_text(encoding="utf-8"))
        if model.get("loader") != "neoforge:obj":
            raise SystemExit(f"{name}: OBJ loader is missing")
        obj = (directory / f"{name}.obj").read_text(encoding="utf-8")
        mtl = (directory / f"{name}.mtl").read_text(encoding="utf-8")
        if obj.count("\nf ") < 40 or obj.count("\nvt ") != obj.count("\nf ") * 3:
            raise SystemExit(f"{name}: invalid or incomplete OBJ face/UV geometry")
        if "map_Kd #texture0" not in mtl:
            raise SystemExit(f"{name}: MTL does not bind the texture0 atlas")
        texture_dir = TEXTURES if namespace == "riftlord" else KUBE_TEXTURES
        with Image.open(texture_dir / f"{name}.png") as texture:
            if texture.size != (128, 128):
                raise SystemExit(f"{name}: texture must be 128x128, got {texture.size}")
            if texture.mode != "RGBA":
                raise SystemExit(f"{name}: texture must use RGBA mode")

# Patch the KubeJS recipe script to add the new custom weapon.
recipe_path = Path("kubejs/server_scripts/riftlord_recipes.js")
recipe = recipe_path.read_text(encoding="utf-8")
marker = "  console.info('[Rift Lord] KubeJS recipe integration loaded.');"
if marker not in recipe:
    raise SystemExit("KubeJS recipe marker was not found")
if "kubejs:rift_scythe" not in recipe:
    recipe = recipe.replace(
        marker,
        """  event.shaped('kubejs:rift_scythe', [
    ' MR',
    ' CK',
    ' N '
  ], {
    M: 'riftlord:monarch_metal',
    R: 'riftlord:refined_netherite',
    C: 'riftlord:rift_core',
    K: 'minecraft:crying_obsidian',
    N: 'minecraft:netherite_ingot'
  }).id('riftlord:rift_scythe');

""" + marker,
        1
    )
    recipe_path.write_text(recipe, encoding="utf-8")

print("Weapon asset repair passed: Rift Staff and Rift Kunai now use square 128x128 atlases.")
print("Blockbench Rift Scythe OBJ/MTL mesh and texture generated for KubeJS.")
