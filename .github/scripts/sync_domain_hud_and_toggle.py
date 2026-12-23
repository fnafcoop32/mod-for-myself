from pathlib import Path

root = Path("src/main/java/com/example/riftlord")
abilities_path = root / "Abilities.java"
payload_path = root / "DomainFxPayload.java"
client_path = root / "Client.java"

# The same server-clock duration must be used by both the gameplay and HUD.
abilities = abilities_path.read_text(encoding="utf-8")

use_anchor = """        long now = level.getGameTime();
        long[] ready = READY.computeIfAbsent(p.getUUID(), u -> new long[COOLDOWN.length]);"""
use_replacement = """        long now = level.getGameTime();

        // Pressing the territory key again closes an active domain, or cancels its reveal.
        if (id == 3) {
            Activation pending = ACTIVATIONS.remove(p.getUUID());
            if (pending != null) {
                PacketDistributor.sendToPlayersTrackingEntityAndSelf(p,
                        new DomainFxPayload(p.getId(), 1, pending.center.x, pending.center.y,
                                pending.center.z, level.getGameTime()));
                discardVisuals(pending.visuals);
                p.displayClientMessage(Component.literal("Алая территория отменена."), true);
                return;
            }
            Domain active = DOMAINS.get(p.getUUID());
            if (active != null) {
                if (active.level != level) {
                    DOMAINS.remove(p.getUUID());
                    clearDomain(active);
                    return;
                }
                if (!active.collapsing) {
                    active.collapsing = true;
                    active.collapseStarted = serverClock;
                    PacketDistributor.sendToPlayersTrackingEntityAndSelf(p,
                            new DomainFxPayload(p.getId(), 4, active.center.x, active.center.y,
                                    active.center.z, level.getGameTime(), 0));
                    CrimsonDimension.collapse(active.level, active.center);
                }
                p.displayClientMessage(Component.literal("Алая территория закрывается."), true);
                return;
            }
        }

        long[] ready = READY.computeIfAbsent(p.getUUID(), u -> new long[COOLDOWN.length]);"""
if abilities.count(use_anchor) != 1:
    raise SystemExit("Ability use insertion point did not match exactly once.")
abilities = abilities.replace(use_anchor, use_replacement, 1)

old_auto_close = """        if (now >= d.end && !d.collapsing) {
            d.collapsing = true;
            d.collapseStarted = now;
            CrimsonDimension.collapse(level, d.center);
        }"""
new_auto_close = """        if (now >= d.end && !d.collapsing) {
            d.collapsing = true;
            d.collapseStarted = now;
            PacketDistributor.sendToPlayersTrackingEntityAndSelf(p,
                    new DomainFxPayload(p.getId(), 4, d.center.x, d.center.y,
                            d.center.z, level.getGameTime(), 0));
            CrimsonDimension.collapse(level, d.center);
        }"""
if abilities.count(old_auto_close) != 1:
    raise SystemExit("Domain auto-collapse block did not match exactly once.")
abilities = abilities.replace(old_auto_close, new_auto_close, 1)

old_sync = """        if (now % 40 == 0) {
            PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new DomainFxPayload(p.getId(), 2,
                    d.center.x, d.center.y, d.center.z, now));
        }"""
new_sync = """        if (now % 20 == 0) {
            int remaining = (int) Math.max(0L, Math.min(Integer.MAX_VALUE, d.end - now));
            PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new DomainFxPayload(p.getId(), 2,
                    d.center.x, d.center.y, d.center.z, level.getGameTime(), remaining));
        }"""
if abilities.count(old_sync) != 1:
    raise SystemExit("Periodic domain timer sync did not match exactly once.")
abilities = abilities.replace(old_sync, new_sync, 1)

old_initial = """            PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new DomainFxPayload(p.getId(), 2,
                    activation.center.x, activation.center.y, activation.center.z, activation.level.getGameTime()));"""
new_initial = """            PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new DomainFxPayload(p.getId(), 2,
                    activation.center.x, activation.center.y, activation.center.z,
                    activation.level.getGameTime(), DOMAIN_DURATION_TICKS));"""
if abilities.count(old_initial) != 1:
    raise SystemExit("Initial active-domain packet did not match exactly once.")
abilities = abilities.replace(old_initial, new_initial, 1)
abilities_path.write_text(abilities, encoding="utf-8")

# Include the authoritative number of ticks remaining in the synchronization packet.
payload = payload_path.read_text(encoding="utf-8")
old_record = """public record DomainFxPayload(int entityId, int action,
                              double centerX, double centerY, double centerZ,
                              long serverTick) implements CustomPacketPayload {"""
new_record = """public record DomainFxPayload(int entityId, int action,
                              double centerX, double centerY, double centerZ,
                              long serverTick, int remainingTicks) implements CustomPacketPayload {
    public DomainFxPayload(int entityId, int action, double centerX, double centerY,
                           double centerZ, long serverTick) {
        this(entityId, action, centerX, centerY, centerZ, serverTick, 0);
    }"""
if payload.count(old_record) != 1:
    raise SystemExit("DomainFxPayload record declaration did not match exactly once.")
payload = payload.replace(old_record, new_record, 1)
old_codec_write = """                buf.writeLong(value.serverTick());
            },
            buf -> new DomainFxPayload(buf.readVarInt(), buf.readVarInt(),
                    buf.readDouble(), buf.readDouble(), buf.readDouble(), buf.readLong()));"""
new_codec_write = """                buf.writeLong(value.serverTick());
                buf.writeVarInt(value.remainingTicks());
            },
            buf -> new DomainFxPayload(buf.readVarInt(), buf.readVarInt(),
                    buf.readDouble(), buf.readDouble(), buf.readDouble(), buf.readLong(), buf.readVarInt()));"""
if payload.count(old_codec_write) != 1:
    raise SystemExit("DomainFxPayload codec did not match exactly once.")
payload = payload.replace(old_codec_write, new_codec_write, 1)
payload_path.write_text(payload, encoding="utf-8")

# Store the server-provided remaining duration, instead of assuming 30 seconds locally.
client = client_path.read_text(encoding="utf-8")
old_domain_record = "    private record ActiveDomain(Vec3 center, ResourceLocation dimension, long lastSeenTick, long since) {}"
new_domain_record = "    private record ActiveDomain(Vec3 center, ResourceLocation dimension, long lastSeenTick, long since, int remainingTicks, boolean collapsing) {}"
if client.count(old_domain_record) != 1:
    raise SystemExit("Client ActiveDomain record did not match exactly once.")
client = client.replace(old_domain_record, new_domain_record, 1)

old_case2 = """                ACTIVE_DOMAINS.put(payload.entityId(), new ActiveDomain(center, mc.level.dimension().location(),
                        mc.level.getGameTime(), old == null ? mc.level.getGameTime() : old.since()));"""
new_case2 = """                ACTIVE_DOMAINS.put(payload.entityId(), new ActiveDomain(center, mc.level.dimension().location(),
                        mc.level.getGameTime(), old == null ? mc.level.getGameTime() : old.since(),
                        payload.remainingTicks(), false));"""
if client.count(old_case2) != 1:
    raise SystemExit("Client active-domain packet handler did not match exactly once.")
client = client.replace(old_case2, new_case2, 1)

old_case3 = """            case 3 -> {
                DOMAIN_ANIMATIONS.remove(payload.entityId());
                ACTIVE_DOMAINS.remove(payload.entityId());
            }"""
new_case3 = """            case 3 -> {
                DOMAIN_ANIMATIONS.remove(payload.entityId());
                ACTIVE_DOMAINS.remove(payload.entityId());
            }
            case 4 -> {
                ActiveDomain old = ACTIVE_DOMAINS.get(payload.entityId());
                if (old != null) {
                    ACTIVE_DOMAINS.put(payload.entityId(), new ActiveDomain(old.center(), old.dimension(),
                            mc.level.getGameTime(), old.since(), 0, true));
                }
            }"""
if client.count(old_case3) != 1:
    raise SystemExit("Client close-domain packet handler did not match exactly once.")
client = client.replace(old_case3, new_case3, 1)

old_hud = """        ActiveDomain own = ACTIVE_DOMAINS.get(mc.player.getId());
        if (own != null) {
            int left = (int) Math.max(0, 600 - (mc.level.getGameTime() - own.since()));
            int x = g.guiWidth() / 2 - 50;
            g.fill(x, 8, x + 100, 12, 0xAA000000);
            g.fill(x, 8, x + left / 6, 12, 0xFFD01830);
        }"""
new_hud = """        ActiveDomain own = ACTIVE_DOMAINS.get(mc.player.getId());
        if (own != null && !own.collapsing()) {
            int left = (int) Math.max(0, own.remainingTicks()
                    - (mc.level.getGameTime() - own.lastSeenTick()));
            if (left > 0) {
                int width = Math.max(0, Math.min(100, left / 12));
                int x = g.guiWidth() / 2 - 50;
                g.fill(x, 8, x + 100, 12, 0xAA000000);
                g.fill(x, 8, x + width, 12, 0xFFD01830);
                g.drawCenteredString(mc.font, Integer.toString((left + 19) / 20) + "с",
                        g.guiWidth() / 2, 14, 0xFFFF657E);
            }
        }"""
if client.count(old_hud) != 1:
    raise SystemExit("Client territory HUD timer block did not match exactly once.")
client = client.replace(old_hud, new_hud, 1)
client_path.write_text(client, encoding="utf-8")

if "DOMAIN_DURATION_TICKS));" not in abilities or "remainingTicks()" not in client:
    raise SystemExit("Domain timer/HUD final verification failed.")
if "active.collapsing = true;" not in abilities:
    raise SystemExit("Repeat-press close action final verification failed.")

print("Domain HUD now displays authoritative remaining time; repeat ability press cancels or collapses the domain.")
