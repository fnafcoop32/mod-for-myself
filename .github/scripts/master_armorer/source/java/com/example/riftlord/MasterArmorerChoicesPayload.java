package com.example.riftlord;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

/** Carries four server-selected registry IDs to the client-side weapon picker. */
public record MasterArmorerChoicesPayload(int session, String first, String second,
                                          String third, String fourth) implements CustomPacketPayload {
    public static final Type<MasterArmorerChoicesPayload> TYPE =
            new Type<>(ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "master_armorer_choices"));
    public static final StreamCodec<RegistryFriendlyByteBuf, MasterArmorerChoicesPayload> CODEC =
            StreamCodec.of(
                    (buf, value) -> {
                        buf.writeVarInt(value.session());
                        buf.writeUtf(value.first(), 256);
                        buf.writeUtf(value.second(), 256);
                        buf.writeUtf(value.third(), 256);
                        buf.writeUtf(value.fourth(), 256);
                    },
                    buf -> new MasterArmorerChoicesPayload(buf.readVarInt(), buf.readUtf(256),
                            buf.readUtf(256), buf.readUtf(256), buf.readUtf(256)));

    @Override public Type<MasterArmorerChoicesPayload> type() { return TYPE; }
}
