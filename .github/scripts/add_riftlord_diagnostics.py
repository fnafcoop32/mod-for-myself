from pathlib import Path

ROOT = Path("src/main/java/com/example/riftlord")

def replace_once(path: Path, old: str, new: str, label: str):
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor in {path}, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

# A small opt-in diagnostic logger. It deliberately writes to latest.log so the
# user can attach one ordinary Minecraft log without installing extra tools.
diag_path = ROOT / "RiftlordDiagnostics.java"
diag_source = r'''package com.example.riftlord;

import com.mojang.logging.LogUtils;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import org.slf4j.Logger;

final class RiftlordDiagnostics {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static volatile boolean enabled;
    private static long tickStartedAt;
    private static long measuredTicks;

    private RiftlordDiagnostics() {}

    static void boot() {
        LOGGER.info("[RiftLord-DIAG] Diagnostic commands ready. Use /riftlord debug on to enable detailed logging.");
    }

    static void register(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("riftlord")
                .then(Commands.literal("debug")
                        .then(Commands.literal("on").executes(context -> {
                            enabled = true;
                            LOGGER.info("[RiftLord-DIAG] ========== DIAGNOSTICS ENABLED ==========");
                            context.getSource().sendSuccess(
                                    () -> Component.literal("Rift Lord: диагностика включена. Воспроизведи проблему, затем выполни /riftlord debug dump."),
                                    false);
                            return 1;
                        }))
                        .then(Commands.literal("off").executes(context -> {
                            enabled = false;
                            LOGGER.info("[RiftLord-DIAG] Diagnostics disabled.");
                            context.getSource().sendSuccess(
                                    () -> Component.literal("Rift Lord: диагностика выключена."),
                                    false);
                            return 1;
                        }))
                        .then(Commands.literal("status").executes(context -> {
                            context.getSource().sendSuccess(
                                    () -> Component.literal("Rift Lord diagnostics: " + (enabled ? "ON" : "OFF")),
                                    false);
                            return 1;
                        }))
                        .then(Commands.literal("dump").executes(context -> {
                            MinecraftServer server = context.getSource().getServer();
                            event("MANUAL_DUMP", "players=" + server.getPlayerList().getPlayers().size());
                            for (ServerPlayer player : server.getPlayerList().getPlayers()) {
                                event("PLAYER", describe(player));
                                if (player.getVehicle() != null) {
                                    var mount = player.getVehicle();
                                    event("MOUNT", "player=" + player.getGameProfile().getName()
                                            + " type=" + mount.getType()
                                            + " id=" + mount.getId()
                                            + " pos=" + mount.blockPosition()
                                            + " onGround=" + mount.onGround()
                                            + " velocity=" + mount.getDeltaMovement());
                                }
                            }
                            context.getSource().sendSuccess(
                                    () -> Component.literal("Rift Lord: снимок состояния записан в logs/latest.log."),
                                    false);
                            return 1;
                        }))));
    }

    static boolean enabled() {
        return enabled;
    }

    static void event(String tag, String details) {
        if (enabled) LOGGER.info("[RiftLord-DIAG] {} | {}", tag, details);
    }

    static long begin(String tag, String details) {
        if (!enabled) return -1L;
        long started = System.nanoTime();
        LOGGER.info("[RiftLord-DIAG] BEGIN {} | {}", tag, details);
        return started;
    }

    static void finish(String tag, String details, long started) {
        if (started < 0L || !enabled) return;
        long elapsedMs = (System.nanoTime() - started) / 1_000_000L;
        LOGGER.info("[RiftLord-DIAG] END {} | {} | elapsed={}ms", tag, details, elapsedMs);
    }

    static void failure(String tag, String details, Throwable failure) {
        if (enabled) LOGGER.error("[RiftLord-DIAG] FAILURE {} | {}", tag, details, failure);
    }

    static String describe(Player player) {
        return "name=" + player.getGameProfile().getName()
                + " uuid=" + player.getUUID()
                + " dimension=" + player.level().dimension().location()
                + " pos=" + player.position()
                + " velocity=" + player.getDeltaMovement()
                + " alive=" + player.isAlive();
    }

    static void tickStart() {
        if (enabled) tickStartedAt = System.nanoTime();
    }

    static void tickEnd(MinecraftServer server) {
        if (!enabled) return;
        long now = System.nanoTime();
        long elapsedMs = tickStartedAt == 0L ? 0L : (now - tickStartedAt) / 1_000_000L;
        tickStartedAt = 0L;
        measuredTicks++;
        if (elapsedMs >= 100L) {
            event("SLOW_SERVER_TICK", "elapsed=" + elapsedMs + "ms players="
                    + server.getPlayerList().getPlayers().size());
        }
        if (measuredTicks % 200L == 0L) {
            event("SERVER_HEARTBEAT", "ticks=" + measuredTicks + " players="
                    + server.getPlayerList().getPlayers().size()
                    + " levels=" + server.levelKeys().size());
        }
    }
}
'''
diag_path.write_text(diag_source, encoding="utf-8")

# Register the command and measure the full logical server tick.
riftlord_path = ROOT / "RiftLord.java"
source = riftlord_path.read_text(encoding="utf-8")
old_payload = '''            net.playToServer(UsePayload.TYPE, UsePayload.CODEC,
                    (payload, ctx) -> Abilities.use(ctx.player(), payload.ability()));'''
new_payload = '''            net.playToServer(UsePayload.TYPE, UsePayload.CODEC, (payload, ctx) -> {
                RiftlordDiagnostics.event("ABILITY_PAYLOAD",
                        RiftlordDiagnostics.describe(ctx.player()) + " ability=" + payload.ability());
                Abilities.use(ctx.player(), payload.ability());
            });'''
if source.count(old_payload) != 1:
    raise SystemExit("Cannot instrument the UsePayload handler safely.")
source = source.replace(old_payload, new_payload, 1)

old_player_tick = '        NeoForge.EVENT_BUS.addListener((PlayerTickEvent.Post e) -> Abilities.tick(e.getEntity()));'
new_player_tick = '''        NeoForge.EVENT_BUS.addListener((PlayerTickEvent.Post e) -> {
            Abilities.tick(e.getEntity());
            if (e.getEntity() instanceof net.minecraft.server.level.ServerPlayer player
                    && player.tickCount % 20 == 0
                    && player.getVehicle() instanceof RiftWolf wolf) {
                RiftlordDiagnostics.event("WOLF_RIDE",
                        "player=" + player.getGameProfile().getName()
                                + " wolfId=" + wolf.getId()
                                + " wolfPos=" + wolf.blockPosition()
                                + " onGround=" + wolf.onGround()
                                + " velocity=" + wolf.getDeltaMovement()
                                + " passengers=" + wolf.getPassengers().size());
            }
        });
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.RegisterCommandsEvent e) ->
                RiftlordDiagnostics.register(e));
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.tick.ServerTickEvent.Pre e) ->
                RiftlordDiagnostics.tickStart());'''
if source.count(old_player_tick) != 1:
    raise SystemExit("Cannot instrument PlayerTickEvent.Post safely.")
source = source.replace(old_player_tick, new_player_tick, 1)

old_server_tick = '''        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.tick.ServerTickEvent.Post e) -> {
            Abilities.serverTick(e.getServer());
            RiftArenaManager.serverTick(e.getServer());
        });'''
new_server_tick = '''        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.tick.ServerTickEvent.Post e) -> {
            Abilities.serverTick(e.getServer());
            RiftArenaManager.serverTick(e.getServer());
            RiftlordDiagnostics.tickEnd(e.getServer());
        });'''
if source.count(old_server_tick) != 1:
    raise SystemExit("Cannot instrument ServerTickEvent.Post safely.")
source = source.replace(old_server_tick, new_server_tick, 1)

old_logout = '        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> Abilities.forget(e.getEntity()));'
new_logout = '''        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent e) ->
                RiftlordDiagnostics.event("PLAYER_LOGIN", RiftlordDiagnostics.describe(e.getEntity())));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> {
            RiftlordDiagnostics.event("PLAYER_LOGOUT", RiftlordDiagnostics.describe(e.getEntity()));
            Abilities.forget(e.getEntity());
        });'''
if source.count(old_logout) != 1:
    raise SystemExit("Cannot instrument player logout safely.")
source = source.replace(old_logout, new_logout, 1)

old_stop = '        NeoForge.EVENT_BUS.addListener((ServerStoppingEvent e) -> Abilities.clearAllDomains());'
new_stop = '''        NeoForge.EVENT_BUS.addListener((ServerStoppingEvent e) -> {
            RiftlordDiagnostics.event("SERVER_STOPPING", "server is stopping");
            Abilities.clearAllDomains();
        });'''
if source.count(old_stop) != 1:
    raise SystemExit("Cannot instrument server shutdown safely.")
source = source.replace(old_stop, new_stop, 1)

old_ctor = '    public RiftLord(IEventBus bus) {'
new_ctor = '''    public RiftLord(IEventBus bus) {
        RiftlordDiagnostics.boot();'''
if source.count(old_ctor) != 1:
    raise SystemExit("Cannot locate RiftLord constructor safely.")
source = source.replace(old_ctor, new_ctor, 1)
riftlord_path.write_text(source, encoding="utf-8")

# Record the two wolf jump requests and the point where the queued impulse is applied.
wolf_path = ROOT / "RiftWolf.java"
wolf = wolf_path.read_text(encoding="utf-8")
for old, tag in (
    ("            queuedJumpVelocity = 0.84;\\n", "FIRST"),
    ("            queuedJumpVelocity = 1.05;\\n", "RUNE"),
):
    new = old + f'''            RiftlordDiagnostics.event("WOLF_JUMP_REQUEST",
                    "kind={tag} jumpsUsed=" + jumpsUsed + " pos=" + blockPosition()
                            + " grounded=" + onGround() + " velocity=" + getDeltaMovement());
'''
    if wolf.count(old) != 1:
        raise SystemExit(f"Cannot instrument {tag} wolf jump assignment; found {wolf.count(old)}.")
    wolf = wolf.replace(old, new, 1)

old_apply = '''            jumpResetDelay = 6;'''
new_apply = '''            jumpResetDelay = 6;
            RiftlordDiagnostics.event("WOLF_JUMP_APPLIED",
                    "jumpsUsed=" + jumpsUsed + " pos=" + blockPosition()
                            + " grounded=" + onGround() + " velocity=" + getDeltaMovement());'''
if wolf.count(old_apply) != 1:
    raise SystemExit("Cannot instrument the queued wolf jump application safely.")
wolf = wolf.replace(old_apply, new_apply, 1)
wolf_path.write_text(wolf, encoding="utf-8")

# Time every Citadel piece/chunk postProcess call and explicitly log exceptions
# before rethrowing them, preserving the original failure behavior.
piece_path = ROOT / "worldgen/RiftCitadelPiece.java"
if not piece_path.is_file():
    raise SystemExit("RiftCitadelPiece.java is missing; refusing a partial diagnostic build.")
piece = piece_path.read_text(encoding="utf-8")
post_start = piece.find("public void postProcess(WorldGenLevel level")
post_end = piece.find("\\n    private Ctx context(", post_start)
if post_start < 0 or post_end < 0:
    raise SystemExit("Cannot locate the Citadel postProcess method boundaries.")
post = piece[post_start:post_end]
open_brace = post.find("{")
close_brace = post.rfind("}")
if open_brace < 0 or close_brace <= open_brace:
    raise SystemExit("Citadel postProcess braces are invalid.")
body = post[open_brace + 1:close_brace]
if "RiftlordDiagnostics.begin(" in body:
    raise SystemExit("Citadel diagnostics already appear to be installed.")
detail = 'String riftlordDiagDetail = "chunkBox=" + box + " pieceBox=" + this.boundingBox;'
wrapped = """{
        """ + detail + """
        long riftlordDiagStarted = RiftlordDiagnostics.begin("CITADEL_POST_PROCESS", riftlordDiagDetail);
        try {""" + body + """
        } catch (RuntimeException | Error failure) {
            RiftlordDiagnostics.failure("CITADEL_POST_PROCESS", riftlordDiagDetail, failure);
            throw failure;
        } finally {
            RiftlordDiagnostics.finish("CITADEL_POST_PROCESS", riftlordDiagDetail, riftlordDiagStarted);
        }
    }"""
piece = piece[:post_start] + post[:open_brace] + wrapped + piece[post_end:]
piece_path.write_text(piece, encoding="utf-8")

# Fail closed on missing expected instrumentation so a JAR cannot silently omit
# the requested diagnostic coverage.
checks = {
    "command": "Commands.literal(\\"debug\\")",
    "wolf request": 'event("WOLF_JUMP_REQUEST"',
    "wolf applied": 'event("WOLF_JUMP_APPLIED"',
    "citadel timing": 'begin("CITADEL_POST_PROCESS"',
    "ability packet": 'event("ABILITY_PAYLOAD"',
}
combined = diag_source + source + wolf + piece
for label, needle in checks.items():
    if needle not in combined:
        raise SystemExit(f"Diagnostic validation failed: missing {label}.")
print("Rift Lord diagnostic mode installed: command, ability payloads, wolf jump/riding state, server tick timing, and Citadel generation timing/errors.")
