package com.example.riftlord;

import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.TriState;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.*;
import net.neoforged.neoforge.event.level.BlockEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import java.util.*;

/** «Изнанка»: уход в разлом. Невидимость и неуязвимость вместо настоящего измерения. */
final class Phase {
    private static final int OPEN = 1, INSIDE = 2, EXIT = 3;
    private static final int OPEN_TICKS = 15, INSIDE_TICKS = 600, EXIT_TICKS = 15, COOLDOWN = 1800;
    private static final class State { int stage = OPEN, left = OPEN_TICKS; Vec3 rift; float yaw; }
    private static final Map<UUID, State> STATES = new HashMap<>();
    private static final Map<UUID, Long> READY = new HashMap<>();

    static boolean active(Player p) { return !p.level().isClientSide && STATES.containsKey(p.getUUID()); }

    private static boolean inside(Object entity) {
        if (!(entity instanceof Player p) || p.level().isClientSide) return false;
        State s = STATES.get(p.getUUID());
        return s != null && s.stage != OPEN;
    }

    static void use(Player p) {
        if (p.level().isClientSide || !p.isAlive() || p.isSpectator() || !Abilities.fullSet(p)) return;
        State s = STATES.get(p.getUUID());
        if (s != null) {
            if (s.stage == INSIDE) {
                Abilities.playPose(p, 6); // та же H запускает выразительную анимацию выхода
                open(p, s, EXIT, EXIT_TICKS);
            }
            return;
        }
        long now = p.level().getGameTime(), ready = READY.getOrDefault(p.getUUID(), 0L);
        if (now < ready) {
            p.displayClientMessage(Component.translatable("msg.riftlord.cooldown", (ready - now + 19) / 20), true);
            return;
        }
        READY.put(p.getUUID(), now + COOLDOWN);
        s = new State();
        STATES.put(p.getUUID(), s);
        Abilities.playPose(p, 5);
        open(p, s, OPEN, OPEN_TICKS);
    }

    private static void open(Player p, State s, int stage, int ticks) {
        s.stage = stage;
        s.left = ticks;
        s.yaw = p.getYRot();
        s.rift = p.position().add(Vec3.directionFromRotation(0, s.yaw).scale(1.6)).add(0, 1.2, 0);
        if (stage == EXIT) {
            // Make the closing pose visible; damage immunity and interaction lock remain until end().
            p.removeEffect(MobEffects.INVISIBILITY);
            p.removeEffect(MobEffects.MOVEMENT_SPEED);
        }
        p.level().playSound(null, p.blockPosition(), SoundEvents.PORTAL_TRIGGER, SoundSource.PLAYERS, 0.5f, 1.8f);
        send(p, s);
    }

    private static void send(Player p, State s) {
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(p,
                new PhasePayload(p.getId(), s.stage, s.left, s.rift, s.yaw));
    }

    private static void tick(Player p) {
        State s = STATES.get(p.getUUID());
        if (s == null || p.level().isClientSide) return;
        if (!p.isAlive() || !Abilities.fullSet(p)) { end(p); return; }
        if (--s.left <= 0) {
            if (s.stage == OPEN) {
                s.stage = INSIDE;
                s.left = INSIDE_TICKS;
                // мобы теряют цель
                p.level().getEntitiesOfClass(Mob.class, p.getBoundingBox().inflate(48), m -> m.getTarget() == p)
                        .forEach(m -> m.setTarget(null));
                send(p, s);
            } else if (s.stage == INSIDE) {
                Abilities.playPose(p, 6);
                open(p, s, EXIT, EXIT_TICKS);
            } else {
                end(p);
                return;
            }
        }
        if (s.stage == INSIDE) {
            p.addEffect(new MobEffectInstance(MobEffects.INVISIBILITY, 5, 0, false, false));
            p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 5, 2, false, false));
            p.clearFire();
        } else if (s.stage == EXIT) {
            // Keep the character visible for the 15-tick exit animation.
            p.removeEffect(MobEffects.INVISIBILITY);
            p.removeEffect(MobEffects.MOVEMENT_SPEED);
        }
        if (p.tickCount % 10 == 0) send(p, s); // для тех, кто подошёл позже
    }

    static void end(Player p) {
        if (STATES.remove(p.getUUID()) == null) return;
        p.removeEffect(MobEffects.INVISIBILITY);
        p.removeEffect(MobEffects.MOVEMENT_SPEED);
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(p,
                new PhasePayload(p.getId(), 0, 0, p.position(), 0));
    }

    static void init() {
        var bus = NeoForge.EVENT_BUS;
        bus.addListener((PlayerTickEvent.Post e) -> tick(e.getEntity()));
        bus.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> end(e.getEntity()));
        bus.addListener((LivingIncomingDamageEvent e) -> {
            if (inside(e.getEntity()) && !e.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY)) e.setCanceled(true);
        });
        bus.addListener((LivingChangeTargetEvent e) -> {
            if (inside(e.getNewAboutToBeSetTarget())) e.setCanceled(true);
        });
        // из изнанки нельзя бить, ломать, использовать и подбирать
        bus.addListener((AttackEntityEvent e) -> { if (inside(e.getEntity())) e.setCanceled(true); });
        bus.addListener((PlayerInteractEvent.RightClickBlock e) -> { if (inside(e.getEntity())) e.setCanceled(true); });
        bus.addListener((PlayerInteractEvent.RightClickItem e) -> { if (inside(e.getEntity())) e.setCanceled(true); });
        bus.addListener((PlayerInteractEvent.EntityInteract e) -> { if (inside(e.getEntity())) e.setCanceled(true); });
        bus.addListener((BlockEvent.BreakEvent e) -> { if (inside(e.getPlayer())) e.setCanceled(true); });
        bus.addListener((ItemEntityPickupEvent.Pre e) -> { if (inside(e.getPlayer())) e.setCanPickup(TriState.FALSE); });
    }
}
