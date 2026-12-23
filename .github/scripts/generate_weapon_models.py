from pathlib import Path
import json
import math
from PIL import Image, ImageDraw

JAVA = Path("src/main/java/com/example/riftlord")
ASSETS = Path("src/main/resources/assets/riftlord")
MODELS = ASSETS / "models/item"
TEXTURES = ASSETS / "textures/item"


def replace_once(path: Path, old: str, new: str, label: str):
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one matching block, found {count}.")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


# ---------------------------------------------------------------------------
# Intro rift: slightly larger while the player falls, then smoothly narrows
# over the full two-minute ground-visible lifetime.
# ---------------------------------------------------------------------------
visual_path = JAVA / "RiftTearVisual.java"
replace_once(
    visual_path,
    """        } else if (stage == 3) {
            open = 1.0 - Math.max(0.0, Math.min(1.0, age / 15.0));
        } else {""",
    """        } else if (stage == 3) {
            open = 1.0 - Math.max(0.0, Math.min(1.0, age / 15.0));
        } else if (stage == 5) {
            // The arrival rift closes continuously, with visible progress every second.
            double progress = Math.max(0.0, Math.min(1.0, age / 2400.0));
            double eased = progress * progress * (3.0 - 2.0 * progress);
            open = 1.0 - eased;
        } else {""",
    "arrival rift closing animation",
)
client_path = JAVA / "RiftIntroClient.java"
replace_once(client_path, "pose.scale(4.8F, 4.8F, 1.0F);",
             "pose.scale(5.9F, 5.9F, 1.0F);", "arrival rift scale")
replace_once(client_path, "visualAge, visualAge, 2400);",
             "visualAge, visualAge, active ? 2 : 5);", "arrival rift open/close stages")


# ---------------------------------------------------------------------------
# Generate native in-game Wavefront OBJ meshes. These are triangle meshes,
# not the cuboid-only Minecraft JSON element model. The model assets are stored directly in the mod
# OBJ and re-export the OBJ/MTL pair without external tools.
# ---------------------------------------------------------------------------
MATERIALS = {
    "steel": (0.00, 0.20),
    "obsidian": (0.20, 0.40),
    "crimson": (0.40, 0.60),
    "gold": (0.60, 0.80),
    "crystal": (0.80, 1.00),
}

def make_atlas(name: str):
    im = Image.new("RGBA", (128, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    palettes = {
        "steel": ((36, 40, 55), (220, 228, 242)),
        "obsidian": ((8, 6, 18), (93, 52, 94)),
        "crimson": ((60, 4, 28), (255, 54, 112)),
        "gold": ((67, 35, 18), (255, 221, 130)),
        "crystal": ((33, 6, 43), (255, 190, 224)),
    }
    for material, (u0, u1) in MATERIALS.items():
        x0 = int(u0 * 128)
        x1 = int(u1 * 128) - 1
        low, high = palettes[material]
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            for y in range(64):
                v = y / 63.0
                shine = 0.16 * math.sin(v * math.pi * 2.0 + t * 5.0)
                c = tuple(max(0, min(255, int(low[k] * (1-v) + high[k] * v + shine * high[k]))) for k in range(3))
                draw.point((x, y), fill=(*c, 255))
    # Fine facets and inlay marks make each strip look forged rather than flat.
    for x in (10, 36, 62, 88, 114):
        draw.line((x, 3, x + 7, 16, x + 2, 30), fill=(255, 235, 248, 170), width=2)
        draw.line((x + 3, 35, x + 10, 48, x + 4, 61), fill=(12, 4, 20, 150), width=2)
    if name == "rift_staff":
        for y in (12, 27, 43, 55):
            draw.line((65, y, 76, y - 5, 85, y + 2), fill=(255, 102, 158, 255), width=2)
    else:
        draw.line((65, 4, 78, 20, 71, 34, 86, 54), fill=(255, 220, 238, 255), width=3)
    im.save(TEXTURES / f"{name}.png")


class ObjBuilder:
    def __init__(self, name: str):
        self.name = name
        self.vertices = []
        self.faces = []
        self.uv_index = 0
        self.vertex_index = 0

    @staticmethod
    def norm(v):
        length = math.sqrt(sum(x*x for x in v))
        return tuple(x / length for x in v) if length > 1e-8 else (0.0, 1.0, 0.0)

    @staticmethod
    def cross(a, b):
        return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])

    @staticmethod
    def add(a, b):
        return tuple(a[i] + b[i] for i in range(3))

    @staticmethod
    def mul(a, s):
        return tuple(x*s for x in a)

    def tri(self, a, b, c, material):
        points = (a, b, c)
        ids = []
        self.faces.append(f"usemtl {material}")
        u0, u1 = MATERIALS[material]
        for point, uv in zip(points, ((u0 + 0.02, 0.08), ((u0 + u1) * 0.5, 0.92), (u1 - 0.02, 0.08))):
            self.vertices.append(point)
            self.uv_index += 1
            self.vertex_index += 1
            ids.append((self.vertex_index, self.uv_index, uv))
        for vertex, tex, uv in ids:
            self.faces.append(f"vt {uv[0]:.6f} {uv[1]:.6f}")
        self.faces.append("f " + " ".join(f"{v}/{t}" for v, t, _ in ids))

    def quad(self, a, b, c, d, material):
        self.tri(a, b, c, material)
        self.tri(a, c, d, material)

    def beam(self, a, b, radius, material, sides=8):
        axis = self.norm(tuple(b[i]-a[i] for i in range(3)))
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
            lo.append((math.cos(angle)*radius, y0, math.sin(angle)*radius))
            hi.append((math.cos(angle)*rt, y1, math.sin(angle)*rt))
        for i in range(sides):
            j = (i + 1) % sides
            self.quad(lo[i], lo[j], hi[j], hi[i], material)
            self.tri((0, y0, 0), lo[j], lo[i], material)
            self.tri((0, y1, 0), hi[i], hi[j], material)

    def gem_y(self, levels, material="crystal", bevel_material="steel", sides=8):
        rings = []
        for y, rx, rz in levels:
            if rx <= 0.00001 or rz <= 0.00001:
                rings.append([(0.0, y, 0.0)])
            else:
                ring = []
                for i in range(sides):
                    angle = 2.0 * math.pi * i / sides + math.pi / 8.0
                    ring.append((math.cos(angle)*rx, y, math.sin(angle)*rz))
                rings.append(ring)
        for r in range(len(rings)-1):
            lower, upper = rings[r], rings[r+1]
            if len(lower) == 1:
                for i in range(sides):
                    j = (i+1) % sides
                    self.tri(lower[0], upper[j], upper[i], material if i % 2 else bevel_material)
            elif len(upper) == 1:
                for i in range(sides):
                    j = (i+1) % sides
                    self.tri(lower[i], lower[j], upper[0], material if i % 2 else bevel_material)
            else:
                for i in range(sides):
                    j = (i+1) % sides
                    mat = material if i % 3 else bevel_material
                    self.quad(lower[i], lower[j], upper[j], upper[i], mat)

    def save(self):
        obj = MODELS / f"{self.name}.obj"
        mtl = MODELS / f"{self.name}.mtl"
        with obj.open("w", encoding="utf-8") as f:
            f.write(f"mtllib {self.name}.mtl\no {self.name}\n")
            for x, y, z in self.vertices:
                f.write(f"v {x:.6f} {y:.6f} {z:.6f}\n")
            for line in self.faces:
                f.write(line + "\n")
        with mtl.open("w", encoding="utf-8") as f:
            for material in MATERIALS:
                f.write(f"newmtl {material}\nKa 1.0 1.0 1.0\nKd 1.0 1.0 1.0\nKs 0.16 0.16 0.16\nNs 36.0\nd 1.0\nillum 2\nmap_Kd #texture0\n\n")
        return obj, mtl


def make_staff():
    b = ObjBuilder("rift_staff")
    # Slim, faceted dark-metal haft with raised steel rails.
    b.cylinder_y(-0.47, 0.29, 0.030, "obsidian", 10)
    b.cylinder_y(-0.43, 0.27, 0.014, "steel", 8)
    b.cylinder_y(-0.45, -0.36, 0.043, "crimson", 10)
    b.cylinder_y(-0.46, -0.42, 0.050, "gold", 10)
    b.cylinder_y(0.21, 0.25, 0.060, "gold", 10)
    for y in (-0.34, -0.16, 0.02, 0.16):
        b.cylinder_y(y, y+0.012, 0.046, "gold", 10)
    # Twisted crimson grip inlay.
    for step in range(24):
        t0, t1 = step / 24.0, (step+1) / 24.0
        y0, y1 = -0.32 + t0*0.49, -0.32 + t1*0.49
        a0, a1 = t0*math.pi*5.5, t1*math.pi*5.5
        p0 = (0.034*math.cos(a0), y0, 0.034*math.sin(a0))
        p1 = (0.034*math.cos(a1), y1, 0.034*math.sin(a1))
        b.beam(p0, p1, 0.0055, "crimson", 5)
    # Ornate pommel.
    b.gem_y([(-0.50, 0.0, 0.0), (-0.47, 0.045, 0.045), (-0.44, 0.025, 0.025), (-0.42, 0.0, 0.0)], "crystal", "gold")
    # Crown housing and clawed crystal mount.
    b.cylinder_y(0.25, 0.31, 0.095, "obsidian", 10)
    b.cylinder_y(0.28, 0.33, 0.082, "gold", 10)
    for i in range(4):
        angle = i * math.pi/2 + math.pi/4
        start = (math.cos(angle)*0.07, 0.29, math.sin(angle)*0.07)
        end = (math.cos(angle)*0.13, 0.41, math.sin(angle)*0.13)
        b.beam(start, end, 0.014, "gold", 6)
    # Faceted, jagged crimson crystal head with a bright inner shard.
    b.gem_y([(0.29, 0.075, 0.070), (0.35, 0.125, 0.090),
             (0.45, 0.092, 0.073), (0.53, 0.0, 0.0)], "crystal", "crimson", 8)
    b.gem_y([(0.34, 0.025, 0.023), (0.39, 0.055, 0.042),
             (0.47, 0.0, 0.0)], "crimson", "crystal", 6)
    return b


def make_kunai():
    b = ObjBuilder("rift_kunai")
    # Octagonal wrapped grip and solid pommel.
    b.cylinder_y(-0.43, 0.025, 0.034, "obsidian", 8, 0.028)
    b.cylinder_y(-0.45, -0.41, 0.047, "gold", 8)
    b.cylinder_y(-0.015, 0.025, 0.050, "gold", 8)
    for y in (-0.35, -0.27, -0.19, -0.11, -0.03):
        b.cylinder_y(y, y+0.009, 0.039, "steel", 8)
    # Raised helical crimson cord.
    for step in range(28):
        t0, t1 = step / 28.0, (step+1) / 28.0
        y0, y1 = -0.39 + t0*0.37, -0.39 + t1*0.37
        a0, a1 = t0*math.pi*8.0, t1*math.pi*8.0
        p0 = (0.038*math.cos(a0), y0, 0.038*math.sin(a0))
        p1 = (0.038*math.cos(a1), y1, 0.038*math.sin(a1))
        b.beam(p0, p1, 0.0055, "crimson", 5)
    # Broad swept guard with separate sharpened wing tips.
    b.beam((-0.21, 0.035, 0.0), (0.21, 0.035, 0.0), 0.027, "obsidian", 8)
    b.beam((-0.20, 0.055, 0.0), (0.20, 0.055, 0.0), 0.012, "gold", 8)
    b.beam((-0.21, 0.035, 0.0), (-0.28, 0.11, 0.0), 0.017, "steel", 6)
    b.beam((0.21, 0.035, 0.0), (0.28, 0.11, 0.0), 0.017, "steel", 6)
    # Three-dimensional leaf blade: tapered diamond cross section with a raised ridge.
    b.gem_y([(0.055, 0.018, 0.015), (0.12, 0.090, 0.030),
             (0.31, 0.105, 0.027), (0.45, 0.065, 0.020),
             (0.53, 0.0, 0.0)], "steel", "obsidian", 8)
    b.gem_y([(0.11, 0.010, 0.012), (0.18, 0.024, 0.018),
             (0.43, 0.012, 0.012), (0.50, 0.0, 0.0)], "crimson", "crystal", 6)
    return b


# Build resources in the standard NeoForge OBJ model format.
MODELS.mkdir(parents=True, exist_ok=True)
TEXTURES.mkdir(parents=True, exist_ok=True)
for name in ("rift_staff", "rift_kunai"):
    make_atlas(name)

display_staff = {
    "thirdperson_righthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.25], "scale": [0.80, 0.80, 0.80]},
    "thirdperson_lefthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.25], "scale": [0.80, 0.80, 0.80]},
    "firstperson_righthand": {"rotation": [0, -90, 18], "translation": [1.0, 2.8, 1.0], "scale": [0.74, 0.74, 0.74]},
    "firstperson_lefthand": {"rotation": [0, 90, -18], "translation": [1.0, 2.8, 1.0], "scale": [0.74, 0.74, 0.74]},
    "gui": {"rotation": [22, 135, 0], "scale": [0.82, 0.82, 0.82]},
    "ground": {"translation": [0, 2, 0], "scale": [0.76, 0.76, 0.76]},
    "fixed": {"scale": [0.78, 0.78, 0.78]},
}
display_kunai = {
    "thirdperson_righthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.0], "scale": [0.90, 0.90, 0.90]},
    "thirdperson_lefthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.0], "scale": [0.90, 0.90, 0.90]},
    "firstperson_righthand": {"rotation": [0, -90, 18], "translation": [1.1, 2.4, 1.1], "scale": [0.82, 0.82, 0.82]},
    "firstperson_lefthand": {"rotation": [0, 90, -18], "translation": [1.1, 2.4, 1.1], "scale": [0.82, 0.82, 0.82]},
    "gui": {"rotation": [20, 135, 0], "scale": [0.95, 0.95, 0.95]},
    "ground": {"translation": [0, 0, 0], "scale": [0.82, 0.82, 0.82]},
    "fixed": {"scale": [0.82, 0.82, 0.82]},
}

for name, builder, display in (
    ("rift_staff", make_staff(), display_staff),
    ("rift_kunai", make_kunai(), display_kunai),
):
    builder.save()
    model = {
        "loader": "neoforge:obj",
        "model": f"riftlord:models/item/{name}.obj",
        "textures": {
            "texture0": f"riftlord:item/{name}",
            "particle": f"riftlord:item/{name}",
        },
        "display": display,
        "automatic_culling": False,
        "shade_quads": True,
        "flip_v": True,
        "emissive_ambient": False,
    }
    (MODELS / f"{name}.json").write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")


# Strengthen final audit to ensure these are actual OBJ meshes, not cuboids.
audit_path = Path(".github/scripts/final_build_validation.py")
audit = audit_path.read_text(encoding="utf-8")
old_intro_marker = '"visualAge, visualAge, 2400",'
if audit.count(old_intro_marker) == 1:
    audit = audit.replace(old_intro_marker, '"visualAge, visualAge, active ? 2 : 5",', 1)
elif audit.count('"visualAge, visualAge, active ? 2 : 5",') != 1:
    raise SystemExit("Could not update the intro visual audit marker safely.")
old_audit = """for filename in ("rift_kunai.json", "rift_staff.json"):
    path = ASSETS / "models/item" / filename
    if path.exists():
        try:
            model = json.loads(path.read_text(encoding="utf-8"))
            if len(model.get("elements", [])) < 12:
                errors.append(f"{path}: expected at least 12 separate 3D geometry parts")
        except Exception as exc:
            errors.append(f"{path}: invalid JSON ({exc})")
"""
new_audit = """for name in ("rift_kunai", "rift_staff"):
    path = ASSETS / "models/item" / f"{name}.json"
    try:
        model = json.loads(path.read_text(encoding="utf-8"))
        if model.get("loader") != "neoforge:obj":
            errors.append(f"{path}: expected NeoForge OBJ model loader")
        for suffix in (".obj", ".mtl"):
            mesh = ASSETS / "models/item" / f"{name}{suffix}"
            if not mesh.is_file():
                errors.append(f"{mesh}: native OBJ mesh resource is missing")
        obj_text = (ASSETS / "models/item" / f"{name}.obj").read_text(encoding="utf-8")
        if obj_text.count("\\nf ") < 40:
            errors.append(f"{name}: OBJ mesh has too few polygon faces")
        if "map_Kd #texture0" not in (ASSETS / "models/item" / f"{name}.mtl").read_text(encoding="utf-8"):
            errors.append(f"{name}: OBJ material does not bind the item texture")
    except Exception as exc:
        errors.append(f"{path}: invalid OBJ model setup ({exc})")

rift_visual = (JAVA / "RiftTearVisual.java").read_text(encoding="utf-8")
if "stage == 5" not in rift_visual or "age / 2400.0" not in rift_visual:
    errors.append("RiftTearVisual.java: gradual two-minute arrival rift closure is missing")
intro_client = (JAVA / "RiftIntroClient.java").read_text(encoding="utf-8")
if "pose.scale(5.9F, 5.9F, 1.0F)" not in intro_client or "active ? 2 : 5" not in intro_client:
    errors.append("RiftIntroClient.java: enlarged arrival rift or closing stage is missing")
"""
if audit.count(old_audit) != 1:
    raise SystemExit("Could not locate old cuboid-model audit block.")
audit = audit.replace(old_audit, new_audit, 1)
audit_path.write_text(audit, encoding="utf-8")

for name in ("rift_kunai", "rift_staff"):
    obj = MODELS / f"{name}.obj"
    if not obj.is_file() or obj.read_text(encoding="utf-8").count("\nf ") < 40:
        raise SystemExit(f"Generated native game mesh is incomplete: {obj}")
    model = json.loads((MODELS / f"{name}.json").read_text(encoding="utf-8"))
    if model.get("loader") != "neoforge:obj":
        raise SystemExit(f"OBJ loader is missing for {name}")

print("Native OBJ meshes generated for Rift Staff and Rift Kunai.")
print("Arrival rift enlarged to 5.9x and closes smoothly over 120 seconds.")
