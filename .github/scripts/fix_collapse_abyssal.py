from pathlib import Path
import json

ROOT = Path("src/main/java/com/example/riftlord")
LANG = Path("src/main/resources/assets/riftlord/lang")


def replace_once(path: Path, old: str, new: str, label: str) -> None:
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{path.name}: expected one {label} anchor, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


# Keep the cooldown slot private to the dedicated Abyss armor ability.
abilities = ROOT / "Abilities.java"
replace_once(
    abilities,
    "            case 6 -> startCollapse(level, p, now);\n",
    "",
    "remove generic Rift-set Collapse dispatch",
)
replace_once(
    abilities,
    "        if (id == 4) { Phase.use(p); return; }\n",
    "        if (id == 4) { Phase.use(p); return; }\n"
    "        if (id == 6) return; // Коллапс доступен только в полном комплекте Бездны.\n",
    "block generic Collapse payload",
)
anchor = "    static void syncWorldSlashCooldown(Player player) {\n"
method = """    static void useCollapse(Player p) {
        if (Phase.active(p) || !p.isAlive() || p.isSpectator()
                || !(p.level() instanceof ServerLevel level)
                || !AbyssalAbilityManager.fullSet(p)) return;
        if (COLLAPSES.containsKey(p.getUUID())) return;
        long now = level.getGameTime();
        long[] ready = READY.computeIfAbsent(p.getUUID(), u -> new long[COOLDOWN.length]);
        if (now < ready[6]) {
            p.displayClientMessage(Component.literal("Коллапс на перезарядке: "
                    + Math.max(1, (ready[6] - now + 19) / 20) + " с"), true);
            return;
        }
        ready[6] = now + COOLDOWN[6];
        SpatialInstability.add(p);
        startCollapse(level, p, now);
    }

"""
replace_once(abilities, anchor, method + anchor, "dedicated Abyss Collapse entry point")
replace_once(
    abilities,
    "            if (collapse.level != level || !p.isAlive() || !fullSet(p)) {\n",
    "            if (collapse.level != level || !p.isAlive() || !AbyssalAbilityManager.fullSet(p)) {\n",
    "Abyss armor collapse lifetime validation",
)
replace_once(
    abilities,
    "level.playSound(null, at, SoundEvents.GENERIC_EXPLODE,\n",
    "level.playSound(null, at, SoundEvents.GENERIC_EXPLODE.value(),\n",
    "NeoForge explosion sound holder",
)


replace_once(
    abilities,
    "SoundEvents.WARDEN_HEARTBEAT,\n                SoundSource.PLAYERS, 1.35F, 0.55);",
    "SoundEvents.WARDEN_HEARTBEAT,\n                SoundSource.PLAYERS, 1.35F, 0.55F);",
    "float sound pitch for Collapse charge",
)

abyss = ROOT / "AbyssalAbilityManager.java"
replace_once(
    abyss,
    "        } else if (action == 2) {\n            beginEcho(owner);\n        }\n",
    "        } else if (action == 2) {\n            beginEcho(owner);\n        } else if (action == 3) {\n            Abilities.useCollapse(owner);\n        }\n",
    "Abyss payload Collapse dispatch",
)

client = ROOT / "Client.java"
replace_once(
    client,
    '            key("phase", InputConstants.KEY_H), key("chain", InputConstants.KEY_J),\n'
    '            key("collapse", InputConstants.KEY_C)};\n',
    '            key("phase", InputConstants.KEY_H), key("chain", InputConstants.KEY_J)};\n',
    "remove Collapse from Rift key array",
)
replace_once(
    client,
    'private static final String[] NAMES = {"slash", "double", "world", "domain", "phase", "chain", "collapse"};',
    'private static final String[] NAMES = {"slash", "double", "world", "domain", "phase", "chain"};',
    "remove Collapse from Rift HUD labels",
)
replace_once(
    client,
    "    private static final KeyMapping ABYSSAL_ECHO_KEY = KEYS[0];\n",
    "    private static final KeyMapping ABYSSAL_ECHO_KEY = KEYS[0];\n"
    '    private static final KeyMapping ABYSSAL_COLLAPSE_KEY = key("collapse", InputConstants.KEY_C);\n',
    "dedicated Abyss Collapse key mapping",
)
replace_once(
    client,
    "int total = (riftSet ? KEYS.length * lineHeight : 0) + (abyssalSet ? 24 : 0);",
    "int total = (riftSet ? KEYS.length * lineHeight : 0) + (abyssalSet ? 32 : 0);",
    "Abyss HUD height",
)
replace_once(
    client,
    '            g.drawString(mc.font, ABYSSAL_ECHO_KEY.getTranslatedKeyMessage().copy().append(" Эхо разлома"),\n'
    '                    2, baseY + row++ * lineHeight, 0xFFFF7188, true);\n'
    '            g.drawString(mc.font, Component.literal("ПКМ Выбрать разлом (только в Изнанке)"),\n',
    '            g.drawString(mc.font, ABYSSAL_ECHO_KEY.getTranslatedKeyMessage().copy().append(" Эхо разлома"),\n'
    '                    2, baseY + row++ * lineHeight, 0xFFFF7188, true);\n'
    '            g.drawString(mc.font, ABYSSAL_COLLAPSE_KEY.getTranslatedKeyMessage().copy().append(" Коллапс"),\n'
    '                    2, baseY + row++ * lineHeight, 0xFFFF5368, true);\n'
    '            g.drawString(mc.font, Component.literal("ПКМ Выбрать разлом (только в Изнанке)"),\n',
    "Abyss HUD Collapse row",
)
replace_once(
    client,
    "            e.register(ABYSSAL_KEY);\n",
    "            e.register(ABYSSAL_KEY);\n            e.register(ABYSSAL_COLLAPSE_KEY);\n",
    "register dedicated Abyss Collapse key",
)
replace_once(
    client,
    "            while (ABYSSAL_KEY.consumeClick())\n"
    "                PacketDistributor.sendToServer(new AbyssalAbilityPayload(0, -1));\n",
    "            while (ABYSSAL_KEY.consumeClick())\n"
    "                PacketDistributor.sendToServer(new AbyssalAbilityPayload(0, -1));\n"
    "            while (ABYSSAL_COLLAPSE_KEY.consumeClick()) {\n"
    "                if (mc.player != null && AbyssalAbilityManager.fullSet(mc.player))\n"
    "                    PacketDistributor.sendToServer(new AbyssalAbilityPayload(3, -1));\n"
    "            }\n",
    "dedicated Collapse input dispatch",
)

for filename, key_label in (("ru_ru.json", "Коллапс пространства"), ("en_us.json", "Spatial Collapse")):
    path = LANG / filename
    data = json.loads(path.read_text(encoding="utf-8"))
    data["key.riftlord.collapse"] = key_label
    data["hud.riftlord.collapse"] = "коллапс" if filename == "ru_ru.json" else "collapse"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print("Collapse moved to full Abyss armor only; dedicated C key, 45s cooldown, validated server dispatch, safe explosion sound.")
