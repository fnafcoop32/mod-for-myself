package com.example.riftlord;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

/** Синхронизация коротких анимаций игрока для всех клиентов рядом. */
public record PosePayload(int entityId, int animation, long serverTick) implements CustomPacketPayload {
    public static final Type<PosePayload> TYPE =
            new Type<>(ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "pose"));
    public static final StreamCodec<RegistryFriendlyByteBuf, PosePayload> CODEC = StreamCodec.of(
            (b, p) -> { b.writeVarInt(p.entityId); b.writeVarInt(p.animation); b.writeLong(p.serverTick); },
            b -> new PosePayload(b.readVarInt(), b.readVarInt(), b.readLong()));

    @Override public Type<PosePayload> type() { return TYPE; }
}
