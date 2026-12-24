from pathlib import Path
import json

JAVA = Path("src/main/java/com/example/riftlord/worldgen")
structure_path = JAVA / "RiftCitadelStructure.java"
piece_path = JAVA / "RiftCitadelPiece.java"

def replace_method(path: Path, signature: str, replacement_body: str) -> None:
    source = path.read_text(encoding="utf-8")
    start = source.find(signature)
    if start < 0:
        raise SystemExit(f"Cannot find method in {path}: {signature}")
    brace = source.find("{", start)
    if brace < 0:
        raise SystemExit(f"Cannot find method body in {path}: {signature}")
    depth = 0
    end = -1
    for i in range(brace, len(source)):
        if source[i] == "{":
            depth += 1
        elif source[i] == "}":
            depth -= 1
            if depth == 0:
                end = i
                break
    if end < 0:
        raise SystemExit(f"Unclosed method body in {path}: {signature}")
    updated = source[:brace + 1] + "\n" + replacement_body.rstrip() + "\n    " + source[end:]
    path.write_text(updated, encoding="utf-8")

replace_method(
    structure_path,
    "protected Optional<GenerationStub> findGenerationPoint(GenerationContext context)",
    """        // Emergency compatibility safeguard: keep the structure and piece types
        // registered so existing save data can be decoded, but do not start new
        // Citadels until the world-generation regression has been diagnosed.
        return Optional.empty();"""
)
replace_method(
    piece_path,
    "public void postProcess(WorldGenLevel level, StructureManager structureManager, ChunkGenerator generator,",
    """        // Existing saved starts are retained for registry compatibility, but
        // heavy procedural placement is temporarily disabled to keep world load
        // and shutdown responsive while the Citadel generator is being fixed.
        return;"""
)
print("Emergency safeguard applied: Citadel starts and block placement are disabled; registries remain compatible.")
