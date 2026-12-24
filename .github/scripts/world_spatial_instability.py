#!/usr/bin/env python3
"""Move spatial instability to world SavedData and remove player HUD/slash contributions."""
from pathlib import Path

JAVA = Path("src/main/java/com/example/riftlord")


def replace_once(path: Path, old: str, new: str) -> None:
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected one anchor, found {count}: {old[:140]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


MANAGER = r'''package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.Vec3;

/** A single saved infection value shared by the entire save, not by an individual player. */
final class SpatialInstability extends SavedData {
    static final int MAX = 100;
    private static final String DATA_ID = "riftlord_spatial_instability";
    private int value;

    private SpatialInstability() {}

    private static SpatialInstability load(CompoundTag tag, HolderLookup.Provider registries) {
        SpatialInstability data = new SpatialInstability();
        data.value = Math.max(0, Math.min(MAX, tag.getInt("value")));
        return data;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putInt("value", value);
        return tag;
    }

    private static SpatialInstability of(ServerLevel level) {
        // The Overworld storage is the root save storage, so every dimension shares one value.
        ServerLevel saveRoot = level.getServer().overworld();
        return saveRoot.getDataStorage().computeIfAbsent(
                new SavedData.Factory<>(SpatialInstability::new, SpatialInstability::load, null), DATA_ID);
    }

    static int get(ServerLevel level) {
        return of(level).value;
    }

    static void add(Player player) {
        change(player, 1);
    }

    static void riftClosed(Player player) {
        change(player, -2);
    }

    private static void change(Player player, int amount) {
        if (player == null || player.level().isClientSide || !(player.level() instanceof ServerLevel level)) return;
        change(level, amount);
    }

    private static void change(ServerLevel level, int amount) {
        SpatialInstability data = of(level);
        int next = Math.max(0, Math.min(MAX, data.value + amount));
        if (next == data.value) return;
        data.value = next;
        data.setDirty();
    }

    /** Natural rifts reduce the shared world value once when a nearby player witnesses their collapse. */
    static void riftClosedNear(ServerLevel level, Vec3 position, double radius) {
        ServerPlayer closest = null;
        double best = radius * radius;
        for (ServerPlayer candidate : level.players()) {
            if (!candidate.isAlive() || candidate.isSpectator()) continue;
            double distance = candidate.position().distanceToSqr(position);
            if (distance <= best) {
                best = distance;
                closest = candidate;
            }
        }
        if (closest != null) riftClosed(closest);
    }

    /** Every player samples the same world value, so the infection's atmosphere follows the world. */
    static void tick(Player player) {
        if (!(player.level() instanceof ServerLevel level) || !player.isAlive()) return;
        int value = get(level);
        if (value <= 0) return;

        int interval = value >= 80 ? 7 : value >= 60 ? 10 : value >= 40 ? 15 : value >= 20 ? 23 : 38;
        if (player.tickCount % interval != 0) return;

        int count = value >= 80 ? 5 : value >= 60 ? 4 : value >= 40 ? 3 : value >= 20 ? 2 : 1;
        // The shared infection stains the nearby environment, not the player's body.
        int radius = 8 + value / 10;
        for (int i = 0; i < count; i++) {
            double angle = level.random.nextDouble() * Math.PI * 2.0;
            double distance = 4.0 + level.random.nextDouble() * radius;
            int x = (int) Math.floor(player.getX() + Math.cos(angle) * distance);
            int z = (int) Math.floor(player.getZ() + Math.sin(angle) * distance);
            BlockPos sample = new BlockPos(x, player.blockPosition().getY(), z);
            if (!level.hasChunkAt(sample)) continue;
            int surfaceY = level.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
            double y = surfaceY + 0.12 + level.random.nextDouble() * 1.8;
            level.sendParticles(CrimsonDimension.scarletDust(0.65F + value / 110.0F),
                    x, y, z, 1, 0.025, 0.035, 0.025, 0.003);
            if (value >= 20 && (i & 1) == 0) {
                level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                        x, y, z, 1, 0.035, 0.045, 0.035, 0.014);
            }
            if (value >= 55 && i == 0) {
                level.sendParticles(ParticleTypes.ELECTRIC_SPARK,
                        x, y, z, 1, 0.045, 0.065, 0.045, 0.005);
            }
            if (value >= 85 && i == count - 1) {
                level.sendParticles(ParticleTypes.SMOKE,
                        x, y, z, 1, 0.035, 0.055, 0.035, 0.003);
            }
        }

        if (value >= 75 && player.tickCount % 100 == 0) {
            level.playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_CHIME,
                    SoundSource.AMBIENT, 0.12F + value / 1200.0F, 0.55F + level.random.nextFloat() * 0.18F);
        }
    }
}
'''


# 1. Replace the player-owned counter with persistent world SavedData.
(JAVA / "SpatialInstability.java").write_text(MANAGER, encoding="utf-8")
(JAVA / "SpatialInstabilityPayload.java").unlink(missing_ok=True)

# 2. Remove the now-unneeded network packet and login sync. The value is server-side world data.
p = JAVA / "RiftLord.java"
replace_once(p,
    '            net.playToClient(SpatialInstabilityPayload.TYPE, SpatialInstabilityPayload.CODEC,\n'
    '                    (payload, ctx) -> ctx.enqueueWork(() -> Client.acceptSpatialInstability(payload.value())));',
    '')
replace_once(p,
    '        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent e) -> {\n'
    '            RiftIntro.onLogin(e.getEntity());\n'
    '            SpatialInstability.sync(e.getEntity());\n'
    '        });',
    '        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent e) -> RiftIntro.onLogin(e.getEntity()));')

# 3. Remove the percentage bar and all client-side copies of the old player counter.
p = JAVA / "Client.java"
replace_once(p,
    '    private static int spatialInstability;\n\n'
    '    static void acceptSpatialInstability(int value) {\n'
    '        spatialInstability = Math.max(0, Math.min(SpatialInstability.MAX, value));\n'
    '    }\n\n',
    '')
replace_once(p,
    '        if (!riftSet && !abyssalSet && spatialInstability <= 0) return;',
    '        if (!riftSet && !abyssalSet) return;')
client = p.read_text(encoding="utf-8")
start = client.find('        if (riftSet || abyssalSet || spatialInstability > 0) {')
if start < 0:
    raise SystemExit("Client.java: could not find spatial instability HUD block")
end = client.find('        ActiveDomain own = ACTIVE_DOMAINS.get(mc.player.getId());', start)
if end < 0:
    raise SystemExit("Client.java: could not find end of spatial instability HUD block")
client = client[:start] + client[end:]
client = client.replace('                spatialInstability = 0;\n', '')
p.write_text(client, encoding="utf-8")

# 4. Slashes and double slashes do not contribute. Other actual abilities still add one point.
p = JAVA / "Abilities.java"
replace_once(p,
    '        SpatialInstability.add(p);',
    '        if (id == 3) SpatialInstability.add(p);')
replace_once(p,
    '        FLYING.add(slash);\n        SpatialInstability.add(player);',
    '        FLYING.add(slash);')

# 5. Closing the Crimson Domain and leaving Phase no longer reduce the world value.
replace_once(p,
    '    private static void clearDomain(Domain domain) {\n'
    '        if (!domain.instabilityClosed) {\n'
    '            Player owner = domain.level.getServer().getPlayerList().getPlayer(domain.ownerId);\n'
    '            if (owner != null) SpatialInstability.riftClosed(owner);\n'
    '            else SpatialInstability.riftClosedNear(domain.level, domain.center, 64.0);\n'
    '            domain.instabilityClosed = true;\n'
    '        }\n'
    '        discardVisuals(domain.visuals);',
    '    private static void clearDomain(Domain domain) {\n        discardVisuals(domain.visuals);')
# The field was only introduced to prevent repeated deductions on Domain close.
p.write_text(p.read_text(encoding="utf-8").replace('        boolean instabilityClosed;\n', ''), encoding="utf-8")

p = JAVA / "Phase.java"
replace_once(p, '        SpatialInstability.riftClosed(p);\n', '')

# Abyssal barrier is a territory-style ability: collapsing its ring does not reduce instability.
p = JAVA / "AbyssalAbilityManager.java"
replace_once(p,
    '        for (RiftWolfRift portal : state.portals) {\n'
    '            if (portal != null && !portal.isRemoved()) {\n'
    '                SpatialInstability.riftClosed(state.owner);\n'
    '                portal.discard();\n'
    '            }\n'
    '        }',
    '        for (RiftWolfRift portal : state.portals)\n'
    '            if (portal != null && !portal.isRemoved()) portal.discard();')

# Ensure this patch did not leave any obsolete HUD or per-player persistence code behind.
checks = {
    "Client.java": ["НЕСТАБИЛЬНОСТЬ", "acceptSpatialInstability", "spatialInstability"],
    "RiftLord.java": ["SpatialInstabilityPayload", "SpatialInstability.sync"],
    "SpatialInstability.java": ["getPersistentData()", "SpatialInstabilityPayload"],
}
for filename, forbidden in checks.items():
    source = (JAVA / filename).read_text(encoding="utf-8")
    for marker in forbidden:
        if marker in source:
            raise SystemExit(f"{filename}: obsolete player-counter marker remains: {marker}")

spatial = (JAVA / "SpatialInstability.java").read_text(encoding="utf-8")
if "extends SavedData" not in spatial or "getServer().overworld()" not in spatial:
    raise SystemExit("SpatialInstability is not stored as save-wide world data")

print("Spatial instability now belongs to the whole save; HUD removed; slashes excluded; Domain/Abyssal/Phase exits no longer subtract points.")
