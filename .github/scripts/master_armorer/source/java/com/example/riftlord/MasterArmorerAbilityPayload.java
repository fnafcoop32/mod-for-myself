package com.example.riftlord;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

/** Server-authoritative controls for the Master Armorer set. */
public record MasterArmorerAbilityPayload(int action, int slot, int session) implements CustomPacketPayload {
    public static final Type<MasterArmorerAbilityPayload> TYPE =
            new Type<>(ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "master_armorer"));
    public static final StreamCodec<RegistryFriendlyByteBuf, MasterArmorerAbilityPayload> CODEC =
            StreamCodec.composite(
                    ByteBufCodecs.VAR_INT, MasterArmorerAbilityPayload::action,
                    ByteBufCodecs.VAR_INT, MasterArmorerAbilityPayload::slot,
                    ByteBufCodecs.VAR_INT, MasterArmorerAbilityPayload::session,
                    MasterArmorerAbilityPayload::new);

    @Override public Type<MasterArmorerAbilityPayload> type() { return TYPE; }
}
