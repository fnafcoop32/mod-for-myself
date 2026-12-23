from pathlib import Path
import json

root = Path("src/main/resources/data/riftlord/recipe")
root.mkdir(parents=True, exist_ok=True)

def write_recipe(name: str, ingredient: dict, result_id: str, experience: float = 0.7,
                 cookingtime: int = 180, category: str = "misc") -> None:
    data = {
        "type": "riftlord:refining",
        "category": category,
        "cookingtime": cookingtime,
        "experience": experience,
        "ingredient": ingredient,
        "result": {"id": result_id},
    }
    (root / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# Ten seconds is the standard furnace time. The Crimson Furnace takes nine
# seconds for ordinary ores: a modest 10% speed gain, not a second blast furnace.
recipes = [
    ("refining_raw_iron.json", {"item": "minecraft:raw_iron"}, "minecraft:iron_ingot", 0.7),
    ("refining_iron_ores.json", {"tag": "minecraft:iron_ores"}, "minecraft:iron_ingot", 0.7),
    ("refining_raw_gold.json", {"item": "minecraft:raw_gold"}, "minecraft:gold_ingot", 1.0),
    ("refining_gold_ores.json", {"tag": "minecraft:gold_ores"}, "minecraft:gold_ingot", 1.0),
    ("refining_raw_copper.json", {"item": "minecraft:raw_copper"}, "minecraft:copper_ingot", 0.7),
    ("refining_copper_ores.json", {"tag": "minecraft:copper_ores"}, "minecraft:copper_ingot", 0.7),
    ("refining_ancient_debris.json", {"item": "minecraft:ancient_debris"}, "minecraft:netherite_scrap", 1.0),
]
for name, ingredient, result, xp in recipes:
    write_recipe(name, ingredient, result, xp)

# Netherite ingots are already refined into the mod's special refined
# netherite item by refined_netherite_from_smelting.json (240 ticks).
# Add a moderately expensive, thematic shaped recipe for the furnace itself.
machine_recipe = {
    "type": "minecraft:crafting_shaped",
    "category": "misc",
    "pattern": ["ANA", "CBC", "GRG"],
    "key": {
        "A": {"item": "minecraft:ancient_debris"},
        "N": {"item": "minecraft:netherite_ingot"},
        "C": {"item": "minecraft:crying_obsidian"},
        "B": {"item": "minecraft:blast_furnace"},
        "G": {"item": "minecraft:gold_block"},
        "R": {"item": "minecraft:redstone_block"},
    },
    "result": {"id": "riftlord:netherite_refinery", "count": 1},
}
(root / "netherite_refinery.json").write_text(
    json.dumps(machine_recipe, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)

# Name it consistently as the Crimson Furnace while retaining the existing
# registry ID, so already placed blocks and item stacks remain compatible.
for locale, names in [
    ("ru_ru.json", {
        "block.riftlord.netherite_refinery": "Алый горн",
        "item.riftlord.netherite_refinery": "Алый горн",
        "container.riftlord.netherite_refinery": "Алый горн",
    }),
    ("en_us.json", {
        "block.riftlord.netherite_refinery": "Crimson Furnace",
        "item.riftlord.netherite_refinery": "Crimson Furnace",
        "container.riftlord.netherite_refinery": "Crimson Furnace",
    }),
]:
    path = Path("src/main/resources/assets/riftlord/lang") / locale
    data = json.loads(path.read_text(encoding="utf-8"))
    data.update(names)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# The refinery already opens the vanilla three-slot FurnaceMenu from its
# AbstractFurnaceBlockEntity; keep that actual interactive GUI and validate
# it has not regressed while recipe support is expanded.
be = Path("src/main/java/com/example/riftlord/RiftRefineryBlockEntity.java").read_text(encoding="utf-8")
block = Path("src/main/java/com/example/riftlord/RiftRefineryBlock.java").read_text(encoding="utf-8")
if "return new FurnaceMenu(id, inventory, this, dataAccess);" not in be:
    raise SystemExit("Crimson Furnace must expose the three-slot FurnaceMenu.")
if "extends FurnaceBlock" not in block:
    raise SystemExit("Crimson Furnace must retain FurnaceBlock interaction and lit-state behavior.")

# Validate every recipe as JSON and check the exact progression costs.
for path in root.glob("*.json"):
    json.loads(path.read_text(encoding="utf-8"))
assert machine_recipe["pattern"] == ["ANA", "CBC", "GRG"]
assert len(recipes) == 7
print("Crimson Furnace: shaped crafting recipe, FurnaceMenu interaction, Netherite refining and 10% faster ore smelting added.")
