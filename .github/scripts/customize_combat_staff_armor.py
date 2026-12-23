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
        double along = (random.nextDouble() * 2.0 - 1.0) * CROSS_REACH;
        double across = (random.nextDouble() * 2.0 - 1.0) * 8.0;
        double diagonal = Math.sqrt(0.5);
        double dx = (along + across) * diagonal;
        double dz = (random.nextBoolean() ? along - across : -along + across) * diagonal;
        return surfacePoint(storm, storm.ground.x + dx, storm.ground.z + dz);
    }"""
staff = replace_once(staff, old_random_point, new_random_point, "X distribution and ground-height helper")

staff = replace_once(
    staff,
    "                Vec3 target = victim == null ? randomCrossPoint(storm) : victim.position();",
    "                Vec3 target = victim == null ? randomCrossPoint(storm)\n"
    "                        : surfacePoint(storm, victim.getX(), victim.getZ());",
    "staff target ground point",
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


# ---------------------------------------------------------------------------
# Armor: repair arm alignment, add angular 3D plates/spurs and repaint both
# the vanilla base material and the emissive 3D geometry in obsidian/crimson.
# ---------------------------------------------------------------------------
armor_path = ROOT / "BloodMonarchArmorLayer.java"
armor = armor_path.read_text(encoding="utf-8")

armor = replace_once(
    armor,
    """        // Broad 3D shoulder pauldrons and several freely levitating shards.
        PartDefinition body = root.addOrReplaceChild("body_geometry", CubeListBuilder.create(), PartPose.ZERO);""",
    """        // Broad 3D shoulder pauldrons and several freely levitating shards.
        PartDefinition body = root.addOrReplaceChild("body_geometry", CubeListBuilder.create(), PartPose.ZERO);""",
    "armor body geometry anchor",
)

head_anchor = """        head.addOrReplaceChild("crown_side_fins", CubeListBuilder.create()
                .texOffs(36, 40).addBox(-5.0F, -8.0F, -0.8F, 1.0F, 3.0F, 1.3F)
                .texOffs(36, 40).addBox(4.0F, -8.0F, -0.8F, 1.0F, 3.0F, 1.3F), PartPose.ZERO);"""
head_extra = head_anchor + """
        head.addOrReplaceChild("crown_center_spike", CubeListBuilder.create()
                .texOffs(48, 0).addBox(-0.75F, -11.2F, -0.75F, 1.5F, 3.2F, 1.5F), PartPose.ZERO);"""
armor = replace_once(armor, head_anchor, head_extra, "3D crown central spike")

left_shard_anchor = "        PartDefinition leftShard = body.addOrReplaceChild(\"left_shard\", CubeListBuilder.create()"
extra_body = """        // A raised sternum keel and waist guard replace the flat, undersized chest silhouette.
        body.addOrReplaceChild("sternum_guard", CubeListBuilder.create()
                .texOffs(44, 40).addBox(-1.7F, -9.2F, -3.75F, 3.4F, 5.2F, 0.9F)
                .texOffs(48, 46).addBox(-1.1F, -8.4F, -4.0F, 2.2F, 3.6F, 0.35F), PartPose.ZERO);
        body.addOrReplaceChild("waist_guard", CubeListBuilder.create()
                .texOffs(0, 56).addBox(-3.3F, -2.0F, -2.85F, 6.6F, 1.35F, 0.85F), PartPose.ZERO);
        body.addOrReplaceChild("left_pauldron_blade", CubeListBuilder.create()
                .texOffs(52, 20).addBox(-8.4F, -8.0F, -0.8F, 1.3F, 3.8F, 1.6F), PartPose.ZERO);
        body.addOrReplaceChild("right_pauldron_blade", CubeListBuilder.create()
                .texOffs(52, 20).addBox(7.1F, -8.0F, -0.8F, 1.3F, 3.8F, 1.6F), PartPose.ZERO);

"""
if left_shard_anchor not in armor:
    raise SystemExit("Armor shard insertion anchor not found.")
armor = armor.replace(left_shard_anchor, extra_body + left_shard_anchor, 1)

body_glow_anchor = """        PartDefinition bodyGlow = root.addOrReplaceChild("body_glow", CubeListBuilder.create(), PartPose.ZERO);"""
body_glow_extra = body_glow_anchor + """
        bodyGlow.addOrReplaceChild("sternum_core", CubeListBuilder.create()
                .texOffs(40, 0).addBox(-0.75F, -7.7F, -4.12F, 1.5F, 2.2F, 0.18F), PartPose.ZERO);"""
armor = replace_once(armor, body_glow_anchor, body_glow_extra, "armor sternum glow")

leg_glow_anchor = """        PartDefinition legGlow = root.addOrReplaceChild("leg_glow", CubeListBuilder.create(), PartPose.ZERO);"""
leg_extra = """        leg.addOrReplaceChild("knee_side_spurs", CubeListBuilder.create()
                .texOffs(48, 50).addBox(-2.9F, 5.2F, -1.2F, 0.75F, 2.0F, 1.7F)
                .texOffs(48, 50).addBox(2.15F, 5.2F, -1.2F, 0.75F, 2.0F, 1.7F), PartPose.ZERO);

""" + leg_glow_anchor
armor = replace_once(armor, leg_glow_anchor, leg_extra, "3D knee side spurs")

arm_glow_anchor = """        PartDefinition armGlow = root.addOrReplaceChild("arm_glow", CubeListBuilder.create(), PartPose.ZERO);"""
arm_extra = """        arms.addOrReplaceChild("forearm_ridge", CubeListBuilder.create()
                .texOffs(44, 40).addBox(-2.15F, 2.2F, -2.72F, 4.3F, 1.0F, 0.5F), PartPose.ZERO);

""" + arm_glow_anchor
armor = replace_once(armor, arm_glow_anchor, arm_extra, "3D forearm ridge")

old_arm_offset = """        // Vanilla's left and right arm cuboids are mirrored around different local X centers.
        float sideOffset = playerArm.x < 0.0F ? -1.0F : 1.0F;
        armGeometry.x += sideOffset;
        armGlow.x += sideOffset;
"""
armor = replace_once(armor, old_arm_offset, "", "armor arm alignment")
armor_path.write_text(armor, encoding="utf-8")


# Create a cohesive dark-obsidian material with crimson seams for the base
# armor layer and the additional 3D plate meshes.
assets = Path("src/main/resources/assets/riftlord/textures/models/armor")
assets.mkdir(parents=True, exist_ok=True)


def make_metal_atlas(path: Path, size: tuple[int, int], geometry: bool) -> None:
    w, h = size
    image = Image.new("RGBA", size, (15, 11, 19, 255))
    pix = image.load()
    for y in range(h):
        for x in range(w):
            tile = (x // 8 + y // 8) & 1
            grain = ((x * 17 + y * 31 + (x * y) % 19) % 7)
            base = 15 + tile * 3 + grain
            pix[x, y] = (base + 2, max(8, base - 4), base + 5, 255)

    draw = ImageDraw.Draw(image)
    for x in range(0, w, 8):
        draw.line((x, 0, x, h - 1), fill=(51, 34, 54, 255), width=1)
        if x + 1 < w:
            draw.line((x + 1, 0, x + 1, h - 1), fill=(24, 17, 29, 255), width=1)
    for y in range(0, h, 8):
        draw.line((0, y, w - 1, y), fill=(47, 29, 45, 255), width=1)

    step = 12 if geometry else 10
    for x in range(3, w, step):
        draw.line((x, 2, x, h - 3), fill=(92, 15, 39, 255), width=1)
        if x + 1 < w:
            draw.line((x + 1, 2, x + 1, h - 3), fill=(174, 24, 58, 255), width=1)
    for y in range(5, h, 16):
        draw.line((2, y, w - 3, y), fill=(72, 17, 45, 255), width=1)

    for cy in range(4, h, 16):
        for cx in range(4, w, 16):
            draw.polygon(
                [(cx, cy - 2), (cx + 2, cy), (cx, cy + 2), (cx - 2, cy)],
                fill=(110, 17, 48, 255),
                outline=(206, 38, 76, 255),
            )
            draw.point((cx, cy), fill=(255, 77, 112, 255))
    # Fine violet bevels and broken scarlet cracks.
    for y in range(2, h, 11):
        draw.line((1, y, max(1, w // 3), max(0, y - 3)), fill=(83, 47, 92, 255), width=1)
        draw.line((w - w // 3, min(h - 1, y + 3), w - 2, y), fill=(113, 21, 54, 255), width=1)

    image.save(path)


def make_glow_atlas(path: Path, size: tuple[int, int] = (64, 64)) -> None:
    image = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    bright = (255, 45, 88, 255)
    mid = (190, 18, 58, 220)
    violet = (154, 54, 196, 205)
    # Helmet eyes and crown gem.
    draw.line((1, 2, 7, 2), fill=bright, width=2)
    draw.line((9, 2, 15, 2), fill=bright, width=2)
    draw.polygon([(19, 0), (22, 3), (19, 6), (16, 3)], fill=bright)
    # Chest runes and shard cores.
    draw.line((24, 1, 24, 9), fill=mid, width=2)
    draw.line((33, 1, 33, 9), fill=mid, width=2)
    draw.polygon([(43, 0), (47, 4), (43, 8), (39, 4)], fill=bright)
    draw.polygon([(54, 0), (58, 4), (54, 8), (50, 4)], fill=violet)
    # Knee, shin, boot and forearm inlays, matching the LayerDefinition texOffs.
    for x, y in [(1, 17), (9, 17), (18, 17), (27, 17), (35, 17), (44, 17), (53, 17)]:
        draw.line((x, y, x, y + 9), fill=bright if x % 2 else violet, width=2)
    draw.line((1, 30, 10, 30), fill=mid, width=2)
    draw.line((24, 42, 24, 54), fill=bright, width=2)
    draw.line((33, 42, 40, 42), fill=violet, width=2)
    draw.polygon([(48, 42), (52, 46), (48, 50), (44, 46)], fill=bright)
    draw.line((56, 42, 56, 58), fill=mid, width=2)
    image.save(path)


make_metal_atlas(assets / "blood_monarch_geometry.png", (64, 64), True)
make_glow_atlas(assets / "blood_monarch_geometry_glow.png", (64, 64))

# Standard ArmorMaterial textures stay 3D around the body, but now share the
# same black-red metal finish as the custom plates instead of the old mismatched skin.
make_metal_atlas(assets / "rift_layer_1.png", (64, 32), False)
make_metal_atlas(assets / "rift_layer_2.png", (64, 32), False)
make_glow_atlas(assets / "rift_layer_1_e.png", (64, 32), False)
make_glow_atlas(assets / "rift_layer_2_e.png", (64, 32), False)


# Refine the staff's existing cuboid model with pointed crown splinters and a
# brighter central crystal; keep the original handle and hand transforms.
model_path = Path("src/main/resources/assets/riftlord/models/item/rift_staff.json")
model = json.loads(model_path.read_text(encoding="utf-8"))
elements = model.get("elements", [])
if len(elements) < 12:
    raise SystemExit("Rift Staff item model has fewer than 12 base elements; refusing an unsafe edit.")


def add_shard(template_index, start, end, rotation):
    element = copy.deepcopy(elements[template_index])
    element["from"] = list(start)
    element["to"] = list(end)
    if rotation is None:
        element.pop("rotation", None)
    else:
        element["rotation"] = rotation
    model["elements"].append(element)


add_shard(10, [2.8, 13.0, 7.0], [6.4, 17.5, 9.0],
          {"angle": -32, "axis": "z", "origin": [4.6, 15.2, 8.0]})
add_shard(10, [9.6, 13.0, 7.0], [13.2, 17.5, 9.0],
          {"angle": 32, "axis": "z", "origin": [11.4, 15.2, 8.0]})
add_shard(10, [7.0, 13.0, 2.8], [9.0, 17.5, 6.4],
          {"angle": 32, "axis": "x", "origin": [8.0, 15.2, 4.6]})
add_shard(10, [7.0, 13.0, 9.6], [9.0, 17.5, 13.2],
          {"angle": -32, "axis": "x", "origin": [8.0, 15.2, 11.4]})
add_shard(8, [5.8, 16.8, 5.8], [10.2, 21.8, 10.2],
          {"angle": 45, "axis": "y", "origin": [8.0, 19.3, 8.0]})
add_shard(9, [7.0, 21.0, 7.0], [9.0, 27.0, 9.0],
          {"angle": 45, "axis": "y", "origin": [8.0, 22.0, 8.0]})
add_shard(1, [5.7, 5.0, 5.7], [10.3, 6.0, 10.3], None)
add_shard(1, [5.8, 8.8, 5.8], [10.2, 9.8, 10.2],
          {"angle": 45, "axis": "y", "origin": [8.0, 9.3, 8.0]})
model_path.write_text(json.dumps(model, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Fail fast if any requested edit was skipped.
assert "BlockStateProperties.WATERLOGGED" in abilities
assert "Math.abs(t) <= 0.80" in abilities
assert "surfacePoint(storm, victim.getX(), victim.getZ())" in staff
assert "new Vec3(target.x, storm.portal.y - 1.5, target.z)" in staff
assert "diagonalA" in storm and "tip.add(0.0, -0.10, 0.0)" in storm
assert "forearm_ridge" in armor and "sternum_guard" in armor
assert len(model["elements"]) >= 20
print("Rift Lord combat, X-rift, armor and staff model updates applied.")
