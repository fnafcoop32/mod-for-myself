package com.example.riftlord;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.phys.Vec3;

public record FxPayload(Vec3 start, Vec3 dir, float range, int tilt, boolean big) implements CustomPacketPayload {
    public static final Type<FxPayload> TYPE =
            new Type<>(ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "fx"));
    public static final StreamCodec<RegistryFriendlyByteBuf, FxPayload> CODEC = StreamCodec.of(
            (b, p) -> {
                b.writeVec3(p.start); b.writeVec3(p.dir);
                b.writeFloat(p.range); b.writeInt(p.tilt); b.writeBoolean(p.big);
            },
            b -> new FxPayload(b.readVec3(), b.readVec3(), b.readFloat(), b.readInt(), b.readBoolean()));

    @Override
    public Type<FxPayload> type() { return TYPE; }
}
