from pathlib import Path
import base64
import io
import shutil
import zipfile

ROOT = Path(".github/scripts/abyss_armor_and_stalker")
JAVA = Path("src/main/java/com/example/riftlord")
RES = Path("src/main/resources/assets/riftlord")

for filename in ("AbyssalArmorLayer.java", "RiftMobClientModels.java"):
    source = ROOT / "source/com/example/riftlord" / filename
    if not source.is_file():
        raise SystemExit(f"Missing uploaded source: {source}")
    JAVA.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, JAVA / filename)

parts_dir = ROOT / "assets.zip.parts"
parts = sorted(parts_dir.glob("part_*.b64"))
if len(parts) != 8:
    raise SystemExit(f"Expected 8 uploaded asset archive parts, found {len(parts)} in {parts_dir}")
encoded = "".join(part.read_text(encoding="ascii").strip() for part in parts)
archive_bytes = base64.b64decode(encoded, validate=True)
unpacked = ROOT / ".unpacked"
shutil.rmtree(unpacked, ignore_errors=True)
with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
    bad = archive.testzip()
    if bad:
        raise SystemExit(f"Corrupt uploaded asset archive entry: {bad}")
    archive.extractall(unpacked)

assets = unpacked / "assets/riftlord"
if not assets.is_dir():
    raise SystemExit(f"Missing uploaded resource tree: {assets}")
required = (
    "textures/entity/rift_stalker.png",
    "textures/entity/rift_stalker_glow.png",
    "textures/models/armor/abyssal_geometry.png",
    "textures/models/armor/abyssal_geometry_glow.png",
    "textures/models/armor/abyssal_layer_1.png",
    "textures/models/armor/abyssal_layer_2.png",
    "textures/item/abyssal_helmet.png",
    "textures/item/abyssal_chestplate.png",
    "textures/item/abyssal_leggings.png",
    "textures/item/abyssal_boots.png",
)
missing = [name for name in required if not (assets / name).is_file()]
if missing:
    raise SystemExit(f"Uploaded Abyss/Stalker textures are incomplete: {missing}")

for source in assets.rglob("*"):
    if source.is_file():
        target = RES / source.relative_to(assets)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)

print("Installed supplied Abyss armor geometry, Stalker v2 model, and all textures.")
