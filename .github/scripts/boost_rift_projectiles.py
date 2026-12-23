from pathlib import Path
import re

root = Path("src/main/java/com/example/riftlord")
staff_path = root / "RiftStaff.java"
client_path = root / "StormClient.java"

staff = staff_path.read_text(encoding="utf-8")
field_anchor = "    private static final List<Storm> STORMS = new ArrayList<>();"
field = "    private static final java.util.Map<java.util.UUID, Long> RIFT_DAMAGE_COOLDOWNS = new java.util.HashMap<>();"
if staff.count(field_anchor) != 1:
    raise SystemExit("RiftStaff storm list anchor did not match exactly once.")
if field not in staff:
    staff = staff.replace(field_anchor, field_anchor + "\n" + field, 1)
old_constants = "private static final int DURATION = 240, FALL = 18;"
new_constants = "private static final int DURATION = 480, FALL = 24;"
if staff.count(old_constants) != 1:
    raise SystemExit("RiftStaff duration constants did not match the expected source; no changes made.")
staff = staff.replace(old_constants, new_constants, 1)

old_spawn = """        if (storm.age > 42 && storm.age < DURATION - 8 && storm.age % 6 == 0) {
            var targets = storm.level.getEntitiesOfClass(LivingEntity.class,
                    new net.minecraft.world.phys.AABB(storm.ground, storm.ground).inflate(TARGET_RADIUS),
                    entity -> isTarget(storm.owner, entity)
                            && entity.position().distanceToSqr(storm.ground) <= TARGET_RADIUS * TARGET_RADIUS);
            Vec3 target = targets.isEmpty() ? randomCrossPoint(storm)
                    : targets.get(random.nextInt(targets.size())).position();
            storm.spears.add(new Spear(target));
            double along = (random.nextDouble() - 0.5) * CROSS_REACH * 1.8;
            double across = (random.nextDouble() - 0.5) * 15.0;
            Vec3 from = random.nextBoolean()
                    ? storm.portal.add(along, -1.5, across)
                    : storm.portal.add(across, -1.5, along);
            send(storm.level, storm.ground, new StormFxPayload(true, from, target, FALL));
        }"""
new_spawn = """        // Three energy lances per pulse, with twice the pulse frequency.
        // This creates a dense barrage while keeping the number in flight bounded by FALL.
        if (storm.age > 42 && storm.age < DURATION - 8 && storm.age % 3 == 0) {
            var targets = storm.level.getEntitiesOfClass(LivingEntity.class,
                    new net.minecraft.world.phys.AABB(storm.ground, storm.ground).inflate(TARGET_RADIUS),
                    entity -> isTarget(storm.owner, entity)
                            && entity.position().distanceToSqr(storm.ground) <= TARGET_RADIUS * TARGET_RADIUS);
            for (int volley = 0; volley < 3; volley++) {
                LivingEntity victim = targets.isEmpty() ? null
                        : targets.get(random.nextInt(targets.size()));
                Vec3 target = victim == null ? randomCrossPoint(storm) : victim.position();
                if (victim != null) {
                    long now = storm.level.getGameTime();
                    long readyAt = RIFT_DAMAGE_COOLDOWNS.getOrDefault(victim.getUUID(), 0L);
                    if (now >= readyAt) {
                        RIFT_DAMAGE_COOLDOWNS.put(victim.getUUID(), now + 10L);
                        victim.invulnerableTime = 0;
                        victim.hurt(storm.level.damageSources().indirectMagic(storm.owner, storm.owner), 4.0f);
                    }
                    if (RIFT_DAMAGE_COOLDOWNS.size() > 4096) {
                        RIFT_DAMAGE_COOLDOWNS.entrySet().removeIf(entry -> entry.getValue() <= now);
                    }
                }
                storm.spears.add(new Spear(target));
                double along = (random.nextDouble() - 0.5) * CROSS_REACH * 1.8;
                double across = (random.nextDouble() - 0.5) * 15.0;
                Vec3 from = random.nextBoolean()
                        ? storm.portal.add(along, -1.5, across)
                        : storm.portal.add(across, -1.5, along);
                send(storm.level, storm.ground, new StormFxPayload(true, from, target, FALL));
            }
        }"""
if staff.count(old_spawn) != 1:
    raise SystemExit("RiftStaff spawn block did not match exactly once; no spawn changes made.")
staff = staff.replace(old_spawn, new_spawn, 1)
staff_path.write_text(staff, encoding="utf-8")

client = client_path.read_text(encoding="utf-8")
active_line = "    private static final List<Active> ACTIVE = new ArrayList<>();"
if client.count(active_line) != 1:
    raise SystemExit("StormClient active list declaration did not match exactly once.")
client = client.replace(active_line, active_line + "\n    private static final double BEAM_SCALE = 2.5;", 1)

old_method = """    private static void spear(VertexConsumer consumer, Matrix4f matrix, StormFxPayload fx, float age) {
        Vec3 delta = fx.pos().subtract(fx.from());
        double lengthSqr = delta.lengthSqr();
        if (lengthSqr < 1.0e-6) return;
        Vec3 direction = delta.scale(1.0 / Math.sqrt(lengthSqr));
        Vec3 side = direction.cross(new Vec3(0, 0, 1));
        if (side.lengthSqr() < 1.0e-6) side = direction.cross(new Vec3(1, 0, 0));
        side = side.normalize();
        Vec3 other = direction.cross(side).normalize();
        double progress = Math.max(0.0, Math.min(1.0, age / fx.life()));
        Vec3 tip = fx.from().lerp(fx.pos(), progress * progress);
        Vec3 mid = tip.subtract(direction.scale(1.2));
        Vec3 tail = tip.subtract(direction.scale(5.5));
        for (Vec3 axis : new Vec3[]{side, other}) {
            DomainRender.quad(consumer, matrix, tip, mid.add(axis.scale(0.48)), tail,
                    mid.subtract(axis.scale(0.48)), 158, 7, 27, 235);
            DomainRender.line(consumer, matrix, tail, tip, axis, 0.06, 255, 220, 240, 255);
        }
        DomainRender.ring(consumer, matrix, fx.pos().add(0, 0.1, 0), 2.5 * (1.0 - progress * 0.6), 0.15, 180);
    }"""
new_method = """    private static void spear(VertexConsumer consumer, Matrix4f matrix, StormFxPayload fx, float age) {
        Vec3 delta = fx.pos().subtract(fx.from());
        double lengthSqr = delta.lengthSqr();
        if (lengthSqr < 1.0e-6) return;
        Vec3 direction = delta.scale(1.0 / Math.sqrt(lengthSqr));
        Vec3 side = direction.cross(new Vec3(0, 0, 1));
        if (side.lengthSqr() < 1.0e-6) side = direction.cross(new Vec3(1, 0, 0));
        side = side.normalize();
        Vec3 other = direction.cross(side).normalize();
        double progress = Math.max(0.0, Math.min(1.0, age / fx.life()));
        Vec3 tip = fx.from().lerp(fx.pos(), progress * progress);
        Vec3 mid = tip.subtract(direction.scale(1.2 * BEAM_SCALE));
        Vec3 tail = tip.subtract(direction.scale(5.5 * BEAM_SCALE));
        for (Vec3 axis : new Vec3[]{side, other}) {
            DomainRender.quad(consumer, matrix, tip, mid.add(axis.scale(0.48 * BEAM_SCALE)), tail,
                    mid.subtract(axis.scale(0.48 * BEAM_SCALE)), 158, 7, 27, 245);
            DomainRender.line(consumer, matrix, tail, tip, axis, 0.16 * BEAM_SCALE, 72, 0, 12, 190);
            DomainRender.line(consumer, matrix, tail, tip, axis, 0.06 * BEAM_SCALE, 255, 220, 240, 255);
        }
        DomainRender.ring(consumer, matrix, fx.pos().add(0, 0.1, 0),
                2.5 * BEAM_SCALE * (1.0 - progress * 0.6), 0.15 * BEAM_SCALE, 200);
    }"""
if client.count(old_method) != 1:
    raise SystemExit("StormClient spear renderer did not match exactly once; no geometry changes made.")
client = client.replace(old_method, new_method, 1)
client = client.replace(
    "/** Большой горизонтальный крест Алого Разлома и падающие из него копья. */",
    "/** Большой горизонтальный крест Алого Разлома и падающие из него энергетические лучи. */"
)
client_path.write_text(client, encoding="utf-8")

sky_pattern = re.compile(r"(?ms)^    private static void sky\(.*?^    \}")
new_sky = """    private static void sky(net.minecraft.client.renderer.MultiBufferSource.BufferSource buffers, Matrix4f matrix,
                            Vec3 center, float age, int life) {
        double opening = smooth(age / 30.0)
                * (1.0 - smooth((age - (life - 60.0)) / 60.0));
        if (opening <= 0.001) return;

        double pulse = 0.94 + 0.12 * Math.sin(age * 0.17);
        double rx = 7.8 * opening * pulse;
        double rz = 4.7 * opening * pulse;
        Vec3 c = center.add(0, 0.10 + Math.sin(age * 0.08) * 0.10, 0);

        // Dark elliptical depth inside the tear.
        VertexConsumer dark = Fx.dark(buffers);
        for (int i = 0; i < 36; i++) {
            double a0 = i * Math.PI * 2.0 / 36.0;
            double a1 = (i + 1) * Math.PI * 2.0 / 36.0;
            Vec3 p0 = c.add(Math.cos(a0) * rx, 0.015, Math.sin(a0) * rz);
            Vec3 p1 = c.add(Math.cos(a1) * rx, 0.015, Math.sin(a1) * rz);
            DomainRender.quad(dark, matrix, c, p0, p1, c, 5, 0, 9, (int) (238 * opening));
        }
        Fx.end(buffers);

        VertexConsumer glow = Fx.glow(buffers);
        // Jagged scarlet rim; this intentionally has no straight cross arms.
        for (int i = 0; i < 48; i++) {
            double a0 = i * Math.PI * 2.0 / 48.0;
            double a1 = (i + 1) * Math.PI * 2.0 / 48.0;
            double w0 = Math.sin(i * 2.7 + age * 0.15) * 0.42 + Math.sin(i * 0.83 - age * 0.09) * 0.18;
            double w1 = Math.sin((i + 1) * 2.7 + age * 0.15) * 0.42 + Math.sin((i + 1) * 0.83 - age * 0.09) * 0.18;
            Vec3 p0 = c.add(Math.cos(a0) * (rx + w0), 0.12, Math.sin(a0) * (rz + w0 * 0.55));
            Vec3 p1 = c.add(Math.cos(a1) * (rx + w1), 0.12, Math.sin(a1) * (rz + w1 * 0.55));
            DomainRender.line(glow, matrix, p0, p1, new Vec3(0, 1, 0), 0.105, 110, 0, 24, (int) (225 * opening));
            DomainRender.line(glow, matrix, p0, p1, new Vec3(0, 1, 0), 0.035, 255, 40, 78, (int) (255 * opening));
        }

        // Wavy interrupted rings create a shimmer/air-distortion effect around the aperture.
        for (int band = 0; band < 3; band++) {
            double bandRx = rx * (1.22 + band * 0.23);
            double bandRz = rz * (1.30 + band * 0.25);
            for (int i = 0; i < 40; i++) {
                if ((i + band * 5) % 13 == 0) continue;
                double a0 = i * Math.PI * 2.0 / 40.0;
                double a1 = (i + 1) * Math.PI * 2.0 / 40.0;
                double w0 = Math.sin(a0 * 5.0 + age * 0.16 + band) * 0.28 + Math.sin(a0 * 11.0 - age * 0.07) * 0.12;
                double w1 = Math.sin(a1 * 5.0 + age * 0.16 + band) * 0.28 + Math.sin(a1 * 11.0 - age * 0.07) * 0.12;
                Vec3 p0 = c.add(Math.cos(a0) * (bandRx + w0), 0.20 + band * 0.035, Math.sin(a0) * (bandRz + w0 * 0.7));
                Vec3 p1 = c.add(Math.cos(a1) * (bandRx + w1), 0.20 + band * 0.035, Math.sin(a1) * (bandRz + w1 * 0.7));
                DomainRender.line(glow, matrix, p0, p1, new Vec3(0, 1, 0), 0.027 + band * 0.006,
                        105 + band * 25, 0, 58 + band * 22, (int) ((105 - band * 18) * opening));
            }
        }

        // Pulsing nucleus at the centre of the rift.
        Vec3 core = c.add(0, 0.25, 0);
        double coreRadius = 1.05 * (0.90 + 0.18 * Math.sin(age * 0.23));
        for (int i = 0; i < 20; i++) {
            double a0 = i * Math.PI * 2.0 / 20.0;
            double a1 = (i + 1) * Math.PI * 2.0 / 20.0;
            Vec3 p0 = core.add(Math.cos(a0) * coreRadius, 0, Math.sin(a0) * coreRadius);
            Vec3 p1 = core.add(Math.cos(a1) * coreRadius, 0, Math.sin(a1) * coreRadius);
            DomainRender.quad(glow, matrix, core, p0, p1, core, 255, 22, 58, (int) (220 * opening));
        }
        DomainRender.ring(glow, matrix, core, coreRadius * 1.45, 0.16, (int) (245 * opening));
        DomainRender.ring(glow, matrix, core.add(0, 0.025, 0), coreRadius * 2.15, 0.055, (int) (175 * opening));
        for (int i = 0; i < 10; i++) {
            double a = i * Math.PI * 2.0 / 10.0 + age * 0.025;
            Vec3 from = core.add(Math.cos(a) * coreRadius * 0.65, 0.02, Math.sin(a) * coreRadius * 0.65);
            Vec3 to = core.add(Math.cos(a) * coreRadius * 1.35, 0.02, Math.sin(a) * coreRadius * 1.35);
            DomainRender.line(glow, matrix, from, to, new Vec3(0, 1, 0), 0.045,
                    255, 118, 132, (int) (215 * opening));
        }
        Fx.end(buffers);
    }"""
match = sky_pattern.search(client)
if match is None:
    raise SystemExit("StormClient sky renderer was not found; refusing to replace the wrong visual.")
client = client[:match.start()] + new_sky + client[match.end():]
client_path.write_text(client, encoding="utf-8")

payload_path = root / "StormFxPayload.java"
payload = payload_path.read_text(encoding="utf-8")
payload = payload.replace(
    "/** spear = false: разлом в небе (pos), spear = true: копьё из from в pos. */",
    "/** spear = false: разлом в небе (pos), spear = true: энергетический луч из from в pos. */"
)
payload_path.write_text(payload, encoding="utf-8")

if "RIFT_DAMAGE_COOLDOWNS" not in staff or "victim.hurt(" not in staff:
    raise SystemExit("Rift projectile damage patch verification failed.")
if "private static void sky" not in client or "bandRx" not in client:
    raise SystemExit("Rift visual patch verification failed.")

print("Rift upgrade applied: jagged spatial tear, air shimmer, pulsing core, fade-out and damaging energy rays.")
