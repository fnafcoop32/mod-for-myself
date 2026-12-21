package com.example.riftlord;

import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.FloatTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Display.BlockDisplay;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

/**
 * Temporary, non-colliding block-display geometry for Crimson Bounds.
 * These are real rendered block models, not particle approximations, and they
 * never replace or edit blocks in the level.
 */
final class CrimsonDimension {
    static final double RADIUS = 50.0;
    static final String VISUAL_TAG = "riftlord_crimson_visual";

    private CrimsonDimension() {}

    static List<Entity> create(ServerLevel level, Vec3 center) {
        List<Entity> created = new ArrayList<>();
        createFloor(level, center, created);
        for (int band = 0; band < 9; band++) createShellBand(level, center, created, band);
        createRim(level, center, created);
        createStructures(level, center, created);
        return created;
    }

    /** Build the dark floor first; the upper shell is added band-by-band during activation. */
    static void createFloor(ServerLevel level, Vec3 c, List<Entity> out) {
        final int step = 12;
        for (int x = -48; x <= 48; x += step) {
            for (int z = -48; z <= 48; z += step) {
                double px = x + step / 2.0;
                double pz = z + step / 2.0;
                if (px * px + pz * pz > RADIUS * RADIUS) continue;
                addPanel(level, out, Blocks.BLACKSTONE.defaultBlockState(),
                        c.add(px, -0.12, pz), step + 0.45f, step + 0.45f, 0.35f,
                        new Vec3(0, 1, 0));
            }
        }

        for (int radius : new int[]{15, 30, 45}) {
            for (int i = 0; i < 32; i++) {
                if ((i + radius) % 7 == 0) continue;
                double angle = i * Math.PI * 2.0 / 32.0;
                Vec3 position = c.add(Math.cos(angle) * radius, 0.10, Math.sin(angle) * radius);
                addPanel(level, out, Blocks.REDSTONE_BLOCK.defaultBlockState(), position,
                        1.9f, 0.18f, 0.16f, new Vec3(0, 1, 0));
            }
        }
    }

    /** One horizontal band of the black upper hemisphere plus its living scarlet seams. */
    static void createShellBand(ServerLevel level, Vec3 c, List<Entity> out, int band) {
        if (band < 0 || band >= 9) return;
        double latitude = Math.toRadians(5.0 + band * 10.0);
        double ringRadius = RADIUS * Math.cos(latitude);
        int segments = Math.max(8, (int) Math.round((2.0 * Math.PI * ringRadius) / 8.5));
        double segmentAngle = 2.0 * Math.PI / segments;
        float panelWidth = (float) Math.max(3.0, ringRadius * segmentAngle * 1.30);
        float panelHeight = (float) (RADIUS * Math.toRadians(10.0) * 1.30);

        for (int part = 0; part < segments; part++) {
            double longitude = part * segmentAngle;
            Vec3 normal = new Vec3(
                    Math.cos(latitude) * Math.cos(longitude),
                    Math.sin(latitude),
                    Math.cos(latitude) * Math.sin(longitude));
            addPanel(level, out, Blocks.BLACK_CONCRETE.defaultBlockState(),
                    c.add(normal.scale(RADIUS)), panelWidth, panelHeight, 1.8f, normal);
        }

        // Fourteen offset fissure segments per band; their particles keep crawling while active.
        for (int seam = 0; seam < 14; seam++) {
            double longitude = seam * (Math.PI * 2.0 / 14.0) + Math.sin(band * 1.7 + seam) * 0.035;
            Vec3 normal = new Vec3(
                    Math.cos(latitude) * Math.cos(longitude),
                    Math.sin(latitude),
                    Math.cos(latitude) * Math.sin(longitude));
            Vec3 position = c.add(normal.scale(RADIUS + 0.24));
            float width = 0.24f + (band % 3) * 0.07f;
            addPanel(level, out, Blocks.REDSTONE_BLOCK.defaultBlockState(), position,
                    width, 3.2f, 0.24f, normal);
        }
    }

    static void createRim(ServerLevel level, Vec3 c, List<Entity> out) {
        for (int i = 0; i < 48; i++) {
            if (i % 6 == 0) continue;
            double angle = i * Math.PI * 2.0 / 48.0;
            Vec3 position = c.add(Math.cos(angle) * RADIUS, 0.18, Math.sin(angle) * RADIUS);
            Vec3 normal = new Vec3(Math.cos(angle), 0.0, Math.sin(angle));
            addPanel(level, out, Blocks.REDSTONE_BLOCK.defaultBlockState(), position,
                    2.4f, 0.28f, 0.22f, normal);
        }
    }

    static void createStructures(ServerLevel level, Vec3 c, List<Entity> out) {
        createFloatingIslands(level, c, out);
        createPillars(level, c, out);
    }

    static void createFloatingIslands(ServerLevel level, Vec3 c, List<Entity> out) {
        // Six sizeable floating islands. Each is built from scaled BlockDisplay cubes,
        // giving the islands actual 3D block geometry rather than particle silhouettes.
        for (int i = 0; i < 6; i++) {
            double angle = i * (Math.PI * 2.0 / 6.0) + 0.22;
            double radius = (i % 2 == 0) ? 20.0 : 31.0;
            int x = (int) Math.round(c.x + Math.cos(angle) * radius);
            int z = (int) Math.round(c.z + Math.sin(angle) * radius);
            int y = (int) Math.round(c.y + 13 + (i % 3) * 4);
            buildIsland(level, out, x, y, z);
        }
    }

    private static void buildIsland(ServerLevel level, List<Entity> out, int cx, int topY, int cz) {
        // Broken, wide top: each display is a block model scaled into a large stone slab.
        for (int x = -1; x <= 1; x++) {
            for (int z = -1; z <= 1; z++) {
                if (Math.abs(x) == 1 && Math.abs(z) == 1 && (x + z) % 2 == 0) continue;
                BlockState top = ((x * 3 + z * 5) & 3) == 0
                        ? Blocks.POLISHED_BASALT.defaultBlockState()
                        : Blocks.BLACKSTONE.defaultBlockState();
                addCube(level, out, top, cx + x * 2, topY, cz + z * 2, 2.15f, 0.95f, 2.15f);
            }
        }

        // A faceted underside narrows into a hanging rocky point.
        int[][] firstLayer = {{0, 0}, {-1, 0}, {1, 0}, {0, -1}, {0, 1}};
        for (int[] offset : firstLayer) {
            addCube(level, out, Blocks.POLISHED_BASALT.defaultBlockState(),
                    cx + offset[0] * 1.75, topY - 1.0, cz + offset[1] * 1.75,
                    2.0f, 1.35f, 2.0f);
        }
        int[][] secondLayer = {{0, 0}, {-1, 0}, {0, 1}};
        for (int[] offset : secondLayer) {
            addCube(level, out, Blocks.COBBLED_DEEPSLATE.defaultBlockState(),
                    cx + offset[0] * 1.45, topY - 2.5, cz + offset[1] * 1.45,
                    1.8f, 1.45f, 1.8f);
        }
        addCube(level, out, Blocks.OBSIDIAN.defaultBlockState(), cx, topY - 4.0, cz,
                1.45f, 2.0f, 1.45f);

        // Scarlet veins are raised 3D strips on the visible sides of each island.
        addCube(level, out, Blocks.REDSTONE_BLOCK.defaultBlockState(), cx, topY - 1.7, cz + 2.5,
                0.34f, 0.42f, 2.4f);
        addCube(level, out, Blocks.REDSTONE_BLOCK.defaultBlockState(), cx - 2.5, topY - 2.1, cz,
                2.4f, 0.42f, 0.34f);
        addCube(level, out, Blocks.OBSIDIAN.defaultBlockState(), cx + 2.0, topY + 0.9, cz,
                0.8f, 1.5f, 0.8f);
    }

    static void createPillars(ServerLevel level, Vec3 c, List<Entity> out) {
        // Six monumental black pillars with broad bases, red bands and stone caps.
        for (int i = 0; i < 6; i++) {
            double angle = i * Math.PI / 3.0 + Math.PI / 6.0;
            int x = (int) Math.round(c.x + Math.cos(angle) * 18.0);
            int z = (int) Math.round(c.z + Math.sin(angle) * 18.0);
            int baseY = (int) Math.floor(c.y - 1.0);

            addCube(level, out, Blocks.BLACKSTONE.defaultBlockState(), x, baseY + 0.5, z,
                    2.8f, 1.0f, 2.8f);
            for (int segment = 0; segment < 6; segment++) {
                int y = baseY + 3 + segment * 3;
                BlockState column = segment % 2 == 0
                        ? Blocks.OBSIDIAN.defaultBlockState()
                        : Blocks.POLISHED_BASALT.defaultBlockState();
                addCube(level, out, column, x, y, z, 1.35f, 3.2f, 1.35f);
                if (segment == 1 || segment == 4) {
                    addCube(level, out, Blocks.REDSTONE_BLOCK.defaultBlockState(), x, y + 1.25, z,
                            1.55f, 0.42f, 1.55f);
                }
            }
            addCube(level, out, Blocks.BLACKSTONE.defaultBlockState(), x, baseY + 22.0, z,
                    2.1f, 1.1f, 2.1f);
            addCube(level, out, Blocks.OBSIDIAN.defaultBlockState(), x, baseY + 23.2, z,
                    1.2f, 1.6f, 1.2f);

            // Raised scarlet rune strokes on two faces of every pillar.
            for (int glyph = 0; glyph < 3; glyph++) {
                double gy = baseY + 5.2 + glyph * 5.0;
                BlockState rune = Blocks.REDSTONE_BLOCK.defaultBlockState();
                // South-facing glyph: stem with offset upper and lower arms.
                addCube(level, out, rune, x, gy + 0.65, z + 0.73, 0.14f, 1.45f, 0.16f);
                addCube(level, out, rune, x + 0.22, gy + 1.18, z + 0.73, 0.72f, 0.14f, 0.16f);
                addCube(level, out, rune, x - 0.20, gy + 0.12, z + 0.73, 0.62f, 0.14f, 0.16f);
                // Matching glyphs on the other two faces keep runes visible from the arena centre.
                addCube(level, out, rune, x, gy + 0.65, z - 0.73, 0.14f, 1.45f, 0.16f);
                addCube(level, out, rune, x - 0.22, gy + 1.18, z - 0.73, 0.72f, 0.14f, 0.16f);
                addCube(level, out, rune, x + 0.20, gy + 0.12, z - 0.73, 0.62f, 0.14f, 0.16f);
                // East and west faces, completing the four-sided rune bands.
                addCube(level, out, rune, x + 0.73, gy + 0.65, z, 0.16f, 1.45f, 0.14f);
                addCube(level, out, rune, x + 0.73, gy + 1.18, z + 0.22, 0.16f, 0.14f, 0.72f);
                addCube(level, out, rune, x + 0.73, gy + 0.12, z - 0.20, 0.16f, 0.14f, 0.62f);
                addCube(level, out, rune, x - 0.73, gy + 0.65, z, 0.16f, 1.45f, 0.14f);
                addCube(level, out, rune, x - 0.73, gy + 1.18, z - 0.22, 0.16f, 0.14f, 0.72f);
                addCube(level, out, rune, x - 0.73, gy + 0.12, z + 0.20, 0.16f, 0.14f, 0.62f);
            }
        }

        // Central spire rises above the arena, with a scarlet crown.
        int cx = (int) Math.floor(c.x);
        int cz = (int) Math.floor(c.z);
        int baseY = (int) Math.floor(c.y - 1.0);
        for (int segment = 0; segment < 8; segment++) {
            int y = baseY + segment * 3;
            float scale = segment < 2 ? 2.4f : 1.5f;
            BlockState stone = segment % 2 == 0
                    ? Blocks.OBSIDIAN.defaultBlockState()
                    : Blocks.POLISHED_BASALT.defaultBlockState();
            addCube(level, out, stone, cx, y + 1.5, cz, scale, 3.0f, scale);
            if (segment == 2 || segment == 5) {
                addCube(level, out, Blocks.REDSTONE_BLOCK.defaultBlockState(), cx, y + 2.7, cz,
                        scale + 0.35f, 0.45f, scale + 0.35f);
            }
        }
        addCube(level, out, Blocks.REDSTONE_BLOCK.defaultBlockState(), cx, baseY + 25.0, cz,
                1.15f, 1.6f, 1.15f);
    }

    /** Moving rings, crawling rifts, ash and short electric arcs on the shell/interior. */
    static void tickEffects(ServerLevel level, Vec3 c, long tick) {
        if (tick % 4 != 0) return;
        DustParticleOptions red = scarletDust(1.25f);
        double drift = tick * 0.018;

        // Two moving energy rings follow the curved dome surface.
        for (double latitude : new double[]{Math.toRadians(18), Math.toRadians(48)}) {
            double ringRadius = RADIUS * Math.cos(latitude);
            double y = c.y + RADIUS * Math.sin(latitude);
            for (int i = 0; i < 32; i++) {
                double angle = i * Math.PI * 2.0 / 32.0 + drift * (latitude < 0.5 ? 1.0 : -0.72);
                double x = c.x + ringRadius * Math.cos(angle);
                double z = c.z + ringRadius * Math.sin(angle);
                level.sendParticles(red, x, y, z, 1, 0.06, 0.08, 0.06, 0.002);
                if (i % 8 == 0) level.sendParticles(ParticleTypes.ELECTRIC_SPARK,
                        x, y, z, 2, 0.12, 0.12, 0.12, 0.01);
            }
        }

        // Crawling red cracks: a bright point travels up each of eight shell meridians.
        double latitude = Math.toRadians(5 + (tick * 3L % 82));
        for (int seam = 0; seam < 8; seam++) {
            double longitude = seam * Math.PI / 4.0 + Math.sin(tick * 0.04 + seam) * 0.035;
            Vec3 normal = new Vec3(Math.cos(latitude) * Math.cos(longitude),
                    Math.sin(latitude), Math.cos(latitude) * Math.sin(longitude));
            Vec3 point = c.add(normal.scale(RADIUS + 0.35));
            level.sendParticles(red, point.x, point.y, point.z, 3, 0.10, 0.14, 0.10, 0.015);
        }

        // Scarlet ash and spatial tears in the interior (no purple portal particles).
        for (int i = 0; i < 18; i++) {
            double angle = i * 2.399963229728653 + tick * 0.013;
            double radius = 4.0 + (i % 6) * 6.5;
            double y = c.y + 3.0 + ((i * 11 + tick / 4) % 37);
            double x = c.x + Math.cos(angle) * radius;
            double z = c.z + Math.sin(angle) * radius;
            level.sendParticles(ParticleTypes.ASH, x, y, z, 1, 0.08, 0.16, 0.08, 0.001);
            if (i % 3 == 0) {
                level.sendParticles(red, x, y, z, 3, 0.05, 0.20, 0.05, 0.008);
                level.sendParticles(ParticleTypes.SMOKE, x, y, z, 1, 0.03, 0.12, 0.03, 0.002);
                // A narrow jagged tear hangs in the air for a moment, then fades into ash.
                for (int step = 0; step < 5; step++) {
                    double tearX = x + Math.sin(step * 1.7 + tick * 0.08) * 0.28;
                    double tearY = y + step * 0.52;
                    double tearZ = z + Math.cos(step * 1.3 + tick * 0.06) * 0.18;
                    level.sendParticles(red, tearX, tearY, tearZ, 1, 0.015, 0.035, 0.015, 0.003);
                }
            }
        }

        // Brief branching electric arcs over the arena, drawn with sparks rather than damaging lightning bolts.
        for (int arc = 0; arc < 3; arc++) {
            double a = tick * 0.031 + arc * (Math.PI * 2.0 / 3.0);
            Vec3 from = c.add(Math.cos(a) * 18.0, 7.0 + arc * 5.0, Math.sin(a) * 18.0);
            Vec3 to = c.add(Math.cos(a + 1.1) * 28.0, 28.0 - arc * 3.0, Math.sin(a + 1.1) * 28.0);
            for (int step = 0; step <= 8; step++) {
                double t = step / 8.0;
                Vec3 point = from.lerp(to, t).add(0, Math.sin(t * Math.PI * 4 + tick * 0.2) * 0.75, 0);
                level.sendParticles(ParticleTypes.ELECTRIC_SPARK, point.x, point.y, point.z,
                        1, 0.12, 0.12, 0.12, 0.01);
            }
        }
    }

    static void collapse(ServerLevel level, Vec3 c) {
        level.sendParticles(ParticleTypes.FLASH, c.x, c.y + 8.0, c.z, 1, 0, 0, 0, 0);
        for (int i = 0; i < 96; i++) {
            double angle = i * Math.PI * 2.0 / 96.0;
            double radius = RADIUS * (0.25 + 0.75 * ((i % 7) / 6.0));
            double x = c.x + Math.cos(angle) * radius;
            double z = c.z + Math.sin(angle) * radius;
            level.sendParticles(scarletDust(1.5f), x, c.y + 0.4, z, 2, 0.12, 0.18, 0.12, 0.012);
            level.sendParticles(ParticleTypes.ASH, x, c.y + 1.0, z, 2, 0.18, 0.3, 0.18, 0.006);
        }
        for (int y = 42; y >= 0; y -= 3) {
            level.sendParticles(ParticleTypes.ASH, c.x, c.y + y, c.z,
                    5, 1.2, 0.6, 1.2, 0.015);
        }
    }

    private static void addCube(ServerLevel level, List<Entity> out, BlockState state,
                                double x, double y, double z, float width, float height, float depth) {
        addPanel(level, out, state, new Vec3(x, y, z), width, height, depth, new Vec3(0, 0, 1));
    }

    private static void addPanel(ServerLevel level, List<Entity> out, BlockState state, Vec3 center,
                                 float width, float height, float depth, Vec3 normal) {
        BlockDisplay display = EntityType.BLOCK_DISPLAY.create(level);
        if (display == null) return;

        Vector3f n = new Vector3f((float) normal.x, (float) normal.y, (float) normal.z).normalize();
        Quaternionf rotation = new Quaternionf().rotationTo(new Vector3f(0, 0, 1), n);
        Vector3f offset = new Vector3f(-width * 0.5f, -height * 0.5f, -depth * 0.5f);
        rotation.transform(offset);

        CompoundTag tag = new CompoundTag();
        tag.put("block_state", NbtUtils.writeBlockState(state));
        CompoundTag transform = new CompoundTag();
        transform.put("translation", vectorTag(offset.x, offset.y, offset.z));
        transform.put("left_rotation", quaternionTag(rotation));
        transform.put("scale", vectorTag(width, height, depth));
        transform.put("right_rotation", quaternionTag(new Quaternionf()));
        tag.put("transformation", transform);
        tag.putFloat("view_range", 4.0f);
        tag.putFloat("width", Math.max(width, Math.max(height, depth)));
        tag.putFloat("height", Math.max(width, Math.max(height, depth)));
        tag.putFloat("shadow_radius", 0.0f);
        tag.putFloat("shadow_strength", 0.0f);

        display.load(tag);
        display.setPos(center.x, center.y, center.z);
        display.setNoGravity(true);
        display.setInvulnerable(true);
        display.setSilent(true);
        display.addTag(VISUAL_TAG);
        if (level.addFreshEntity(display)) out.add(display);
    }

    private static ListTag vectorTag(float x, float y, float z) {
        ListTag tag = new ListTag();
        tag.add(FloatTag.valueOf(x));
        tag.add(FloatTag.valueOf(y));
        tag.add(FloatTag.valueOf(z));
        return tag;
    }

    private static ListTag quaternionTag(Quaternionf q) {
        ListTag tag = new ListTag();
        tag.add(FloatTag.valueOf(q.x));
        tag.add(FloatTag.valueOf(q.y));
        tag.add(FloatTag.valueOf(q.z));
        tag.add(FloatTag.valueOf(q.w));
        return tag;
    }

    static DustParticleOptions scarletDust(float scale) {
        return new DustParticleOptions(new Vector3f(0.92f, 0.015f, 0.025f), scale);
    }
}
