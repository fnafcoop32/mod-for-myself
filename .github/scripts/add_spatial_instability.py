#!/usr/bin/env python3
"""Install the persistent Rift Lord spatial-instability mechanic into generated sources."""
from pathlib import Path
import argparse

PAYLOAD = r'''package com.example.riftlord;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

public record SpatialInstabilityPayload(int value) implements CustomPacketPayload {
    public static final Type<SpatialInstabilityPayload> TYPE =
            new Type<>(ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "spatial_instability"));
    public static final StreamCodec<RegistryFriendlyByteBuf, SpatialInstabilityPayload> CODEC =
            StreamCodec.composite(ByteBufCodecs.VAR_INT, SpatialInstabilityPayload::value,
                    SpatialInstabilityPayload::new);

    @Override public Type<SpatialInstabilityPayload> type() { return TYPE; }
}
'''

MANAGER = r'''package com.example.riftlord;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.network.PacketDistributor;

/** Persistent, purely visual feedback for repeated manipulation of space. */
final class SpatialInstability {
    static final int MAX = 100;
    private static final String DATA_KEY = "riftlord_spatial_instability";

    private SpatialInstability() {}

    static int get(Player player) {
        return Math.max(0, Math.min(MAX, player.getPersistentData().getInt(DATA_KEY)));
    }

    static void add(Player player) {
        change(player, 1);
    }

    static void riftClosed(Player player) {
        change(player, -2);
    }

    private static void change(Player player, int amount) {
        if (player == null || player.level().isClientSide) return;
        int old = get(player);
        int value = Math.max(0, Math.min(MAX, old + amount));
        if (value == old) return;
        player.getPersistentData().putInt(DATA_KEY, value);
        sync(player);
    }

    static void sync(Player player) {
        if (player instanceof ServerPlayer serverPlayer) {
            PacketDistributor.sendToPlayer(serverPlayer, new SpatialInstabilityPayload(get(player)));
        }
    }

    /** Nearby natural rifts calm the closest observer when they collapse on their own. */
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

    static void tick(Player player) {
        if (!(player.level() instanceof ServerLevel level) || !player.isAlive()) return;
        int value = get(player);
        if (player.tickCount % 40 == 0) sync(player);
        if (value <= 0) return;

        int interval = value >= 80 ? 7 : value >= 60 ? 10 : value >= 40 ? 15 : value >= 20 ? 23 : 38;
        if (player.tickCount % interval != 0) return;

        int count = value >= 80 ? 5 : value >= 60 ? 4 : value >= 40 ? 3 : value >= 20 ? 2 : 1;
        double radius = 0.38 + value / 240.0;
        for (int i = 0; i < count; i++) {
            double angle = level.random.nextDouble() * Math.PI * 2.0;
            double x = player.getX() + Math.cos(angle) * radius;
            double y = player.getY() + 0.25 + level.random.nextDouble() * Math.max(0.5, player.getBbHeight() - 0.3);
            double z = player.getZ() + Math.sin(angle) * radius;
            level.sendParticles(CrimsonDimension.scarletDust(0.65F + value / 110.0F),
                    x, y, z, 1, 0.015, 0.025, 0.015, 0.002);
            if (value >= 20 && (i & 1) == 0) {
                level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                        x, y, z, 1, 0.025, 0.035, 0.025, 0.012);
            }
            if (value >= 55 && i == 0) {
                level.sendParticles(ParticleTypes.ELECTRIC_SPARK,
                        x, y, z, 1, 0.035, 0.055, 0.035, 0.004);
            }
            if (value >= 85 && i == count - 1) {
                level.sendParticles(ParticleTypes.SMOKE,
                        x, y, z, 1, 0.025, 0.04, 0.025, 0.002);
            }
        }

        // At high instability, a quiet crystalline crack occasionally punctuates the visual noise.
        if (value >= 75 && player.tickCount % 100 == 0) {
            level.playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_CHIME,
                    SoundSource.AMBIENT, 0.12F + value / 1200.0F, 0.55F + level.random.nextFloat() * 0.18F);
        }
    }
}
'''


def replace_once(path: Path, old: str, new: str) -> None:
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected one anchor, found {count}: {old[:120]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


def apply(root: Path) -> None:
    java = root / "main/java/com/example/riftlord"
    required = ["RiftLord.java", "Abilities.java", "Phase.java", "AbyssalAbilityManager.java",
                "RiftArenaManager.java", "RiftWolfSummoning.java", "RiftWolfRift.java",
                "RiftStaff.java", "RiftKunaiManager.java", "Client.java"]
    missing = [name for name in required if not (java / name).is_file()]
    if missing:
        raise SystemExit(f"Spatial instability patch: missing generated sources: {missing}")

    payload_path = java / "SpatialInstabilityPayload.java"
    manager_path = java / "SpatialInstability.java"
    if payload_path.exists() and payload_path.read_text(encoding="utf-8") != PAYLOAD:
        raise SystemExit(f"Refusing to overwrite customized {payload_path}")
    if manager_path.exists() and manager_path.read_text(encoding="utf-8") != MANAGER:
        raise SystemExit(f"Refusing to overwrite customized {manager_path}")
    payload_path.write_text(PAYLOAD, encoding="utf-8")
    manager_path.write_text(MANAGER, encoding="utf-8")

    p = java / "RiftLord.java"
    replace_once(p,
        '            net.playToClient(PhasePayload.TYPE, PhasePayload.CODEC,\n                    (payload, ctx) -> ctx.enqueueWork(() -> PhaseClient.accept(payload)));',
        '            net.playToClient(PhasePayload.TYPE, PhasePayload.CODEC,\n                    (payload, ctx) -> ctx.enqueueWork(() -> PhaseClient.accept(payload)));\n'
        '            net.playToClient(SpatialInstabilityPayload.TYPE, SpatialInstabilityPayload.CODEC,\n'
        '                    (payload, ctx) -> ctx.enqueueWork(() -> Client.acceptSpatialInstability(payload.value())));')
    replace_once(p,
        '            Abilities.tick(e.getEntity());\n            AbyssalAbilityManager.tick(e.getEntity());',
        '            Abilities.tick(e.getEntity());\n            AbyssalAbilityManager.tick(e.getEntity());\n'
        '            SpatialInstability.tick(e.getEntity());')
    replace_once(p,
        '        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent e) -> RiftIntro.onLogin(e.getEntity()));',
        '        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent e) -> {\n'
        '            RiftIntro.onLogin(e.getEntity());\n'
        '            SpatialInstability.sync(e.getEntity());\n'
        '        });')

    p = java / "Abilities.java"
    replace_once(p,
        '        ready[id] = now + (RiftGear.has(p, RiftLord.RIFT_WEAVE.get()) ? COOLDOWN[id] * 3L / 4 : COOLDOWN[id]);',
        '        ready[id] = now + (RiftGear.has(p, RiftLord.RIFT_WEAVE.get()) ? COOLDOWN[id] * 3L / 4 : COOLDOWN[id]);\n'
        '        SpatialInstability.add(p);')
    replace_once(p,
        '        SCYTHE_PULLS.add(pull);',
        '        SCYTHE_PULLS.add(pull);\n        SpatialInstability.add(player);')
    replace_once(p,
        '        FLYING.add(slash);',
        '        FLYING.add(slash);\n        SpatialInstability.add(player);')
    replace_once(p,
        '    private static void cancelScythePull(ScythePull pull) {\n'
        '        if (pull.scythe != null && !pull.scythe.isRemoved()) pull.scythe.discard();\n'
        '        releaseScytheVictim(pull, false);\n'
        '        syncAllScytheRifts(pull, false);\n'
        '    }',
        '    private static void cancelScythePull(ScythePull pull) {\n'
        '        if (pull.scythe != null && !pull.scythe.isRemoved()) pull.scythe.discard();\n'
        '        releaseScytheVictim(pull, false);\n'
        '        syncAllScytheRifts(pull, false);\n'
        '    }')
    replace_once(p,
        '                    syncAllScytheRifts(pull, false);\n                    iterator.remove();',
        '                    syncAllScytheRifts(pull, false);\n'
        '                    iterator.remove();')

    p = java / "Abilities.java"
    replace_once(p,
        '        final int rearRiftId;\n',
        '        final int rearRiftId;\n        final Set<Integer> openRifts = new HashSet<>();\n')
    replace_once(p,
        '        float widthScale = (float) Math.max(0.42, Math.min(2.4, fullWidth / 1.9));',
        '        if (open) pull.openRifts.add(id);\n'
        '        else if (pull.openRifts.remove(id)) SpatialInstability.riftClosed(pull.owner);\n'
        '        float widthScale = (float) Math.max(0.42, Math.min(2.4, fullWidth / 1.9));')

    p = java / "Abilities.java"
    replace_once(p,
        '        boolean collapsing;\n',
        '        boolean collapsing;\n        boolean instabilityClosed;\n')
    replace_once(p,
        '    private static void clearDomain(Domain domain) {\n        discardVisuals(domain.visuals);',
        '    private static void clearDomain(Domain domain) {\n'
        '        if (!domain.instabilityClosed) {\n'
        '            Player owner = domain.level.getServer().getPlayerList().getPlayer(domain.ownerId);\n'
        '            if (owner != null) SpatialInstability.riftClosed(owner);\n'
        '            else SpatialInstability.riftClosedNear(domain.level, domain.center, 64.0);\n'
        '            domain.instabilityClosed = true;\n'
        '        }\n'
        '        discardVisuals(domain.visuals);')

    p = java / "Phase.java"
    replace_once(p,
        '        STATES.put(p.getUUID(), s);\n        Abilities.playPose(p, 5);',
        '        STATES.put(p.getUUID(), s);\n        SpatialInstability.add(p);\n        Abilities.playPose(p, 5);')
    replace_once(p,
        '        if (state == null) return;\n        restorePhaseFlight(p, state);',
        '        if (state == null) return;\n        SpatialInstability.riftClosed(p);\n        restorePhaseFlight(p, state);')

    p = java / "AbyssalAbilityManager.java"
    replace_once(p,
        '        ACTIVE.put(owner.getUUID(), state);',
        '        ACTIVE.put(owner.getUUID(), state);\n        SpatialInstability.add(owner);')
    replace_once(p,
        '        for (RiftWolfRift portal : state.portals) {\n'
        '            if (portal == null) {\n'
        '                finish(state, "Не удалось сомкнуть барьер разломов.");\n'
        '                return;\n'
        '            }\n'
        '        }',
        '        for (RiftWolfRift portal : state.portals) {\n'
        '            if (portal == null) {\n'
        '                finish(state, "Не удалось сомкнуть барьер разломов.");\n'
        '                return;\n'
        '            }\n'
        '        }')
    replace_once(p,
        '        for (RiftWolfRift portal : state.portals) if (portal != null && !portal.isRemoved()) portal.discard();',
        '        for (RiftWolfRift portal : state.portals) {\n'
        '            if (portal != null && !portal.isRemoved()) {\n'
        '                SpatialInstability.riftClosed(state.owner);\n'
        '                portal.discard();\n'
        '            }\n'
        '        }')

    p = java / "RiftArenaManager.java"
    replace_once(p,
        '        final boolean dangerous;\n\n'
        '        PortalRecord(ServerLevel level, BlockPos base, Direction facing, long expiresAt, boolean dangerous) {',
        '        final boolean dangerous;\n'
        '        boolean closed;\n\n'
        '        PortalRecord(ServerLevel level, BlockPos base, Direction facing, long expiresAt, boolean dangerous) {')
    old = '''    private static void clearPortalCells(ServerLevel level, BlockPos base, Direction facing) {
        Direction right = facing.getClockWise();
        for (int dx = -1; dx <= 1; dx++) {
            for (int dy = 0; dy <= 2; dy++) {
                BlockPos pos = base.relative(right, dx).above(dy);
                if (level.getBlockState(pos).is(RiftLord.RIFT_PORTAL.get())) {
                    level.setBlock(pos, Blocks.AIR.defaultBlockState(), 3);
                }
            }
        }
    }'''
    new = '''    private static void clearPortalCells(ServerLevel level, BlockPos base, Direction facing) {
        clearPortalCells(level, base, facing, null);
    }

    private static void clearPortalCells(ServerLevel level, BlockPos base, Direction facing, Player beneficiary) {
        Direction right = facing.getClockWise();
        boolean removed = false;
        for (int dx = -1; dx <= 1; dx++) {
            for (int dy = 0; dy <= 2; dy++) {
                BlockPos pos = base.relative(right, dx).above(dy);
                if (level.getBlockState(pos).is(RiftLord.RIFT_PORTAL.get())) {
                    level.setBlock(pos, Blocks.AIR.defaultBlockState(), 3);
                    removed = true;
                }
            }
        }
        if (removed && beneficiary != null) SpatialInstability.riftClosed(beneficiary);
    }'''
    replace_once(p, old, new)
    old = '''    private static void clearPortal(PortalRecord record) {
        if (record.level.hasChunkAt(record.base)) RiftSounds.play(record.level, record.base,
                RiftSounds.RIFT_CLOSE, SoundSource.AMBIENT, 0.64F, 0.92F);
        for (long key : record.blockKeys) {
            BlockPos pos = BlockPos.of(key);
            PORTAL_BLOCKS.remove(key);
            if (record.level.getBlockState(pos).is(RiftLord.RIFT_PORTAL.get())) {
                record.level.setBlock(pos, Blocks.AIR.defaultBlockState(), 3);
            }
        }
    }'''
    new = '''    private static void clearPortal(PortalRecord record) {
        clearPortal(record, null);
    }

    private static void clearPortal(PortalRecord record, ServerPlayer beneficiary) {
        if (record.closed) return;
        record.closed = true;
        if (record.level.hasChunkAt(record.base)) RiftSounds.play(record.level, record.base,
                RiftSounds.RIFT_CLOSE, SoundSource.AMBIENT, 0.64F, 0.92F);
        boolean removed = false;
        for (long key : record.blockKeys) {
            BlockPos pos = BlockPos.of(key);
            PORTAL_BLOCKS.remove(key);
            if (record.level.getBlockState(pos).is(RiftLord.RIFT_PORTAL.get())) {
                record.level.setBlock(pos, Blocks.AIR.defaultBlockState(), 3);
                removed = true;
            }
        }
        if (removed) {
            if (beneficiary != null) SpatialInstability.riftClosed(beneficiary);
            else SpatialInstability.riftClosedNear(record.level, Vec3.atCenterOf(record.base), 64.0);
        }
    }'''
    replace_once(p, old, new)
    replace_once(p,
        '        clearPortal(source);\n        BlockPos center = arenaCenter(player.getUUID());',
        '        clearPortal(source, player);\n        BlockPos center = arenaCenter(player.getUUID());')
    replace_once(p,
        '            if (run.exitPortalBase != null) clearPortalCells(run.arena, run.exitPortalBase, run.exitFacing, player);\n'
        '        } else {\n            destination = overworld.getSharedSpawnPos();',
        '            if (run.exitPortalBase != null) clearPortalCells(run.arena, run.exitPortalBase, run.exitFacing, player);\n'
        '        } else {\n            destination = overworld.getSharedSpawnPos();')

    p = java / "RiftWolfRift.java"
    replace_once(p,
        '    private static final EntityDataAccessor<Boolean> PORTAL_SELECTED =\n'
        '            SynchedEntityData.defineId(RiftWolfRift.class, EntityDataSerializers.BOOLEAN);',
        '    private static final EntityDataAccessor<Boolean> PORTAL_SELECTED =\n'
        '            SynchedEntityData.defineId(RiftWolfRift.class, EntityDataSerializers.BOOLEAN);\n'
        '    private static final EntityDataAccessor<Integer> INSTABILITY_OWNER =\n'
        '            SynchedEntityData.defineId(RiftWolfRift.class, EntityDataSerializers.INT);')
    replace_once(p,
        '        builder.define(PORTAL_SELECTED, false);',
        '        builder.define(PORTAL_SELECTED, false);\n        builder.define(INSTABILITY_OWNER, -1);')
    replace_once(p,
        '    boolean isPortalSelected() { return entityData.get(PORTAL_SELECTED); }',
        '    boolean isPortalSelected() { return entityData.get(PORTAL_SELECTED); }\n'
        '    void setInstabilityOwner(int entityId) { entityData.set(INSTABILITY_OWNER, entityId); }')
    replace_once(p,
        '        if (!level().isClientSide && tickCount >= getLifetime()) discard();',
        '        if (!level().isClientSide && tickCount >= getLifetime()) {\n'
        '            int ownerId = entityData.get(INSTABILITY_OWNER);\n'
        '            if (ownerId >= 0 && level().getEntity(ownerId) instanceof net.minecraft.world.entity.player.Player owner) {\n'
        '                SpatialInstability.riftClosed(owner);\n'
        '                entityData.set(INSTABILITY_OWNER, -1);\n'
        '            }\n'
        '            discard();\n'
        '        }')

    p = java / "RiftWolfSummoning.java"
    replace_once(p,
        '        portal.setVisualType(RiftWolfRift.TYPE_RIFT);\n        portal.setLifetime(66);',
        '        portal.setVisualType(RiftWolfRift.TYPE_RIFT);\n'
        '        portal.setInstabilityOwner(owner.getId());\n'
        '        portal.setLifetime(66);')
    replace_once(p,
        '        level.addFreshEntity(portal);\n\n        PENDING.add(new Pending(level, pos, owner.getUUID(), level.getGameTime()));',
        '        if (!level.addFreshEntity(portal)) {\n'
        '            tag.remove(OWNER_LOCK_KEY);\n'
        '            return false;\n'
        '        }\n'
        '        SpatialInstability.add(owner);\n\n'
        '        PENDING.add(new Pending(level, pos, owner.getUUID(), level.getGameTime()));')
    replace_once(p,
        '        portal.setVisualType(RiftWolfRift.TYPE_RIFT);\n        portal.setLifetime(54);',
        '        portal.setVisualType(RiftWolfRift.TYPE_RIFT);\n'
        '        ServerPlayer owner = level.getServer().getPlayerList().getPlayer(wolf.getOwnerUUID());\n'
        '        if (owner != null) portal.setInstabilityOwner(owner.getId());\n'
        '        portal.setLifetime(54);')
    replace_once(p,
        '        level.addFreshEntity(portal);\n\n        wolf.beginRecall();',
        '        if (!level.addFreshEntity(portal)) return false;\n'
        '        if (owner != null) SpatialInstability.add(owner);\n\n'
        '        wolf.beginRecall();')

    p = java / "RiftStaff.java"
    replace_once(p,
        '        if (!storm.owner.isAlive() || storm.owner.level() != storm.level) return true;',
        '        if (!storm.owner.isAlive() || storm.owner.level() != storm.level) {\n'
        '            if (!storm.instabilityClosed) {\n'
        '                SpatialInstability.riftClosed(storm.owner);\n'
        '                storm.instabilityClosed = true;\n'
        '            }\n'
        '            return true;\n'
        '        }')
    replace_once(p,
        '        final List<Spear> spears = new ArrayList<>();',
        '        final List<Spear> spears = new ArrayList<>();\n        boolean instabilityClosed;')
    replace_once(p,
        '            STORMS.add(storm);',
        '            STORMS.add(storm);\n            SpatialInstability.add(player);')
    replace_once(p,
        '        return storm.age >= DURATION && storm.spears.isEmpty();',
        '        boolean finished = storm.age >= DURATION && storm.spears.isEmpty();\n'
        '        if (finished && !storm.instabilityClosed) {\n'
        '            SpatialInstability.riftClosed(storm.owner);\n'
        '            storm.instabilityClosed = true;\n'
        '        }\n'
        '        return finished;')

    p = java / "RiftKunaiManager.java"
    replace_once(p,
        '            player.displayClientMessage(Component.translatable("message.riftlord.kunai_returned"), true);',
        '            SpatialInstability.add(player);\n'
        '            player.displayClientMessage(Component.translatable("message.riftlord.kunai_returned"), true);')
    replace_once(p,
        '            FLIGHT_UNTIL.put(id, Long.MAX_VALUE);\n            Abilities.playPose(player, 1);',
        '            FLIGHT_UNTIL.put(id, Long.MAX_VALUE);\n'
        '            SpatialInstability.add(player);\n'
        '            Abilities.playPose(player, 1);')

    p = java / "Client.java"
    replace_once(p,
        '    private static final Map<Integer, ActiveDomain> ACTIVE_DOMAINS = new HashMap<>();',
        '    private static final Map<Integer, ActiveDomain> ACTIVE_DOMAINS = new HashMap<>();\n'
        '    private static int spatialInstability;\n\n'
        '    static void acceptSpatialInstability(int value) {\n'
        '        spatialInstability = Math.max(0, Math.min(SpatialInstability.MAX, value));\n'
        '    }')
    replace_once(p,
        '        if (!riftSet && !abyssalSet) return;',
        '        if (!riftSet && !abyssalSet && spatialInstability <= 0) return;')
    replace_once(p,
        '        g.pose().popPose();\n        ActiveDomain own = ACTIVE_DOMAINS.get(mc.player.getId());',
        '        g.pose().popPose();\n'
        '        if (riftSet || abyssalSet || spatialInstability > 0) {\n'
        '            int barWidth = 110;\n'
        '            int x = g.guiWidth() / 2 - barWidth / 2;\n'
        '            int y = g.guiHeight() - 39;\n'
        '            int filled = barWidth * spatialInstability / SpatialInstability.MAX;\n'
        '            int color = spatialInstability >= 80 ? 0xFFFF6578\n'
        '                    : spatialInstability >= 55 ? 0xFFE13A4F\n'
        '                    : spatialInstability >= 25 ? 0xFFC52A3E : 0xFF963044;\n'
        '            g.drawCenteredString(mc.font, Component.literal("НЕСТАБИЛЬНОСТЬ  " + spatialInstability + "%"),\n'
        '                    g.guiWidth() / 2, y - 10, color);\n'
        '            g.fill(x, y, x + barWidth, y + 4, 0xAA08070A);\n'
        '            if (filled > 0) g.fill(x, y, x + filled, y + 4, color);\n'
        '            for (int segment = 1; segment < 10; segment++) {\n'
        '                int sx = x + segment * barWidth / 10;\n'
        '                g.fill(sx, y, sx + 1, y + 4, 0xA9000000);\n'
        '            }\n'
        '        }\n'
        '        ActiveDomain own = ACTIVE_DOMAINS.get(mc.player.getId());')
    replace_once(p,
        '            if (mc.level == null) {\n                DOMAIN_ANIMATIONS.clear();',
        '            if (mc.level == null) {\n                spatialInstability = 0;\n                DOMAIN_ANIMATIONS.clear();')

    print(f"Installed spatial instability system into {root}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="src", help="source root containing main/java")
    args = parser.parse_args()
    apply(Path(args.root))