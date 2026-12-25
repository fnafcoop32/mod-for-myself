from pathlib import Path
import json
import math
import random
import re
from PIL import Image, ImageDraw

JAVA = Path("src/main/java/com/example/riftlord")
RES = Path("src/main/resources")
ASSETS = RES / "assets/riftlord"
MODELS = ASSETS / "models/item"
ITEMS = ASSETS / "items"
TEXTURES = ASSETS / "textures/item"


def replace_once(path: Path, old: str, new: str, label: str) -> None:
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{path.name}: expected one {label} anchor, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


# ---------------------------------------------------------------------------
# 1) Collapse: fix the remaining float literal after the visual generator.
#    The detonation and BlockParticleOption debris are installed by the
#    immediately preceding final visual pass and are audited below.
abilities_path = JAVA / "Abilities.java"
abilities = abilities_path.read_text(encoding="utf-8")
# progress is double by design; explicitly narrow the heartbeat pitch expression.
abilities, expression_fixes = re.subn(
    r"SoundSource\.PLAYERS,\s*0\.8F,\s*0\.55F\s*\+\s*progress\s*\*\s*0\.45F\)",
    "SoundSource.PLAYERS, 0.8F, (float)(0.55F + progress * 0.45F))",
    abilities,
)
if expression_fixes > 1:
    raise SystemExit(f"Collapse heartbeat pitch expression is ambiguous: {expression_fixes}")
if "new BlockParticleOption(ParticleTypes.BLOCK, state)" not in abilities:
    raise SystemExit("Collapse block-fragment particle implementation is missing.")
if "double radius = 8.5 - 7.3 * progress;" not in abilities:
    raise SystemExit("Expanded cinematic Collapse vortex was not generated.")
if "sendCollapseBlockDebris(level, center, false, 150);" not in abilities:
    raise SystemExit("Expanded Collapse detonation debris was not generated.")

# Make the implosion and detonation visibly larger than the previous pass.
collapse_changes = (
    ("double radius = 8.5 - 7.3 * progress;", "double radius = 13.5 - 12.0 * progress;"),
    ("sendCollapseBlockDebris(level, center, true, 28);", "sendCollapseBlockDebris(level, center, true, 48);"),
    ("sendCollapseBlockDebris(level, center, false, 150);", "sendCollapseBlockDebris(level, center, false, 240);"),
    ("double radius = ring == 0 ? 8.0 : 11.0;", "double radius = ring == 0 ? 13.0 : 18.0;"),
    ("new net.minecraft.world.phys.AABB(center.x - 10.0, center.y - 5.0, center.z - 10.0,\n                        center.x + 10.0, center.y + 8.0, center.z + 10.0)", "new net.minecraft.world.phys.AABB(center.x - 17.0, center.y - 8.0, center.z - 17.0,\n                        center.x + 17.0, center.y + 12.0, center.z + 17.0)"),
    ("if (distance > 9.0) continue;", "if (distance > 15.0) continue;"),
    ("double strength = 1.0 - distance / 9.0;", "double strength = 1.0 - distance / 15.0;"),
    ("outward.x * (2.1 + strength),\n                    0.9 + strength * 1.0, outward.z * (2.1 + strength)", "outward.x * (3.3 + strength * 1.5),\n                    1.3 + strength * 1.3, outward.z * (3.3 + strength * 1.5)"),
    ("double force = 1.75 + ThreadLocalRandom.current().nextDouble() * 1.45;", "double force = 2.4 + ThreadLocalRandom.current().nextDouble() * 1.8;"),
    ("1.15 + ThreadLocalRandom.current().nextDouble() * 1.35", "1.5 + ThreadLocalRandom.current().nextDouble() * 1.55"),
)
for old, new in collapse_changes:
    count = abilities.count(old)
    if count != 1:
        raise SystemExit(f"Collapse cinematic scale anchor expected once, found {count}: {old[:80]}")
    abilities = abilities.replace(old, new, 1)
abilities_path.write_text(abilities, encoding="utf-8")


# ---------------------------------------------------------------------------
# 2) Rift Wolf: keep the visual 2x scale, but make jumping independent of the
#    ridden-travel calculation. Queue the impulse and apply it after super.tick
#    so vanilla travel cannot erase it; use a collision probe for ground state.
wolf_path = JAVA / "RiftWolf.java"
wolf = wolf_path.read_text(encoding="utf-8")
if ".add(Attributes.SCALE, 2.0);" not in wolf:
    raise SystemExit("Rift Wolf is not configured for uniform 2x scale.")
if "private double queuedJumpVelocity;" not in wolf or "private double queuedForwardBoost;" not in wolf:
    raise SystemExit("Rift Wolf queued jump state is missing.")
if "private int jumpResetDelay;" not in wolf:
    replace_once(
        wolf_path,
        "    private double queuedForwardBoost;\n",
        "    private double queuedForwardBoost;\n    private int jumpResetDelay;\n",
        "jump reset grace field",
    )
    wolf = wolf_path.read_text(encoding="utf-8")

replace_once(
    wolf_path,
    """    private boolean groundedForRiderJump() {
        if (onGround() && getDeltaMovement().y <= 0.08) return true;
        double feetY = getBoundingBox().minY;
        BlockPos belowFeet = BlockPos.containing(getX(), feetY - 0.11, getZ());
        return getDeltaMovement().y <= 0.08
                && feetY - (belowFeet.getY() + 1.0) <= 0.12
                && level().getBlockState(belowFeet).blocksMotion();
    }""",
    """    private boolean groundedForRiderJump() {
        if (getDeltaMovement().y > 0.08) return false;
        if (onGround()) return true;
        // A short collision probe is reliable for a scaled mount and on slabs,
        // stairs, and uneven terrain where a single block-position test fails.
        return !level().noCollision(this, getBoundingBox().move(0.0, -0.16, 0.0));
    }""",
    "robust grounded detection",
)
wolf = wolf_path.read_text(encoding="utf-8")
replace_once(
    wolf_path,
    "            queuedJumpVelocity = 0.72;\n",
    "            queuedJumpVelocity = 0.84;\n",
    "strong first jump impulse",
)
wolf = wolf_path.read_text(encoding="utf-8")
replace_once(
    wolf_path,
    "            queuedJumpVelocity = 0.96;\n",
    "            queuedJumpVelocity = 1.05;\n",
    "stronger rune double-jump impulse",
)
wolf = wolf_path.read_text(encoding="utf-8")

old_reset = "        if (onGround() && getDeltaMovement().y <= 0.08 && queuedJumpVelocity <= 0.0) jumpsUsed = 0;"
new_reset = """        if (jumpResetDelay > 0) jumpResetDelay--;
        if (queuedJumpVelocity > 0.0) {
            Vec3 velocity = getDeltaMovement();
            Vec3 direction = horizontalForward();
            // Clear grounded collision state before the next vanilla movement step.
            setOnGround(false);
            setDeltaMovement(velocity.x + direction.x * queuedForwardBoost,
                    queuedJumpVelocity,
                    velocity.z + direction.z * queuedForwardBoost);
            hasImpulse = true;
            hurtMarked = true;
            queuedJumpVelocity = 0.0;
            queuedForwardBoost = 0.0;
            jumpResetDelay = 6;
        }
        if (onGround() && getDeltaMovement().y <= 0.08
                && queuedJumpVelocity <= 0.0 && jumpResetDelay == 0) jumpsUsed = 0;"""
replace_once(wolf_path, old_reset, new_reset, "server-side post-tick jump impulse")
wolf = wolf_path.read_text(encoding="utf-8")
travel_block = """        // Apply the jump after vanilla ridden travel has processed movement input.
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
if wolf.count(travel_block) != 1:
    raise SystemExit("Rift Wolf: expected one old travel-time jump block, refusing to leave duplicate impulses.")
wolf_path.write_text(wolf.replace(travel_block, "", 1), encoding="utf-8")


# ---------------------------------------------------------------------------
# 3) Rift Echo: create three separate delayed copies (the original plus two),
#    all of which replay every recorded hit. Keep the requested +20s duration;
#    do not mistake the number of copies for the per-activation hit limit.
echo_path = JAVA / "AbyssalAbilityManager.java"
echo = echo_path.read_text(encoding="utf-8")
replace_once(
    echo_path,
    "    private record EchoStrike(int targetId, UUID targetUuid, float damage, long dueTick) {}",
    "    private record EchoStrike(int targetId, UUID targetUuid, float damage, long dueTick, int echoIndex) {}",
    "echo strike copy index",
)
echo = echo_path.read_text(encoding="utf-8")
replace_once(
    echo_path,
    "        final RiftEchoEntity echo;\n",
    "        final List<RiftEchoEntity> echoes;\n",
    "multiple echo entities",
)
echo = echo_path.read_text(encoding="utf-8")
replace_once(
    echo_path,
    "        EchoState(ServerPlayer owner, ServerLevel level, RiftEchoEntity echo,\n"
    "                  long endTick, boolean coreEmpowered) {\n"
    "            this.owner = owner;\n"
    "            this.level = level;\n"
    "            this.echo = echo;\n",
    "        EchoState(ServerPlayer owner, ServerLevel level, List<RiftEchoEntity> echoes,\n"
    "                  long endTick, boolean coreEmpowered) {\n"
    "            this.owner = owner;\n"
    "            this.level = level;\n"
    "            this.echoes = List.copyOf(echoes);\n",
    "echo state list constructor",
)
echo = echo_path.read_text(encoding="utf-8")
replace_once(
    echo_path,
    "            this.maxStrikes = coreEmpowered ? 12 : 8;",
    "            this.maxStrikes = coreEmpowered ? 10 : 6;",
    "restore hit cap while increasing actual copy count",
)
echo = echo_path.read_text(encoding="utf-8")

begin_pattern = re.compile(
    r"    private static void beginEcho\(ServerPlayer owner\) \{.*?\n    \}\n\n    private static void recordEchoStrike",
    re.S,
)
begin_replacement = r'''    private static Vec3 echoPosition(Vec3 origin, float yaw, int index) {
        Vec3 forward = Vec3.directionFromRotation(0.0F, yaw).normalize();
        Vec3 right = new Vec3(-forward.z, 0.0, forward.x);
        double back = index == 0 ? 0.95 : 1.55;
        double side = index == 0 ? 0.0 : (index == 1 ? -1.30 : 1.30);
        return origin.subtract(forward.scale(back)).add(right.scale(side));
    }

    private static void beginEcho(ServerPlayer owner) {
        if (!owner.isAlive() || owner.isSpectator() || !fullSet(owner)) {
            owner.displayClientMessage(Component.literal("Для Эха разлома нужен полный комплект Брони Бездны."), true);
            return;
        }
        EchoState activeEcho = ECHOES.get(owner.getUUID());
        if (activeEcho != null) {
            finishEcho(activeEcho, "Эхо разлома рассеялось по твоему приказу.");
            return;
        }

        ServerLevel level = owner.serverLevel();
        long now = level.getGameTime();
        long ready = ECHO_READY_AT.getOrDefault(owner.getUUID(), 0L);
        if (now < ready) {
            owner.displayClientMessage(Component.literal("Эхо разлома восстанавливается: "
                    + Math.max(1, (ready - now + 19) / 20) + " сек."), true);
            return;
        }

        boolean coreEmpowered = RiftGear.equippedArtifact(owner, RiftLord.RIFT_CORE.get());
        List<RiftEchoEntity> echoes = new ArrayList<>(3);
        for (int i = 0; i < 3; i++) {
            RiftEchoEntity echo = RiftLord.RIFT_ECHO.get().create(level);
            if (echo == null) {
                for (RiftEchoEntity spawned : echoes) spawned.discard();
                owner.displayClientMessage(Component.literal("Не удалось открыть все три Эха разлома."), true);
                return;
            }

            Vec3 spawn = echoPosition(owner.position(), owner.getYRot(), i);
            echo.moveTo(spawn.x, spawn.y, spawn.z, owner.getYRot(), owner.getXRot());
            echo.setYHeadRot(owner.getYRot());
            echo.setYBodyRot(owner.getYRot());
            echo.setNoAi(true);
            echo.setNoGravity(true);
            echo.setSilent(true);
            echo.setInvulnerable(true);
            echo.noPhysics = true;
            if (!level.addFreshEntity(echo)) {
                echo.discard();
                for (RiftEchoEntity spawned : echoes) spawned.discard();
                owner.displayClientMessage(Component.literal("Не удалось закрепить три копии в пространстве."), true);
                return;
            }
            echoes.add(echo);
        }

        int duration = coreEmpowered ? ECHO_CORE_DURATION : ECHO_BASE_DURATION;
        ECHO_READY_AT.put(owner.getUUID(), now + (coreEmpowered ? ECHO_CORE_COOLDOWN : ECHO_BASE_COOLDOWN));
        EchoState state = new EchoState(owner, level, echoes, now + duration, coreEmpowered);
        for (int i = 0; i <= ECHO_DELAY_TICKS; i++)
            state.trail.addLast(new EchoPose(owner.position(), owner.getYRot(), owner.getXRot()));
        ECHOES.put(owner.getUUID(), state);
        SpatialInstability.add(owner);
        for (RiftEchoEntity echo : echoes) {
            level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                    echo.getX(), echo.getY() + 0.9, echo.getZ(), 18, 0.28, 0.55, 0.28, 0.045);
        }
        level.playSound(null, owner.blockPosition(), SoundEvents.END_PORTAL_SPAWN,
                SoundSource.PLAYERS, 0.70F, coreEmpowered ? 0.72F : 0.90F);
        owner.displayClientMessage(Component.literal(coreEmpowered
                ? "Эхо усилено Ядром: 34 секунды, 3 копии, до 10 повторов с уроном 60%."
                : "Эхо разлома открыто: 30 секунд, 3 копии, до 6 повторов с уроном 40%."), true);
    }

    private static void recordEchoStrike'''
echo, count = begin_pattern.subn(begin_replacement, echo, count=1)
if count != 1:
    raise SystemExit("Rift Echo beginEcho method did not match exactly.")
echo_path.write_text(echo, encoding="utf-8")

echo = echo_path.read_text(encoding="utf-8")
old_strike = """        state.strikes.add(new EchoStrike(victim.getId(), victim.getUUID(),
                Math.min(event.getAmount(), 32.0F), state.level.getGameTime() + ECHO_DELAY_TICKS));
        state.recorded++;
        state.level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                state.echo.getX(), state.echo.getY() + 1.0, state.echo.getZ(),
                2, 0.12, 0.35, 0.12, 0.025);"""
new_strike = """        float recordedDamage = Math.min(event.getAmount(), 32.0F);
        long due = state.level.getGameTime() + ECHO_DELAY_TICKS;
        for (int i = 0; i < state.echoes.size(); i++) {
            state.strikes.add(new EchoStrike(victim.getId(), victim.getUUID(),
                    recordedDamage, due + i * 2L, i));
            RiftEchoEntity echo = state.echoes.get(i);
            state.level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                    echo.getX(), echo.getY() + 1.0, echo.getZ(),
                    3, 0.12, 0.35, 0.12, 0.025);
        }
        state.recorded++;"""
replace_once(echo_path, old_strike, new_strike, "three-copy hit recording")

echo = echo_path.read_text(encoding="utf-8")
old_valid = """                || !fullSet(owner) || state.echo.isRemoved()) {"""
new_valid = """                || !fullSet(owner) || state.echoes.isEmpty()
                || state.echoes.stream().anyMatch(Entity::isRemoved)) {"""
replace_once(echo_path, old_valid, new_valid, "all-three-echo lifetime validation")

echo = echo_path.read_text(encoding="utf-8")
old_pose = """        Vec3 forward = Vec3.directionFromRotation(0.0F, owner.getYRot()).normalize();
        Vec3 right = new Vec3(-forward.z, 0.0, forward.x);
        Vec3 trailPosition = owner.position().subtract(forward.scale(0.85)).add(right.scale(0.28));
        state.trail.addLast(new EchoPose(trailPosition, owner.getYRot(), owner.getXRot()));
        while (state.trail.size() > ECHO_DELAY_TICKS + 1) state.trail.removeFirst();
        EchoPose delayed = state.trail.peekFirst();
        if (delayed != null) {
            state.echo.moveTo(delayed.position().x, delayed.position().y, delayed.position().z,
                    delayed.yaw(), delayed.pitch());
            state.echo.setYHeadRot(delayed.yaw());
            state.echo.setYBodyRot(delayed.yaw());
            state.echo.setDeltaMovement(Vec3.ZERO);
            state.echo.setNoGravity(true);
            state.echo.noPhysics = true;
        }"""
new_pose = """        state.trail.addLast(new EchoPose(owner.position(), owner.getYRot(), owner.getXRot()));
        while (state.trail.size() > ECHO_DELAY_TICKS + 1) state.trail.removeFirst();
        EchoPose delayed = state.trail.peekFirst();
        if (delayed != null) {
            for (int i = 0; i < state.echoes.size(); i++) {
                RiftEchoEntity echo = state.echoes.get(i);
                Vec3 delayedPosition = echoPosition(delayed.position(), delayed.yaw(), i);
                echo.moveTo(delayedPosition.x, delayedPosition.y, delayedPosition.z,
                        delayed.yaw(), delayed.pitch());
                echo.setYHeadRot(delayed.yaw());
                echo.setYBodyRot(delayed.yaw());
                echo.setDeltaMovement(Vec3.ZERO);
                echo.setNoGravity(true);
                echo.noPhysics = true;
            }
        }"""
replace_once(echo_path, old_pose, new_pose, "three delayed echo formations")

echo = echo_path.read_text(encoding="utf-8")
old_damage = """                float replayDamage = Math.min(strike.damage() * state.damageScale, state.damageCap);
                ECHO_REPLAYING.add(owner.getUUID());"""
new_damage = """                float replayDamage = Math.min(strike.damage() * state.damageScale, state.damageCap);
                RiftEchoEntity attackingEcho = state.echoes.get(strike.echoIndex());
                ECHO_REPLAYING.add(owner.getUUID());"""
replace_once(echo_path, old_damage, new_damage, "identify the attacking echo copy")
echo = echo_path.read_text(encoding="utf-8")
old_hit_particles = """                    state.level.sendParticles(ParticleTypes.CRIT,
                            victim.getX(), victim.getY(0.55), victim.getZ(),
                            8, 0.18, 0.26, 0.18, 0.11);"""
new_hit_particles = """                    state.level.sendParticles(ParticleTypes.CRIT,
                            victim.getX(), victim.getY(0.55), victim.getZ(),
                            8, 0.18, 0.26, 0.18, 0.11);
                    state.level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                            attackingEcho.getX(), attackingEcho.getY() + 0.9, attackingEcho.getZ(),
                            10, 0.18, 0.32, 0.18, 0.035);"""
replace_once(echo_path, old_hit_particles, new_hit_particles, "attacking echo strike particles")
echo = echo_path.read_text(encoding="utf-8")
old_idle = """        if ((now % 3L) == 0L) {
            state.level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                    state.echo.getX(), state.echo.getY() + 0.85, state.echo.getZ(),
                    3, 0.20, 0.55, 0.20, 0.018);
        }"""
new_idle = """        if ((now % 3L) == 0L) {
            for (RiftEchoEntity echo : state.echoes) {
                state.level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                        echo.getX(), echo.getY() + 0.85, echo.getZ(),
                        3, 0.20, 0.55, 0.20, 0.018);
            }
        }"""
replace_once(echo_path, old_idle, new_idle, "particles for all echo copies")
echo = echo_path.read_text(encoding="utf-8")
old_finish = """        if (!state.echo.isRemoved()) state.echo.discard();"""
new_finish = """        for (RiftEchoEntity echo : state.echoes)
            if (!echo.isRemoved()) echo.discard();"""
replace_once(echo_path, old_finish, new_finish, "discard every echo copy")
echo = echo_path.read_text(encoding="utf-8")
if re.search(r"state\.echo(?!es)", echo):
    raise SystemExit("A singular state.echo reference remains after the three-copy migration.")
echo = echo.replace(
    "this.maxStrikes = coreEmpowered ? 12 : 8;",
    "this.maxStrikes = coreEmpowered ? 10 : 6;",
)
if "ECHO_BASE_DURATION = 600;" not in echo or "ECHO_CORE_DURATION = 680;" not in echo:
    raise SystemExit("Rift Echo +20-second duration values are missing.")
echo_path.write_text(echo, encoding="utf-8")


# ---------------------------------------------------------------------------
# 4) Citadel: enforce broad separation between starts, and make all generation
#    feature dispatches honor the actual current-chunk slice before entering
#    their builders. The earlier chunk-slice patch provides the slice itself.
structure_set = RES / "data/riftlord/worldgen/structure_set/rift_citadel.json"
settings = json.loads(structure_set.read_text(encoding="utf-8"))
placement = settings.get("placement", {})
if placement.get("type") != "minecraft:random_spread":
    raise SystemExit("Citadel structure placement is no longer random_spread.")
placement["spacing"] = 72
placement["separation"] = 64
structure_set.write_text(json.dumps(settings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

piece_path = JAVA / "worldgen/RiftCitadelPiece.java"
piece = piece_path.read_text(encoding="utf-8")
post_start = piece.find("public void postProcess(WorldGenLevel level")
if post_start < 0 or "BoundingBox slice = new BoundingBox(minX, minY, minZ, maxX, maxY, maxZ);" not in piece:
    raise SystemExit("Citadel current-chunk bounding slice was not installed.")
post_end = piece.find("\n    private Ctx context(", post_start)
if post_end < 0:
    raise SystemExit("Citadel postProcess method boundary not found.")
post = piece[post_start:post_end]
gates = [
    ("if (slice.maxY() >= baseY - 11 && slice.minY() <= baseY - 2)",
     "if (cTouches(slice, cx, baseY, cz, -15, 15, -16, 9)\n                && slice.maxY() >= baseY - 11 && slice.minY() <= baseY - 2)"),
    ("if (slice.maxY() >= baseY - 10 && slice.minY() <= baseY + 1)",
     "if (cTouches(slice, cx, baseY, cz, -4, 4, -8, 6)\n                && slice.maxY() >= baseY - 10 && slice.minY() <= baseY + 1)"),
    ("if (slice.maxY() >= baseY - 1 && slice.minY() <= baseY + 4)",
     "if (cTouches(slice, cx, baseY, cz, -9, 9, -57, -22)\n                && slice.maxY() >= baseY - 1 && slice.minY() <= baseY + 4)"),
    ("if (slice.maxY() >= baseY && slice.minY() <= baseY + 13)",
     "if (cTouches(slice, cx, baseY, cz, -14, 14, -23, -17)\n                && slice.maxY() >= baseY && slice.minY() <= baseY + 13)"),
    ("if (slice.maxY() >= baseY && slice.minY() <= baseY + 52)",
     "if (cTouches(slice, cx, baseY, cz, -23, 23, -23, -9)\n                && slice.maxY() >= baseY && slice.minY() <= baseY + 52)"),
    ("if (slice.maxY() >= baseY && slice.minY() <= baseY + 11)",
     "if (cTouches(slice, cx, baseY, cz, -16, 16, -19, 13)\n                && slice.maxY() >= baseY && slice.minY() <= baseY + 11)"),
    ("if (slice.maxY() >= baseY + 1 && slice.minY() <= baseY + 18)",
     "if (cTouches(slice, cx, baseY, cz, -5, 5, -11, 3)\n                && slice.maxY() >= baseY + 1 && slice.minY() <= baseY + 18)"),
    ("if (slice.maxY() >= baseY && slice.minY() <= baseY + 60)",
     "if (cTouches(slice, cx, baseY, cz - 6, -17, 17, 6, 35)\n                && slice.maxY() >= baseY && slice.minY() <= baseY + 60)"),
]
for old, new in gates:
    if post.count(old) != 1:
        raise SystemExit(f"Citadel feature gate anchor mismatch: {old}")
    post = post.replace(old, new, 1)
# Shift only the main throne hall 6 blocks toward the island centre.
# The bridge, entrance platform, gatehouse, towers and courtyard keep their original origins.
hall_anchor = "keep(context(level, slice, cx, baseY, cz, 0xD1L));"
if post.count(hall_anchor) != 1:
    raise SystemExit("Citadel main-hall context anchor missing or ambiguous.")
post = post.replace(hall_anchor,
    "// The keep floor now sits fully on the island; the floating bridge remains unchanged.\n"
    "            keep(context(level, slice, cx, baseY, cz - 6, 0xD1L));", 1)
if "context(level, box," in post or "cTouches(box," in post:
    raise SystemExit("Citadel still has an unclipped feature context.")
piece = piece[:post_start] + post + piece[post_end:]
piece_path.write_text(piece, encoding="utf-8")


# ---------------------------------------------------------------------------
# 5) Rebuild the three 3D weapon material atlases as actual pixel-art surfaces.
#    Each 32x128 vertical panel is used by the native cuboid UVs; the old
#    straight-line tiles were technically valid but looked like crude stripes.
def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def make_tile(kind, palette, seed):
    dark, mid, light, glow = palette
    rng = random.Random(seed)
    im = Image.new("RGBA", (32, 128), (0, 0, 0, 255))
    px = im.load()

    # Hand-worked base: chipped gradients and mineral mottling instead of
    # repeated vertical rails. Each panel keeps its own material identity.
    for y in range(128):
        for x in range(32):
            center = 1.0 - abs(x - 15.5) / 17.0
            wave = 0.08 * math.sin(y * 0.075 + x * 0.23) + 0.045 * math.sin(y * 0.19 - x * 0.11)
            if kind == "steel":
                t = 0.18 + 0.58 * max(0.0, center) + wave
            elif kind == "gold":
                t = 0.20 + 0.52 * max(0.0, center) + wave
            elif kind == "leather":
                t = 0.16 + 0.38 * max(0.0, center) + wave
            elif kind == "crimson":
                t = 0.12 + 0.43 * max(0.0, center) + wave
            else:
                t = 0.10 + 0.42 * max(0.0, center) + wave
            color = mix(dark, mid, max(0.0, min(1.0, t)))
            grain = rng.randint(-9, 9)
            if rng.random() < 0.035:
                grain += rng.choice((-22, -15, 17, 24))
            px[x, y] = tuple(max(0, min(255, c + grain)) for c in color) + (255,)

    d = ImageDraw.Draw(im)

    if kind == "obsidian":
        # Several broken, branching fault lines; no perfect center stripe.
        for crack in range(4):
            x = rng.randrange(6, 27)
            y = rng.randrange(-8, 118)
            steps = rng.randrange(18, 34)
            points = []
            for _ in range(steps):
                points.append((x, y))
                x = max(3, min(28, x + rng.choice((-2, -1, 0, 1, 2))))
                y += rng.randrange(3, 7)
            if len(points) > 2:
                d.line(points, fill=(45, 3, 20, 255), width=rng.choice((3, 4, 5)))
                d.line(points, fill=(150, 7, 42, 255), width=2)
                for branch_at in rng.sample(range(3, len(points) - 3), 2):
                    bx, by = points[branch_at]
                    side = rng.choice((-1, 1))
                    branch = [(bx, by), (bx + side * 3, by + 3),
                              (bx + side * 5, by + 7), (bx + side * 8, by + 10)]
                    d.line(branch, fill=(112, 6, 37, 255), width=2)
                    d.line(branch[-2:], fill=glow, width=1)
                for px0, py0 in points[::rng.randrange(4, 7)]:
                    d.point((px0, py0), fill=(255, 170, 192, 255))
        for _ in range(34):
            x, y = rng.randrange(3, 29), rng.randrange(2, 126)
            color = rng.choice(((65, 16, 33, 255), (112, 22, 50, 255),
                                (192, 14, 55, 255), (18, 8, 19, 255)))
            d.rectangle((x, y, min(31, x + rng.randrange(1, 3)),
                         min(127, y + rng.randrange(1, 3))), fill=color)

    elif kind == "steel":
        # Irregular blade facets, nicks, and diagonal polish marks.
        for _ in range(34):
            x, y = rng.randrange(2, 30), rng.randrange(2, 125)
            length = rng.randrange(2, 8)
            direction = rng.choice((-1, 1))
            end = (max(1, min(30, x + direction * length)), min(127, y + rng.randrange(1, 5)))
            color = rng.choice((light, mix(mid, light, 0.58), dark))
            d.line((x, y, end[0], end[1]), fill=color, width=1)
            if rng.random() < 0.35:
                d.point((x, y + 1), fill=glow)
        for y in (rng.randrange(14, 38), rng.randrange(54, 88), rng.randrange(96, 120)):
            x = rng.randrange(7, 24)
            d.line((x - 3, y, x, y - 2, x + 3, y + 1), fill=light, width=1)
            d.point((x, y), fill=(245, 248, 255, 255))
        # Short broken bevels only; no full-height bright edge.
        for y in range(0, 128, 19):
            if rng.random() < 0.65:
                d.line((1, y + 2, 2, y + 5), fill=light, width=1)
            if rng.random() < 0.65:
                d.line((29, y + 8, 30, y + 11), fill=dark, width=1)

    elif kind == "crimson":
        # Jagged energy veins fork unpredictably and flare in small hot nodes.
        for crack in range(3):
            x = rng.randrange(8, 25)
            y = rng.randrange(-4, 112)
            points = []
            for _ in range(rng.randrange(24, 39)):
                points.append((x, y))
                x = max(4, min(27, x + rng.choice((-3, -2, -1, 0, 1, 2, 3))))
                y += rng.randrange(2, 6)
            d.line(points, fill=(52, 2, 20, 255), width=rng.choice((4, 5, 6)))
            d.line(points, fill=(174, 5, 44, 255), width=3)
            d.line(points, fill=glow, width=1)
            branch_points = rng.sample(range(4, len(points) - 3), 3)
            for index in branch_points:
                bx, by = points[index]
                side = rng.choice((-1, 1))
                branch = [(bx, by), (bx + side * 3, by + 3),
                          (bx + side * 5, by + 5), (bx + side * 8, by + 6)]
                d.line(branch, fill=(170, 7, 44, 255), width=2)
                d.line(branch[-2:], fill=glow, width=1)
            for index in branch_points:
                bx, by = points[index]
                d.rectangle((bx - 1, by - 1, bx + 1, by + 1), fill=(255, 217, 229, 255))
        for _ in range(42):
            x, y = rng.randrange(3, 29), rng.randrange(1, 127)
            if rng.random() < 0.55:
                d.point((x, y), fill=glow)
            else:
                d.line((x, y, x + rng.choice((-2, -1, 1, 2)), y + 1),
                       fill=(194, 9, 55, 255), width=1)

    elif kind == "gold":
        # A few broken bronze collars and hand-cut runic etchings.
        for y in (rng.randrange(8, 22), rng.randrange(47, 76), rng.randrange(98, 119)):
            left = rng.randrange(3, 8)
            right = rng.randrange(24, 29)
            d.line((left, y, right, y + rng.choice((-1, 0, 1))), fill=dark, width=4)
            d.line((left + 1, y - 1, right - 1, y - 1), fill=light, width=1)
            for x in range(left + 2, right - 1, 5):
                d.point((x, y + 1), fill=glow)
        for _ in range(7):
            x, y = rng.randrange(7, 23), rng.randrange(5, 124)
            d.line((x, y - 3, x - 2, y, x, y + 3, x + 2, y),
                   fill=light, width=1)
            d.point((x, y), fill=(255, 239, 191, 255))
        for _ in range(22):
            x, y = rng.randrange(4, 28), rng.randrange(2, 126)
            d.point((x, y), fill=rng.choice((dark, mid, light, glow)))

    elif kind == "leather":
        # Uneven cross-wrap with staggered wear and crimson stitches.
        y = -8
        while y < 136:
            offset = rng.randrange(-4, 5)
            d.line((4, y + offset, 28, y + 9 + offset),
                   fill=mix(dark, mid, 0.72), width=rng.choice((2, 3, 4)))
            d.line((5, y + offset - 1, 27, y + 8 + offset),
                   fill=light, width=1)
            for stitch in range(rng.randrange(2, 5)):
                sx = rng.randrange(6, 27)
                sy = y + offset + rng.randrange(1, 7)
                d.point((sx, sy), fill=glow)
            y += rng.randrange(9, 16)
        for _ in range(14):
            x, y = rng.randrange(4, 28), rng.randrange(2, 126)
            d.rectangle((x, y, x + 1, y + 1), fill=light)

    # Final scattered chips and tiny embers add pixel-scale detail.
    for _ in range(46):
        x, y = rng.randrange(2, 30), rng.randrange(1, 127)
        color = rng.choice((mid, light, glow, dark))
        if rng.random() < 0.7:
            d.point((x, y), fill=color)
        else:
            d.rectangle((x, y, min(31, x + 1), min(127, y + 1)), fill=color)
    return im

schemes = {
    "rift_staff": [
        ("obsidian", ((7, 5, 13), (35, 19, 36), (117, 51, 82), (226, 27, 82))),
        ("steel", ((17, 22, 34), (93, 109, 133), (224, 232, 247), (255, 123, 164))),
        ("crimson", ((20, 4, 16), (92, 7, 34), (201, 15, 63), (255, 72, 122))),
        ("gold", ((30, 17, 11), (119, 72, 31), (227, 174, 89), (255, 224, 151))),
    ],
    "rift_kunai": [
        ("leather", ((8, 6, 14), (48, 22, 36), (119, 61, 76), (224, 31, 78))),
        ("steel", ((15, 21, 33), (103, 119, 145), (237, 244, 255), (255, 129, 170))),
        ("crimson", ((20, 3, 15), (103, 5, 37), (211, 13, 69), (255, 77, 132))),
        ("gold", ((29, 16, 9), (130, 77, 29), (239, 186, 91), (255, 229, 163))),
    ],
    "rift_scythe": [
        ("obsidian", ((6, 5, 12), (31, 16, 33), (107, 46, 77), (217, 22, 73))),
        ("steel", ((13, 18, 29), (76, 93, 119), (216, 229, 246), (255, 134, 174))),
        ("crimson", ((18, 3, 14), (91, 4, 34), (195, 10, 63), (255, 64, 119))),
        ("gold", ((27, 15, 9), (112, 66, 27), (214, 161, 72), (255, 222, 146))),
    ],
}

for name, materials in schemes.items():
    atlas = Image.new("RGBA", (128, 128), (5, 4, 9, 255))
    for index, (kind, palette) in enumerate(materials):
        atlas.paste(make_tile(kind, palette, 1700 + index * 97 + len(name) * 13), (index * 32, 0))
    draw = ImageDraw.Draw(atlas)
    for x in (31, 63, 95, 127):
        draw.line((x, 0, x, 127), fill=(3, 2, 7, 255), width=1)
    TEXTURES.mkdir(parents=True, exist_ok=True)
    # Native handheld JSON models use a compact 32x32 atlas. Nearest-neighbour
    # scaling preserves the original pixel edges and avoids OBJ/MTL loaders.
    small_atlas = atlas.resize((32, 32), Image.Resampling.NEAREST)
    small_atlas.save(TEXTURES / f"{name}.png")
    with Image.open(TEXTURES / f"{name}.png") as check:
        if check.size != (32, 32) or check.mode != "RGBA":
            raise SystemExit(f"{name}: atlas size/mode validation failed")
        if len(set(check.getdata())) < 50:
            raise SystemExit(f"{name}: atlas is still visually under-detailed")

# Verify the active native 3D item definitions and every face's UV binding.
for name in ("rift_staff", "rift_kunai", "rift_scythe"):
    model_path = MODELS / f"{name}.json"
    item_path = ITEMS / f"{name}.json"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    item = json.loads(item_path.read_text(encoding="utf-8"))
    if model.get("parent") != "minecraft:item/handheld" or len(model.get("elements", [])) < 8:
        raise SystemExit(f"{name}: native 3D item mesh is missing.")
    if item.get("model", {}).get("model") != f"riftlord:item/{name}":
        raise SystemExit(f"{name}: item definition does not point to the 3D model.")
    if "loader" in model or model.get("parent") != "minecraft:item/handheld":
        raise SystemExit(f"{name}: OBJ/third-party loader is not allowed in the final native model.")
    for extension in (".obj", ".mtl"):
        if (MODELS / f"{name}{extension}").exists():
            raise SystemExit(f"{name}: stale {extension} asset remains beside the native model.")
    texture_path = TEXTURES / f"{name}.png"
    with Image.open(texture_path) as texture:
        if texture.size != (32, 32) or texture.mode != "RGBA":
            raise SystemExit(f"{name}: final handheld texture must be 32x32 RGBA.")
    for element in model["elements"]:
        for face in element.get("faces", {}).values():
            uv = face.get("uv", [])
            if face.get("texture") != "#layer0" or len(uv) != 4 or min(uv) < 0 or max(uv) > 16:
                raise SystemExit(f"{name}: invalid UV/texture binding.")
wolf_check = (JAVA / "RiftWolf.java").read_text(encoding="utf-8")
if "setOnGround(false);" not in wolf_check or "hurtMarked = true;" not in wolf_check:
    raise SystemExit("Rift Wolf jump impulse is not clearing ground state and syncing velocity.")
print("Final Rift Lord repairs applied: ground-state-safe wolf double-jump, 32x32 native handheld weapon atlases, Echo, Collapse and Citadel checks.")
