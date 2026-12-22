package com.example.riftlord;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.phys.Vec3;

/** Небольшой эффект разреза от обычного удара рукой. */
public record MeleeSlashPayload(Vec3 center, Vec3 direction) implements CustomPacketPayload {
    public static final Type<MeleeSlashPayload> TYPE =
            new Type<>(ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "melee_slash"));
    public static final StreamCodec<RegistryFriendlyByteBuf, MeleeSlashPayload> CODEC = StreamCodec.of(
            (b, p) -> { b.writeVec3(p.center); b.writeVec3(p.direction); },
            b -> new MeleeSlashPayload(b.readVec3(), b.readVec3()));

    @Override public Type<MeleeSlashPayload> type() { return TYPE; }
}
