from pathlib import Path
import copy
import json
import math
import re
from PIL import Image, ImageDraw

ROOT = Path("src/main/java/com/example/riftlord")


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one matching source block, found {count}.")
    return source.replace(old, new, 1)


# ---------------------------------------------------------------------------
# Slash destruction: keep the ordinary attacks sharp, but reduce their cut
# density; the spatial slash also removes fluid blocks and waterlogged fluid.
# ---------------------------------------------------------------------------
abilities_path = ROOT / "Abilities.java"
abilities = abilities_path.read_text(encoding="utf-8")

abilities = abilities.replace(
    "import net.minecraft.world.level.block.Blocks;",
    "import net.minecraft.world.level.block.Blocks;\n"
    "import net.minecraft.world.level.block.LiquidBlock;\n"
    "import net.minecraft.world.level.block.state.properties.BlockStateProperties;",
    1,
)

old_cut_loop = """                    if (f.breaks) {
                        cut(f, BlockPos.containing(at));
                        if (f.big) {
                            cut(f, BlockPos.containing(at.add(f.across.scale(0.7))));
                            cut(f, BlockPos.containing(at.subtract(f.across.scale(0.7))));
                            cut(f, BlockPos.containing(at.add(f.across.scale(1.3))));
                            cut(f, BlockPos.containing(at.subtract(f.across.scale(1.3))));
                            for (int dy = 1; dy <= 3; dy++) {
                                cut(f, BlockPos.containing(at.add(0, dy, 0)));
                                cut(f, BlockPos.containing(at.add(0, -dy, 0)));
                                cut(f, BlockPos.containing(at.add(f.across.scale(0.7)).add(0, dy, 0)));
                                cut(f, BlockPos.containing(at.subtract(f.across.scale(0.7)).add(0, dy, 0)));
                                cut(f, BlockPos.containing(at.add(f.across.scale(0.7)).add(0, -dy, 0)));
                                cut(f, BlockPos.containing(at.subtract(f.across.scale(0.7)).add(0, -dy, 0)));
                            }
                        } else {
                            cut(f, BlockPos.containing(at.add(0, 1, 0)));
                            cut(f, BlockPos.containing(at.add(0, -1, 0)));
                        }
                    }"""
new_cut_loop = """                    if (f.breaks) {
                        if (f.big) {
                            cut(f, BlockPos.containing(at));
                            cut(f, BlockPos.containing(at.add(f.across.scale(0.7))));
                            cut(f, BlockPos.containing(at.subtract(f.across.scale(0.7))));
                            cut(f, BlockPos.containing(at.add(f.across.scale(1.3))));
                            cut(f, BlockPos.containing(at.subtract(f.across.scale(1.3))));
                            for (int dy = 1; dy <= 3; dy++) {
                                cut(f, BlockPos.containing(at.add(0, dy, 0)));
                                cut(f, BlockPos.containing(at.add(0, -dy, 0)));
                                cut(f, BlockPos.containing(at.add(f.across.scale(0.7)).add(0, dy, 0)));
                                cut(f, BlockPos.containing(at.subtract(f.across.scale(0.7)).add(0, dy, 0)));
                                cut(f, BlockPos.containing(at.add(f.across.scale(0.7)).add(0, -dy, 0)));
                                cut(f, BlockPos.containing(at.subtract(f.across.scale(0.7)).add(0, -dy, 0)));
                            }
                        } else {
                            // Ordinary and double slashes now cut a narrower, sparser ribbon.
                            int sample = (int) Math.floor(s * 2.0);
                            if ((sample & 1) == 0 && Math.abs(t) <= 0.80) {
                                cut(f, BlockPos.containing(at));
                            }
                            if ((sample & 3) == 0 && Math.abs(t) <= 0.35) {
                                cut(f, BlockPos.containing(at.add(0, 1, 0)));
                                cut(f, BlockPos.containing(at.add(0, -1, 0)));
                            }
                        }
                    }"""
abilities = replace_once(abilities, old_cut_loop, new_cut_loop, "ordinary/double slash cut density")

old_cut_method = """    private static void cut(Flying f, BlockPos pos) {
        if (!f.level.isLoaded(pos) || !f.owner.mayBuild() || !f.level.mayInteract(f.owner, pos)) return;
        var state = f.level.getBlockState(pos);
        float hardness = state.getDestroySpeed(f.level, pos);
        // бедрок, обсидиан и блоки с содержимым (сундуки и т.п.) остаются целыми
        if (state.isAir() || hardness < 0 || hardness >= 50 || state.hasBlockEntity()) return;
        if (NeoForge.EVENT_BUS.post(new BlockEvent.BreakEvent(f.level, pos, state, f.owner)).isCanceled()) return;
        f.level.destroyBlock(pos, false, f.owner);
    }"""
new_cut_method = """    private static void cut(Flying f, BlockPos pos) {
        if (!f.level.isLoaded(pos) || !f.owner.mayBuild() || !f.level.mayInteract(f.owner, pos)) return;
        var state = f.level.getBlockState(pos);
        if (state.isAir()) return;

        // Only the spatial slash (big=true) severs fluids. Waterlogged blocks are
        // dried without destroying their solid block; standalone modded fluids are
        // removed even when their reported hardness is effectively unbreakable.
        if (f.big && !state.getFluidState().isEmpty()) {
            if (state.hasProperty(BlockStateProperties.WATERLOGGED)
                    && state.getValue(BlockStateProperties.WATERLOGGED)) {
                if (NeoForge.EVENT_BUS.post(new BlockEvent.BreakEvent(f.level, pos, state, f.owner)).isCanceled()) return;
                f.level.setBlock(pos, state.setValue(BlockStateProperties.WATERLOGGED, false), Block.UPDATE_CLIENTS);
                return;
            }
            if (!state.hasBlockEntity()) {
                if (NeoForge.EVENT_BUS.post(new BlockEvent.BreakEvent(f.level, pos, state, f.owner)).isCanceled()) return;
                if (state.getBlock() instanceof LiquidBlock || !state.getFluidState().isEmpty()) {
                    f.level.destroyBlock(pos, false, f.owner);
                    return;
                }
            }
        }

        float hardness = state.getDestroySpeed(f.level, pos);
        // Bedrock, obsidian and block entities remain protected for solid blocks.
        if (hardness < 0 || hardness >= 50 || state.hasBlockEntity()) return;
        if (NeoForge.EVENT_BUS.post(new BlockEvent.BreakEvent(f.level, pos, state, f.owner)).isCanceled()) return;
        f.level.destroyBlock(pos, false, f.owner);
    }"""
abilities = replace_once(abilities, old_cut_method, new_cut_method, "fluid-aware spatial cut")
abilities_path.write_text(abilities, encoding="utf-8")


# ---------------------------------------------------------------------------
# Staff: place the X-shaped attack over the terrain surface and align every
# projectile source directly above its ground target so beams fall vertically.
# ---------------------------------------------------------------------------
staff_path = ROOT / "RiftStaff.java"
staff = staff_path.read_text(encoding="utf-8")
staff = staff.replace(
    "import net.minecraft.core.particles.ParticleTypes;",
    "import net.minecraft.core.BlockPos;\n"
    "import net.minecraft.core.particles.ParticleTypes;\n"
    "import net.minecraft.world.level.levelgen.Heightmap;",
    1,
)

staff = replace_once(
    staff,
    "            storm.ground = player.pick(40, 1.0f, false).getLocation();",
    """            Vec3 picked = player.pick(40, 1.0f, false).getLocation();
            BlockPos surface = server.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                    BlockPos.containing(picked));
            storm.ground = new Vec3(picked.x, surface.getY(), picked.z);""",
    "staff ground anchor",
)

old_random_point = """    private static Vec3 randomCrossPoint(Storm storm) {
        var random = storm.level.random;
        double along = (random.nextDouble() * 2.0 - 1.0) * CROSS_REACH;
        double across = (random.nextDouble() * 2.0 - 1.0) * 8.0;
        return random.nextBoolean()
                ? storm.ground.add(along, 0.0, across)
                : storm.ground.add(across, 0.0, along);
    }"""
new_random_point = """    private static Vec3 surfacePoint(Storm storm, double x, double z) {
        BlockPos column = BlockPos.containing(x, storm.ground.y, z);
        if (storm.level.hasChunkAt(column)) {
            BlockPos surface = storm.level.getHeightmapPos(
                    Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, column);
            return new Vec3(x, surface.getY(), z);
        }
        // Do not generate distant chunks only to obtain a cosmetic impact height.
        return new Vec3(x, storm.ground.y, z);
    }

    private static Vec3 randomCrossPoint(Storm storm) {
        var random = storm.level.random;
        double angle = random.nextDouble() * Math.PI * 2.0;
        // sqrt(r) gives an even density across the whole disk, not a dense center.
        double radius = Math.sqrt(random.nextDouble()) * TARGET_RADIUS;
        double x = storm.ground.x + Math.cos(angle) * radius;
        double z = storm.ground.z + Math.sin(angle) * radius;
        return surfacePoint(storm, x, z);
    }"""
staff = replace_once(staff, old_random_point, new_random_point, "X distribution and ground-height helper")

staff = replace_once(
    staff,
    "                Vec3 target = victim == null ? randomCrossPoint(storm) : victim.position();",
    "                // Give every beam its own random point; mob selection must not stack beams.\n"
    "                Vec3 target = randomCrossPoint(storm);",
    "staff radial target point",
)

old_from = """                double along = (random.nextDouble() - 0.5) * CROSS_REACH * 1.8;
                double across = (random.nextDouble() - 0.5) * 15.0;
                Vec3 from = random.nextBoolean()
                        ? storm.portal.add(along, -1.5, across)
                        : storm.portal.add(across, -1.5, along);
                send(storm.level, storm.ground, new StormFxPayload(true, from, target, FALL));"""
new_from = """                // Keep X/Z identical at both ends: each lance is a vertical fall from the sky.
                Vec3 from = new Vec3(target.x, storm.portal.y - 1.5, target.z);
                send(storm.level, storm.ground, new StormFxPayload(true, from, target, FALL));"""
staff = replace_once(staff, old_from, new_from, "vertical staff beam origin")
staff = staff.replace(
    "раскрывает гигантский крест разлома у потолка мира.",
    "раскрывает гигантский заострённый X-образный разлом у потолка мира.",
    1,
)
staff_path.write_text(staff, encoding="utf-8")


# ---------------------------------------------------------------------------
# Sky rift: restore the broad four-arm cross, rotate it 45 degrees into an X,
# and sharpen all four ends into long crimson spatial blades.
# ---------------------------------------------------------------------------
storm_path = ROOT / "StormClient.java"
storm = storm_path.read_text(encoding="utf-8")
sky_pattern = re.compile(r"(?ms)^    private static void sky\(.*?^    \}")
new_sky = """    private static void sky(net.minecraft.client.renderer.MultiBufferSource.BufferSource buffers, Matrix4f matrix,
                            Vec3 center, float age, int life) {
        double opening = smooth(age / 22.0)
                * (1.0 - smooth((age - (life - 52.0)) / 52.0));
        if (opening <= 0.001) return;

        double pulse = 0.96 + 0.08 * Math.sin(age * 0.15);
        double yaw = 0.12 * Math.sin(age * 0.012);
        Vec3 worldX = new Vec3(Math.cos(yaw), 0.0, Math.sin(yaw));
        Vec3 worldZ = new Vec3(-Math.sin(yaw), 0.0, Math.cos(yaw));
        Vec3 diagonalA = worldX.add(worldZ).normalize();
        Vec3 diagonalB = worldX.subtract(worldZ).normalize();
        Vec3 c = center.add(0.0, 0.12 + Math.sin(age * 0.08) * 0.08, 0.0);

        double span = 156.0 * opening * pulse;
        double width = 6.6 * opening * pulse;
        Vec3 up = new Vec3(0.0, 1.0, 0.0);
        VertexConsumer glow = Fx.glow(buffers);

        // Four pointed blades form two crossed diagonals: a clear X silhouette
        // rather than a plus sign or a flat circular portal.
        for (Vec3 axis : new Vec3[]{diagonalA, diagonalB}) {
            for (int sign : new int[]{-1, 1}) {
                Vec3 dir = axis.scale(sign);
                Vec3 side = new Vec3(-dir.z, 0.0, dir.x);
                Vec3 tip = c.add(dir.scale(span));
                Vec3 shoulder = c.add(dir.scale(span * 0.70));
                Vec3 darkCenter = c.add(0.0, -0.10, 0.0);
                Vec3 redCenter = c.add(0.0, 0.00, 0.0);
                Vec3 hotCenter = c.add(0.0, 0.11, 0.0);

                // Deep outer silhouette, broad crimson body, then a narrow hot core.
                DomainRender.quad(glow, matrix, darkCenter,
                        shoulder.add(side.scale(width * 1.42)), tip.add(0.0, -0.10, 0.0),
                        shoulder.subtract(side.scale(width * 1.42)),
                        42, 0, 18, (int) (225 * opening));
                DomainRender.quad(glow, matrix, redCenter,
                        shoulder.add(side.scale(width)), tip, shoulder.subtract(side.scale(width)),
                        154, 4, 34, (int) (245 * opening));
                DomainRender.quad(glow, matrix, hotCenter,
                        shoulder.add(side.scale(width * 0.30)), tip.add(0.0, 0.12, 0.0),
                        shoulder.subtract(side.scale(width * 0.30)),
                        255, 42, 84, (int) (245 * opening));

                DomainRender.line(glow, matrix, redCenter, tip, up,
                        0.18 * opening, 95, 0, 22, (int) (195 * opening));
                DomainRender.line(glow, matrix, hotCenter, tip.add(0.0, 0.12, 0.0), up,
                        0.055 * opening, 255, 170, 190, (int) (255 * opening));

                // Jagged side seams make the arms read as sharpened spatial blades.
                for (int edge = -1; edge <= 1; edge += 2) {
                    Vec3 shoulderEdge = shoulder.add(side.scale(width * edge));
                    Vec3 tipEdge = tip.add(side.scale(width * 0.02 * edge));
                    DomainRender.line(glow, matrix, shoulderEdge, tipEdge, up,
                            0.045 * opening, 255, 68, 105, (int) (230 * opening));
                }

                // Small broken fragments peel from each blade, but stay attached to the X.
                for (int shard = 1; shard <= 3; shard++) {
                    double along = span * (0.18 + shard * 0.16);
                    double lateral = width * (1.45 + shard * 0.18)
                            * Math.sin(age * 0.08 + shard * 1.7);
                    Vec3 p = c.add(dir.scale(along)).add(side.scale(lateral));
                    Vec3 q = p.add(dir.scale(span * 0.035)).add(up.scale(0.35 + shard * 0.10));
                    DomainRender.quad(glow, matrix, p.add(side.scale(0.18)), q,
                            p.subtract(side.scale(0.18)), p.add(up.scale(0.05)),
                            215, 8, 48, (int) (205 * opening));
                }
            }
        }

        // Raised central obsidian gem, with two luminous diagonal cuts.
        Vec3 hub = c.add(0.0, 0.22, 0.0);
        double hubSize = 9.2 * opening;
        Vec3 a = diagonalA.scale(hubSize);
        Vec3 b = diagonalB.scale(hubSize);
        DomainRender.quad(glow, matrix, hub.add(a), hub.add(b), hub.subtract(a), hub.subtract(b),
                58, 0, 22, (int) (255 * opening));
        DomainRender.quad(glow, matrix, hub.add(a.scale(0.58)).add(0.0, 0.12, 0.0),
                hub.add(b.scale(0.58)).add(0.12, 0.12, 0.0),
                hub.subtract(a.scale(0.58)).add(0.0, 0.12, 0.0),
                hub.subtract(b.scale(0.58)).subtract(0.12, 0.0, 0.0),
                255, 38, 78, (int) (250 * opening));
        DomainRender.ring(glow, matrix, hub, 2.6 * opening, 0.12 * opening, (int) (255 * opening));
        Fx.end(buffers);
    }"""
m = sky_pattern.search(storm)
if not m:
    raise SystemExit("StormClient sky renderer was not found; refusing to replace an unknown method.")
storm = storm[:m.start()] + new_sky + storm[m.end():]
storm_path.write_text(storm, encoding="utf-8")


# Armor intentionally remains untouched here.  The 1.0.6 source model and
# original atlas textures are restored from riftlord_src.zip on every build.
# Keeping the original arm-side alignment is important for both player skins.

# Rebuild the staff as a slim 3D relic instead of the previous bulky UV-mapped block.
# Keep the existing hand/display transforms where possible, but scale the model
# to a believable staff silhouette in third-person and first-person views.
model_path = Path("src/main/resources/assets/riftlord/models/item/rift_staff.json")
old_model = json.loads(model_path.read_text(encoding="utf-8"))
display = old_model.get("display", {})
display["thirdperson_righthand"] = {
    "rotation": [-90, 0, 0], "translation": [0, 1.4, -2.25], "scale": [0.72, 0.72, 0.72]
}
display["thirdperson_lefthand"] = {
    "rotation": [-90, 0, 0], "translation": [0, 1.4, -2.25], "scale": [0.72, 0.72, 0.72]
}
display["firstperson_righthand"] = {
    "rotation": [0, -90, 18], "translation": [1.0, 2.8, 1.0], "scale": [0.66, 0.66, 0.66]
}
display["firstperson_lefthand"] = {
    "rotation": [0, 90, -18], "translation": [1.0, 2.8, 1.0], "scale": [0.66, 0.66, 0.66]
}
display["gui"] = {"rotation": [22, 135, 0], "translation": [0, 0, 0], "scale": [0.78, 0.78, 0.78]}
display["ground"] = {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.58, 0.58, 0.58]}
display["fixed"] = {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.7, 0.7, 0.7]}


def cube(start, end, uv, rotation=None):
    """Create one small textured 3D staff element with independent face UVs."""
    u, v, w, h = uv
    element = {
        "from": list(start),
        "to": list(end),
        "faces": {
            "north": {"uv": [u, v, u + w, v + h], "texture": "#layer0"},
            "south": {"uv": [u + w, v, u + 2 * w, v + h], "texture": "#layer0"},
            "east": {"uv": [u + 2 * w, v, u + 3 * w, v + h], "texture": "#layer0"},
            "west": {"uv": [u + 3 * w, v, u + 4 * w, v + h], "texture": "#layer0"},
            "up": {"uv": [u, v + h, u + w, v + h + w], "texture": "#layer0"},
            "down": {"uv": [u + w, v + h, u + 2 * w, v + h + w], "texture": "#layer0"},
        },
    }
    if rotation is not None:
        element["rotation"] = rotation
    return element


elements = [
    # Long, narrow shaft: 1.8 pixels thick instead of a large central cube.
    cube([7.1, 0.0, 7.1], [8.9, 14.2, 8.9], (0, 14, 2, 14)),
    # Grip and two thin metal collars.
    cube([6.7, 2.2, 6.7], [9.3, 5.2, 9.3], (16, 14, 2, 3)),
    cube([6.35, 4.6, 6.35], [9.65, 5.2, 9.65], (20, 14, 2, 1)),
    cube([6.5, 0.0, 6.5], [9.5, 1.0, 9.5], (28, 16, 1, 1)),
    # Compact head housing with a distinct central crystal.
    cube([5.0, 13.0, 5.0], [11.0, 16.8, 11.0], (0, 0, 6, 4)),
    cube([6.4, 15.0, 6.4], [9.6, 21.0, 9.6], (0, 4, 3, 6),
         {"angle": 45, "axis": "y", "origin": [8.0, 18.0, 8.0]}),
    # Four short sharpened fins point outward from the crystal, not thick blocks.
    cube([2.8, 14.0, 7.35], [6.7, 15.5, 8.65], (0, 11, 4, 2),
         {"angle": -25, "axis": "y", "origin": [4.8, 14.75, 8.0]}),
    cube([9.3, 14.0, 7.35], [13.2, 15.5, 8.65], (4, 11, 4, 2),
         {"angle": 25, "axis": "y", "origin": [11.2, 14.75, 8.0]}),
    cube([7.35, 14.0, 2.8], [8.65, 15.5, 6.7], (8, 11, 2, 2),
         {"angle": 25, "axis": "x", "origin": [8.0, 14.75, 4.8]}),
    cube([7.35, 14.0, 9.3], [8.65, 15.5, 13.2], (10, 11, 2, 2),
         {"angle": -25, "axis": "x", "origin": [8.0, 14.75, 11.2]}),
    # A thin upper spike completes the silhouette.
    cube([7.25, 18.0, 7.25], [8.75, 23.0, 8.75], (24, 14, 2, 5),
         {"angle": 45, "axis": "y", "origin": [8.0, 20.5, 8.0]}),
]

model = {
    "parent": "minecraft:item/handheld",
    "textures": {"layer0": "riftlord:item/rift_staff"},
    "display": display,
    "elements": elements,
}
model_path.write_text(json.dumps(model, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# Purpose-built 32x32 pixel atlas: bright crimson crystal, visible gold collars,
# and dark steel shaft. This replaces the tiny old 16x16 icon stretched over
# the surfaces of every cuboid, which made the whole item read as a purple block.
staff_texture = Path("src/main/resources/assets/riftlord/textures/item/rift_staff.png")
staff_texture.parent.mkdir(parents=True, exist_ok=True)
atlas = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
draw = ImageDraw.Draw(atlas)

dark = (24, 16, 24, 255)
steel = (54, 43, 52, 255)
steel_hi = (105, 75, 76, 255)
gold = (225, 174, 76, 255)
gold_hi = (255, 220, 132, 255)
red = (168, 12, 45, 255)
red_hi = (255, 48, 86, 255)
red_hot = (255, 146, 160, 255)
violet = (108, 48, 142, 255)

# Four narrow shaft strips, each 2x14 pixels, separately UV-mapped.
for x0 in (0, 2, 4, 6):
    draw.rectangle((x0, 14, x0 + 1, 27), fill=dark)
    draw.line((x0, 14, x0, 27), fill=steel_hi)
    draw.point((x0 + 1, 16), fill=red)
    draw.point((x0 + 1, 17), fill=red_hi)
    draw.line((x0, 19, x0 + 1, 19), fill=gold)
    draw.line((x0, 24, x0 + 1, 24), fill=gold_hi)
    draw.line((x0, 27, x0 + 1, 27), fill=steel_hi)

# Small gold caps and fittings.
for rect in [(16, 14, 17, 16), (22, 14, 24, 14), (22, 16, 24, 16)]:
    draw.rectangle(rect, fill=gold)
draw.point((17, 15), fill=gold_hi)
draw.point((23, 15), fill=red_hi)

# Four 6x4 head-face atlas panels.
for index, x0 in enumerate((0, 6, 12, 18)):
    draw.rectangle((x0, 0, x0 + 5, 3), fill=dark)
    draw.rectangle((x0, 0, x0 + 5, 0), fill=gold)
    draw.rectangle((x0 + 1, 1, x0 + 4, 2), fill=red if index % 2 == 0 else steel)
    draw.line((x0 + 2, 1, x0 + 2, 2), fill=red_hi)
    draw.point((x0 + 3, 1), fill=gold_hi)
# Top and underside faces for the head.
draw.rectangle((24, 0, 29, 5), fill=dark)
draw.polygon([(26, 0), (29, 2), (28, 5), (25, 5), (24, 2)], fill=red)
draw.polygon([(26, 1), (28, 2), (27, 4), (25, 4)], fill=red_hi)
draw.point((26, 2), fill=red_hot)
draw.rectangle((24, 6, 29, 11), fill=steel)
draw.rectangle((25, 7, 28, 10), fill=dark)
draw.point((26, 8), fill=violet)

# Four gem-side panels plus a bright top facet.
for index, x0 in enumerate((0, 3, 6, 9)):
    draw.rectangle((x0, 4, x0 + 2, 9), fill=red)
    draw.line((x0, 4, x0, 9), fill=red_hi)
    draw.line((x0 + 1, 5, x0 + 1, 8), fill=red_hot if index == 0 else gold)
draw.rectangle((12, 4, 14, 6), fill=red_hi)
draw.point((13, 5), fill=red_hot)
draw.rectangle((15, 4, 17, 6), fill=dark)
draw.point((16, 5), fill=gold_hi)

# Fin/spike UV panels.
for x0 in (0, 4, 8, 10):
    draw.rectangle((x0, 11, x0 + (3 if x0 < 8 else 1), 12), fill=steel)
    draw.line((x0, 11, x0 + (3 if x0 < 8 else 1), 11), fill=red_hi)
    draw.point((x0, 12), fill=gold)
# The top spike's four side faces use this bright narrow strip.
draw.rectangle((24, 14, 31, 18), fill=steel)
draw.line((24, 14, 31, 14), fill=gold)
draw.line((27, 15, 27, 18), fill=red_hi, width=2)
draw.point((27, 15), fill=red_hot)
atlas.save(staff_texture)


# Increase the actual impact radius of each falling energy lance and apply
# damage to a horizontal circular area around its landing point.
staff_source = staff_path.read_text(encoding="utf-8")
staff_source = replace_once(
    staff_source,
    "    private static final double CROSS_REACH = 160.0;",
    "    private static final double CROSS_REACH = 160.0;\n    private static final double IMPACT_RADIUS = 4.5;",
    "staff impact radius constant",
)
staff_source = replace_once(
    staff_source,
    "    private static final double TARGET_RADIUS = 30.0;",
    "    private static final double TARGET_RADIUS = 36.0;",
    "staff target disk radius",
)
beam_loop = "for (int i = 0; i < 3; i++)"
if staff_source.count(beam_loop) == 1:
    staff_source = staff_source.replace(beam_loop, "for (int i = 0; i < 5; i++)", 1)
else:
    marker = staff_source.rfind("new StormFxPayload(true")
    context = staff_source[max(0, marker - 2200):marker + 500] if marker >= 0 else staff_source[:3200]
    print("STAFF_BEAM_LOOP_DEBUG_BEGIN\\n" + context + "\\nSTAFF_BEAM_LOOP_DEBUG_END")
    raise SystemExit(f"staff beam loop anchor mismatch: expected one count-three loop, found {staff_source.count(beam_loop)}.")
old_impact = """            for (LivingEntity entity : storm.level.getEntitiesOfClass(LivingEntity.class,
                    new net.minecraft.world.phys.AABB(target, target).inflate(2.5),
                    entity -> isTarget(storm.owner, entity))) {
                entity.invulnerableTime = 0;
                entity.hurt(storm.level.damageSources().indirectMagic(storm.owner, storm.owner), 12.0f);
            }"""
new_impact = """            for (LivingEntity entity : storm.level.getEntitiesOfClass(LivingEntity.class,
                    new net.minecraft.world.phys.AABB(target.x - IMPACT_RADIUS, target.y - 1.0, target.z - IMPACT_RADIUS,
                            target.x + IMPACT_RADIUS, target.y + 5.0, target.z + IMPACT_RADIUS),
                    entity -> {
                        if (!isTarget(storm.owner, entity)) return false;
                        double dx = entity.getX() - target.x;
                        double dz = entity.getZ() - target.z;
                        double dy = entity.getY(0.5) - target.y;
                        return dx * dx + dz * dz <= IMPACT_RADIUS * IMPACT_RADIUS && Math.abs(dy) <= 5.0;
                    })) {
                entity.invulnerableTime = 0;
                entity.hurt(storm.level.damageSources().indirectMagic(storm.owner, storm.owner), 12.0f);
                entity.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                        net.minecraft.world.effect.MobEffects.GLOWING, 30, 0, true, false));
            }
            // A visible scarlet ground ring marks the full damage radius.
            for (int i = 0; i < 32; i++) {
                double angle = i * Math.PI * 2.0 / 32.0;
                double x = target.x + Math.cos(angle) * IMPACT_RADIUS;
                double z = target.z + Math.sin(angle) * IMPACT_RADIUS;
                storm.level.sendParticles(CrimsonDimension.scarletDust(1.25f), x, target.y + 0.12, z,
                        1, 0.02, 0.03, 0.02, 0.004);
            }"""
staff_source = replace_once(staff_source, old_impact, new_impact, "staff area impact damage")
staff_path.write_text(staff_source, encoding="utf-8")


# Fail fast if a requested visual/combat change was skipped.
assert "BlockStateProperties.WATERLOGGED" in abilities
assert "Math.abs(t) <= 0.80" in abilities
assert "surfacePoint(storm, victim.getX(), victim.getZ())" in staff_source
assert "new Vec3(target.x, storm.portal.y - 1.5, target.z)" in staff_source
assert "IMPACT_RADIUS = 4.5" in staff_source and "TARGET_RADIUS = 36.0" in staff_source
assert "diagonalA" in storm and "tip.add(0.0, -0.10, 0.0)" in storm
assert len(model["elements"]) == 11
assert staff_texture.exists()
for element in model["elements"]:
    for face in element["faces"].values():
        assert max(face["uv"][0], face["uv"][2]) <= 32
        assert max(face["uv"][1], face["uv"][3]) <= 32
print("Rift Lord combat, X-rift, vertical lances, slim staff model and impact area applied; original armor restored.")
