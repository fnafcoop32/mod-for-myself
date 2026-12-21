package com.example.riftlord;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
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

    private static final String[] NAMES = {"slash", "double", "world", "domain"};

    // список способностей слева снизу
    private static void hud(GuiGraphics g, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.options.hideGui || !Abilities.fullSet(mc.player)) return;
        int y = g.guiHeight() - 40 - KEYS.length * 11;
        for (int i = 0; i < KEYS.length; i++) {
            Component line = Component.empty().append(KEYS[i].getTranslatedKeyMessage())
                    .append(" - ").append(Component.translatable("key.riftlord." + NAMES[i]));
            g.drawString(mc.font, line, 6, y + i * 11, 0xFFFFB040);
        }
    }

    static void init(IEventBus bus) {
        bus.addListener((RegisterGuiLayersEvent e) -> e.registerAboveAll(
                ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "abilities"), Client::hud));
        bus.addListener((RegisterKeyMappingsEvent e) -> {
            for (KeyMapping k : KEYS) e.register(k);
        });
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post e) -> {
            for (int i = 0; i < KEYS.length; i++)
                while (KEYS[i].consumeClick()) PacketDistributor.sendToServer(new UsePayload(i));
        });
    }
}
