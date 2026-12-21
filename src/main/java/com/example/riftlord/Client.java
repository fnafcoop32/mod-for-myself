package com.example.riftlord;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.KeyMapping;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.network.PacketDistributor;

final class Client {
    private static final KeyMapping[] KEYS = {
            key("slash", InputConstants.KEY_R), key("double", InputConstants.KEY_G),
            key("world", InputConstants.KEY_V), key("domain", InputConstants.KEY_B)};

    private static KeyMapping key(String name, int code) {
        return new KeyMapping("key.riftlord." + name, code, "key.categories.riftlord");
    }

    static void init(IEventBus bus) {
        bus.addListener((RegisterKeyMappingsEvent e) -> {
            for (KeyMapping k : KEYS) e.register(k);
        });
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post e) -> {
            for (int i = 0; i < KEYS.length; i++)
                while (KEYS[i].consumeClick()) PacketDistributor.sendToServer(new UsePayload(i));
        });
    }
}
