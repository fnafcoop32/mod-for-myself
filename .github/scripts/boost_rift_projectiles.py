from pathlib import Path

root = Path("src/main/java/com/example/riftlord")
staff_path = root / "RiftStaff.java"
client_path = root / "StormClient.java"

staff = staff_path.read_text(encoding="utf-8")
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
                Vec3 target = targets.isEmpty() ? randomCrossPoint(storm)
                        : targets.get(random.nextInt(targets.size())).position();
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

payload_path = root / "StormFxPayload.java"
payload = payload_path.read_text(encoding="utf-8")
payload = payload.replace(
    "/** spear = false: разлом в небе (pos), spear = true: копьё из from в pos. */",
    "/** spear = false: разлом в небе (pos), spear = true: энергетический луч из from в pos. */"
)
payload_path.write_text(payload, encoding="utf-8")

print("Rift projectile upgrade applied: 24-second rift, 3x volley every 3 ticks, 2.5x beam geometry.")
