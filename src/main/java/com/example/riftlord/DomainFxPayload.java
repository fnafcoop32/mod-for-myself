package com.example.riftlord;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

/** Syncs the third-person intro and the active arena bounds to tracking clients. */
public record DomainFxPayload(int entityId, int action,
                              double centerX, double centerY, double centerZ,
                              long serverTick) implements CustomPacketPayload {
    public static final Type<DomainFxPayload> TYPE =
            new Type<>(ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "domain_fx"));

    public static final StreamCodec<RegistryFriendlyByteBuf, DomainFxPayload> CODEC = StreamCodec.of(
            (buf, value) -> {
                buf.writeVarInt(value.entityId());
                buf.writeVarInt(value.action());
                buf.writeDouble(value.centerX());
                buf.writeDouble(value.centerY());
                buf.writeDouble(value.centerZ());
                buf.writeLong(value.serverTick());
            },
            buf -> new DomainFxPayload(buf.readVarInt(), buf.readVarInt(),
                    buf.readDouble(), buf.readDouble(), buf.readDouble(), buf.readLong()));

    @Override
    public Type<DomainFxPayload> type() { return TYPE; }
}
