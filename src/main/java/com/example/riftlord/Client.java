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
        int y = g.guiHeight() - 2 - KEYS.length * 10;
        for (int i = 0; i < KEYS.length; i++) {
            Component line = Component.empty().append(KEYS[i].getTranslatedKeyMessage())
                    .append(" - ").append(Component.translatable("key.riftlord." + NAMES[i]));
            g.drawString(mc.font, line, 2, y + i * 10, 0xFFFFB040);
        }
    }

    private static final int CHARGE = 30; // 1,5 секунды
    private static int held;

    private static void charge() {
        var player = Minecraft.getInstance().player;
        if (player == null || !KEYS[2].isDown() || !Abilities.fullSet(player)) { held = 0; return; }
        if (held > CHARGE) return; // чтобы повторить, отпустите кнопку
        held++;
        int bars = held * 10 / CHARGE;
        player.displayClientMessage(Component.literal("|".repeat(bars) + ".".repeat(10 - bars)), true);
        if (held == CHARGE) {
            PacketDistributor.sendToServer(new UsePayload(2));
            held++;
        }
    }

    static void init(IEventBus bus) {
        NeoForge.EVENT_BUS.addListener(SlashFx::render);
        bus.addListener((RegisterGuiLayersEvent e) -> e.registerAboveAll(
                ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "abilities"), Client::hud));
        bus.addListener((RegisterKeyMappingsEvent e) -> {
            for (KeyMapping k : KEYS) e.register(k);
        });
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post e) -> {
            for (int i = 0; i < KEYS.length; i++)
                while (KEYS[i].consumeClick())
                    if (i != 2) PacketDistributor.sendToServer(new UsePayload(i));
            charge();
        });
    }
}
