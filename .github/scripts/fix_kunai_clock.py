from pathlib import Path

path = Path("src/main/java/com/example/riftlord/RiftKunaiManager.java")
source = path.read_text(encoding="utf-8")

def replace_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one matching block, found {count}.")
    source = source.replace(old, new, 1)

# Game time is dimension-local. Use the Overworld clock as the server-wide
# tick source so a dimension change cannot extend or instantly expire cooldowns.
replace_once("        long now = level.getGameTime();",
             "        long now = player.getServer().overworld().getGameTime();",
             "kunai ability clock")
replace_once("player.serverLevel().getGameTime() + 300L",
             "player.getServer().overworld().getGameTime() + 300L",
             "kunai mark expiry clock")
replace_once("    private static void serverTick(MinecraftServer server) {\n        MARKS.entrySet().removeIf(entry -> {",
             "    private static void serverTick(MinecraftServer server) {\n        long now = server.overworld().getGameTime();\n        MARKS.entrySet().removeIf(entry -> {",
             "kunai global server clock")
replace_once("player.serverLevel().getGameTime() >= mark.expiresAt()",
             "now >= mark.expiresAt()",
             "kunai mark expiry comparison")
expiry_check = "player.serverLevel().getGameTime() >= entry.getValue()"
if source.count(expiry_check) != 2:
    raise SystemExit("Kunai flight and cooldown expiry checks should both use the same dimension-local expression.")
source = source.replace(expiry_check, "now >= entry.getValue()")
if "long now = server.overworld().getGameTime();" not in source:
    raise SystemExit("Kunai manager global clock was not installed.")
path.write_text(source, encoding="utf-8")
print("Kunai timers now use the server-wide Overworld clock across dimensions.")
