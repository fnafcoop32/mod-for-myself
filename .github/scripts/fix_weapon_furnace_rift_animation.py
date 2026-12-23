from pathlib import Path
import json
import math
import re
from PIL import Image, ImageDraw

JAVA = Path("src/main/java/com/example/riftlord")
RES = Path("src/main/resources")
ASSETS = RES / "assets/riftlord"
ITEMS = ASSETS / "textures/item"

def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one matching block, found {count}.")
    return source.replace(old, new, 1)

def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# ---------------------------------------------------------------------------
# Crimson Furnace: explicitly open the furnace menu from both empty- and
# occupied-hand interactions instead of relying on the inherited interaction.
# ---------------------------------------------------------------------------
block_path = JAVA / "RiftRefineryBlock.java"
block = block_path.read_text(encoding="utf-8")
menu_methods = r'''
    private net.minecraft.world.InteractionResult openRefineryMenu(
            net.minecraft.world.level.Level level,
            net.minecraft.core.BlockPos pos,
            net.minecraft.world.entity.player.Player player) {
        if (level.isClientSide) {
            return net.minecraft.world.InteractionResult.SUCCESS;
        }
        if (player instanceof net.minecraft.server.level.ServerPlayer serverPlayer
                && level.getBlockEntity(pos) instanceof net.minecraft.world.MenuProvider provider) {
            serverPlayer.openMenu(provider);
            serverPlayer.awardStat(net.minecraft.stats.Stats.INTERACT_WITH_FURNACE);
            return net.minecraft.world.InteractionResult.CONSUME;
        }
        return net.minecraft.world.InteractionResult.PASS;
    }

    @Override
    public net.minecraft.world.InteractionResult useWithoutItem(
            net.minecraft.world.level.block.state.BlockState state,
            net.minecraft.world.level.Level level,
            net.minecraft.core.BlockPos pos,
            net.minecraft.world.entity.player.Player player,
            net.minecraft.world.phys.BlockHitResult hit) {
        return openRefineryMenu(level, pos, player);
    }

    @Override
    public net.minecraft.world.ItemInteractionResult useItemOn(
            net.minecraft.world.item.ItemStack stack,
            net.minecraft.world.level.block.state.BlockState state,
            net.minecraft.world.level.Level level,
            net.minecraft.core.BlockPos pos,
            net.minecraft.world.entity.player.Player player,
            net.minecraft.world.InteractionHand hand,
            net.minecraft.world.phys.BlockHitResult hit) {
        if (level.isClientSide) {
            return net.minecraft.world.ItemInteractionResult.SUCCESS;
        }
        if (player instanceof net.minecraft.server.level.ServerPlayer serverPlayer
                && level.getBlockEntity(pos) instanceof net.minecraft.world.MenuProvider provider) {
            serverPlayer.openMenu(provider);
            serverPlayer.awardStat(net.minecraft.stats.Stats.INTERACT_WITH_FURNACE);
            return net.minecraft.world.ItemInteractionResult.CONSUME;
        }
        return net.minecraft.world.ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }
'''
if "openRefineryMenu(" not in block:
    # Replace pre-existing interaction methods if the source already supplied one.
    for name in ("useWithoutItem", "useItemOn"):
        pattern = re.compile(
            r"(?s)    @Override\s+public\s+(?:net\.minecraft\.world\.)?InteractionResult\s+"
            + name + r"\s*\([^)]*\)\s*\{.*?\n    \}"
        )
        block, count = pattern.subn("", block, count=1)
    insert = block.rfind("}")
    if insert < 0:
        raise SystemExit("RiftRefineryBlock has no class-closing brace.")
    block = block[:insert] + menu_methods + "\n" + block[insert:]
if "openRefineryMenu(level, pos, player)" not in block:
    raise SystemExit("Crimson Furnace menu interaction was not installed.")
block_path.write_text(block, encoding="utf-8")

# Keep the block entity's expected FurnaceMenu provider and verify both hooks.
be_path = JAVA / "RiftRefineryBlockEntity.java"
be = be_path.read_text(encoding="utf-8")
if "return new FurnaceMenu(id, inventory, this, dataAccess);" not in be:
    raise SystemExit("Crimson Furnace block entity no longer exposes FurnaceMenu.")

# ---------------------------------------------------------------------------
# Spatial Kunai: retain vanilla projectile gravity and collision indefinitely.
# Hitting a mob embeds the actual projectile in that mob; its mark follows the
# target and resolves to a safe position behind the target's facing direction.
# ---------------------------------------------------------------------------
projectile_path = JAVA / "RiftKunaiProjectile.java"
projectile = projectile_path.read_text(encoding="utf-8")
if "private int embeddedEntityId" not in projectile:
    projectile = replace_once(
        projectile,
        "    private Vec3 origin = Vec3.ZERO;",
        "    private int embeddedEntityId = -1;\n    private Vec3 embeddedOffset = Vec3.ZERO;",
        "embedded target tracking fields"
    )
projectile = projectile.replace("        this.origin = position();\n", "")

tick_start = projectile.find("        if (anchored) {")
tick_end = projectile.find("        super.tick();", tick_start)
if tick_start < 0 or tick_end < 0:
    raise SystemExit("Could not locate the kunai's anchored tick branch.")
anchored_tick = r'''        if (anchored) {
            if (embeddedEntityId >= 0) {
                net.minecraft.world.entity.Entity embedded = level().getEntity(embeddedEntityId);
                if (embedded instanceof LivingEntity living && living.isAlive()) {
                    Vec3 attached = living.position().add(embeddedOffset);
                    setPos(attached.x, attached.y, attached.z);
                }
            }
            if (level() instanceof ServerLevel server) {
                double progress = 1.0 - anchorTicks / 60.0;
                double radius = 0.28 + 0.12 * Math.sin(progress * Math.PI);
                for (int i = 0; i < 16; i++) {
                    double angle = i * Math.PI * 2.0 / 16.0 + tickCount * 0.095;
                    double x = getX() + Math.cos(angle) * radius;
                    double y = getY() + 0.10 + Math.sin(angle * 2.0 + tickCount * 0.04) * 0.13;
                    double z = getZ() + Math.sin(angle) * radius;
                    if ((i & 1) == 0) {
                        server.sendParticles(CrimsonDimension.scarletDust(0.9F),
                                x, y, z, 1, 0.0, 0.012, 0.0, 0.0);
                    } else {
                        server.sendParticles(ParticleTypes.REVERSE_PORTAL,
                                x, y, z, 1, 0.012, 0.018, 0.012, 0.012);
                    }
                    if (i % 4 == 0) {
                        server.sendParticles(ParticleTypes.ELECTRIC_SPARK,
                                x, y, z, 1, 0.015, 0.025, 0.015, 0.0);
                    }
                }
                if (anchorTicks % 12 == 0) {
                    server.sendParticles(ParticleTypes.REVERSE_PORTAL, getX(), getY(), getZ(),
                            5, 0.12, 0.18, 0.12, 0.02);
                }
                if (anchorTicks-- <= 0) {
                    if (getOwner() instanceof ServerPlayer owner) RiftKunaiManager.flightEnded(owner);
                    discard();
                }
            }
            return;
        }
'''
projectile = projectile[:tick_start] + anchored_tick + projectile[tick_end:]
# Replace the old distance cap with a finite safety timeout for missed throws.
projectile = re.sub(
    r"\n        if \(!level\(\)\.isClientSide && \(tickCount > 100 \|\| origin\.distanceToSqr\(position\(\)\) > 48\.0 \* 48\.0\)\) \{\n"
    r"\s*if \(getOwner\(\) instanceof ServerPlayer owner\) RiftKunaiManager\.flightEnded\(owner\);\n"
    r"\s*discard\(\);\n"
    r"\s*\}",
    "",
    projectile,
    count=1
)
if "origin.distanceToSqr(position())" in projectile or "tickCount > 100" in projectile:
    raise SystemExit("A kunai max-flight range or lifetime limit remains.")
flight_guard = """        super.tick();
        if (!level().isClientSide && tickCount > 200) {
            if (getOwner() instanceof ServerPlayer owner) RiftKunaiManager.flightEnded(owner);
            discard();
        }
"""
if projectile.count("        super.tick();\\n") != 1:
    raise SystemExit("Could not install exactly one finite kunai flight timeout.")
projectile = projectile.replace("        super.tick();\\n", flight_guard, 1)
if "tickCount > 200" not in projectile:
    raise SystemExit("Kunai flight safety timeout was not installed.")

# Replace onHit as a whole so block hits and living-entity hits have different
# attachment behavior, while the visible impact rift closes after three seconds.
hit_start = projectile.find("    @Override protected void onHit(HitResult result)")
class_end = projectile.rfind("\n}")
if hit_start < 0 or class_end < hit_start:
    raise SystemExit("Kunai onHit method was not found.")
new_hit = r'''    @Override protected void onHit(HitResult result) {
        if (level().isClientSide || anchored) return;

        Vec3 direction = getDeltaMovement().normalize();
        if (direction.lengthSqr() < 1.0E-6) direction = getLookAngle();
        if (direction.lengthSqr() < 1.0E-6) direction = new Vec3(0.0, 0.0, 1.0);
        Vec3 anchor = result.getLocation();
        LivingEntity embeddedTarget = null;

        if (result instanceof EntityHitResult entityHit) {
            Entity target = entityHit.getEntity();
            if (target != getOwner() && target instanceof LivingEntity living) {
                living.invulnerableTime = 0;
                living.hurt(damageSources().thrown(this, getOwner()), 6.0F);
                embeddedTarget = living;
                embeddedEntityId = living.getId();
                embeddedOffset = anchor.subtract(living.position());
            }
        }

        if (getOwner() instanceof ServerPlayer owner) {
            if (embeddedTarget != null) {
                RiftKunaiManager.markBehind(owner, embeddedTarget);
            } else {
                RiftKunaiManager.mark(owner, anchor);
            }
        }

        anchored = true;
        anchorTicks = 60;
        setDeltaMovement(Vec3.ZERO);
        setNoGravity(true);
        setPos(anchor.x, anchor.y, anchor.z);

        if (level() instanceof ServerLevel server) {
            server.playSound(null, blockPosition(), net.minecraft.sounds.SoundEvents.ENDERMAN_TELEPORT,
                    net.minecraft.sounds.SoundSource.PLAYERS, 0.58F, 1.62F);
            for (int i = 0; i < 32; i++) {
                double angle = i * Math.PI * 2.0 / 32.0;
                double radius = 0.24 + (i % 4) * 0.075;
                double x = anchor.x + Math.cos(angle) * radius;
                double y = anchor.y + 0.08 + Math.sin(angle * 2.0) * 0.17;
                double z = anchor.z + Math.sin(angle) * radius;
                server.sendParticles(CrimsonDimension.scarletDust(1.0F),
                        x, y, z, 1, 0.0, 0.018, 0.0, 0.0);
                if (i % 2 == 0) {
                    server.sendParticles(ParticleTypes.REVERSE_PORTAL,
                            x, y, z, 1, 0.018, 0.025, 0.018, 0.02);
                }
                if (i % 4 == 0) {
                    server.sendParticles(ParticleTypes.ELECTRIC_SPARK,
                            x, y, z, 1, 0.02, 0.03, 0.02, 0.0);
                }
            }
            server.sendParticles(ParticleTypes.REVERSE_PORTAL,
                    anchor.x, anchor.y, anchor.z, 24, 0.24, 0.38, 0.24, 0.035);
        }
    }
'''
projectile = projectile[:hit_start] + new_hit + projectile[class_end:]
if "anchorTicks = 60" not in projectile or "markBehind(owner, embeddedTarget)" not in projectile or "tickCount > 200" not in projectile:
    raise SystemExit("Kunai embed-and-return behavior was not installed.")
projectile_path.write_text(projectile, encoding="utf-8")

# Manager: flight lock lasts until impact, marks follow living targets, and
# teleport destinations are selected behind the mob with collision checks.
manager_path = JAVA / "RiftKunaiManager.java"
manager = manager_path.read_text(encoding="utf-8")
if "import net.minecraft.world.entity.LivingEntity;" not in manager:
    manager = manager.replace(
        "import net.minecraft.world.level.Level;",
        "import net.minecraft.world.entity.Entity;\nimport net.minecraft.world.entity.LivingEntity;\nimport net.minecraft.world.level.Level;",
        1
    )
if "MARK_TARGETS" not in manager:
    manager = replace_once(
        manager,
        "    private static final Map<UUID, Mark> MARKS = new HashMap<>();",
        "    private static final Map<UUID, Mark> MARKS = new HashMap<>();\n"
        "    private static final Map<UUID, Integer> MARK_TARGETS = new HashMap<>();",
        "target-linked kunai marks"
    )
manager = replace_once(
    manager,
    """            Vec3 destination = findSafePosition(level, mark.point(), player);""",
    """            Vec3 returnPoint = mark.point();
            Integer targetId = MARK_TARGETS.get(id);
            if (targetId != null) {
                Entity target = targetId == null ? null : level.getEntity(targetId);
                if (target instanceof LivingEntity living && living.isAlive()) {
                    returnPoint = behindPoint(living);
                } else {
                    MARK_TARGETS.remove(id);
                }
            }
            Vec3 destination = findSafePosition(level, returnPoint, player);""",
    "dynamic target-relative teleport position"
)
manager = manager.replace(
    "                MARKS.remove(id);\n                player.displayClientMessage(Component.translatable(\"message.riftlord.kunai_mark_lost\"), true);",
    "                MARKS.remove(id);\n                MARK_TARGETS.remove(id);\n                player.displayClientMessage(Component.translatable(\"message.riftlord.kunai_mark_lost\"), true);",
    1
)
manager = replace_once(
    manager,
    "            MARKS.remove(id);\n            COOLDOWN_UNTIL.put(id, now + 100L);",
    "            MARKS.remove(id);\n            MARK_TARGETS.remove(id);\n            COOLDOWN_UNTIL.put(id, now + 100L);",
    "clear target after return"
)
# A projectile is the only active kunai until it hits something; no time-based unlock.
manager = replace_once(
    manager,
    "            FLIGHT_UNTIL.put(id, now + 100L);",
    "            FLIGHT_UNTIL.put(id, Long.MAX_VALUE);",
    "unlimited kunai flight lock"
)
manager = replace_once(
    manager,
    """    static void mark(ServerPlayer player, Vec3 point) {
        MARKS.put(player.getUUID(), new Mark(player.serverLevel().dimension(), point,
                player.getServer().overworld().getGameTime() + 300L));
        FLIGHT_UNTIL.remove(player.getUUID());
        player.displayClientMessage(Component.translatable("message.riftlord.kunai_marked"), true);
    }""",
    """    static void mark(ServerPlayer player, Vec3 point) {
        UUID id = player.getUUID();
        MARKS.put(id, new Mark(player.serverLevel().dimension(), point,
                player.serverLevel().getGameTime() + 300L));
        MARK_TARGETS.remove(id);
        FLIGHT_UNTIL.remove(id);
        player.displayClientMessage(Component.translatable("message.riftlord.kunai_marked"), true);
    }

    static void markBehind(ServerPlayer player, LivingEntity target) {
        Vec3 point = behindPoint(target);
        mark(player, point);
        MARK_TARGETS.put(player.getUUID(), target.getId());
    }

    private static Vec3 behindPoint(LivingEntity target) {
        Vec3 forward = Vec3.directionFromRotation(0.0F, target.getYRot());
        Vec3 behind = target.position().subtract(forward.scale(target.getBbWidth() * 0.5 + 1.35));
        return new Vec3(behind.x, target.getY(), behind.z);
    }""",
    "living-target kunai mark"
)
# Remove target references when a mark expires or its player logs out.
manager = manager.replace(
    """                player.displayClientMessage(Component.translatable("message.riftlord.kunai_mark_lost"), true);
                return true;""",
    """                player.displayClientMessage(Component.translatable("message.riftlord.kunai_mark_lost"), true);
                MARK_TARGETS.remove(entry.getKey());
                return true;""",
    1
)
manager = manager.replace(
    """                player.displayClientMessage(Component.translatable("message.riftlord.kunai_expired"), true);
                return true;""",
    """                player.displayClientMessage(Component.translatable("message.riftlord.kunai_expired"), true);
                MARK_TARGETS.remove(entry.getKey());
                return true;""",
    1
)
manager = replace_once(
    manager,
    """        MARKS.remove(id);
        FLIGHT_UNTIL.remove(id);""",
    """        MARKS.remove(id);
        MARK_TARGETS.remove(id);
        FLIGHT_UNTIL.remove(id);""",
    "clear tracked mob mark"
)
if "Long.MAX_VALUE" not in manager or "behindPoint(LivingEntity target)" not in manager:
    raise SystemExit("Kunai manager did not receive unlimited flight and mob-following marks.")
manager_path.write_text(manager, encoding="utf-8")

# The in-flight render keeps the weapon aligned to velocity. Once embedded,
# show a full open tear at the impact point instead of the tiny flight wake.
renderer_path = JAVA / "RiftKunaiProjectileRenderer.java"
renderer = renderer_path.read_text(encoding="utf-8")
old_trail = """        poseStack.pushPose();
        poseStack.translate(0.0F, -0.65F, 0.0F);
        poseStack.scale(0.23F, 0.31F, 0.23F);
        RiftTearVisual.draw(poseStack.last().pose(), buffers, Vec3.ZERO,
                0.0F, age, entity.level().getGameTime() + partialTick, 4);
        poseStack.popPose();"""
new_trail = """        boolean embedded = entity.getDeltaMovement().lengthSqr() < 1.0E-5 && entity.tickCount > 2;
        poseStack.pushPose();
        if (embedded) {
            poseStack.translate(0.0F, -0.08F, 0.0F);
            poseStack.scale(0.52F, 0.88F, 0.48F);
            RiftTearVisual.draw(poseStack.last().pose(), buffers, Vec3.ZERO,
                    0.0F, age, entity.level().getGameTime() + partialTick, 2);
        } else {
            poseStack.translate(0.0F, -0.65F, 0.0F);
            poseStack.scale(0.23F, 0.31F, 0.23F);
            RiftTearVisual.draw(poseStack.last().pose(), buffers, Vec3.ZERO,
                    0.0F, age, entity.level().getGameTime() + partialTick, 4);
        }
        poseStack.popPose();"""
renderer = replace_once(renderer, old_trail, new_trail, "embedded kunai rift renderer")
renderer_path.write_text(renderer, encoding="utf-8")

# ---------------------------------------------------------------------------
# Staff rift rendering: expose the event method to the client registration
# class. The listener remains package-private, not public API.
# ---------------------------------------------------------------------------
storm_path = JAVA / "StormClient.java"
storm_source = storm_path.read_text(encoding="utf-8")
storm_source = replace_once(
    storm_source,
    "private static void render(",
    "static void render(",
    "staff sky-rift render visibility",
)
storm_path.write_text(storm_source, encoding="utf-8")

client_path = JAVA / "Client.java"
client = client_path.read_text(encoding="utf-8")
if "StormClient.render(event)" not in client:
    anchor = "NeoForge.EVENT_BUS.addListener(MeleeSlashFx::render);"
    if anchor not in client:
        anchor = "NeoForge.EVENT_BUS.addListener(SlashFx::render);"
    if anchor not in client:
        raise SystemExit("Could not find the client render-listener registration point.")
    client = client.replace(anchor, anchor + "\n        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.client.event.RenderLevelStageEvent event) -> StormClient.render(event));", 1)
client_path.write_text(client, encoding="utf-8")

# ---------------------------------------------------------------------------
# True multi-part item geometry. The former models had one extruded cuboid and
# purple edge pixels. These models use separate meshes/material textures for
# the blade, guard, grip, staff shaft, metal claws and faceted rift crystals.
# ---------------------------------------------------------------------------
ITEMS.mkdir(parents=True, exist_ok=True)

def mat_texture(name: str, base, hi, mid=None, pattern="metal"):
    im = Image.new("RGBA", (16, 16), base)
    d = ImageDraw.Draw(im)
    mid = mid or base
    if pattern == "blade":
        d.polygon([(7, 0), (12, 4), (10, 11), (8, 15), (5, 10), (4, 4)], fill=mid)
        d.line([(7, 1), (9, 6), (8, 13)], fill=hi, width=2)
        d.line([(10, 4), (12, 8), (9, 12)], fill=base, width=1)
        d.line([(5, 5), (4, 9), (7, 13)], fill=hi, width=1)
        d.line([(8, 3), (6, 7), (9, 9), (7, 12)], fill=(210, 28, 63, 255), width=1)
    elif pattern == "gold":
        for y in (2, 7, 12):
            d.line((1, y, 14, y), fill=hi, width=2)
            d.line((1, y + 1, 14, y + 1), fill=mid, width=1)
        d.line((3, 0, 3, 15), fill=base, width=1)
        d.line((12, 0, 12, 15), fill=hi, width=1)
    elif pattern == "grip":
        for y in range(-8, 24, 4):
            d.line((0, y, 15, y + 10), fill=hi, width=1)
            d.line((0, y + 2, 15, y + 12), fill=mid, width=1)
        d.line((7, 0, 7, 15), fill=(214, 27, 62, 255), width=1)
    elif pattern == "crystal":
        d.polygon([(8, 0), (13, 4), (11, 12), (8, 15), (4, 10), (3, 4)], fill=mid)
        d.polygon([(8, 1), (10, 5), (8, 11), (6, 7)], fill=hi)
        d.line([(8, 1), (10, 5), (8, 11), (8, 15)], fill=(255, 194, 209, 255), width=1)
        d.line([(4, 5), (6, 8), (5, 11)], fill=(240, 36, 82, 255), width=1)
    elif pattern == "shaft":
        for x in (2, 6, 10, 14):
            d.line((x, 0, x, 15), fill=hi if x == 6 else mid, width=1)
        d.line((8, 0, 8, 15), fill=(234, 28, 67, 255), width=1)
        d.line((9, 0, 9, 15), fill=(104, 13, 36, 255), width=1)
    else:
        for y in (3, 11):
            d.line((0, y, 15, y), fill=hi, width=1)
        d.line((2, 0, 2, 15), fill=mid, width=1)
        d.line((13, 0, 13, 15), fill=hi, width=1)
    im.save(ITEMS / f"{name}.png")

materials = {
    "rift_kunai_blade": ((34, 35, 48, 255), (229, 225, 228, 255), (105, 112, 128, 255), "blade"),
    "rift_kunai_steel": ((19, 20, 29, 255), (142, 145, 158, 255), (66, 66, 82, 255), "metal"),
    "rift_kunai_gold": ((106, 65, 24, 255), (255, 219, 128, 255), (194, 130, 48, 255), "gold"),
    "rift_kunai_grip": ((25, 10, 21, 255), (133, 45, 59, 255), (68, 23, 38, 255), "grip"),
    "rift_kunai_crystal": ((55, 5, 23, 255), (255, 105, 145, 255), (177, 14, 58, 255), "crystal"),
    "rift_staff_shaft": ((16, 12, 22, 255), (108, 72, 81, 255), (44, 22, 37, 255), "shaft"),
    "rift_staff_iron": ((18, 17, 26, 255), (151, 129, 137, 255), (65, 43, 58, 255), "metal"),
    "rift_staff_gold": ((104, 65, 23, 255), (255, 222, 137, 255), (197, 131, 53, 255), "gold"),
    "rift_staff_grip": ((24, 9, 20, 255), (130, 43, 60, 255), (65, 22, 40, 255), "grip"),
    "rift_staff_crystal": ((52, 4, 24, 255), (255, 115, 155, 255), (185, 13, 60, 255), "crystal"),
}
for name, values in materials.items():
    mat_texture(name, *values)

def faces(front: str, sides: str):
    return {
        "north": {"uv": [0, 0, 16, 16], "texture": "#" + front},
        "south": {"uv": [0, 0, 16, 16], "texture": "#" + front},
        "east": {"uv": [0, 0, 16, 16], "texture": "#" + sides},
        "west": {"uv": [0, 0, 16, 16], "texture": "#" + sides},
        "up": {"uv": [0, 0, 16, 16], "texture": "#" + sides},
        "down": {"uv": [0, 0, 16, 16], "texture": "#" + sides},
    }

def cube(start, end, front, side=None, rotation=None):
    value = {"from": start, "to": end, "faces": faces(front, side or front)}
    if rotation is not None:
        value["rotation"] = rotation
    return value

kunai_display = {
    "thirdperson_righthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.0], "scale": [0.9, 0.9, 0.9]},
    "thirdperson_lefthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.0], "scale": [0.9, 0.9, 0.9]},
    "firstperson_righthand": {"rotation": [0, -90, 18], "translation": [1.1, 2.4, 1.1], "scale": [0.82, 0.82, 0.82]},
    "firstperson_lefthand": {"rotation": [0, 90, -18], "translation": [1.1, 2.4, 1.1], "scale": [0.82, 0.82, 0.82]},
    "gui": {"rotation": [20, 135, 0], "scale": [0.95, 0.95, 0.95]},
    "ground": {"translation": [0, 0, 0], "scale": [0.82, 0.82, 0.82]},
    "fixed": {"scale": [0.82, 0.82, 0.82]},
}
kunai_textures = {
    "layer0": "riftlord:item/rift_kunai",
    "blade": "riftlord:item/rift_kunai_blade",
    "steel": "riftlord:item/rift_kunai_steel",
    "gold": "riftlord:item/rift_kunai_gold",
    "grip": "riftlord:item/rift_kunai_grip",
    "crystal": "riftlord:item/rift_kunai_crystal",
}
kunai_elements = [
    cube([6, 0, 6], [10, 2, 10], "blade", "steel"),
    cube([4, 2, 6], [12, 6, 10], "blade", "steel"),
    cube([5, 6, 6], [11, 8, 10], "blade", "steel"),
    cube([7, 1, 5.4], [9, 7, 10.6], "crystal", "steel"),
    cube([4.3, 2.5, 5.7], [5.6, 6.5, 10.3], "steel"),
    cube([10.4, 2.5, 5.7], [11.7, 6.5, 10.3], "steel"),
    cube([3, 7.7, 5.3], [13, 9.0, 10.7], "gold", "steel"),
    cube([1.2, 8, 5.6], [5, 9.5, 10.4], "gold", "steel",
         {"origin": [3.2, 8.8, 8], "axis": "z", "angle": -22.5}),
    cube([11, 8, 5.6], [14.8, 9.5, 10.4], "gold", "steel",
         {"origin": [12.8, 8.8, 8], "axis": "z", "angle": 22.5}),
    cube([6, 9, 6], [10, 10.7, 10], "gold", "steel"),
    cube([6.2, 10, 6.2], [9.8, 14.8, 9.8], "grip", "steel"),
    cube([5.9, 10.8, 5.9], [10.1, 11.6, 10.1], "gold", "steel"),
    cube([5.9, 12.4, 5.9], [10.1, 13.1, 10.1], "gold", "steel"),
    cube([5.9, 14, 5.9], [10.1, 14.7, 10.1], "gold", "steel"),
    cube([5.4, 14.6, 5.4], [10.6, 16, 10.6], "steel", "gold"),
    cube([7.1, 14.9, 5.2], [8.9, 15.8, 10.8], "crystal", "steel"),
]

staff_display = {
    "thirdperson_righthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.25], "scale": [0.82, 0.82, 0.82]},
    "thirdperson_lefthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.25], "scale": [0.82, 0.82, 0.82]},
    "firstperson_righthand": {"rotation": [0, -90, 18], "translation": [1.0, 2.8, 1.0], "scale": [0.76, 0.76, 0.76]},
    "firstperson_lefthand": {"rotation": [0, 90, -18], "translation": [1.0, 2.8, 1.0], "scale": [0.76, 0.76, 0.76]},
    "gui": {"rotation": [22, 135, 0], "scale": [0.84, 0.84, 0.84]},
    "ground": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.78, 0.78, 0.78]},
    "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.78, 0.78, 0.78]},
}
staff_textures = {
    "layer0": "riftlord:item/rift_staff",
    "shaft": "riftlord:item/rift_staff_shaft",
    "iron": "riftlord:item/rift_staff_iron",
    "gold": "riftlord:item/rift_staff_gold",
    "grip": "riftlord:item/rift_staff_grip",
    "crystal": "riftlord:item/rift_staff_crystal",
}
staff_elements = [
    cube([7, 4, 7], [9, 15, 9], "shaft", "iron"),
    cube([6.4, 8, 6.4], [9.6, 14, 9.6], "grip", "iron"),
    cube([7.3, 5, 6.35], [8.7, 14, 6.8], "crystal", "iron"),
    cube([6, 5, 6], [10, 6, 10], "gold", "iron"),
    cube([6, 9, 6], [10, 10, 10], "gold", "iron"),
    cube([6, 13.7, 6], [10, 14.7, 10], "gold", "iron"),
    cube([5.6, 14.6, 5.6], [10.4, 16, 10.4], "iron", "gold"),
    cube([5.3, 3.2, 5.3], [10.7, 5.2, 10.7], "gold", "iron"),
    cube([5, 0.8, 5], [11, 5.4, 11], "crystal", "iron"),
    cube([6.3, 1.2, 4.65], [9.7, 4.8, 11.35], "crystal", "iron"),
    cube([4.2, 1.4, 5.4], [11.8, 2.3, 10.6], "gold", "iron"),
    cube([3.1, 1.0, 6.8], [5.6, 4.3, 9.2], "iron", "gold",
         {"origin": [4.3, 2.6, 8], "axis": "z", "angle": -22.5}),
    cube([10.4, 1.0, 6.8], [12.9, 4.3, 9.2], "iron", "gold",
         {"origin": [11.7, 2.6, 8], "axis": "z", "angle": 22.5}),
    cube([3.4, 2.8, 5.4], [5.3, 5.8, 7.4], "crystal", "iron",
         {"origin": [4.4, 4.0, 6.4], "axis": "z", "angle": -22.5}),
    cube([10.7, 2.8, 8.6], [12.6, 5.8, 10.6], "crystal", "iron",
         {"origin": [11.6, 4.0, 9.6], "axis": "z", "angle": 22.5}),
    cube([5.8, 3.0, 4.7], [10.2, 4.6, 5.7], "gold", "iron"),
]
write_json(ASSETS / "models/item/rift_kunai.json", {
    "parent": "minecraft:item/handheld",
    "textures": kunai_textures,
    "display": kunai_display,
    "elements": kunai_elements,
})
write_json(ASSETS / "models/item/rift_staff.json", {
    "parent": "minecraft:item/handheld",
    "textures": staff_textures,
    "display": staff_display,
    "elements": staff_elements,
})

def draw_kunai_icon():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(16, 0), (23, 7), (22, 14), (19, 17), (13, 17), (10, 14), (9, 7)],
              fill=(69, 76, 91, 255), outline=(222, 222, 230, 255))
    d.line([(16, 2), (17, 8), (15, 15)], fill=(255, 233, 239, 255), width=2)
    d.line([(15, 7), (13, 11), (17, 13)], fill=(235, 32, 79, 255), width=2)
    d.polygon([(3, 14), (11, 16), (21, 16), (29, 14), (25, 19), (7, 19)],
              fill=(196, 137, 61, 255), outline=(255, 221, 143, 255))
    d.rectangle((13, 18, 19, 27), fill=(31, 15, 27, 255), outline=(126, 46, 61, 255))
    for y in (20, 23, 26):
        d.line((13, y, 19, y + 1), fill=(147, 65, 75, 255), width=1)
    d.line((16, 18, 16, 27), fill=(240, 33, 82, 255), width=1)
    d.polygon([(12, 27), (20, 27), (18, 31), (14, 31)], fill=(91, 59, 40, 255))
    return im

def draw_staff_icon():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(14, 8), (18, 8), (19, 28), (17, 31), (14, 29)],
              fill=(34, 24, 35, 255), outline=(137, 87, 73, 255))
    d.line((16, 10, 16, 28), fill=(237, 34, 80, 255), width=1)
    for y in (12, 19, 26):
        d.line((13, y, 19, y), fill=(220, 166, 82, 255), width=1)
    d.polygon([(16, 0), (22, 5), (22, 10), (17, 14), (11, 10), (10, 5)],
              fill=(100, 8, 42, 255), outline=(245, 60, 109, 255))
    d.line((16, 1, 18, 7, 15, 11, 17, 13), fill=(255, 200, 219, 255), width=2)
    d.polygon([(10, 6), (5, 9), (12, 10)], fill=(190, 133, 59, 255))
    d.polygon([(22, 6), (27, 9), (20, 10)], fill=(190, 133, 59, 255))
    return im

draw_kunai_icon().save(ITEMS / "rift_kunai.png")
draw_staff_icon().save(ITEMS / "rift_staff.png")

# ---------------------------------------------------------------------------
# Rift Core: eight animated pixel-art frames. The orbiting shards and runic
# energy ring rotate while the central heart contracts and pulses.
# ---------------------------------------------------------------------------
core_path = ITEMS / "rift_core.png"
base_core = Image.open(core_path).convert("RGBA")
if base_core.size != (32, 32):
    base_core = base_core.crop((0, 0, 32, 32))
frames = []
for frame_index in range(8):
    frame = base_core.copy()
    d = ImageDraw.Draw(frame)
    phase = frame_index * math.pi / 4.0
    pulse = 1.0 + 0.12 * math.sin(phase)
    # Three orbiting shards, with a bright edge and a dark ruby facet.
    for shard in range(3):
        angle = phase + shard * math.pi * 2.0 / 3.0
        cx = 16 + math.cos(angle) * 10.0
        cy = 16 + math.sin(angle) * 10.0
        rx = 2.0 if shard == frame_index % 3 else 1.5
        points = [(cx, cy - 3.2 * pulse), (cx + rx, cy), (cx, cy + 3.2 * pulse), (cx - rx, cy)]
        d.polygon(points, fill=(74, 5, 30, 255), outline=(255, 56, 111, 255))
        d.line((cx, cy - 2.6 * pulse, cx + 0.4, cy + 1.4 * pulse),
               fill=(255, 196, 218, 255), width=1)
    # Small moving sparks make the rotation legible even at inventory scale.
    for spark in range(8):
        angle = phase * 1.35 + spark * math.pi / 4.0
        sx = int(round(16 + math.cos(angle) * (12 + (spark % 2))))
        sy = int(round(16 + math.sin(angle) * (12 + (spark % 2))))
        if 1 <= sx < 31 and 1 <= sy < 31:
            d.point((sx, sy), fill=(255, 92 + (spark % 3) * 35, 148, 255))
    # A breathing white-red highlight at the heart of the core.
    r = 1 + (frame_index % 3)
    d.polygon([(16, 8-r//2), (18+r, 15), (16, 23+r//2), (14-r, 16)],
              fill=(230, 18, 75, 230), outline=(255, 175, 207, 255))
    d.point((16, 15), fill=(255, 250, 255, 255))
    frames.append(frame)

sheet = Image.new("RGBA", (32, 32 * len(frames)), (0, 0, 0, 0))
for i, frame in enumerate(frames):
    sheet.paste(frame, (0, i * 32))
sheet.save(core_path)
write_json(ITEMS / "rift_core.png.mcmeta", {
    "animation": {"frametime": 3, "interpolate": True, "frames": list(range(8))}
})

# ---------------------------------------------------------------------------
# Client rift and item sanity: a broken/unrendered sky rift is a build error.
# ---------------------------------------------------------------------------
if "StormClient.render(event)" not in client:
    raise SystemExit("The staff sky-rift renderer is not registered.")
if "RenderLevelStageEvent event) -> StormClient.render(event)" not in client:
    raise SystemExit("Missing staff rift RenderLevelStageEvent listener.")
if len(kunai_elements) < 12 or len(staff_elements) < 12:
    raise SystemExit("Weapon geometry must contain separate 3D parts, not a single extrusion.")
for name, count in (("rift_kunai", len(kunai_elements)), ("rift_staff", len(staff_elements))):
    model = json.loads((ASSETS / f"models/item/{name}.json").read_text(encoding="utf-8"))
    if len(model.get("elements", [])) != count:
        raise SystemExit(f"{name} did not retain all 3D geometry parts.")
    for element in model["elements"]:
        for face in element["faces"].values():
            if any(value < 0 or value > 16 for value in face["uv"]):
                raise SystemExit(f"{name} has UV coordinates outside its 16x16 material atlas.")
with Image.open(core_path) as image:
    if image.size != (32, 256):
        raise SystemExit(f"Animated Rift Core sheet must be 32x256, got {image.size}.")
if not (ITEMS / "rift_core.png.mcmeta").is_file():
    raise SystemExit("Rift Core animation metadata is missing.")

print("Rift Lord fixes applied: interactive Crimson Furnace; unlimited physics-based Kunai;")
print("embedded mob hits and behind-target teleport; multi-part 3D weapons; registered staff rift;")
print("and an eight-frame animated Rift Core.")
