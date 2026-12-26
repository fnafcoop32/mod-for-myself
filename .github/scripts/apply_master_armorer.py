#!/usr/bin/env python3
"""Integrate the Master Armorer set into the generated NeoForge project."""
from pathlib import Path
import json
import random
import sys
from PIL import Image, ImageDraw

ROOT = Path(sys.argv[1])
JAVA = ROOT / "java/com/example/riftlord"
ASSETS = ROOT / "resources/assets/riftlord"
DATA = ROOT / "resources/data/riftlord"

def once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor, found {count}.")
    return source.replace(old, new, 1)

# Java classes are kept in the repository beside this patch and copied only into
# the generated MDK source tree.
source_root = Path(".github/scripts/master_armorer/source/java/com/example/riftlord")
for source in source_root.glob("*.java"):
    (JAVA / source.name).write_text(source.read_text(encoding="utf-8"), encoding="utf-8")

# 1. A separate armor material, item holders and the hidden display-only items.
lord_path = JAVA / "RiftLord.java"
lord = lord_path.read_text(encoding="utf-8")
material_anchor = """    // Keep this order stable: Abilities.fullSet uses chestplate, leggings, boots.
"""
material_insert = """    static final Holder<ArmorMaterial> MASTER_ARMORER = MATERIALS.register("master_armorer", () -> new ArmorMaterial(
            Map.of(ArmorItem.Type.HELMET, 3, ArmorItem.Type.CHESTPLATE, 8,
                   ArmorItem.Type.LEGGINGS, 6, ArmorItem.Type.BOOTS, 3),
            18, RiftSounds.ARMOR_EQUIP, () -> Ingredient.of(Items.NETHERITE_INGOT),
            List.of(new ArmorMaterial.Layer(ResourceLocation.fromNamespaceAndPath(ID, "master_armorer"))),
            3.0f, 0.1f));

"""
lord = once(lord, material_anchor, material_insert + material_anchor, "Master Armorer material")
abyss_helmet_anchor = """    static final DeferredHolder<Item, ArmorItem> ABYSSAL_HELMET =
            abyssalArmor("abyssal_helmet", ArmorItem.Type.HELMET);
"""
armor_items = """    static DeferredHolder<Item, ArmorItem> masterArmorerArmor(String name, ArmorItem.Type type) {
        return ITEMS.register(name, () -> new ArmorItem(MASTER_ARMORER, type,
                new Item.Properties().durability(type.getDurability(34))));
    }

    static final List<DeferredHolder<Item, ArmorItem>> MASTER_ARMORER_ARMOR = List.of(
            masterArmorerArmor("master_armorer_chestplate", ArmorItem.Type.CHESTPLATE),
            masterArmorerArmor("master_armorer_leggings", ArmorItem.Type.LEGGINGS),
            masterArmorerArmor("master_armorer_boots", ArmorItem.Type.BOOTS));
    static final DeferredHolder<Item, ArmorItem> MASTER_ARMORER_HELMET =
            masterArmorerArmor("master_armorer_helmet", ArmorItem.Type.HELMET);

    // These are 3D display props for the ability animations, not normal loot items.
    static final DeferredHolder<Item, Item> ARMORER_HAND = ITEMS.register("armorer_hand",
            () -> new Item(new Item.Properties().stacksTo(1)));
    static final DeferredHolder<Item, Item> ARMORER_CRATE = ITEMS.register("armorer_crate",
            () -> new Item(new Item.Properties().stacksTo(1)));
"""
lord = once(lord, abyss_helmet_anchor, abyss_helmet_anchor + "\n" + armor_items, "Master Armorer armor items")
wolf_entity_anchor = """    static final DeferredHolder<EntityType<?>, EntityType<RiftWolf>> RIFT_WOLF = ENTITY_TYPES.register("rift_wolf","""
wolf_entity_insert = """    static final DeferredHolder<EntityType<?>, EntityType<ArmorerWeaponDisplay>> ARMORER_DISPLAY = ENTITY_TYPES.register("armorer_display",
            () -> EntityType.Builder.of(ArmorerWeaponDisplay::new, MobCategory.MISC)
                    .sized(0.1F, 0.1F).clientTrackingRange(48).updateInterval(1)
                    .build("riftlord:armorer_display"));

"""
lord = once(lord, wolf_entity_anchor, wolf_entity_insert + wolf_entity_anchor, "Master Armorer display entity")

tab_anchor = """                    ABYSSAL_ARMOR.forEach(a -> out.accept(a.get()));
"""
lord = once(lord, tab_anchor, tab_anchor +
            """                    out.accept(MASTER_ARMORER_HELMET.get());
                    MASTER_ARMORER_ARMOR.forEach(a -> out.accept(a.get()));
""", "Master Armorer creative tab")

payload_anchor = """            net.playToServer(UsePayload.TYPE, UsePayload.CODEC, (payload, ctx) -> {
"""
payload_add = """            net.playToServer(MasterArmorerAbilityPayload.TYPE, MasterArmorerAbilityPayload.CODEC,
                    (payload, ctx) -> ctx.enqueueWork(() -> MasterArmorerAbilityManager.handle(
                            ctx.player(), payload.action(), payload.slot(), payload.session())));
            if (FMLEnvironment.dist.isClient()) {
                net.playToClient(MasterArmorerChoicesPayload.TYPE, MasterArmorerChoicesPayload.CODEC,
                        (payload, ctx) -> ctx.enqueueWork(() -> MasterArmorerScreen.open(payload)));
            }
"""
lord = once(lord, payload_anchor, payload_add + payload_anchor, "Master Armorer payload registration")

tick_anchor = """            SpatialInstability.tick(e.getEntity());
"""
lord = once(lord, tick_anchor, tick_anchor + """            MasterArmorerAbilityManager.tick(e.getEntity());
""", "Master Armorer player tick")
logout_anchor = """            AbyssalAbilityManager.forget(e.getEntity());
"""
lord = once(lord, logout_anchor, logout_anchor + """            MasterArmorerAbilityManager.forget(e.getEntity());
""", "Master Armorer logout cleanup")
init_anchor = """        AbyssalAbilityManager.init();
"""
lord = once(lord, init_anchor, init_anchor + """        MasterArmorerAbilityManager.init();
""", "Master Armorer event registration")
lord_path.write_text(lord, encoding="utf-8")

# 2. Route the existing four combat keys to this set only when it is worn.
client_path = JAVA / "Client.java"
client = client_path.read_text(encoding="utf-8")
layer_anchor = """                playerRenderer.addLayer(new AbyssalArmorLayer(playerRenderer));
"""
client = once(client, layer_anchor, layer_anchor +
              """                playerRenderer.addLayer(new MasterArmorerArmorLayer(playerRenderer));
""", "Master Armorer player render layer")
wolf_renderer_anchor = """            e.registerEntityRenderer(RiftLord.RIFT_WOLF.get(), RiftWolfModel.Renderer::new);
"""
client = once(client, wolf_renderer_anchor,
              """            e.registerEntityRenderer(RiftLord.ARMORER_DISPLAY.get(), ArmorerWeaponDisplayRenderer::new);
""" + wolf_renderer_anchor, "Master Armorer display renderer")
client = once(client,
    """        boolean abyssalSet = AbyssalAbilityManager.fullSet(mc.player);
        if (!riftSet && !abyssalSet) return;
""",
    """        boolean abyssalSet = AbyssalAbilityManager.fullSet(mc.player);
        boolean masterArmorerSet = MasterArmorerAbilityManager.fullSet(mc.player);
        if (!riftSet && !abyssalSet && !masterArmorerSet) return;
""", "Master Armorer HUD set check")
client = once(client,
    """        int total = (riftSet ? KEYS.length * lineHeight : 0) + (abyssalSet ? 32 : 0);
""",
    """        int total = (riftSet ? KEYS.length * lineHeight : 0)
                + (masterArmorerSet ? 4 * lineHeight : 0) + (abyssalSet ? 32 : 0);
""", "Master Armorer HUD height")
abyss_hud_anchor = """        if (abyssalSet) {
"""
master_hud = """        if (masterArmorerSet) {
            String[] labels = {"оружейный ящик / подобрать", "удар разлома", "оружейный залп", "территория арсенала"};
            for (int i = 0; i < 4; i++) {
                Component line = Component.empty().append(KEYS[i].getTranslatedKeyMessage())
                        .append(" ").append(labels[i]);
                g.drawString(mc.font, line, 2, baseY + row++ * lineHeight, 0xFFFF536D, true);
            }
        }
"""
client = once(client, abyss_hud_anchor, master_hud + abyss_hud_anchor, "Master Armorer HUD labels")
old_input = """            for (int i = 0; i < KEYS.length; i++) {
                while (KEYS[i].consumeClick()) {
                    if (i == 0) {
                        // R is shared: route by the armor set actually worn.
                        if (mc.player != null && AbyssalAbilityManager.fullSet(mc.player)) {
                            PacketDistributor.sendToServer(new AbyssalAbilityPayload(2, -1));
                        } else if (mc.player != null && Abilities.fullSet(mc.player)) {
                            PacketDistributor.sendToServer(new UsePayload(0));
                        }
                    } else if (i != 2) {
                        PacketDistributor.sendToServer(new UsePayload(i));
                    }
                }
            }
"""
new_input = """            for (int i = 0; i < KEYS.length; i++) {
                while (KEYS[i].consumeClick()) {
                    if (mc.player == null) continue;
                    if (MasterArmorerAbilityManager.fullSet(mc.player)) {
                        int action = switch (i) {
                            case 0 -> 0; // R: crate, or pick a weapon while inside the territory.
                            case 1 -> 2; // G: rift-hand impact.
                            case 2 -> 3; // V: airborne arsenal barrage.
                            case 3 -> 4; // B: closed weapon territory.
                            default -> -1;
                        };
                        if (action >= 0)
                            PacketDistributor.sendToServer(new MasterArmorerAbilityPayload(action, -1, 0));
                    } else if (i == 0) {
                        // R remains shared between the existing armor sets.
                        if (AbyssalAbilityManager.fullSet(mc.player)) {
                            PacketDistributor.sendToServer(new AbyssalAbilityPayload(2, -1));
                        } else if (Abilities.fullSet(mc.player)) {
                            PacketDistributor.sendToServer(new UsePayload(0));
                        }
                    } else if (i != 2) {
                        PacketDistributor.sendToServer(new UsePayload(i));
                    }
                }
            }
"""
client = once(client, old_input, new_input, "Master Armorer key routing")
client_path.write_text(client, encoding="utf-8")

# 3. Pixel-art texture atlases for the separate 3D armor mesh and its emissive runes.
rng = random.Random(20261226)
armor_dir = ASSETS / "textures/models/armor"
item_dir = ASSETS / "textures/item"
armor_dir.mkdir(parents=True, exist_ok=True)
item_dir.mkdir(parents=True, exist_ok=True)

base = Image.new("RGBA", (128, 128), (12, 8, 14, 255))
glow = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
draw = ImageDraw.Draw(base)
gd = ImageDraw.Draw(glow)
palette = [(11, 8, 14), (22, 12, 19), (40, 13, 23), (65, 15, 29),
           (93, 18, 35), (125, 22, 43), (163, 30, 52), (205, 43, 69)]
for y in range(0, 128, 8):
    for x in range(0, 128, 8):
        shade = palette[rng.randrange(len(palette))]
        draw.rectangle((x, y, x + 7, y + 7), fill=(*shade, 255))
        if rng.random() < 0.45:
            draw.line((x, y + 1, x + 7, y + 1), fill=(118, 29, 47, 255))
        if rng.random() < 0.28:
            draw.point((x + rng.randrange(8), y + rng.randrange(8)), fill=(220, 49, 73, 255))
# Repeated black-steel plate borders and rivets.
for y in (4, 36, 68, 100):
    for x in (4, 36, 68, 100):
        draw.rectangle((x, y, x + 27, y + 27), outline=(8, 6, 11, 255), width=2)
        draw.line((x + 3, y + 3, x + 24, y + 3), fill=(166, 42, 59, 255), width=1)
        for dx, dy in ((4, 4), (23, 4), (4, 23), (23, 23)):
            draw.point((x + dx, y + dy), fill=(231, 66, 83, 255))
# The emissive atlas is a network of thin crimson blade-runes, not a solid glow layer.
for x in range(8, 120, 16):
    gd.line((x, 6, x, 20), fill=(255, 35, 68, 255), width=2)
    gd.line((x - 3, 13, x + 3, 13), fill=(255, 80, 95, 255), width=1)
for y in range(8, 120, 16):
    gd.line((6, y, 22, y), fill=(255, 35, 68, 240), width=2)
    gd.line((14, y - 4, 14, y + 4), fill=(255, 80, 95, 240), width=1)
for x, y in ((32, 32), (64, 32), (96, 32), (32, 64), (64, 64), (96, 64),
             (32, 96), (64, 96), (96, 96)):
    gd.polygon([(x, y - 6), (x + 4, y), (x, y + 6), (x - 4, y)], fill=(255, 40, 76, 255))
base.save(armor_dir / "master_armorer_geometry.png")
glow.save(armor_dir / "master_armorer_geometry_glow.png")
Image.new("RGBA", (64, 32), (0, 0, 0, 0)).save(armor_dir / "master_armorer_layer_1.png")
Image.new("RGBA", (64, 32), (0, 0, 0, 0)).save(armor_dir / "master_armorer_layer_2.png")

def icon(kind: str) -> Image.Image:
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dark = (16, 10, 16, 255); plate = (72, 17, 30, 255); red = (235, 39, 67, 255)
    silver = (130, 113, 120, 255)
    if kind == "helmet":
        d.polygon([(3, 5), (5, 2), (7, 4), (8, 1), (10, 4), (13, 2), (13, 6), (12, 13), (4, 13)], fill=dark)
        d.rectangle((4, 6, 11, 11), fill=plate)
        d.rectangle((6, 7, 9, 8), fill=red); d.line((8, 4, 8, 12), fill=red)
    elif kind == "chestplate":
        d.polygon([(3, 2), (6, 3), (8, 4), (10, 3), (13, 2), (14, 7), (12, 14), (4, 14), (2, 7)], fill=dark)
        d.rectangle((4, 5, 11, 12), fill=plate); d.line((8, 5, 8, 11), fill=red, width=2)
        d.line((5, 8, 11, 8), fill=red)
    elif kind == "leggings":
        d.rectangle((3, 2, 7, 7), fill=dark); d.rectangle((9, 2, 13, 7), fill=dark)
        d.rectangle((3, 7, 6, 14), fill=plate); d.rectangle((10, 7, 13, 14), fill=plate)
        d.line((4, 9, 5, 12), fill=red); d.line((11, 9, 12, 12), fill=red)
    else:
        d.rectangle((3, 2, 7, 9), fill=dark); d.rectangle((9, 2, 13, 9), fill=dark)
        d.polygon([(3, 8), (7, 8), (8, 14), (2, 14)], fill=plate)
        d.polygon([(9, 8), (13, 8), (14, 14), (8, 14)], fill=plate)
        d.line((4, 10, 6, 10), fill=red); d.line((10, 10, 12, 10), fill=red)
    d.point((7, 6), fill=silver); d.point((9, 6), fill=silver)
    return im

for part in ("helmet", "chestplate", "leggings", "boots"):
    icon(part).save(item_dir / f"master_armorer_{part}.png")

# 3D hand prop: segmented gauntlet and squared fingers.
hand = Image.new("RGBA", (64, 64), (14, 8, 14, 255))
hd = ImageDraw.Draw(hand)
hd.rectangle((5, 5, 58, 58), fill=(20, 10, 18, 255))
hd.rectangle((8, 8, 55, 55), outline=(118, 30, 47, 255), width=3)
hd.rectangle((20, 7, 43, 51), fill=(45, 16, 27, 255))
for y in (12, 22, 32, 42):
    hd.rectangle((19, y, 44, y + 3), fill=(95, 24, 40, 255))
hd.rectangle((22, 46, 42, 58), fill=(70, 18, 33, 255))
hd.rectangle((26, 49, 38, 53), fill=(242, 40, 70, 255))
for x in (22, 28, 34, 40):
    hd.rectangle((x, 2, x + 3, 12), fill=(110, 31, 44, 255))
hd.rectangle((16, 39, 48, 47), fill=(130, 33, 50, 255))
hand.save(item_dir / "armorer_hand.png")

# 3D crate prop with iron corner fittings and a glowing red lock.
crate = Image.new("RGBA", (64, 64), (24, 10, 12, 255))
cd = ImageDraw.Draw(crate)
cd.rectangle((4, 5, 59, 58), fill=(47, 22, 20, 255), outline=(10, 8, 12, 255), width=4)
for y in (13, 28, 43):
    cd.line((8, y, 55, y), fill=(106, 49, 35, 255), width=3)
cd.rectangle((5, 6, 58, 15), fill=(31, 17, 19, 255), outline=(139, 38, 52, 255), width=2)
cd.rectangle((7, 48, 56, 55), fill=(18, 12, 16, 255))
for x in (7, 52):
    cd.rectangle((x, 7, x + 4, 55), fill=(115, 93, 94, 255))
cd.rectangle((26, 22, 38, 43), fill=(135, 32, 50, 255), outline=(13, 8, 14, 255), width=2)
cd.rectangle((29, 27, 35, 37), fill=(255, 55, 81, 255))
crate.save(item_dir / "armorer_crate.png")

# Item definitions and inventories.
models = ASSETS / "models/item"
models.mkdir(parents=True, exist_ok=True)
itemdefs = ASSETS / "items"
itemdefs.mkdir(parents=True, exist_ok=True)
for part in ("helmet", "chestplate", "leggings", "boots"):
    name = f"master_armorer_{part}"
    (models / f"{name}.json").write_text(json.dumps({
        "parent": "minecraft:item/generated",
        "textures": {"layer0": f"riftlord:item/{name}"}
    }, indent=2), encoding="utf-8")
    (itemdefs / f"{name}.json").write_text(json.dumps({
        "model": {"type": "minecraft:model", "model": f"riftlord:item/{name}"}
    }, indent=2), encoding="utf-8")

def cube(from_, to, uv):
    faces = {face: {"uv": uv, "texture": "#layer0"} for face in
             ("north", "south", "east", "west", "up", "down")}
    return {"from": from_, "to": to, "faces": faces}

hand_model = {
    "gui_light": "front",
    "textures": {"layer0": "riftlord:item/armorer_hand", "particle": "riftlord:item/armorer_hand"},
    "elements": [
        cube([6, 3, 6], [10, 13, 10], [0, 0, 16, 16]),
        cube([5, 7, 5], [11, 9, 11], [16, 0, 32, 16]),
        cube([4, 11, 4], [12, 15, 12], [32, 0, 48, 16]),
        cube([3, 13, 5], [13, 16, 11], [0, 16, 16, 32]),
        cube([2, 10, 5], [4, 14, 11], [16, 16, 32, 32]),
        cube([12, 10, 5], [14, 14, 11], [32, 16, 48, 32]),
        cube([5, 14, 5], [7, 16, 11], [48, 16, 64, 32]),
        cube([9, 14, 5], [11, 16, 11], [48, 32, 64, 48])
    ],
    "display": {
        "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1.35, 1.35, 1.35]},
        "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.8, 0.8, 0.8]},
        "gui": {"rotation": [25, 225, 0], "translation": [0, 0, 0], "scale": [0.8, 0.8, 0.8]}
    }
}
crate_model = {
    "gui_light": "front",
    "textures": {"layer0": "riftlord:item/armorer_crate", "particle": "riftlord:item/armorer_crate"},
    "elements": [
        cube([2, 3, 2], [14, 12, 14], [0, 0, 16, 16]),
        cube([1, 1, 1], [15, 5, 15], [16, 0, 32, 16]),
        cube([1, 11, 1], [15, 13, 15], [32, 0, 48, 16]),
        cube([2, 4, 0], [14, 6, 2], [0, 16, 16, 32]),
        cube([2, 4, 14], [14, 6, 16], [16, 16, 32, 32]),
        cube([0, 4, 2], [2, 6, 14], [32, 16, 48, 32]),
        cube([14, 4, 2], [16, 6, 14], [48, 16, 64, 32]),
        cube([7, 6, 0], [9, 10, 2], [0, 32, 16, 48])
    ],
    "display": {
        "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.95, 0.95, 0.95]},
        "ground": {"rotation": [0, 0, 0], "translation": [0, 1, 0], "scale": [0.72, 0.72, 0.72]},
        "gui": {"rotation": [25, 225, 0], "translation": [0, 0, 0], "scale": [0.75, 0.75, 0.75]}
    }
}
for name, model in (("armorer_hand", hand_model), ("armorer_crate", crate_model)):
    (models / f"{name}.json").write_text(json.dumps(model, indent=2), encoding="utf-8")
    (itemdefs / f"{name}.json").write_text(json.dumps({
        "model": {"type": "minecraft:model", "model": f"riftlord:item/{name}"}
    }, indent=2), encoding="utf-8")

# 4. Expensive but craftable progression recipes.
recipes = DATA / "recipe"
recipes.mkdir(parents=True, exist_ok=True)
patterns = {
    "master_armorer_helmet": ["MMM", "MCM", "W W"],
    "master_armorer_chestplate": ["M M", "MCM", "WWW"],
    "master_armorer_leggings": ["MWM", "M M", "W W"],
    "master_armorer_boots": ["W W", "M M"]
}
for name, pattern in patterns.items():
    recipe = {
        "type": "minecraft:crafting_shaped",
        "category": "equipment",
        "pattern": pattern,
        "key": {
            "M": {"item": "riftlord:monarch_metal"},
            "C": {"item": "riftlord:rift_core"},
            "W": {"item": "riftlord:rift_weave"}
        },
        "result": {"id": f"riftlord:{name}", "count": 1}
    }
    (recipes / f"{name}.json").write_text(json.dumps(recipe, indent=2), encoding="utf-8")

# 5. Localised names and controls.
for locale, values in {
    "ru_ru": {
        "item.riftlord.master_armorer_helmet": "Шлем Мастера Оружейника",
        "item.riftlord.master_armorer_chestplate": "Кираса Мастера Оружейника",
        "item.riftlord.master_armorer_leggings": "Поножи Мастера Оружейника",
        "item.riftlord.master_armorer_boots": "Сапоги Мастера Оружейника",
        "item.riftlord.armorer_hand": "Рука Оружейника",
        "item.riftlord.armorer_crate": "Арсенальный ящик",
        "screen.riftlord.master_armorer": "Арсенал Разлома",
        "screen.riftlord.master_armorer.subtitle": "Выбери одно оружие из четырёх случайных",
        "screen.riftlord.master_armorer.choose": "Взять",
        "screen.riftlord.master_armorer.hint": "Выбор действует 20 секунд",
        "hud.riftlord.master_crate": "ящик / подобрать оружие",
        "hud.riftlord.master_strike": "удар разлома",
        "hud.riftlord.master_burst": "оружейный залп",
        "hud.riftlord.master_domain": "территория арсенала"
    },
    "en_us": {
        "item.riftlord.master_armorer_helmet": "Master Armorer Helmet",
        "item.riftlord.master_armorer_chestplate": "Master Armorer Chestplate",
        "item.riftlord.master_armorer_leggings": "Master Armorer Leggings",
        "item.riftlord.master_armorer_boots": "Master Armorer Boots",
        "item.riftlord.armorer_hand": "Armorer's Hand",
        "item.riftlord.armorer_crate": "Armory Crate",
        "screen.riftlord.master_armorer": "Rift Armory",
        "screen.riftlord.master_armorer.subtitle": "Choose one of four random weapons",
        "screen.riftlord.master_armorer.choose": "Choose",
        "screen.riftlord.master_armorer.hint": "The weapon lasts 20 seconds",
        "hud.riftlord.master_crate": "crate / choose weapon",
        "hud.riftlord.master_strike": "rift-hand strike",
        "hud.riftlord.master_burst": "weapon barrage",
        "hud.riftlord.master_domain": "armory territory"
    }
}.items():
    path = ASSETS / "lang" / f"{locale}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.loads(path.read_text(encoding="utf-8"))
    data.update(values)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print("Master Armorer: 4-piece armor, 3D atlas and props, weapon picker, four abilities, territory weapons, hidden traits and recipes integrated.")
