from pathlib import Path

JAVA = Path("src/main/java/com/example/riftlord")

server = r'''package com.example.riftlord;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingFallEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * First-arrival story sequence. The seen flag is stored in the player's
 * persistent data, so it belongs to this player in this save and survives
 * disconnects/restarts. An interrupted sequence is replayed on next login.
 */
final class RiftIntro {
    private static final String SEEN = "riftlord_intro_seen";
    private static final String ACTIVE = "riftlord_intro_active";
    private static final String TICKS = "riftlord_intro_ticks";
    private static final String YAW = "riftlord_intro_yaw";
    private static final String PITCH = "riftlord_intro_pitch";
    private static final String GROUND = "riftlord_intro_ground_y";

    private RiftIntro() {}

    static void onLogin(Player player) {
        if (!(player instanceof ServerPlayer serverPlayer)
                || !(serverPlayer.level() instanceof ServerLevel level)
                || !level.dimension().equals(Level.OVERWORLD)) {
            return;
        }

        var data = serverPlayer.getPersistentData();
        serverPlayer.setNoGravity(false);
        if (data.getBoolean(SEEN)) {
            data.remove(ACTIVE);
            return;
        }

        // If a player left during the falling sequence, restart it cleanly.
        data.remove(ACTIVE);
        serverPlayer.setDeltaMovement(Vec3.ZERO);

        int blockX = serverPlayer.getBlockX();
        int blockZ = serverPlayer.getBlockZ();
        int groundY = level.getHeight(Heightmap.Types.MOTION_BLOCKING, blockX, blockZ);
        int startY = Math.min(groundY + 105, level.getMaxBuildHeight() - 12);
        if (startY - groundY < 28) {
            // Do not risk placing a player inside the build ceiling in unusual worlds.
            data.putBoolean(SEEN, true);
            data.remove(ACTIVE);
            return;
        }

        float yaw = serverPlayer.getYRot();
        float pitch = serverPlayer.getXRot();
        double x = blockX + 0.5;
        double z = blockZ + 0.5;

        data.putBoolean(ACTIVE, true);
        data.putInt(TICKS, 0);
        data.putFloat(YAW, yaw);
        data.putFloat(PITCH, pitch);
        data.putInt(GROUND, groundY);

        serverPlayer.teleportTo(level, x, startY, z, yaw, -82.0F);
        serverPlayer.setNoGravity(true);
        serverPlayer.fallDistance = 0.0F;
        serverPlayer.setDeltaMovement(0.0, -0.22, 0.0);

        // A huge, animated rift is drawn locally above the falling player.
        PacketDistributor.sendToPlayer(serverPlayer,
                new RiftIntroPayload(true, yaw, pitch, x, startY + 20.0, z));
    }

    static void tick(Player player) {
        if (!(player instanceof ServerPlayer serverPlayer)) return;
        var data = serverPlayer.getPersistentData();
        if (!data.getBoolean(ACTIVE)) return;

        if (!(serverPlayer.level() instanceof ServerLevel level)) {
            finish(serverPlayer, false);
            return;
        }

        int age = data.getInt(TICKS) + 1;
        data.putInt(TICKS, age);
        float yaw = data.getFloat(YAW);
        serverPlayer.setNoGravity(true);
        serverPlayer.setYRot(yaw);
        serverPlayer.setXRot(cinematicPitch(age));
        serverPlayer.fallDistance = 0.0F;

        // Keep the fall cinematic and straight; vanilla collision still decides
        // when the player reaches the actual terrain.
        // Accelerate the fall over time so the terrain visibly rushes toward the player.
        float progress = Math.min(1.0F, age / 72.0F);
        float eased = progress * progress * (3.0F - 2.0F * progress);
        double fallSpeed = 0.22 + 1.95 * eased;
        serverPlayer.setDeltaMovement(0.0, -fallSpeed, 0.0);

        if ((age & 1) == 0) {
            double angle = age * 0.24;
            double radius = 0.7 + 0.25 * Math.sin(age * 0.18);
            double px = serverPlayer.getX() + Math.cos(angle) * radius;
            double pz = serverPlayer.getZ() + Math.sin(angle) * radius;
            level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                    px, serverPlayer.getY() + 0.2, pz, 3,
                    0.08, 0.12, 0.08, 0.025);
            level.sendParticles(CrimsonDimension.scarletDust(0.9F),
                    px, serverPlayer.getY() + 0.2, pz, 1,
                    0.025, 0.04, 0.025, 0.0);
        }

        if (age > 8 && (serverPlayer.onGround() || serverPlayer.isInWater())) {
            finish(serverPlayer, false);
        } else if (age >= 110) {
            finish(serverPlayer, true);
        }
    }

    private static void finish(ServerPlayer player, boolean forceSafeLanding) {
        var data = player.getPersistentData();
        if (!data.getBoolean(ACTIVE)) return;

        float yaw = data.getFloat(YAW);
        float pitch = data.getFloat(PITCH);
        if (forceSafeLanding && player.level() instanceof ServerLevel level) {
            int groundY = data.getInt(GROUND);
            player.teleportTo(level, player.getX(), groundY + 0.05, player.getZ(), yaw, pitch);
        }

        player.setNoGravity(false);
        player.setDeltaMovement(Vec3.ZERO);
        player.fallDistance = 0.0F;
        player.setYRot(yaw);
        player.setXRot(pitch);
        data.putBoolean(SEEN, true);
        data.remove(ACTIVE);

        PacketDistributor.sendToPlayer(player,
                new RiftIntroPayload(false, yaw, pitch, 0.0, 0.0, 0.0));
    }

    private static float cinematicPitch(float tick) {
        if (tick < 24.0F) return lerp(-82.0F, -58.0F, smooth(tick / 24.0F));
        if (tick < 62.0F) return lerp(-58.0F, 18.0F, smooth((tick - 24.0F) / 38.0F));
        return lerp(18.0F, 76.0F, smooth((tick - 62.0F) / 38.0F));
    }

    private static float smooth(float value) {
        float x = Math.max(0.0F, Math.min(1.0F, value));
        return x * x * (3.0F - 2.0F * x);
    }

    private static float lerp(float from, float to, float amount) {
        return from + (to - from) * amount;
    }

    static void cancelFall(LivingFallEvent event) {
        if (event.getEntity() instanceof ServerPlayer player
                && player.getPersistentData().getBoolean(ACTIVE)) {
            event.setCanceled(true);
        }
    }

    static void onLogout(Player player) {
        if (!(player instanceof ServerPlayer serverPlayer)) return;
        var data = serverPlayer.getPersistentData();
        if (data.getBoolean(ACTIVE)) {
            serverPlayer.setNoGravity(false);
            serverPlayer.setDeltaMovement(Vec3.ZERO);
            data.remove(ACTIVE);
        }
    }
}
'''

payload = r'''package com.example.riftlord;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

/** Starts or finishes one player's first-arrival cinematic. */
public record RiftIntroPayload(boolean start, float yaw, float pitch,
                               double riftX, double riftY, double riftZ)
        implements CustomPacketPayload {
    public static final Type<RiftIntroPayload> TYPE =
            new Type<>(ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "intro"));

    public static final StreamCodec<RegistryFriendlyByteBuf, RiftIntroPayload> CODEC = StreamCodec.of(
            (buf, value) -> {
                buf.writeBoolean(value.start());
                buf.writeFloat(value.yaw());
                buf.writeFloat(value.pitch());
                buf.writeDouble(value.riftX());
                buf.writeDouble(value.riftY());
                buf.writeDouble(value.riftZ());
            },
            buf -> new RiftIntroPayload(buf.readBoolean(), buf.readFloat(), buf.readFloat(),
                    buf.readDouble(), buf.readDouble(), buf.readDouble()));

    @Override
    public Type<RiftIntroPayload> type() {
        return TYPE;
    }
}
'''

client = r'''package com.example.riftlord;

import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderGuiEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.common.NeoForge;

/** Local presentation for the first-arrival falling sequence. */
final class RiftIntroClient {
    private static boolean active;
    private static boolean ending;
    private static int ticks;
    private static int endingTicks = -1;
    private static int portalRemaining = 0;
    private static int portalAge = 0;
    private static int soundTick = 0;
    private static float introYaw;
    private static float originalPitch;
    private static double riftX;
    private static double riftY;
    private static double riftZ;
    private static CameraType previousCamera = CameraType.FIRST_PERSON;

    private RiftIntroClient() {}

    static void accept(RiftIntroPayload payload) {
        Minecraft mc = Minecraft.getInstance();
        if (payload.start()) {
            if (active) return;
            active = true;
            ending = false;
            ticks = 0;
            endingTicks = -1;
            introYaw = payload.yaw();
            originalPitch = payload.pitch();
            riftX = payload.riftX();
            riftY = payload.riftY();
            riftZ = payload.riftZ();
            previousCamera = mc.options.getCameraType();
            soundTick = 0;
            playSound(mc, net.minecraft.sounds.SoundEvents.END_PORTAL_SPAWN, 0.90F, 0.68F);
            playSound(mc, net.minecraft.sounds.SoundEvents.PORTAL_TRAVEL, 0.72F, 0.78F);
            mc.options.setCameraType(CameraType.FIRST_PERSON);
            if (mc.player != null) {
                mc.player.setNoGravity(true);
                mc.player.fallDistance = 0.0F;
            }
        } else if (active) {
            if (mc.player != null) {
                mc.player.setNoGravity(false);
                mc.player.fallDistance = 0.0F;
            }
            beginEnding();
            portalRemaining = 2400;
            portalAge = 0;
            playSound(mc, net.minecraft.sounds.SoundEvents.GENERIC_EXPLODE, 0.62F, 0.58F);
            playSound(mc, net.minecraft.sounds.SoundEvents.ANVIL_LAND, 0.34F, 0.72F);
            introYaw = payload.yaw();
            originalPitch = payload.pitch();
        }
    }

    static void init() {
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> tick());
        NeoForge.EVENT_BUS.addListener(RiftIntroClient::renderFade);
        NeoForge.EVENT_BUS.addListener(RiftIntroClient::renderRift);
    }

    private static void tick() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null) {
            if (active) restore(mc);
            return;
        }
        if (mc.isPaused()) return;
        if (portalRemaining > 0) {
            portalRemaining--;
            portalAge++;
            if (portalRemaining % 60 == 0) {
                playSound(mc, net.minecraft.sounds.SoundEvents.PORTAL_AMBIENT,
                        0.20F, 0.62F + (portalAge % 5) * 0.035F);
            }
        }
        if (!active) return;

        if (!ending) {
            soundTick++;
            if (soundTick % 18 == 0) {
                float fallPitch = 0.72F + Math.min(0.55F, ticks * 0.006F);
                playSound(mc, net.minecraft.sounds.SoundEvents.ELYTRA_FLYING, 0.30F, fallPitch);
            }
            mc.player.setNoGravity(true);
            mc.player.fallDistance = 0.0F;
            // Lock view and horizontal movement for a true first-person cutscene.
            mc.player.setYRot(introYaw);
            mc.player.setXRot(cinematicPitch(ticks));
        }
        ticks++;
        if (!ending && ticks > 8 && mc.player.onGround()) beginEnding();
        if (ending) {
            endingTicks++;
            if (endingTicks == 12) mc.options.setCameraType(previousCamera);
            if (endingTicks >= 40) restore(mc);
        }
    }

    private static void beginEnding() {
        if (!active || ending) return;
        ending = true;
        endingTicks = 0;
    }

    private static void restore(Minecraft mc) {
        if (mc.options != null) mc.options.setCameraType(previousCamera);
        if (mc.player != null) {
            mc.player.setNoGravity(false);
            mc.player.fallDistance = 0.0F;
        }
        active = false;
        ending = false;
        ticks = 0;
        endingTicks = -1;
    }

    /** Called before the mod's other camera effects. */
    static boolean overrideCamera(net.neoforged.neoforge.client.event.ViewportEvent.ComputeCameraAngles event) {
        if (!active || endingTicks >= 12) return false;
        float t = ticks + (float) event.getPartialTick();
        event.setYaw(introYaw);
        event.setPitch(cinematicPitch(t));
        // A restrained roll adds movement without letting mouse input steer the shot.
        float fallProgress = Math.max(0.0F, Math.min(1.0F, t / 90.0F));
        event.setRoll((float) Math.sin(t * 0.075F) * fallProgress * 1.4F);
        return true;
    }

    private static void renderFade(RenderGuiEvent.Post event) {
        if (!active || !ending || endingTicks < 0) return;
        GuiGraphics graphics = event.getGuiGraphics();
        float alpha;
        if (endingTicks < 12) {
            alpha = smooth(endingTicks / 12.0F);
        } else if (endingTicks < 25) {
            alpha = 1.0F;
        } else {
            alpha = 1.0F - smooth((endingTicks - 25) / 15.0F);
        }
        int a = Math.max(0, Math.min(255, Math.round(alpha * 255.0F)));
        graphics.fill(0, 0, graphics.guiWidth(), graphics.guiHeight(), (a << 24));
    }

    private static void renderRift(RenderLevelStageEvent event) {
        if ((!active && portalRemaining <= 0)
                || event.getStage() != RenderLevelStageEvent.Stage.AFTER_PARTICLES) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;

        float partial = event.getPartialTick().getGameTimeDeltaPartialTick(false);
        var pose = event.getPoseStack();
        Vec3 camera = event.getCamera().getPosition();
        pose.pushPose();
        pose.translate(-camera.x, -camera.y, -camera.z);
        pose.translate(riftX, riftY, riftZ);
        // Rotate the rift plane flat so it lies horizontally above the player.
        pose.mulPose(com.mojang.math.Axis.XP.rotationDegrees(90.0F));
        pose.scale(4.8F, 4.8F, 1.0F);
        var buffers = mc.renderBuffers().bufferSource();
        float visualAge = active ? ticks + partial : portalAge + partial;
        RiftTearVisual.draw(pose.last().pose(), buffers, Vec3.ZERO, introYaw,
                visualAge, visualAge, 2400);
        Fx.end(buffers);
        pose.popPose();
    }

    private static void playSound(Minecraft mc, net.minecraft.sounds.SoundEvent sound,
                                  float volume, float pitch) {
        if (mc.level == null || mc.player == null) return;
        mc.level.playLocalSound(mc.player.getX(), mc.player.getY(), mc.player.getZ(),
                sound, net.minecraft.sounds.SoundSource.AMBIENT, volume, pitch, false);
    }

    private static void playSound(Minecraft mc,
                                  net.minecraft.core.Holder<net.minecraft.sounds.SoundEvent> sound,
                                  float volume, float pitch) {
        if (mc.level == null || mc.player == null) return;
        mc.level.playLocalSound(mc.player.getX(), mc.player.getY(), mc.player.getZ(),
                sound.value(), net.minecraft.sounds.SoundSource.AMBIENT, volume, pitch, false);
    }

    private static float cinematicPitch(float tick) {
        if (tick < 24.0F) return lerp(-82.0F, -58.0F, smooth(tick / 24.0F));
        if (tick < 62.0F) return lerp(-58.0F, 18.0F, smooth((tick - 24.0F) / 38.0F));
        return lerp(18.0F, 76.0F, smooth((tick - 62.0F) / 38.0F));
    }

    private static float lerp(float from, float to, float amount) {
        return from + (to - from) * amount;
    }

    private static float smooth(float value) {
        float x = Math.max(0.0F, Math.min(1.0F, value));
        return x * x * (3.0F - 2.0F * x);
    }
}
'''

(JAVA / "RiftIntro.java").write_text(server, encoding="utf-8")
(JAVA / "RiftIntroPayload.java").write_text(payload, encoding="utf-8")
(JAVA / "RiftIntroClient.java").write_text(client, encoding="utf-8")

# Wire the client packet and the server-side per-player lifecycle.
mod_path = JAVA / "RiftLord.java"
mod = mod_path.read_text(encoding="utf-8")
packet_anchor = '            var net = e.registrar("1");'
if "RiftIntroPayload.TYPE" not in mod:
    if mod.count(packet_anchor) != 1:
        raise SystemExit("Could not find payload registrar anchor.")
    mod = mod.replace(packet_anchor, packet_anchor + '''
            net.playToClient(RiftIntroPayload.TYPE, RiftIntroPayload.CODEC,
                    (payload, ctx) -> RiftIntroClient.accept(payload));''', 1)

listener_anchor = '''        NeoForge.EVENT_BUS.addListener((PlayerTickEvent.Post e) -> Abilities.tick(e.getEntity()));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> Abilities.forget(e.getEntity()));'''
if "RiftIntro.onLogin" not in mod:
    if mod.count(listener_anchor) != 1:
        raise SystemExit("Could not find player lifecycle listener anchor.")
    mod = mod.replace(listener_anchor, listener_anchor + '''
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent e) -> RiftIntro.onLogin(e.getEntity()));
        NeoForge.EVENT_BUS.addListener((PlayerTickEvent.Post e) -> RiftIntro.tick(e.getEntity()));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> RiftIntro.onLogout(e.getEntity()));
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.entity.living.LivingFallEvent e) -> RiftIntro.cancelFall(e));''', 1)
mod_path.write_text(mod, encoding="utf-8")

# Register client rendering and give the intro camera priority over ability cameras.
client_path = JAVA / "Client.java"
source = client_path.read_text(encoding="utf-8")
if "RiftIntroClient.init();" not in source:
    source = source.replace("        PhaseClient.init();", "        PhaseClient.init();\n        RiftIntroClient.init();", 1)
camera_anchor = '''    private static void animateCamera(ViewportEvent.ComputeCameraAngles event) {
        Minecraft mc = Minecraft.getInstance();'''
if "RiftIntroClient.overrideCamera(event)" not in source:
    if source.count(camera_anchor) != 1:
        raise SystemExit("Could not find the camera animation method.")
    source = source.replace(camera_anchor, '''    private static void animateCamera(ViewportEvent.ComputeCameraAngles event) {
        if (RiftIntroClient.overrideCamera(event)) return;
        Minecraft mc = Minecraft.getInstance();''', 1)
client_path.write_text(source, encoding="utf-8")

# Extend the final source audit so an incomplete cinematic cannot be packaged.
audit_path = Path(".github/scripts/final_build_validation.py")
audit = audit_path.read_text(encoding="utf-8")
if '"RiftIntro.java": [' not in audit:
    marker = 'checks = {\n'
    addition = '''checks = {
    "RiftIntro.java": [
        "riftlord_intro_seen",
        "riftlord_intro_active",
        "Heightmap.Types.MOTION_BLOCKING",
        "PacketDistributor.sendToPlayer",
        "setNoGravity(true)",
    ],
    "RiftIntroPayload.java": [
        "ResourceLocation.fromNamespaceAndPath",
        "StreamCodec",
    ],
    "RiftIntroClient.java": [
        "RiftTearVisual.draw",
        "RenderGuiEvent.Post",
        "CameraType.FIRST_PERSON",\n        "portalRemaining > 0",
        "endingTicks",\n        "portalRemaining = 2400",\n        "visualAge, visualAge, 2400",
        "Rotate the rift plane flat",
    ],
'''
    if audit.count(marker) != 1:
        raise SystemExit("Could not find final validation check dictionary.")
    audit = audit.replace(marker, addition, 1)
    # Add required source files to the validator's mandatory-file list.
    req_anchor = 'required_files = [\n'
    req_insert = '''required_files = [
    "RiftIntro.java",
    "RiftIntroPayload.java",
    "RiftIntroClient.java",
'''
    if audit.count(req_anchor) != 1:
        raise SystemExit("Could not find final validator required-file list.")
    audit = audit.replace(req_anchor, req_insert, 1)
    audit_path.write_text(audit, encoding="utf-8")

print("First-arrival Rift intro installed: per-player save flag, falling sequence, sky rift, cinematic camera and landing fade.")
