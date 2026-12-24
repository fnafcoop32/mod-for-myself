from pathlib import Path

ROOT = Path("src/main")
JAVA = ROOT / "java/com/example/riftlord"


def replace_once(path: Path, old: str, new: str) -> None:
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected exactly one patch anchor, found {count}: {old[:120]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


# Payload classes are generated from the same authoritative source as their handlers.
(JAVA / "WorldSlashCooldownPayload.java").write_text("""package com.example.riftlord;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

/** Server-authoritative remaining cooldown for the client's World Slash HUD. */
public record WorldSlashCooldownPayload(int remainingTicks) implements CustomPacketPayload {
    public static final Type<WorldSlashCooldownPayload> TYPE =
            new Type<>(ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "world_slash_cooldown"));
    public static final StreamCodec<RegistryFriendlyByteBuf, WorldSlashCooldownPayload> CODEC =
            StreamCodec.composite(ByteBufCodecs.VAR_INT,
                    WorldSlashCooldownPayload::remainingTicks, WorldSlashCooldownPayload::new);

    @Override
    public Type<WorldSlashCooldownPayload> type() { return TYPE; }
}
""", encoding="utf-8")
(JAVA / "RiftWolfJumpPayload.java").write_text("""package com.example.riftlord;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

/** Edge-triggered jump request from the player currently riding a Rift Wolf. */
public record RiftWolfJumpPayload(int press) implements CustomPacketPayload {
    public static final Type<RiftWolfJumpPayload> TYPE =
            new Type<>(ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "rift_wolf_jump"));
    public static final StreamCodec<RegistryFriendlyByteBuf, RiftWolfJumpPayload> CODEC =
            StreamCodec.composite(ByteBufCodecs.VAR_INT, RiftWolfJumpPayload::press, RiftWolfJumpPayload::new);

    @Override
    public Type<RiftWolfJumpPayload> type() { return TYPE; }
}
""", encoding="utf-8")

# Dedicated server-to-client cooldown state and client-to-server mount jump input.
riftlord = JAVA / "RiftLord.java"
replace_once(
    riftlord,
    """            net.playToServer(UsePayload.TYPE, UsePayload.CODEC,
                    (payload, ctx) -> Abilities.use(ctx.player(), payload.ability()));
""",
    """            net.playToServer(UsePayload.TYPE, UsePayload.CODEC,
                    (payload, ctx) -> Abilities.use(ctx.player(), payload.ability()));
            net.playToClient(WorldSlashCooldownPayload.TYPE, WorldSlashCooldownPayload.CODEC,
                    (payload, ctx) -> ctx.enqueueWork(() -> Client.worldSlashCooldown(payload)));
            net.playToServer(RiftWolfJumpPayload.TYPE, RiftWolfJumpPayload.CODEC,
                    (payload, ctx) -> RiftWolf.handleJumpRequest(ctx.player()));
"""
)
replace_once(
    riftlord,
    "        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent e) -> RiftIntro.onLogin(e.getEntity()));",
    """        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent e) -> {
            RiftIntro.onLogin(e.getEntity());
            Abilities.syncWorldSlashCooldown(e.getEntity());
        });"""
)

# Server is the authority for cooldown timing. Client receives remaining ticks as
# soon as the slash is used, on login, or after a rejected cooldown attempt.
abilities = JAVA / "Abilities.java"
replace_once(
    abilities,
    "import net.minecraft.server.level.ServerLevel;\n",
    "import net.minecraft.server.level.ServerLevel;\nimport net.minecraft.server.level.ServerPlayer;\n"
)
replace_once(
    abilities,
    """        if (now < ready[id]) {
            p.displayClientMessage(Component.translatable("msg.riftlord.cooldown",
                    (ready[id] - now + 19) / 20), true);
            return;
        }
""",
    """        if (now < ready[id]) {
            long remaining = ready[id] - now;
            if (id == 2) {
                syncWorldSlashCooldown(p);
                p.displayClientMessage(Component.literal("Мировой слэш на перезарядке: "
                        + Math.max(1, (remaining + 19) / 20) + " с"), true);
            } else {
                p.displayClientMessage(Component.translatable("msg.riftlord.cooldown",
                        (remaining + 19) / 20), true);
            }
            return;
        }
"""
)
replace_once(
    abilities,
    """        ready[id] = now + (RiftGear.has(p, RiftLord.RIFT_WEAVE.get()) ? COOLDOWN[id] * 3L / 4 : COOLDOWN[id]);
""",
    """        long cooldownTicks = RiftGear.has(p, RiftLord.RIFT_WEAVE.get())
                ? COOLDOWN[id] * 3L / 4 : COOLDOWN[id];
        ready[id] = now + cooldownTicks;
        if (id == 2) syncWorldSlashCooldown(p);
"""
)
replace_once(
    abilities,
    "    private static boolean overlapsExistingDomain(ServerLevel level, Vec3 center, UUID sameOwner) {",
    """    static void syncWorldSlashCooldown(Player player) {
        if (!(player instanceof ServerPlayer serverPlayer)
                || !(player.level() instanceof ServerLevel level)) return;
        long[] cooldowns = READY.get(player.getUUID());
        long remaining = cooldowns == null ? 0L
                : Math.max(0L, cooldowns[2] - level.getGameTime());
        PacketDistributor.sendToPlayer(serverPlayer,
                new WorldSlashCooldownPayload((int) Math.min(Integer.MAX_VALUE, remaining)));
    }

    private static boolean overlapsExistingDomain(ServerLevel level, Vec3 center, UUID sameOwner) {"""
)

# World slash UI: a cooldown prompt replaces charge particles/bar; charging starts
# only after the server-authoritative timer reaches zero.
client = JAVA / "Client.java"
replace_once(
    client,
    "    private static final int CHARGE = 30; // 1,5 секунды\n    private static int held;\n\n    private static void charge() {\n        var player = Minecraft.getInstance().player;\n        if (player == null || !KEYS[2].isDown() || !Abilities.fullSet(player)) { held = 0; return; }\n        if (held > CHARGE) return; // чтобы повторить, отпустите кнопку\n        held++;\n",
    """    private static final int CHARGE = 30; // 1,5 секунды
    private static int held;
    private static long worldSlashCooldownUntil;
    private static boolean worldSlashCooldownPrompt;
    private static boolean wolfJumpKeyWasDown;

    static void worldSlashCooldown(WorldSlashCooldownPayload payload) {
        Minecraft mc = Minecraft.getInstance();
        held = 0;
        long remaining = Math.max(0L, payload.remainingTicks());
        worldSlashCooldownUntil = mc.level == null ? 0L : mc.level.getGameTime() + remaining;
        worldSlashCooldownPrompt = remaining > 0L && KEYS[2].isDown();
    }

    private static int worldSlashCooldownRemaining() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return 0;
        return (int) Math.max(0L, worldSlashCooldownUntil - mc.level.getGameTime());
    }

    private static void wolfJumpInput() {
        Minecraft mc = Minecraft.getInstance();
        boolean mountedOnRiftWolf = mc.player != null && mc.player.getVehicle() instanceof RiftWolf;
        boolean jumpDown = mountedOnRiftWolf && mc.options.keyJump.isDown();
        if (jumpDown && !wolfJumpKeyWasDown) {
            PacketDistributor.sendToServer(new RiftWolfJumpPayload(1));
        }
        wolfJumpKeyWasDown = jumpDown;
    }

    private static void charge() {
        Minecraft mc = Minecraft.getInstance();
        var player = mc.player;
        if (player == null || !Abilities.fullSet(player)) {
            held = 0;
            worldSlashCooldownPrompt = false;
            return;
        }
        if (!KEYS[2].isDown()) {
            held = 0;
            worldSlashCooldownPrompt = false;
            return;
        }
        int cooldownRemaining = worldSlashCooldownRemaining();
        if (cooldownRemaining > 0) {
            held = 0;
            worldSlashCooldownPrompt = true;
            return;
        }
        worldSlashCooldownPrompt = false;
        if (held > CHARGE) return; // чтобы повторить, отпустите кнопку
        held++;
"""
)
replace_once(
    client,
    """            String status = charge == CHARGE ? "ГОТОВО" : (charge * 100 / CHARGE) + "%";
            g.drawCenteredString(mc.font, Component.literal(status),
                    centerX, panelY + 23, charge == CHARGE ? 0xFFFFA0B0 : 0xFFD95A70);
        }
}
""",
    """            String status = charge == CHARGE ? "ГОТОВО" : (charge * 100 / CHARGE) + "%";
            g.drawCenteredString(mc.font, Component.literal(status),
                    centerX, panelY + 23, charge == CHARGE ? 0xFFFFA0B0 : 0xFFD95A70);
        }
        int cooldownRemaining = worldSlashCooldownRemaining();
        if (worldSlashCooldownPrompt && cooldownRemaining > 0) {
            int centerX = g.guiWidth() / 2;
            int panelX = centerX - 85;
            int panelY = g.guiHeight() - 58;
            g.fill(panelX, panelY, panelX + 170, panelY + 34, 0xC80A050B);
            g.fill(panelX, panelY, panelX + 170, panelY + 1, 0xFF8D1830);
            g.drawCenteredString(mc.font, Component.literal("МИРОВОЙ СЛЭШ"),
                    centerX, panelY + 5, 0xFFFF7188);
            g.drawCenteredString(mc.font, Component.literal("ПЕРЕЗАРЯДКА: "
                    + ((cooldownRemaining + 19) / 20) + " с"),
                    centerX, panelY + 19, 0xFFD95A70);
        }
}
"""
)
replace_once(
    client,
    """            if (mc.level == null) {
                DOMAIN_ANIMATIONS.clear();
                ABILITY_ANIMATIONS.clear();
                ACTIVE_DOMAINS.clear();
            } else {
""",
    """            if (mc.level == null) {
                DOMAIN_ANIMATIONS.clear();
                ABILITY_ANIMATIONS.clear();
                ACTIVE_DOMAINS.clear();
                worldSlashCooldownUntil = 0L;
                worldSlashCooldownPrompt = false;
                held = 0;
                wolfJumpKeyWasDown = false;
            } else {
"""
)
replace_once(
    client,
    """            for (int i = 0; i < KEYS.length; i++)
                while (KEYS[i].consumeClick())
""",
    """            wolfJumpInput();
            for (int i = 0; i < KEYS.length; i++)
                while (KEYS[i].consumeClick())
"""
)

# Replace unreliable polling of LivingEntity.jumping with an explicit edge-triggered
# packet from the rider's client. Server validates ownership/passenger state.
wolf = JAVA / "RiftWolf.java"
replace_once(
    wolf,
    "import net.minecraft.network.syncher.EntityDataAccessor;\n",
    "import net.minecraft.core.BlockPos;\nimport net.minecraft.network.syncher.EntityDataAccessor;\n"
)
replace_once(wolf, "    private boolean jumpWasDown;\n", "")
replace_once(
    wolf,
    """    private void performRuneJump() {
""",
    """    static void handleJumpRequest(Player rider) {
        if (rider != null && rider.getVehicle() instanceof RiftWolf wolf) {
            wolf.requestRiderJump(rider);
        }
    }

    private boolean groundedForRiderJump() {
        if (onGround() && getDeltaMovement().y <= 0.08) return true;
        double feetY = getBoundingBox().minY();
        BlockPos belowFeet = BlockPos.containing(getX(), feetY - 0.11, getZ());
        return getDeltaMovement().y <= 0.08
                && feetY - (belowFeet.getY() + 1.0) <= 0.12
                && level().getBlockState(belowFeet).blocksMotion();
    }

    private void requestRiderJump(Player rider) {
        if (level().isClientSide || !isAlive() || isRecalling() || !isVehicle()
                || getControllingPassenger() != rider || !isOwnedBy(rider)) return;

        if (groundedForRiderJump()) {
            jumpsUsed = 1;
            Vec3 velocity = getDeltaMovement();
            Vec3 forward = horizontalForward();
            setDeltaMovement(velocity.x * 0.78 + forward.x * 0.08, 0.64,
                    velocity.z * 0.78 + forward.z * 0.08);
            hasImpulse = true;
            level().playSound(null, blockPosition(), SoundEvents.WOLF_STEP,
                    SoundSource.NEUTRAL, 0.8F, 0.72F);
        } else if (jumpsUsed == 1) {
            performRuneJump();
        }
    }

    private void performRuneJump() {
"""
)
replace_once(
    wolf,
    """            // NeoForge access transformer exposes the server-synchronised jump input.
            boolean jumpDown = rider.jumping;
            if (!level().isClientSide) {
                if (onGround() && getDeltaMovement().y <= 0.08) jumpsUsed = 0;
                if (jumpDown && !jumpWasDown) {
                    if (onGround()) {
                        jumpsUsed = 1;
                        Vec3 v = getDeltaMovement();
                        Vec3 f = horizontalForward();
                        setDeltaMovement(v.x * 0.78 + f.x * 0.08, 0.64,
                                v.z * 0.78 + f.z * 0.08);
                        hasImpulse = true;
                        level().playSound(null, blockPosition(), SoundEvents.WOLF_STEP,
                                SoundSource.NEUTRAL, 0.8F, 0.72F);
                    } else if (jumpsUsed == 1) {
                        performRuneJump();
                    }
                }
                jumpWasDown = jumpDown;
            }

""",
    ""
)
replace_once(wolf, "            jumpWasDown = false;\n", "")

if "rider.jumping" in wolf.read_text(encoding="utf-8") or "jumpWasDown" in wolf.read_text(encoding="utf-8"):
    raise SystemExit("RiftWolf still polls the old LivingEntity.jumping state")
if "worldSlashCooldownPrompt" not in client.read_text(encoding="utf-8"):
    raise SystemExit("World Slash cooldown prompt was not installed")

print("Applied server-synced World Slash cooldown UI and explicit Rift Wolf rider jump input.")
