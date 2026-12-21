package com.example.riftlord;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.RenderPlayerEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.network.PacketDistributor;
import java.util.HashMap;
import java.util.Map;

final class Client {
    private record DomainAnimation(long startTick) {}
    private record ActiveDomain(Vec3 center, ResourceLocation dimension, long lastSeenTick) {}
    private static final Map<Integer, DomainAnimation> DOMAIN_ANIMATIONS = new HashMap<>();
    private static final Map<Integer, ActiveDomain> ACTIVE_DOMAINS = new HashMap<>();

    static void domainFx(DomainFxPayload payload) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;
        Vec3 center = new Vec3(payload.centerX(), payload.centerY(), payload.centerZ());
        switch (payload.action()) {
            case 0 -> DOMAIN_ANIMATIONS.put(payload.entityId(), new DomainAnimation(mc.level.getGameTime()));
            case 1 -> DOMAIN_ANIMATIONS.remove(payload.entityId());
            case 2 -> {
                DOMAIN_ANIMATIONS.remove(payload.entityId());
                ACTIVE_DOMAINS.put(payload.entityId(), new ActiveDomain(center,
                        mc.level.dimension().location(), mc.level.getGameTime()));
            }
            case 3 -> {
                DOMAIN_ANIMATIONS.remove(payload.entityId());
                ACTIVE_DOMAINS.remove(payload.entityId());
            }
            default -> { }
        }
    }

    /** Deep black-crimson fog while the camera is inside a synchronized arena. */
    private static void darkenDomainFog(ViewportEvent.ComputeFogColor event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) return;
        Vec3 cameraPosition = event.getCamera().getPosition();
        for (ActiveDomain active : ACTIVE_DOMAINS.values()) {
            if (active.dimension().equals(mc.level.dimension().location())
                    && mc.level.getGameTime() - active.lastSeenTick() <= 80L
                    && cameraPosition.distanceToSqr(active.center())
                    <= CrimsonDimension.RADIUS * CrimsonDimension.RADIUS) {
                event.setRed(event.getRed() * 0.12f + 0.055f);
                event.setGreen(event.getGreen() * 0.035f + 0.002f);
                event.setBlue(event.getBlue() * 0.035f + 0.004f);
                return;
            }
        }
    }

    private static float animationTickForLocalPlayer(double partialTick) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) return -1.0f;
        DomainAnimation animation = DOMAIN_ANIMATIONS.get(mc.player.getId());
        if (animation == null) return -1.0f;
        return (float) (mc.level.getGameTime() - animation.startTick()) + (float) partialTick;
    }

    private static void animateCamera(ViewportEvent.ComputeCameraAngles event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.options.getCameraType().isFirstPerson()) return;
        float tick = animationTickForLocalPlayer(event.getPartialTick());
        if (tick < 0.0f || tick >= 80.0f) return;
        // A restrained shake is concentrated at the final seal, not throughout the scene.
        float strength = smooth((tick - 73.0f) / 7.0f);
        if (strength <= 0.0f) return;
        float wave = (float) Math.sin(tick * 2.35f);
        event.setYaw(event.getYaw() + wave * 0.65f * strength);
        event.setPitch(event.getPitch() + (float) Math.cos(tick * 1.85f) * 0.45f * strength);
        event.setRoll(event.getRoll() + wave * 0.20f * strength);
    }

    private static void zoomCamera(ViewportEvent.ComputeFov event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.options.getCameraType().isFirstPerson()) return;
        float tick = animationTickForLocalPlayer(event.getPartialTick());
        if (tick < 0.0f || tick >= 80.0f) return;
        float approach = smooth(tick / 25.0f);
        float release = 1.0f - smooth((tick - 55.0f) / 25.0f);
        float amount = Math.min(approach, release);
        // Narrow FOV by up to 7% during the buildup, then return to the user's setting.
        event.setFOV(event.getFOV() * (1.0 - 0.07 * amount));
    }

    private static float smooth(float value) {
        float x = Math.max(0.0f, Math.min(1.0f, value));
        return x * x * (3.0f - 2.0f * x);
    }

    /** The server packet starts this pose on every tracking client, including the caster in third person. */
    private static void animatePlayer(RenderPlayerEvent.Pre event) {
        Player player = event.getEntity();
        DomainAnimation animation = DOMAIN_ANIMATIONS.get(player.getId());
        Minecraft mc = Minecraft.getInstance();
        if (animation == null || mc.level == null) return;

        float tick = (float) (mc.level.getGameTime() - animation.startTick()) + event.getPartialTick();
        if (tick >= 80.0f) {
            DOMAIN_ANIMATIONS.remove(player.getId());
            return;
        }

        PlayerModel<?> model = event.getRenderer().getModel();
        float rightX;
        float leftX;
        float rightY;
        float leftY;
        float bodyX = 0.0f;

        if (tick < 20.0f) {
            // Phase 1: gather energy above both hands.
            float p = smooth(tick / 20.0f);
            rightX = leftX = -2.72f * p;
            rightY = -0.12f;
            leftY = 0.12f;
            bodyX = -0.10f * p;
        } else if (tick < 40.0f) {
            // Phase 2: spread the arms; the server emits the expanding ground fracture.
            float p = smooth((tick - 20.0f) / 20.0f);
            rightX = leftX = -2.72f + 1.18f * p;
            rightY = -0.12f - 0.78f * p;
            leftY = 0.12f + 0.78f * p;
            bodyX = -0.10f + 0.16f * p;
        } else if (tick < 60.0f) {
            // Phase 3: lift the hands as the black dome and islands rise.
            float p = smooth((tick - 40.0f) / 20.0f);
            rightX = leftX = -1.54f - 0.95f * p;
            rightY = -0.90f + 0.20f * p;
            leftY = 0.90f - 0.20f * p;
            bodyX = 0.06f - 0.13f * p;
        } else {
            // Phase 4: pull both hands together to seal the territory.
            float p = smooth((tick - 60.0f) / 20.0f);
            rightX = leftX = -2.49f - 0.18f * p;
            rightY = -0.70f + 0.58f * p;
            leftY = 0.70f - 0.58f * p;
            bodyX = -0.07f;
        }

        model.rightArm.xRot = rightX;
        model.leftArm.xRot = leftX;
        model.rightArm.yRot = rightY;
        model.leftArm.yRot = leftY;
        model.body.xRot = bodyX;
    }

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
            level.addParticle(net.minecraft.core.particles.ParticleTypes.SMOKE, x, y, z, 0, 0.015, 0);
            if (i % 2 == 0)
                level.addParticle(CrimsonDimension.scarletDust(0.75f), x, y, z, 0, 0.025, 0);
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
        NeoForge.EVENT_BUS.addListener(Client::animatePlayer);
        NeoForge.EVENT_BUS.addListener(Client::animateCamera);
        NeoForge.EVENT_BUS.addListener(Client::zoomCamera);
        NeoForge.EVENT_BUS.addListener(Client::darkenDomainFog);
        bus.addListener((RegisterGuiLayersEvent e) -> e.registerAboveAll(
                ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "abilities"), Client::hud));
        bus.addListener((RegisterKeyMappingsEvent e) -> {
            for (KeyMapping k : KEYS) e.register(k);
        });
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post e) -> {
            Minecraft mc = Minecraft.getInstance();
            if (mc.level == null) {
                DOMAIN_ANIMATIONS.clear();
                ACTIVE_DOMAINS.clear();
            } else {
                DOMAIN_ANIMATIONS.entrySet().removeIf(entry ->
                        mc.level.getGameTime() - entry.getValue().startTick() > 80L);
                ACTIVE_DOMAINS.entrySet().removeIf(entry ->
                        !entry.getValue().dimension().equals(mc.level.dimension().location())
                                || mc.level.getGameTime() - entry.getValue().lastSeenTick() > 80L);
            }
            for (int i = 0; i < KEYS.length; i++)
                while (KEYS[i].consumeClick())
                    if (i != 2) PacketDistributor.sendToServer(new UsePayload(i));
            charge();
        });
    }
}
