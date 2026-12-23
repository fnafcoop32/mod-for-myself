from pathlib import Path

path = Path("src/main/java/com/example/riftlord/Abilities.java")
source = path.read_text(encoding="utf-8")

clock_field = "    private static long serverClock;"
duration_line = "    private static final int DOMAIN_DURATION_TICKS = 600;  // 30 секунд после активации"
if clock_field not in source:
    if source.count(duration_line) != 1:
        raise SystemExit("Could not find domain duration declaration; refusing an unsafe edit.")
    source = source.replace(duration_line, duration_line + "\n" + clock_field, 1)

old_clock_init = "            this.lastDamageTick = level.getGameTime();"
if source.count(old_clock_init) != 1:
    raise SystemExit("Domain damage clock initializer did not match exactly once.")
source = source.replace(old_clock_init, "            this.lastDamageTick = serverClock;", 1)

old_end = """            Domain domain = new Domain(activation.level, activation.center,
                    now + DOMAIN_DURATION_TICKS, p);"""
new_end = """            Domain domain = new Domain(activation.level, activation.center,
                    serverClock + DOMAIN_DURATION_TICKS, p);"""
if source.count(old_end) != 1:
    raise SystemExit("Domain lifetime creation did not match exactly once.")
source = source.replace(old_end, new_end, 1)

tick_method = source.index("    static void tick(Player p) {")
domain_start = source.index("        Domain d = DOMAINS.get(p.getUUID());", tick_method)
domain_end_marker = "\n    }\n\n    private static boolean isInsideDomain"
domain_end = source.index(domain_end_marker, domain_start)
source = source[:domain_start] + source[domain_end:]

old_server_tick = """    static void serverTick(net.minecraft.server.MinecraftServer server) {
        fly();"""
new_server_tick = """    static void serverTick(net.minecraft.server.MinecraftServer server) {
        serverClock++;
        fly();
        tickDomains(server);"""
if source.count(old_server_tick) != 1:
    raise SystemExit("Global server tick entry did not match exactly once.")
source = source.replace(old_server_tick, new_server_tick, 1)

helper = r'''
    /**
     * Domain timing is driven by the server-wide clock, not by ServerLevel#getGameTime.
     * Pocket dimensions can pause their local clock while unloaded; that must never
     * make an ability permanent. This also cleans domains when their owner dies,
     * disconnects, changes dimension, or loses the required armor.
     */
    private static void tickDomains(net.minecraft.server.MinecraftServer server) {
        for (Map.Entry<UUID, Domain> entry : new ArrayList<>(DOMAINS.entrySet())) {
            UUID ownerId = entry.getKey();
            Domain domain = entry.getValue();
            Player owner = server.getPlayerList().getPlayer(ownerId);
            if (owner == null || owner.level() != domain.level
                    || !owner.isAlive() || !fullSet(owner)) {
                DOMAINS.remove(ownerId);
                clearDomain(domain);
                continue;
            }
            tickDomain(owner, domain);
        }
    }

    private static void tickDomain(Player p, Domain d) {
        long now = serverClock;
        ServerLevel level = d.level;

        if (now >= d.end && !d.collapsing) {
            d.collapsing = true;
            d.collapseStarted = now;
            CrimsonDimension.collapse(level, d.center);
        }
        if (d.collapsing) {
            double progress = Math.min(1.0, (now - d.collapseStarted) / 12.0);
            double remaining = 1.0 - progress;
            for (Entity visual : d.visuals) {
                if (visual == null || visual.isRemoved()) continue;
                Vec3 contracted = d.center.add(visual.position().subtract(d.center).scale(remaining));
                visual.setPos(contracted.x, contracted.y, contracted.z);
            }
            if (now % 2 == 0) {
                level.sendParticles(CrimsonDimension.scarletDust(1.7f), d.center.x,
                        d.center.y + 2.0 + progress * 18.0, d.center.z,
                        18, 1.0 + progress * 3.0, 0.8, 1.0 + progress * 3.0, 0.018);
                level.sendParticles(ParticleTypes.ASH, d.center.x, d.center.y + 5.0,
                        d.center.z, 12, 1.5, 1.2, 1.5, 0.012);
            }
            if (progress >= 1.0) {
                PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new DomainFxPayload(p.getId(), 3,
                        d.center.x, d.center.y, d.center.z, level.getGameTime()));
                DOMAINS.remove(p.getUUID());
                clearDomain(d);
            }
            return;
        }

        if (now % 40 == 0) {
            PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new DomainFxPayload(p.getId(), 2,
                    d.center.x, d.center.y, d.center.z, now));
        }
        clearStep(d, p);
        if (now % 40 == 0) level.playSound(null, BlockPos.containing(d.center),
                SoundEvents.WARDEN_HEARTBEAT, SoundSource.PLAYERS, 3f, 0.7f);

        // Captured entities cannot cross the rim of the hemispherical arena.
        if (now % 2 == 0) for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class,
                new net.minecraft.world.phys.AABB(d.center.x - DOMAIN_RADIUS - 8,
                        d.center.y - 10, d.center.z - DOMAIN_RADIUS - 8,
                        d.center.x + DOMAIN_RADIUS + 8, d.center.y + DOMAIN_RADIUS + 8,
                        d.center.z + DOMAIN_RADIUS + 8), LivingEntity::isAlive)) {
            boolean captured = d.contained.contains(e.getUUID());
            Vec3 entityPos = e.position();
            double dx = entityPos.x - d.center.x;
            double dz = entityPos.z - d.center.z;
            double dy = entityPos.y - d.center.y;
            double horizontal = Math.sqrt(dx * dx + dz * dz);
            if (dy < -8.0) continue;

            if (e instanceof Player spectator && spectator.isSpectator()) {
                d.contained.remove(e.getUUID());
                continue;
            }
            if (isInsideDomain(d.center, entityPos)) {
                d.contained.add(e.getUUID());
            } else if (captured) {
                double maxHorizontal = dy <= 0.0 ? DOMAIN_RADIUS
                        : Math.sqrt(Math.max(0.0, DOMAIN_RADIUS * DOMAIN_RADIUS - dy * dy));
                double safeRadius = Math.max(0.0, maxHorizontal - 0.8);
                Vec3 outward = new Vec3(dx, 0.0, dz).normalize();
                if (dy > DOMAIN_RADIUS - 0.8 || horizontal > safeRadius + 1.0) {
                    double scale = horizontal > 1.0e-5 ? Math.min(1.0, safeRadius / horizontal) : 1.0;
                    e.teleportTo(d.center.x + dx * scale, Math.min(e.getY(), d.center.y + DOMAIN_RADIUS - 0.8),
                            d.center.z + dz * scale);
                } else if (horizontal > safeRadius - 1.0) {
                    e.setDeltaMovement(e.getDeltaMovement().scale(0.4).subtract(outward.scale(0.3)));
                    e.hurtMarked = true;
                }
            }
        }

        // 4 HP every second for every living target in the territory, except its owner.
        if (now - d.lastDamageTick >= 20) {
            d.lastDamageTick = now;
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class,
                    new net.minecraft.world.phys.AABB(d.center.x - DOMAIN_RADIUS,
                            d.center.y - 8, d.center.z - DOMAIN_RADIUS,
                            d.center.x + DOMAIN_RADIUS, d.center.y + DOMAIN_RADIUS + 1,
                            d.center.z + DOMAIN_RADIUS),
                    e -> e != p && e.isAlive() && isInsideDomain(d.center, e.position()))) {
                e.invulnerableTime = 0;
                e.hurt(level.damageSources().magic(), 4.0f);
                e.addEffect(new MobEffectInstance(MobEffects.GLOWING, 30, 0, true, false));
                level.sendParticles(CrimsonDimension.scarletDust(1.6f),
                        e.getX(), e.getY(0.5), e.getZ(), 16, 0.32, 0.48, 0.32, 0.035);
                level.sendParticles(ParticleTypes.SWEEP_ATTACK,
                        e.getX(), e.getY(0.5), e.getZ(), 2, 0.16, 0.25, 0.16, 0.01);
                level.sendParticles(ParticleTypes.ASH,
                        e.getX(), e.getY(0.5), e.getZ(), 5, 0.2, 0.3, 0.2, 0.008);
            }
        }
    }

'''
insert_anchor = "    private static boolean isInsideDomain(Vec3 center, Vec3 position) {"
if source.count(insert_anchor) != 1:
    raise SystemExit("Could not find isInsideDomain insertion anchor.")
source = source.replace(insert_anchor, helper + insert_anchor, 1)

source = source.replace(
    "    static void clearAllDomains() {" + chr(10),
    "    static void clearAllDomains() {" + chr(10) + "        serverClock = 0L;" + chr(10),
    1
)

if "tickDomains(server);" not in source or "serverClock + DOMAIN_DURATION_TICKS" not in source:
    raise SystemExit("Global domain clock patch failed its final verification.")
if "Domain d = DOMAINS.get(p.getUUID());" in source:
    raise SystemExit("Old player-local domain ticking block was not fully removed.")

path.write_text(source, encoding="utf-8")
print("Domain scheduler migrated to global server tick; cleanup now works in the pocket rift dimension.")
