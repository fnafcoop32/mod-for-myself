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
        // Нарастающее красно-чёрное кольцо энергии вокруг руки во время зарядки.
        var level = player.level();
        var eye = player.getEyePosition();
        var look = player.getLookAngle();
        var right = net.minecraft.world.phys.Vec3.directionFromRotation(0, player.getYRot() + 90);
        var hand = eye.add(look.scale(0.48)).add(right.scale(0.38)).add(0, -0.32, 0);
        double radius = 0.18 + 0.42 * held / (double) CHARGE;
        for (int i = 0; i < 10; i++) {
            double a = i * Math.PI / 5 + held * 0.22;
            double x = hand.x + Math.cos(a) * radius;
            double y = hand.y + Math.sin(a) * radius;
            double z = hand.z + Math.sin(a * 1.7) * radius * 0.35;
            level.addParticle(net.minecraft.core.particles.ParticleTypes.SOUL_FIRE_FLAME, x, y, z, 0, 0.015, 0);
            if (i % 2 == 0)
                level.addParticle(net.minecraft.core.particles.ParticleTypes.PORTAL, x, y, z, 0, 0.025, 0);
        }
        if (held % 5 == 0) {
            level.addParticle(net.minecraft.core.particles.ParticleTypes.FLASH, hand.x, hand.y, hand.z, 0, 0, 0);
            level.addParticle(net.minecraft.core.particles.ParticleTypes.CRIT, hand.x, hand.y, hand.z, 0.12, 0.12, 0.12);
        }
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
