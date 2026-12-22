package com.example.riftlord;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.network.PacketDistributor;
import java.util.HashMap;
import java.util.Map;

final class Client {
    private record DomainAnimation(long startTick, Vec3 center) {}
    private record AbilityAnimation(int animation, long startTick) {}
    private static final Map<Integer, AbilityAnimation> ABILITY_ANIMATIONS = new HashMap<>();
    private record ActiveDomain(Vec3 center, ResourceLocation dimension, long lastSeenTick, long since) {}
    private static final Map<Integer, DomainAnimation> DOMAIN_ANIMATIONS = new HashMap<>();
    private static final Map<Integer, ActiveDomain> ACTIVE_DOMAINS = new HashMap<>();

    static void abilityPose(PosePayload payload) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;
        ABILITY_ANIMATIONS.put(payload.entityId(), new AbilityAnimation(payload.animation(), payload.serverTick()));
    }

    private static float abilityTick(int entityId, double partial) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return -1.0f;
        AbilityAnimation animation = ABILITY_ANIMATIONS.get(entityId);
        if (animation == null) return -1.0f;
        return (float) (mc.level.getGameTime() - animation.startTick()) + (float) partial;
    }

    static void domainFx(DomainFxPayload payload) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;
        Vec3 center = new Vec3(payload.centerX(), payload.centerY(), payload.centerZ());
        switch (payload.action()) {
            case 0 -> DOMAIN_ANIMATIONS.put(payload.entityId(), new DomainAnimation(payload.serverTick(), center));
            case 1 -> DOMAIN_ANIMATIONS.remove(payload.entityId());
            case 2 -> {
                DOMAIN_ANIMATIONS.remove(payload.entityId());
                ActiveDomain old = ACTIVE_DOMAINS.get(payload.entityId());
                ACTIVE_DOMAINS.put(payload.entityId(), new ActiveDomain(center, mc.level.dimension().location(),
                        mc.level.getGameTime(), old == null ? mc.level.getGameTime() : old.since()));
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
        if (mc.level != null) {
            float since = mc.level.getGameTime() - releaseTick + (float) event.getPartialTick();
            if (since < 10) {
                float kick = (1 - since / 10) * (float) Math.sin(since * 2.6);
                event.setRoll(event.getRoll() + kick * 2.5f);
                event.setPitch(event.getPitch() - (1 - since / 10) * 3f);
            }
        }
        if (mc.options.getCameraType().isFirstPerson()) return;
        float phaseTick = abilityTick(mc.player == null ? -1 : mc.player.getId(), event.getPartialTick());
        AbilityAnimation localAnimation = mc.player == null ? null : ABILITY_ANIMATIONS.get(mc.player.getId());
        if (localAnimation != null && phaseTick >= 0 && phaseTick < 15) {
            float p = smooth(phaseTick / 15.0f);
            if (localAnimation.animation() == 5) {
                event.setPitch(event.getPitch() - 2.5f * p);
                event.setYaw(event.getYaw() + 1.8f * (float) Math.sin(p * Math.PI));
                event.setRoll(event.getRoll() + 0.6f * (float) Math.sin(p * Math.PI));
            } else if (localAnimation.animation() == 6) {
                event.setPitch(event.getPitch() + 2.0f * p);
                event.setRoll(event.getRoll() - 0.7f * (float) Math.sin(p * Math.PI));
            }
        }
        float tick = animationTickForLocalPlayer(event.getPartialTick());
        if (tick < 0.0f || tick >= 80.0f) return;

        // Cinematic camera language inspired by God Wand's cutscene presentation:
        // a slow push-in, a small orbit during the reveal, then a short sealing impact.
        float gather = smooth(tick / 18.0f);
        float reveal = smooth((tick - 18.0f) / 22.0f);
        float rise = smooth((tick - 38.0f) / 20.0f);
        float seal = smooth((tick - 62.0f) / 18.0f);
        float impact = smooth((tick - 74.0f) / 6.0f);

        float orbit = (float) Math.sin(tick * 0.045f) * (0.6f + reveal * 1.8f);
        event.setYaw(event.getYaw() + orbit + 2.8f * reveal * (1.0f - seal));
        event.setPitch(event.getPitch() - 1.2f * gather - 2.0f * rise
                + 1.0f * seal + (float) Math.cos(tick * 1.9f) * 0.55f * impact);
        event.setRoll(event.getRoll() + (float) Math.sin(tick * 2.35f) * 0.42f * impact);
    }

    private static void zoomCamera(ViewportEvent.ComputeFov event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.options.getCameraType().isFirstPerson()) return;
        float phaseTick = mc.player == null ? -1.0f : abilityTick(mc.player.getId(), event.getPartialTick());
        AbilityAnimation localAnimation = mc.player == null ? null : ABILITY_ANIMATIONS.get(mc.player.getId());
        if (localAnimation != null && phaseTick >= 0 && phaseTick < 15
                && (localAnimation.animation() == 5 || localAnimation.animation() == 6)) {
            float amount = (float) Math.sin(Math.PI * phaseTick / 15.0f);
            event.setFOV(event.getFOV() * (1.0 - 0.035 * amount));
        }
        float tick = animationTickForLocalPlayer(event.getPartialTick());
        if (tick < 0.0f || tick >= 80.0f) return;
        float approach = smooth(tick / 22.0f);
        float release = 1.0f - smooth((tick - 62.0f) / 18.0f);
        float amount = Math.min(approach, release);
        event.setFOV(event.getFOV() * (1.0 - 0.09 * amount));
    }

    private static float smooth(float value) {
        float x = Math.max(0.0f, Math.min(1.0f, value));
        return x * x * (3.0f - 2.0f * x);
    }

    private static long releaseTick = -100;

    static boolean hasDomains() { return !DOMAIN_ANIMATIONS.isEmpty() || !ACTIVE_DOMAINS.isEmpty(); }

    static void drawDomains(org.joml.Matrix4f m, float partial) {
        var level = Minecraft.getInstance().level;
        if (level == null) return;
        long now = level.getGameTime();
        DOMAIN_ANIMATIONS.values().forEach(a -> DomainRender.draw(m, a.center(), now - a.startTick() + partial));
        // +80: активная территория продолжает анимацию с конца раскрытия
        ACTIVE_DOMAINS.values().forEach(a -> DomainRender.draw(m, a.center(), now - a.since() + 80 + partial));
    }

    private static boolean applyAbilityPose(PlayerModel<?> model, Player player, float partial) {
        AbilityAnimation animation = ABILITY_ANIMATIONS.get(player.getId());
        if (animation == null) return false;
        float age = abilityTick(player.getId(), partial);
        int duration = switch (animation.animation()) {
            case 0 -> 6;   // обычный удар кулаком
            case 1 -> 10;  // разрез
            case 2 -> 14;  // двойной разрез
            case 3 -> 30;  // мировой разрез
            case 5, 6 -> 15; // вход/выход из Изнанки
            default -> 0;
        };
        if (duration == 0) return false;
        if (age >= duration || age < -1) {
            ABILITY_ANIMATIONS.remove(player.getId());
            return false;
        }
        float t = Math.max(0.0f, Math.min(1.0f, age / duration));
        float wind, hit, recover;
        switch (animation.animation()) {
            case 0 -> {
                wind = smooth(t / 0.22f);
                hit = smooth((t - 0.18f) / 0.28f);
                recover = smooth((t - 0.48f) / 0.52f);
                model.rightArm.xRot = -0.25f - 0.95f * wind + 2.45f * hit - 1.25f * recover;
                model.rightArm.zRot = -0.22f + 0.48f * hit;
                model.leftArm.xRot = -0.18f;
                model.body.yRot = -0.20f * hit;
                model.body.xRot = -0.10f * hit;
                model.head.yRot += -0.08f * hit;
            }
            case 1 -> {
                wind = smooth(t / 0.34f);
                hit = smooth((t - 0.28f) / 0.34f);
                recover = smooth((t - 0.62f) / 0.38f);
                model.rightArm.xRot = -0.65f - 1.65f * wind + 2.15f * hit - 0.35f * recover;
                model.rightArm.yRot = -0.10f - 0.50f * hit;
                model.rightArm.zRot = 0.32f - 0.90f * hit + 0.22f * recover;
                model.leftArm.xRot = -0.35f - 0.42f * hit;
                model.body.yRot = -0.48f * wind + 0.85f * hit - 0.20f * recover;
                model.body.xRot = -0.08f + 0.12f * hit;
                model.head.yRot += 0.14f * hit;
            }
            case 2 -> {
                float first = smooth(t / 0.42f);
                float second = smooth((t - 0.42f) / 0.42f);
                float settle = smooth((t - 0.82f) / 0.18f);
                model.rightArm.xRot = -0.35f - 1.9f * first + 2.45f * second - 0.25f * settle;
                model.leftArm.xRot = -0.25f - 0.35f * first - 1.95f * second + 1.15f * settle;
                model.rightArm.zRot = 0.25f - 0.75f * first;
                model.leftArm.zRot = -0.18f + 0.85f * second;
                model.body.yRot = -0.45f * first + 0.90f * second - 0.22f * settle;
                model.body.xRot = 0.10f * (first + second);
            }
            case 3 -> {
                float gather = smooth(t / 0.35f);
                float release = smooth((t - 0.34f) / 0.24f);
                float recoil = smooth((t - 0.64f) / 0.36f);
                model.rightArm.xRot = -0.25f - 2.15f * gather + 2.55f * release - 0.25f * recoil;
                model.leftArm.xRot = -0.25f - 2.05f * gather + 2.35f * release - 0.20f * recoil;
                model.rightArm.zRot = 0.35f - 0.58f * release;
                model.leftArm.zRot = -0.35f + 0.58f * release;
                model.body.xRot = -0.18f * gather + 0.30f * release - 0.08f * recoil;
                model.body.yRot = 0.12f * (float) Math.sin(t * Math.PI * 2.0);
                model.head.xRot -= 0.12f * gather;
                model.rightLeg.xRot = -0.08f * release;
                model.leftLeg.xRot = 0.08f * release;
            }
            case 5 -> {
                float raise = smooth(t / 0.48f);
                float spread = smooth((t - 0.42f) / 0.58f);
                model.rightArm.xRot = -0.15f - 2.15f * raise + 0.45f * spread;
                model.leftArm.xRot = -0.15f - 2.15f * raise + 0.45f * spread;
                model.rightArm.zRot = -0.22f - 0.58f * spread;
                model.leftArm.zRot = 0.22f + 0.58f * spread;
                model.body.xRot = -0.14f * raise + 0.12f * spread;
                model.head.xRot = -0.10f * raise;
                model.rightLeg.xRot = 0.08f * spread;
                model.leftLeg.xRot = 0.08f * spread;
            }
            case 6 -> {
                float drawIn = smooth(t / 0.42f);
                float returnOut = smooth((t - 0.40f) / 0.60f);
                model.rightArm.xRot = -1.95f + 0.70f * drawIn + 1.10f * returnOut;
                model.leftArm.xRot = -1.95f + 0.70f * drawIn + 1.10f * returnOut;
                model.rightArm.zRot = -0.72f + 0.48f * returnOut;
                model.leftArm.zRot = 0.72f - 0.48f * returnOut;
                model.body.xRot = 0.18f * drawIn - 0.16f * returnOut;
                model.head.xRot = 0.12f * drawIn - 0.12f * returnOut;
            }
            default -> { return false; }
        }
        return true;
    }

    /** Замах при зарядке и синхронизированные позы способностей для всех видимых игроков. */
    static void pose(PlayerModel<?> model, Player player, float partial) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;
        if (player == mc.player) {
            float since = mc.level.getGameTime() - releaseTick + partial;
            if (held > 0 && held <= CHARGE) {
                float p = smooth(held / (float) CHARGE);
                model.rightArm.xRot = -2.9f * p;
                model.rightArm.zRot = 0.35f * p;
                model.body.yRot = 0.35f * p;
            } else if (since < 10) {
                float p = smooth(since / 4f);
                model.rightArm.xRot = -2.9f + 2.5f * p;
                model.rightArm.zRot = 0.35f - 0.8f * p;
                model.body.yRot = 0.35f - 0.75f * p;
            }
        }
        if (applyAbilityPose(model, player, partial)) {
            model.hat.copyFrom(model.head);
            model.jacket.copyFrom(model.body);
            model.rightSleeve.copyFrom(model.rightArm);
            model.leftSleeve.copyFrom(model.leftArm);
            model.rightPants.copyFrom(model.rightLeg);
            model.leftPants.copyFrom(model.leftLeg);
            return;
        }
        DomainAnimation animation = DOMAIN_ANIMATIONS.get(player.getId());
        if (animation == null) return;
        float tick = (float) (mc.level.getGameTime() - animation.startTick()) + partial;
        if (tick >= 80.0f) return;

        float rightX, leftX, rightY, leftY, rightZ, leftZ;
        float bodyX = 0.0f, bodyY = 0.0f, headX = 0.0f;
        float rightLegX = 0.0f, leftLegX = 0.0f;

        if (tick < 18.0f) {
            // I — gather: arms curl upward as the energy condenses above the hands.
            float p = smooth(tick / 18.0f);
            rightX = leftX = -2.18f - 0.20f * p;
            rightY = -0.18f;
            leftY = 0.18f;
            rightZ = 0.18f + 0.12f * p;
            leftZ = -0.18f - 0.12f * p;
            bodyX = -0.10f * p;
            headX = -0.12f * p;
            rightLegX = 0.04f * p;
            leftLegX = 0.04f * p;
        } else if (tick < 38.0f) {
            // II — rupture: the arms sweep wide while the ground ring expands.
            float p = smooth((tick - 18.0f) / 20.0f);
            rightX = leftX = -2.38f + 0.78f * p;
            rightY = -0.18f - 0.42f * p;
            leftY = 0.18f + 0.42f * p;
            rightZ = 0.30f - 0.92f * p;
            leftZ = -0.30f + 0.92f * p;
            bodyX = -0.10f + 0.20f * p;
            bodyY = 0.10f * p;
            headX = -0.12f + 0.06f * p;
            rightLegX = -0.10f * p;
            leftLegX = 0.10f * p;
        } else if (tick < 60.0f) {
            // III — rise: both arms lift as the shell, islands and pillars emerge.
            float p = smooth((tick - 38.0f) / 22.0f);
            rightX = leftX = -1.60f - 1.18f * p;
            rightY = -0.60f + 0.32f * p;
            leftY = 0.60f - 0.32f * p;
            rightZ = -0.62f + 0.46f * p;
            leftZ = 0.62f - 0.46f * p;
            bodyX = 0.10f - 0.28f * p;
            bodyY = 0.06f * (1.0f - p);
            headX = -0.06f - 0.24f * p;
            rightLegX = -0.08f * (1.0f - p);
            leftLegX = 0.08f * (1.0f - p);
        } else {
            // IV — seal: hands draw together, the torso snaps forward, and the camera hits.
            float p = smooth((tick - 60.0f) / 20.0f);
            rightX = leftX = -2.78f + 0.30f * p;
            rightY = -0.28f + 0.18f * p;
            leftY = 0.28f - 0.18f * p;
            rightZ = -0.16f * (1.0f - p);
            leftZ = 0.16f * (1.0f - p);
            bodyX = -0.18f + 0.30f * p;
            bodyY = 0.0f;
            headX = -0.30f + 0.28f * p;
            rightLegX = 0.12f * (1.0f - p);
            leftLegX = 0.12f * (1.0f - p);
        }

        model.rightArm.xRot = rightX;
        model.leftArm.xRot = leftX;
        model.rightArm.yRot = rightY;
        model.leftArm.yRot = leftY;
        model.rightArm.zRot = rightZ;
        model.leftArm.zRot = leftZ;
        model.body.xRot = bodyX;
        model.body.yRot = bodyY;
        model.head.xRot = headX;
        model.rightLeg.xRot = rightLegX;
        model.leftLeg.xRot = leftLegX;
    }

    private static final KeyMapping[] KEYS = {
            key("slash", InputConstants.KEY_R), key("double", InputConstants.KEY_G),
            key("world", InputConstants.KEY_V), key("domain", InputConstants.KEY_B),
            key("phase", InputConstants.KEY_H), key("chain", InputConstants.KEY_J)};

    private static KeyMapping key(String name, int code) {
        return new KeyMapping("key.riftlord." + name, code, "key.categories.riftlord");
    }

    private static final String[] NAMES = {"slash", "double", "world", "domain", "phase", "chain"};

    // Компактный список способностей в левом нижнем углу (мелкий шрифт, короткие названия)
    private static final float HUD_SCALE = 0.55f;

    private static void hud(GuiGraphics g, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.options.hideGui || !Abilities.fullSet(mc.player)) return;
        int lineHeight = 8;
        int total = KEYS.length * lineHeight;
        g.pose().pushPose();
        g.pose().scale(HUD_SCALE, HUD_SCALE, 1f);
        int baseY = (int) (g.guiHeight() / HUD_SCALE) - total - 2;
        for (int i = 0; i < KEYS.length; i++) {
            Component line = Component.empty().append(KEYS[i].getTranslatedKeyMessage())
                    .append(" ").append(Component.translatable("hud.riftlord." + NAMES[i]));
            g.drawString(mc.font, line, 2, baseY + i * lineHeight, 0xFFFFB040, true);
        }
        g.pose().popPose();
        ActiveDomain own = ACTIVE_DOMAINS.get(mc.player.getId());
        if (own != null) {
            int left = (int) Math.max(0, 600 - (mc.level.getGameTime() - own.since()));
            int x = g.guiWidth() / 2 - 50;
            g.fill(x, 8, x + 100, 12, 0xAA000000);
            g.fill(x, 8, x + left / 6, 12, 0xFFD01830);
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
            releaseTick = level.getGameTime();
            level.playLocalSound(player.getX(), player.getY(), player.getZ(),
                    net.minecraft.sounds.SoundEvents.WARDEN_SONIC_BOOM,
                    net.minecraft.sounds.SoundSource.PLAYERS, 1f, 0.8f, false);
            held++;
        }
    }

    private static void addBloodMonarchLayer(EntityRenderersEvent.AddLayers event) {
        for (var skin : event.getSkins()) {
            var renderer = event.getSkin(skin);
            if (renderer instanceof PlayerRenderer playerRenderer) {
                boolean slim = skin == net.minecraft.client.resources.PlayerSkin.Model.SLIM;
                var layer = slim ? net.minecraft.client.model.geom.ModelLayers.PLAYER_SLIM
                        : net.minecraft.client.model.geom.ModelLayers.PLAYER;
                try {
                    var field = net.minecraft.client.renderer.entity.LivingEntityRenderer.class.getDeclaredField("model");
                    field.setAccessible(true);
                    field.set(playerRenderer, new RiftPlayerModel(event.getEntityModels().bakeLayer(layer), slim));
                } catch (ReflectiveOperationException ex) {
                    com.mojang.logging.LogUtils.getLogger().warn("Rift Lord: анимации игрока отключены", ex);
                }
                playerRenderer.addLayer(new BloodMonarchArmorLayer(playerRenderer));
            }
        }
    }

    static void init(IEventBus bus) {
        PhaseClient.init();
        bus.addListener((net.neoforged.neoforge.client.event.EntityRenderersEvent.RegisterRenderers e) -> {
            e.registerBlockEntityRenderer(RiftLord.RIFT_PORTAL_ENTITY.get(), RiftPortalBlockRenderer::new);
            e.registerEntityRenderer(RiftLord.RIFT_MAGE.get(), RiftMobClientModels.MageRenderer::new);
            e.registerEntityRenderer(RiftLord.RIFT_EXECUTIONER.get(), RiftMobClientModels.ExecutionerRenderer::new);
            e.registerEntityRenderer(RiftLord.RIFT_SENTINEL.get(), RiftMobClientModels.SentinelRenderer::new);
            e.registerEntityRenderer(RiftLord.FALLEN_BLADE.get(), RiftMobClientModels.BladeRenderer::new);
        });
        bus.addListener((net.neoforged.neoforge.client.event.EntityRenderersEvent.RegisterLayerDefinitions e) -> {
            e.registerLayerDefinition(RiftMobClientModels.MageModel.LAYER, RiftMobClientModels.MageModel::createBodyLayer);
            e.registerLayerDefinition(RiftMobClientModels.ExecutionerModel.LAYER, RiftMobClientModels.ExecutionerModel::createBodyLayer);
            e.registerLayerDefinition(RiftMobClientModels.SentinelModel.LAYER, RiftMobClientModels.SentinelModel::createBodyLayer);
            e.registerLayerDefinition(RiftMobClientModels.BladeModel.LAYER, RiftMobClientModels.BladeModel::createBodyLayer);
        });
        bus.addListener(Client::addBloodMonarchLayer);
        NeoForge.EVENT_BUS.addListener(SlashFx::render);
        NeoForge.EVENT_BUS.addListener(MeleeSlashFx::render);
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
                ABILITY_ANIMATIONS.clear();
                ACTIVE_DOMAINS.clear();
            } else {
                ABILITY_ANIMATIONS.entrySet().removeIf(entry ->
                        mc.level.getGameTime() - entry.getValue().startTick() > 80L
                                || mc.level.getGameTime() < entry.getValue().startTick());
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
            if (mc.level != null && !mc.isPaused())
                ACTIVE_DOMAINS.values().forEach(a -> DomainRender.particles(a.center()));
        });
    }
}
