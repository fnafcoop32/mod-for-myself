from pathlib import Path
import shutil

ROOT = Path(".github/scripts/abyss_armor_and_stalker")
JAVA = Path("src/main/java/com/example/riftlord")
RES = Path("src/main/resources/assets/riftlord")

for filename in ("AbyssalArmorLayer.java", "RiftMobClientModels.java"):
    source = ROOT / "source/com/example/riftlord" / filename
    if not source.is_file():
        raise SystemExit(f"Missing uploaded source: {source}")
    JAVA.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, JAVA / filename)

assets = ROOT / "assets/riftlord"
if not assets.is_dir():
    raise SystemExit(f"Missing uploaded resource tree: {assets}")
for source in assets.rglob("*"):
    if source.is_file():
        target = RES / source.relative_to(assets)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)

print("Installed supplied Abyss armor geometry, Stalker v2 model, and all textures.")
