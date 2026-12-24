from pathlib import Path
import json
import math
from PIL import Image, ImageDraw

JAVA = Path("src/main/java/com/example/riftlord")
ASSETS = Path("src/main/resources/assets/riftlord")
MODELS = ASSETS / "models/item"
TEXTURES = ASSETS / "textures/item"

def replace_once(path, old, new, label):
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

# --- Rift Wolf: queue impulses until after ridden travel, then apply them.
wolf_path = JAVA / "RiftWolf.java"
wolf = wolf_path.read_text(encoding="utf-8")
wolf = wolf.replace(
    "                .add(Attributes.KNOCKBACK_RESISTANCE, 0.70);",
    "                .add(Attributes.KNOCKBACK_RESISTANCE, 0.70)\n"
    "                .add(Attributes.SCALE, 2.0);"
)
if ".add(Attributes.SCALE, 2.0);" not in wolf:
    raise SystemExit("Rift Wolf scale attribute was not installed.")
wolf = wolf.replace(
    "    private int jumpsUsed;\n",
    "    private int jumpsUsed;\n"
    "    private double queuedJumpVelocity;\n"
    "    private double queuedForwardBoost;\n"
)
wolf = wolf.replace(
    "        if (onGround() && getDeltaMovement().y <= 0.08) jumpsUsed = 0;",
    "        if (onGround() && getDeltaMovement().y <= 0.08 && queuedJumpVelocity <= 0.0) jumpsUsed = 0;"
)
start = wolf.index("    private void requestRiderJump(Player rider) {")
end = wolf.index("\n    @Override\n    public void travel(Vec3 travelVector)", start)
new_jump = """    private void requestRiderJump(Player rider) {
        if (level().isClientSide || !isAlive() || isRecalling() || !isVehicle()
                || getControllingPassenger() != rider || !isOwnedBy(rider)
                || queuedJumpVelocity > 0.0) return;

        if (jumpsUsed == 0 && groundedForRiderJump()) {
            jumpsUsed = 1;
            queuedJumpVelocity = 0.72;
            queuedForwardBoost = 0.08;
            level().playSound(null, blockPosition(), SoundEvents.WOLF_STEP,
                    SoundSource.NEUTRAL, 0.8F, 0.72F);
        } else if (jumpsUsed == 1 && !groundedForRiderJump()) {
            jumpsUsed = 2;
            queuedJumpVelocity = 0.96;
            queuedForwardBoost = 0.13;
            entityData.set(RUNE_JUMP_TICKS, 15);
            if (level() instanceof ServerLevel server) {
                RiftWolfSummoning.spawnJumpRune(server, position(), getYRot());
                server.playSound(null, blockPosition(), SoundEvents.RESPAWN_ANCHOR_CHARGE,
                        SoundSource.NEUTRAL, 0.82F, 1.55F);
            }
        }
    }

"""
wolf = wolf[:start] + new_jump + wolf[end:]
old_travel = """            setSpeed((float) getAttributeValue(Attributes.MOVEMENT_SPEED));
            super.travel(new Vec3(strafe, travelVector.y, forward));
        } else {
            super.travel(travelVector);
        }
"""
new_travel = """            setSpeed((float) getAttributeValue(Attributes.MOVEMENT_SPEED));
            super.travel(new Vec3(strafe, travelVector.y, forward));
        } else {
            super.travel(travelVector);
        }

        // Apply the jump after vanilla ridden travel has processed movement input.
        // This prevents the mount's travel step from cancelling the server impulse.
        if (!level().isClientSide && queuedJumpVelocity > 0.0) {
            Vec3 velocity = getDeltaMovement();
            Vec3 direction = horizontalForward();
            setDeltaMovement(velocity.x + direction.x * queuedForwardBoost,
                    queuedJumpVelocity,
                    velocity.z + direction.z * queuedForwardBoost);
            hasImpulse = true;
            queuedJumpVelocity = 0.0;
            queuedForwardBoost = 0.0;
        }
"""
if wolf.count(old_travel) != 1:
    raise SystemExit("Rift Wolf travel block did not match exactly.")
wolf = wolf.replace(old_travel, new_travel, 1)
wolf_path.write_text(wolf, encoding="utf-8")

# Ensure jump payload executes on the logical server thread.
lord_path = JAVA / "RiftLord.java"
replace_once(
    lord_path,
    """            net.playToServer(RiftWolfJumpPayload.TYPE, RiftWolfJumpPayload.CODEC,
                    (payload, ctx) -> RiftWolf.handleJumpRequest(ctx.player()));""",
    """            net.playToServer(RiftWolfJumpPayload.TYPE, RiftWolfJumpPayload.CODEC,
                    (payload, ctx) -> ctx.enqueueWork(() -> RiftWolf.handleJumpRequest(ctx.player())));""",
    "Rift Wolf jump packet scheduling"
)

# --- Rift Echo: +2 recorded echoes and +20 seconds for both normal and Core variants.
echo_path = JAVA / "AbyssalAbilityManager.java"
echo = echo_path.read_text(encoding="utf-8")
for old, new, label in (
    ("private static final int ECHO_BASE_DURATION = 200;", "private static final int ECHO_BASE_DURATION = 600;", "base duration"),
    ("private static final int ECHO_CORE_DURATION = 280;", "private static final int ECHO_CORE_DURATION = 680;", "Core duration"),
    ("this.maxStrikes = coreEmpowered ? 10 : 6;", "this.maxStrikes = coreEmpowered ? 12 : 8;", "echo count"),
    ('? "Эхо усилено Ядром: 14 секунд, до 10 повторов с уроном 60%."',
     '? "Эхо усилено Ядром: 34 секунды, до 12 повторов с уроном 60%."',
     "Core tooltip"),
    (': "Эхо разлома открыто: 10 секунд, до 6 повторов с уроном 40%."',
     ': "Эхо разлома открыто: 30 секунд, до 8 повторов с уроном 40%."',
     "base tooltip"),
):
    if echo.count(old) != 1:
        raise SystemExit(f"Rift Echo {label}: expected one anchor, found {echo.count(old)}")
    echo = echo.replace(old, new, 1)
echo_path.write_text(echo, encoding="utf-8")

# --- Collapse: a much wider inward implosion, a large outward detonation,
#     and real block-textured debris sampled down to the ground below the target.
abilities_path = JAVA / "Abilities.java"
abilities = abilities_path.read_text(encoding="utf-8")
start = abilities.index("    private static void tickCollapse(Player owner, CollapseActivation collapse, long now) {")
end = abilities.index("\n    static void useCollapse(Player p)", start)
collapse_code = r'''    private static void tickCollapse(Player owner, CollapseActivation collapse, long now) {
        int age = (int) Math.max(0L, now - collapse.started);
        Vec3 center = collapse.center;
        ServerLevel level = collapse.level;

        // A broad, three-ring vortex visibly drags the surrounding space inward.
        if (age < 36) {
            double progress = age / 36.0;
            double radius = 8.5 - 7.3 * progress;
            for (int ring = 0; ring < 3; ring++) {
                double ringRadius = radius * (1.0 + ring * 0.19);
                int points = 20;
                for (int i = 0; i < points; i++) {
                    double angle = i * Math.PI * 2.0 / points
                            + age * (ring == 1 ? -0.22 : 0.18) + ring * 0.7;
                    double x = center.x + Math.cos(angle) * ringRadius;
                    double y = center.y + 0.4 + Math.sin(angle * 2.0 + age * 0.12) * (0.65 + ring * 0.25);
                    double z = center.z + Math.sin(angle) * ringRadius;
                    level.sendParticles(ParticleTypes.REVERSE_PORTAL, x, y, z,
                            1, 0.025, 0.035, 0.025, 0.025);
                    if ((i + ring) % 2 == 0)
                        level.sendParticles(CrimsonDimension.scarletDust(1.45F + ring * 0.2F),
                                x, y, z, 1, 0.018, 0.025, 0.018, 0.018);
                    if (i % 5 == 0)
                        level.sendParticles(ParticleTypes.ELECTRIC_SPARK, x, y, z,
                                1, 0.035, 0.06, 0.035, 0.0);
                }
            }
            if (age % 4 == 0) sendCollapseBlockDebris(level, center, true, 28);
            if (age % 3 == 0) {
                level.sendParticles(ParticleTypes.SMOKE, center.x, center.y + 0.5, center.z,
                        18, 2.0, 1.0, 2.0, 0.025);
                level.sendParticles(CrimsonDimension.scarletDust(2.0F),
                        center.x, center.y + 0.8, center.z, 22, 2.4, 1.2, 2.4, 0.045);
            }
            if (age % 8 == 0)
                level.playSound(null, BlockPos.containing(center), SoundEvents.WARDEN_HEARTBEAT,
                        SoundSource.PLAYERS, 0.8F, 0.55F + progress * 0.45F);
        }

        if (age >= 36 && !collapse.detonated) {
            collapse.detonated = true;
            detonateCollapse(owner, level, center);
        }
        if (age >= 54) COLLAPSES.remove(owner.getUUID(), collapse);
    }

    private static void detonateCollapse(Player owner, ServerLevel level, Vec3 center) {
        BlockPos at = BlockPos.containing(center.x, center.y, center.z);
        level.playSound(null, at, SoundEvents.GENERIC_EXPLODE.value(),
                SoundSource.PLAYERS, 3.2F, 0.48F);
        level.sendParticles(ParticleTypes.FLASH, center.x, center.y + 0.5, center.z,
                1, 0.0, 0.0, 0.0, 0.0);
        level.sendParticles(ParticleTypes.EXPLOSION_EMITTER, center.x, center.y + 0.5, center.z,
                1, 0.0, 0.0, 0.0, 0.0);
        level.sendParticles(ParticleTypes.EXPLOSION, center.x, center.y + 0.5, center.z,
                100, 4.2, 2.2, 4.2, 0.48);
        level.sendParticles(ParticleTypes.SMOKE, center.x, center.y + 0.7, center.z,
                150, 4.6, 2.2, 4.6, 0.25);
        level.sendParticles(CrimsonDimension.scarletDust(3.4F), center.x, center.y + 0.45, center.z,
                220, 5.2, 2.4, 5.2, 0.11);
        level.sendParticles(ParticleTypes.CRIT, center.x, center.y + 0.5, center.z,
                100, 4.4, 2.0, 4.4, 0.65);
        level.sendParticles(ParticleTypes.POOF, center.x, center.y + 0.4, center.z,
                90, 4.0, 1.8, 4.0, 0.22);
        sendCollapseBlockDebris(level, center, false, 150);

        // Two expanding scarlet shock fronts give the blast a readable silhouette.
        for (int ring = 0; ring < 2; ring++) {
            double radius = ring == 0 ? 8.0 : 11.0;
            for (int i = 0; i < 96; i++) {
                double angle = i * Math.PI * 2.0 / 96.0 + ring * 0.035;
                double x = center.x + Math.cos(angle) * radius;
                double z = center.z + Math.sin(angle) * radius;
                level.sendParticles(CrimsonDimension.scarletDust(ring == 0 ? 2.5F : 1.65F),
                        x, center.y + 0.18 + ring * 0.12, z,
                        2, 0.12, 0.22, 0.12, 0.035);
                if ((i & 1) == 0)
                    level.sendParticles(ParticleTypes.SWEEP_ATTACK,
                            x, center.y + 0.12, z, 1, 0.04, 0.12, 0.04, 0.0);
            }
        }

        for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class,
                new net.minecraft.world.phys.AABB(center.x - 10.0, center.y - 5.0, center.z - 10.0,
                        center.x + 10.0, center.y + 8.0, center.z + 10.0),
                entity -> entity.isAlive() && entity != owner)) {
            Vec3 offset = target.position().add(0.0, target.getBbHeight() * 0.35, 0.0).subtract(center);
            double distance = offset.length();
            if (distance > 9.0) continue;
            Vec3 outward = distance < 0.001 ? owner.getLookAngle().scale(-1.0) : offset.scale(1.0 / distance);
            double strength = 1.0 - distance / 9.0;
            target.invulnerableTime = 0;
            target.hurt(level.damageSources().magic(), 16.0F);
            target.setDeltaMovement(target.getDeltaMovement().add(outward.x * (2.1 + strength),
                    0.9 + strength * 1.0, outward.z * (2.1 + strength)));
            target.hurtMarked = true;
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 50, 2, true, false));
        }
    }

    /** Emits actual block-textured debris without removing or damaging world blocks. */
    private static void sendCollapseBlockDebris(ServerLevel level, Vec3 center,
                                                 boolean inward, int maximum) {
        BlockPos origin = BlockPos.containing(center.x, center.y, center.z);
        List<BlockPos> candidates = new ArrayList<>();
        // Search a wide horizontal footprint and well below an airborne target;
        // the old +/-2 vertical scan often found no blocks at all.
        for (int x = -8; x <= 8; x++) for (int y = -10; y <= 3; y++) for (int z = -8; z <= 8; z++) {
            if (x * x + z * z > 64 || y < -10) continue;
            BlockPos pos = origin.offset(x, y, z);
            var state = level.getBlockState(pos);
            if (state.isAir() || !state.getFluidState().isEmpty() || state.hasBlockEntity()
                    || isProtectedBlock(state)) continue;
            float hardness = state.getDestroySpeed(level, pos);
            if (hardness < 0.0F || hardness >= 50.0F) continue;
            candidates.add(pos.immutable());
        }
        Collections.shuffle(candidates, ThreadLocalRandom.current());
        int amount = Math.min(maximum, candidates.size());
        for (int i = 0; i < amount; i++) {
            BlockPos pos = candidates.get(i);
            var state = level.getBlockState(pos);
            if (state.isAir()) continue;
            Vec3 radial = new Vec3(pos.getX() + 0.5 - center.x,
                    pos.getY() + 0.5 - center.y, pos.getZ() + 0.5 - center.z);
            if (radial.lengthSqr() < 1.0E-5) radial = new Vec3(0.0, 1.0, 0.0);
            radial = radial.normalize();
            Vec3 velocity;
            if (inward) {
                velocity = radial.scale(-0.75).add(0.0, 0.28, 0.0);
            } else {
                double force = 1.75 + ThreadLocalRandom.current().nextDouble() * 1.45;
                velocity = radial.scale(force).add(0.0,
                        1.15 + ThreadLocalRandom.current().nextDouble() * 1.35, 0.0);
            }
            // Count zero means one particle with the supplied velocity vector.
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state),
                    pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5,
                    0, velocity.x, velocity.y, velocity.z, 0.0);
        }
    }
'''
abilities = abilities[:start] + collapse_code + abilities[end:]
abilities_path.write_text(abilities, encoding="utf-8")

# --- Replace the four crude vertical stripe tiles with detailed, distinct
#     material atlases. Existing cuboid UVs address each 32px-wide material tile.
def material_tile(draw, x0, base, accent, bright, kind, seed):
    x1 = x0 + 31
    draw.rectangle((x0, 0, x1, 127), fill=base)
    # Dark edge bevels and a central material sheen.
    draw.line((x0 + 2, 0, x0 + 2, 127), fill=bright, width=2)
    draw.line((x1 - 2, 0, x1 - 2, 127), fill=(8, 6, 14, 255), width=2)
    draw.line((x0 + 8, 0, x0 + 8, 127), fill=accent, width=2)
    draw.line((x0 + 22, 0, x0 + 22, 127), fill=(15, 10, 20, 255), width=2)
    for y in range(4 + seed, 128, 16):
        if kind == "obsidian":
            draw.line((x0 + 4, y, x0 + 27, y + 5), fill=accent, width=2)
            draw.line((x0 + 7, y + 7, x0 + 23, y + 2), fill=bright, width=1)
        elif kind == "steel":
            draw.line((x0 + 4, y, x0 + 27, y), fill=bright, width=2)
            draw.line((x0 + 5, y + 3, x0 + 25, y + 3), fill=accent, width=1)
            draw.line((x0 + 11, y + 6, x0 + 20, y + 9), fill=(224, 229, 241, 255), width=1)
        elif kind == "crimson":
            draw.polygon([(x0 + 15, y - 5), (x0 + 21, y), (x0 + 15, y + 7),
                          (x0 + 10, y + 1)], fill=accent, outline=bright)
            draw.line((x0 + 15, y - 3, x0 + 15, y + 5), fill=bright, width=1)
        else:
            draw.line((x0 + 4, y, x1 - 4, y), fill=bright, width=3)
            draw.line((x0 + 5, y + 3, x1 - 5, y + 3), fill=(42, 24, 18, 255), width=1)
    if kind == "obsidian":
        for y in range(10, 128, 31):
            draw.line((x0 + 11, y, x0 + 20, y + 7, x0 + 12, y + 15),
                      fill=bright, width=1)
    elif kind == "steel":
        draw.line((x0 + 15, 0, x0 + 15, 127), fill=bright, width=1)
        for y in (22, 58, 94):
            draw.line((x0 + 5, y, x0 + 12, y - 3, x0 + 20, y + 4, x0 + 27, y),
                      fill=(240, 244, 255, 255), width=1)
    elif kind == "crimson":
        draw.line((x0 + 15, 0, x0 + 12, 21, x0 + 18, 43, x0 + 11, 68,
                   x0 + 18, 91, x0 + 14, 127), fill=bright, width=3)
    else:
        draw.line((x0 + 5, 0, x0 + 5, 127), fill=bright, width=2)
        draw.line((x0 + 26, 0, x0 + 26, 127), fill=accent, width=2)

palettes = {
    "rift_staff": [
        ((13, 9, 20, 255), (73, 35, 68, 255), (143, 67, 111, 255), "obsidian"),
        ((49, 56, 73, 255), (111, 128, 154, 255), (224, 232, 247, 255), "steel"),
        ((48, 4, 23, 255), (202, 15, 67, 255), (255, 116, 160, 255), "crimson"),
        ((64, 37, 19, 255), (179, 119, 49, 255), (255, 220, 137, 255), "gold"),
    ],
    "rift_kunai": [
        ((12, 8, 19, 255), (76, 35, 62, 255), (155, 73, 108, 255), "obsidian"),
        ((44, 53, 70, 255), (121, 142, 169, 255), (239, 244, 255, 255), "steel"),
        ((57, 4, 26, 255), (218, 18, 75, 255), (255, 130, 170, 255), "crimson"),
        ((57, 34, 20, 255), (186, 128, 57, 255), (255, 225, 148, 255), "gold"),
    ],
    "rift_scythe": [
        ((10, 7, 17, 255), (66, 31, 58, 255), (137, 62, 105, 255), "obsidian"),
        ((39, 48, 66, 255), (116, 135, 164, 255), (235, 243, 255, 255), "steel"),
        ((63, 3, 25, 255), (219, 17, 75, 255), (255, 122, 166, 255), "crimson"),
        ((68, 39, 17, 255), (192, 129, 55, 255), (255, 225, 145, 255), "gold"),
    ],
}
for name, palette in palettes.items():
    image = Image.new("RGBA", (128, 128), (8, 6, 13, 255))
    draw = ImageDraw.Draw(image)
    for index, (base, accent, bright, kind) in enumerate(palette):
        material_tile(draw, index * 32, base, accent, bright, kind, index * 3)
    # Weapon-specific silhouette marks within the matching atlas tile.
    if name == "rift_staff":
        for y in (18, 48, 78, 108):
            draw.polygon([(80, y - 7), (87, y), (80, y + 7), (73, y)],
                         fill=(206, 12, 65, 255), outline=(255, 184, 203, 255))
        draw.line((112, 0, 112, 127), fill=(255, 229, 163, 255), width=2)
    elif name == "rift_kunai":
        draw.line((48, 4, 55, 27, 47, 51, 56, 77, 48, 104, 55, 125),
                  fill=(250, 252, 255, 255), width=3)
        draw.line((80, 0, 77, 127), fill=(255, 60, 110, 255), width=3)
        draw.polygon([(112, 8), (119, 17), (112, 26), (105, 17)],
                     fill=(255, 221, 143, 255))
    else:
        draw.arc((82, 8, 125, 62), 10, 335, fill=(255, 80, 130, 255), width=5)
        draw.line((82, 20, 101, 28, 121, 20), fill=(241, 246, 255, 255), width=3)
        for y in (22, 62, 102):
            draw.polygon([(80, y - 6), (86, y), (80, y + 6), (74, y)],
                         fill=(240, 26, 80, 255), outline=(255, 185, 204, 255))
    image.save(TEXTURES / f"{name}.png")
    with Image.open(TEXTURES / f"{name}.png") as check:
        if check.size != (128, 128) or check.mode != "RGBA":
            raise SystemExit(f"{name}: texture atlas validation failed")

# Validate all three item definitions still point to their native cuboid models.
for name in ("rift_staff", "rift_kunai", "rift_scythe"):
    model_path = MODELS / f"{name}.json"
    item_path = ASSETS / "items" / f"{name}.json"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    item = json.loads(item_path.read_text(encoding="utf-8"))
    if model.get("parent") != "minecraft:item/handheld" or len(model.get("elements", [])) < 8:
        raise SystemExit(f"{name}: native 3D model missing or incomplete")
    if item.get("model", {}).get("model") != f"riftlord:item/{name}":
        raise SystemExit(f"{name}: item definition points to the wrong model")
    for element in model["elements"]:
        for face in element.get("faces", {}).values():
            uv = face.get("uv", [])
            if face.get("texture") != "#layer0" or len(uv) != 4 or min(uv) < 0 or max(uv) > 16:
                raise SystemExit(f"{name}: invalid UV/texture binding")
print("Rift Wolf jump/scale, Echo duration/strikes, Collapse debris, and weapon atlas audit passed.")
