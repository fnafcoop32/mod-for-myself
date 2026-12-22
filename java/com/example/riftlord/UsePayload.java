package com.example.riftlord;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

public record UsePayload(int ability) implements CustomPacketPayload {
    public static final Type<UsePayload> TYPE =
            new Type<>(ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "use"));
    public static final StreamCodec<RegistryFriendlyByteBuf, UsePayload> CODEC =
            StreamCodec.composite(ByteBufCodecs.VAR_INT, UsePayload::ability, UsePayload::new);

    @Override
    public Type<UsePayload> type() { return TYPE; }
}
