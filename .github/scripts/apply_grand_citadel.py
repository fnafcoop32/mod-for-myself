#!/usr/bin/env python3
"""Safely integrate only the Grand Citadel delta into an existing Rift Lord tree."""
from __future__ import annotations

import hashlib
import json
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

ARCHIVE = Path("RiftLord-GrandCitadel-sources.zip")
ARCHIVE_PREFIX = "RiftLord-GrandCitadel/project/src/main/"
TEST_PATH = "RiftLord-GrandCitadel/project/tests/ArchitectureCheck.java"

JAVA_FILES = (
    "java/com/example/riftlord/worldgen/CitadelArchitecture.java",
    "java/com/example/riftlord/worldgen/GrandCitadelPiece.java",
    "java/com/example/riftlord/worldgen/RiftCitadelStructure.java",
)
RESOURCE_FILES = (
    "resources/assets/riftlord/blockstates/citadel_vein.json",
    "resources/assets/riftlord/models/block/citadel_vein.json",
    "resources/assets/riftlord/textures/block/citadel_vein.png",
    "resources/assets/riftlord/textures/block/citadel_vein.png.mcmeta",
)
LANG_FILES = (
    "resources/assets/riftlord/lang/ru_ru.json",
    "resources/assets/riftlord/lang/en_us.json",
)
TAG_FILE = "resources/data/minecraft/tags/block/mineable/pickaxe.json"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def read_json(raw: bytes, label: str):
    try:
        return json.loads(raw.decode("utf-8"))
    except Exception as exc:
        raise SystemExit(f"Invalid JSON in {label}: {exc}") from exc


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one source anchor, found {count}.")
    return text.replace(old, new, 1)


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python .github/scripts/apply_grand_citadel.py <mdk/src/main>")

    destination = Path(sys.argv[1]).resolve()
    root = Path.cwd().resolve()
    archive_path = root / ARCHIVE
    require(archive_path.is_file(), f"Missing source archive: {archive_path}")
    require(destination.is_dir(), f"Missing target source directory: {destination}")
    require((destination / "java/com/example/riftlord/RiftLord.java").is_file(),
            "Target is not the existing Rift Lord source tree.")

    with zipfile.ZipFile(archive_path, "r") as archive:
        broken = archive.testzip()
        require(broken is None, f"The supplied Citadel archive contains a corrupt entry: {broken}")
        infos = archive.infolist()
        require(len(infos) <= 20000, f"Citadel archive has an excessive number of entries: {len(infos)}")
        total_size = sum(info.file_size for info in infos)
        require(total_size <= 250 * 1024 * 1024, f"Citadel archive is unexpectedly large: {total_size} bytes")
        for info in infos:
            path = PurePosixPath(info.filename)
            require(not path.is_absolute() and ".." not in path.parts,
                    f"Unsafe path in Citadel archive: {info.filename}")

        names = set(archive.namelist())
        required_archive_paths = {
            ARCHIVE_PREFIX + rel for rel in JAVA_FILES + RESOURCE_FILES + LANG_FILES + (TAG_FILE,)
        }
        required_archive_paths.add(TEST_PATH)
        missing = sorted(required_archive_paths - names)
        require(not missing, "Citadel archive is incomplete; missing: " + ", ".join(missing))
        payload = {name: archive.read(name) for name in sorted(required_archive_paths)}

    # Validate geometry and the new StructurePiece before touching the target tree.
    architecture = payload[ARCHIVE_PREFIX + JAVA_FILES[0]].decode("utf-8")
    grand_piece = payload[ARCHIVE_PREFIX + JAVA_FILES[1]].decode("utf-8")
    new_structure = payload[ARCHIVE_PREFIX + JAVA_FILES[2]].decode("utf-8")
    require("HALF_X=94,FRONT=134,BACK=94,DEPTH=62,HEIGHT=156" in architecture.replace(" ", ""),
            "Unexpected Grand Citadel geometry constants.")
    require("public enum Material { AIR, ROCK, BRICK, TILE, OBSIDIAN, CRIMSON, VEIN, GLASS }" in architecture,
            "Unexpected Citadel material palette; refusing to mismatch block states.")
    require("RIFT_CITADEL_GRAND" in grand_piece and "CitadelArchitecture" in grand_piece,
            "Grand Citadel piece does not use its separate registered piece ID and architecture.")
    require("chunk.getMinBlockX()" in grand_piece and "chunk.getMaxBlockX()" in grand_piece
            and "chunk.getMinBlockZ()" in grand_piece and "chunk.getMaxBlockZ()" in grand_piece,
            "Grand Citadel piece is missing chunk-local horizontal clipping.")
    require("getChunk(" not in grand_piece and "addRegionTicket" not in grand_piece
            and "ServerTickEvent" not in grand_piece,
            "Grand Citadel piece unexpectedly contains chunk-loading or tick-driven generation code.")
    require("MIN_SPAWN_DISTANCE_CHUNKS = 24" in new_structure
            and "Optional.of(new GenerationStub" in new_structure
            and "new GrandCitadelPiece(origin)" in new_structure,
            "New structure class does not preserve normal worldgen or the existing spawn-safety radius.")

    # Use one set of constants for the piece bounds and the architecture origin.
    old_bounds = """super(RiftWorldgen.RIFT_CITADEL_GRAND.get(),0,new BoundingBox(min.getX(),min.getY(),min.getZ(),
                min.getX()+188,min.getY()+218,min.getZ()+228));"""
    new_bounds = """super(RiftWorldgen.RIFT_CITADEL_GRAND.get(), 0, new BoundingBox(
                min.getX(), min.getY(), min.getZ(),
                min.getX() + CitadelArchitecture.HALF_X * 2,
                min.getY() + CitadelArchitecture.DEPTH + CitadelArchitecture.HEIGHT,
                min.getZ() + CitadelArchitecture.FRONT + CitadelArchitecture.BACK));"""
    if old_bounds in grand_piece:
        grand_piece = replace_once(grand_piece, old_bounds, new_bounds, "GrandCitadelPiece bounds")
    else:
        require("CitadelArchitecture.HALF_X * 2" in grand_piece
                and "CitadelArchitecture.DEPTH + CitadelArchitecture.HEIGHT" in grand_piece
                and "CitadelArchitecture.FRONT + CitadelArchitecture.BACK" in grand_piece,
                "GrandCitadelPiece bounds do not match the reviewed architecture dimensions.")

    old_origin = "int cx=boundingBox.minX()+94,cy=boundingBox.minY()+62,cz=boundingBox.minZ()+134;"
    new_origin = "int cx=boundingBox.minX()+CitadelArchitecture.HALF_X,cy=boundingBox.minY()+CitadelArchitecture.DEPTH,cz=boundingBox.minZ()+CitadelArchitecture.FRONT;"
    if old_origin in grand_piece:
        grand_piece = replace_once(grand_piece, old_origin, new_origin, "GrandCitadelPiece architecture origin")
    else:
        require("CitadelArchitecture.HALF_X" in grand_piece
                and "CitadelArchitecture.DEPTH" in grand_piece
                and "CitadelArchitecture.FRONT" in grand_piece,
                "GrandCitadelPiece origin does not use shared architecture constants.")

    # Validate the animated block texture and all model links before copying resources.
    png = payload[ARCHIVE_PREFIX + "resources/assets/riftlord/textures/block/citadel_vein.png"]
    require(png.startswith(b"\x89PNG\r\n\x1a\n") and len(png) > 64, "citadel_vein texture is not a valid PNG.")
    width, height = struct.unpack(">II", png[16:24])
    require(width == 32 and height == 128, f"Unexpected citadel_vein texture dimensions: {width}x{height}.")

    blockstate = read_json(payload[ARCHIVE_PREFIX + RESOURCE_FILES[0]], "citadel_vein blockstate")
    model = read_json(payload[ARCHIVE_PREFIX + RESOURCE_FILES[1]], "citadel_vein model")
    metadata = read_json(payload[ARCHIVE_PREFIX + RESOURCE_FILES[3]], "citadel_vein animation metadata")
    require(blockstate.get("variants", {}).get("", {}).get("model") == "riftlord:block/citadel_vein",
            "citadel_vein blockstate points to an unexpected model.")
    require(model.get("parent") == "minecraft:block/cube_all"
            and model.get("textures", {}).get("all") == "riftlord:block/citadel_vein",
            "citadel_vein model points to an unexpected texture.")
    animation = metadata.get("animation", {})
    require(animation.get("frametime") == 6 and animation.get("interpolate") is True,
            "citadel_vein animation settings are not the reviewed settings.")

    # Patch only the Citadel-specific additions into the current worldgen registry.
    worldgen_path = destination / "java/com/example/riftlord/RiftWorldgen.java"
    require(worldgen_path.is_file(), "Current RiftWorldgen.java is missing; refusing to replace the registration system.")
    worldgen = worldgen_path.read_text(encoding="utf-8")
    required_legacy = (
        "RIFT_CITADEL",
        "RIFT_CITADEL_PIECE",
        "new RiftCitadelPiece(context, tag)",
        "STRUCTURE_TYPES.register(modEventBus)",
        "PIECE_TYPES.register(modEventBus)",
    )
    for marker in required_legacy:
        require(marker in worldgen, f"Existing Citadel registry is missing legacy registration: {marker}")

    grand_holder = """    public static final DeferredHolder<StructurePieceType, StructurePieceType> RIFT_CITADEL_GRAND =
            PIECE_TYPES.register("rift_citadel_grand", () -> (StructurePieceType) (context, tag) ->
                    new com.example.riftlord.worldgen.GrandCitadelPiece(context, tag));
    private static final DeferredRegister<net.minecraft.world.level.block.Block> BLOCKS =
            DeferredRegister.create(Registries.BLOCK, MODID);
    public static final DeferredHolder<net.minecraft.world.level.block.Block, net.minecraft.world.level.block.Block> CITADEL_VEIN =
            BLOCKS.register("citadel_vein", () -> new net.minecraft.world.level.block.Block(
                    net.minecraft.world.level.block.state.BlockBehaviour.Properties.of()
                            .strength(5.0F, 30.0F).lightLevel(state -> 12)
                            .sound(net.minecraft.world.level.block.SoundType.DEEPSLATE)));
"""
    already_registered = (
        "RIFT_CITADEL_GRAND" in worldgen and "CITADEL_VEIN" in worldgen
        and "BLOCKS.register(modEventBus)" in worldgen
    )
    if not already_registered:
        require("RIFT_CITADEL_GRAND" not in worldgen and "CITADEL_VEIN" not in worldgen,
                "Partial Grand Citadel registration exists; refusing to layer a duplicate registration.")
        piece_anchor = """    public static final DeferredHolder<StructurePieceType, StructurePieceType> RIFT_CITADEL_PIECE =
            PIECE_TYPES.register("rift_citadel",
                    () -> (StructurePieceType) (context, tag) -> new RiftCitadelPiece(context, tag));
"""
        worldgen = replace_once(worldgen, piece_anchor, piece_anchor + "\n" + grand_holder,
                                "RiftWorldgen legacy piece registration")
        register_anchor = """    public static void register(IEventBus modEventBus) {
        STRUCTURE_TYPES.register(modEventBus);
        PIECE_TYPES.register(modEventBus);
    }
"""
        register_new = """    public static void register(IEventBus modEventBus) {
        BLOCKS.register(modEventBus);
        STRUCTURE_TYPES.register(modEventBus);
        PIECE_TYPES.register(modEventBus);
    }
"""
        worldgen = replace_once(worldgen, register_anchor, register_new, "RiftWorldgen mod-bus registration")
    else:
        for marker in ("BLOCKS.register(modEventBus)", "RIFT_CITADEL_GRAND", "CITADEL_VEIN"):
            require(marker in worldgen, f"Incomplete Grand Citadel registry: {marker}")
    worldgen_path.write_text(worldgen, encoding="utf-8")

    # Preserve both locales and existing mining tags; merge one new block key only.
    for relative in LANG_FILES:
        source = read_json(payload[ARCHIVE_PREFIX + relative], relative)
        key = "block.riftlord.citadel_vein"
        require(key in source, f"Missing Citadel localization key in {relative}.")
        target_path = destination / relative
        require(target_path.is_file(), f"Existing locale file is missing: {target_path}")
        target = read_json(target_path.read_bytes(), str(target_path))
        expected_value = source[key]
        if key in target:
            require(target[key] == expected_value,
                    f"Conflicting existing localization for {key}; refusing to overwrite it.")
        else:
            target[key] = expected_value
        target_path.write_text(json.dumps(target, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    tag_source = read_json(payload[ARCHIVE_PREFIX + TAG_FILE], TAG_FILE)
    require("riftlord:citadel_vein" in tag_source.get("values", []),
            "Uploaded pickaxe tag does not include citadel_vein.")
    tag_path = destination / TAG_FILE
    if tag_path.is_file():
        tag = read_json(tag_path.read_bytes(), str(tag_path))
        values = tag.get("values")
        require(isinstance(values, list), "Existing Minecraft pickaxe tag has no values array.")
    else:
        tag = {"replace": False, "values": []}
        values = tag["values"]
    if "riftlord:citadel_vein" not in values:
        values.append("riftlord:citadel_vein")
    tag["replace"] = False
    tag_path.parent.mkdir(parents=True, exist_ok=True)
    tag_path.write_text(json.dumps(tag, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Copy only the reviewed Citadel sources/resources. The legacy piece, gameplay,
    # teleport code, structure set, Gradle files and the remainder of the project stay untouched.
    for relative in JAVA_FILES:
        raw = grand_piece.encode("utf-8") if relative == JAVA_FILES[1] else payload[ARCHIVE_PREFIX + relative]
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)

    for relative in RESOURCE_FILES:
        target = destination / relative
        raw = payload[ARCHIVE_PREFIX + relative]
        if target.exists():
            require(target.read_bytes() == raw,
                    f"Conflicting resource already exists; refusing to overwrite: {target}")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)

    structure_path = destination / "java/com/example/riftlord/worldgen/RiftCitadelStructure.java"
    structure_text = structure_path.read_text(encoding="utf-8")
    require("MIN_SPAWN_DISTANCE_CHUNKS = 24" in structure_text
            and "new GrandCitadelPiece(origin)" in structure_text,
            "Applied Citadel structure class failed its registration/safety checks.")
    final_worldgen = worldgen_path.read_text(encoding="utf-8")
    require("RIFT_CITADEL_GRAND" in final_worldgen and "RIFT_CITADEL_PIECE" in final_worldgen,
            "Both new and legacy Citadel piece IDs must remain registered.")
    require((destination / "java/com/example/riftlord/worldgen/RiftCitadelPiece.java").is_file(),
            "Legacy RiftCitadelPiece source is missing; refusing to ship a registry without its old piece.")

    structure_json = read_json(
        (destination / "resources/data/riftlord/worldgen/structure/rift_citadel.json").read_bytes(),
        "existing rift_citadel structure JSON")
    require(structure_json.get("type") == "riftlord:rift_citadel",
            "The existing Citadel structure data ID changed unexpectedly.")
    structure_set_path = destination / "resources/data/riftlord/worldgen/structure_set/rift_citadel.json"
    structure_set = read_json(structure_set_path.read_bytes(), "existing rift_citadel structure_set JSON")
    placement = structure_set.get("placement", {})
    require(placement.get("salt") == 1428571428 and placement.get("spacing") == 72
            and placement.get("separation") == 64,
            "Citadel random-spread settings changed; refusing to alter existing world placement.")

    entry = destination / "java/com/example/riftlord/RiftLord.java"
    require("RiftWorldgen.register(bus)" in entry.read_text(encoding="utf-8"),
            "Worldgen DeferredRegisters are not attached to the existing mod event bus.")

    # Repeat the author's standalone geometry test in CI before Gradle compilation.
    test_source = payload[TEST_PATH]
    with tempfile.TemporaryDirectory(prefix="riftlord-citadel-test-") as temp_dir:
        temp = Path(temp_dir)
        test_path = temp / "ArchitectureCheck.java"
        test_path.write_bytes(test_source)
        architecture_path = destination / JAVA_FILES[0]
        subprocess.run(["javac", "-encoding", "UTF-8", "-d", str(temp),
                        str(architecture_path), str(test_path)], check=True)
        subprocess.run(["java", "-cp", str(temp), "ArchitectureCheck"], check=True)

    archive_hash = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    print("Grand Citadel integrated selectively; legacy piece retained; random-spread unchanged.")
    print(f"Grand Citadel source archive SHA-256: {archive_hash}")


if __name__ == "__main__":
    main()
