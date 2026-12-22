package com.example.riftlord;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.phys.Vec3;

/** state: 0 конец, 1 разлом открывается, 2 игрок внутри, 3 выход. */
public record PhasePayload(int entityId, int state, int ticksLeft, Vec3 rift, float yaw) implements CustomPacketPayload {
    public static final Type<PhasePayload> TYPE =
            new Type<>(ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "phase"));
    public static final StreamCodec<RegistryFriendlyByteBuf, PhasePayload> CODEC = StreamCodec.of(
            (b, p) -> {
                b.writeVarInt(p.entityId); b.writeVarInt(p.state); b.writeVarInt(p.ticksLeft);
                b.writeVec3(p.rift); b.writeFloat(p.yaw);
            },
            b -> new PhasePayload(b.readVarInt(), b.readVarInt(), b.readVarInt(), b.readVec3(), b.readFloat()));

    @Override
    public Type<PhasePayload> type() { return TYPE; }
}
