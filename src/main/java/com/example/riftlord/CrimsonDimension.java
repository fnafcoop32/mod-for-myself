package com.example.riftlord;

import net.minecraft.core.particles.DustParticleOptions;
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
        createBlackDome(level, center, created);
        createFloor(level, center, created);
        createFloatingIslands(level, center, created);
        createPillars(level, center, created);
        return created;
    }

    private static void createBlackDome(ServerLevel level, Vec3 c, List<Entity> out) {
        // Black concrete panels make a closed, dark upper hemisphere.
        // Panels overlap slightly to hide gaps caused by the spherical curvature.
        double latitudeStep = Math.toRadians(10.0);
        for (int band = 0; band < 9; band++) {
            double latitude = Math.toRadians(5.0 + band * 10.0);
            double ringRadius = RADIUS * Math.cos(latitude);
            int segments = Math.max(8, (int) Math.round((2.0 * Math.PI * ringRadius) / 8.5));
            double segmentAngle = 2.0 * Math.PI / segments;
            float panelWidth = (float) Math.max(3.0, ringRadius * segmentAngle * 1.22);
            float panelHeight = (float) (RADIUS * latitudeStep * 1.22);

            for (int part = 0; part < segments; part++) {
                double longitude = part * segmentAngle;
                Vec3 normal = new Vec3(
                        Math.cos(latitude) * Math.cos(longitude),
                        Math.sin(latitude),
                        Math.cos(latitude) * Math.sin(longitude));
                addPanel(level, out, Blocks.BLACK_CONCRETE.defaultBlockState(),
                        c.add(normal.scale(RADIUS)), panelWidth, panelHeight, 1.65f, normal);
            }
        }
        addPanel(level, out, Blocks.BLACK_CONCRETE.defaultBlockState(), c.add(0, RADIUS, 0),
                12.0f, 12.0f, 1.8f, new Vec3(0, 1, 0));

        // Fourteen jagged scarlet fissures run from the crown towards the rim.
        for (int seam = 0; seam < 14; seam++) {
            double baseLongitude = seam * (Math.PI * 2.0 / 14.0);
            for (int step = 0; step < 9; step++) {
                double latitude = Math.toRadians(7.0 + step * 9.0);
                double longitude = baseLongitude + Math.sin(step * 1.7 + seam) * 0.035;
                Vec3 normal = new Vec3(
                        Math.cos(latitude) * Math.cos(longitude),
                        Math.sin(latitude),
                        Math.cos(latitude) * Math.sin(longitude));
                Vec3 position = c.add(normal.scale(RADIUS + 0.22));
                float width = 0.24f + (step % 3) * 0.07f;
                addPanel(level, out, Blocks.REDSTONE_BLOCK.defaultBlockState(), position,
                        width, 3.0f, 0.22f, normal);
            }
        }

        // A broken scarlet ring outlines the bottom edge of the dome.
        for (int i = 0; i < 48; i++) {
            if (i % 6 == 0) continue;
            double angle = i * Math.PI * 2.0 / 48.0;
            Vec3 position = c.add(Math.cos(angle) * RADIUS, 0.18, Math.sin(angle) * RADIUS);
            Vec3 normal = new Vec3(Math.cos(angle), 0.0, Math.sin(angle));
            addPanel(level, out, Blocks.REDSTONE_BLOCK.defaultBlockState(), position,
                    2.4f, 0.28f, 0.22f, normal);
        }
    }

    private static void createFloor(ServerLevel level, Vec3 c, List<Entity> out) {
        // A blackstone floor is rendered just above the ground; the world itself is untouched.
        final int step = 12;
        for (int x = -48; x <= 48; x += step) {
            for (int z = -48; z <= 48; z += step) {
                double px = x + step / 2.0;
                double pz = z + step / 2.0;
                if (px * px + pz * pz > 50.0 * 50.0) continue;
                addPanel(level, out, Blocks.BLACKSTONE.defaultBlockState(),
                        c.add(px, -0.12, pz), step + 0.45f, step + 0.45f, 0.35f,
                        new Vec3(0, 1, 0));
            }
        }

        // Broken red concentric inlays in the floor.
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

    private static void createFloatingIslands(ServerLevel level, Vec3 c, List<Entity> out) {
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

    private static void createPillars(ServerLevel level, Vec3 c, List<Entity> out) {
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
