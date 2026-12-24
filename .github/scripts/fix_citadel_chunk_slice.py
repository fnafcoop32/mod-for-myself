from pathlib import Path

path = Path("src/main/java/com/example/riftlord/worldgen/RiftCitadelPiece.java")
source = path.read_text(encoding="utf-8")
signature = "public void postProcess(WorldGenLevel level, StructureManager structureManager, ChunkGenerator generator,"
start = source.find(signature)
if start < 0:
    raise SystemExit("Citadel postProcess method not found")
brace = source.find("{", start)
if brace < 0:
    raise SystemExit("Citadel postProcess body not found")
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
    raise SystemExit("Citadel postProcess method has unbalanced braces")

method = source[brace:end + 1]
anchor = """        int cx = this.boundingBox.minX() + HALF_X;
        int baseY = this.boundingBox.minY() + DEPTH;
        int cz = this.boundingBox.minZ() + FRONT;
"""
replacement = """        // Never let one structure-piece pass scan/write the complete citadel.
        // Clip the caller's region to the actual chunk being generated and to
        // this piece's own bounds. The chunk position is authoritative here.
        int minX = Math.max(Math.max(box.minX(), this.boundingBox.minX()), chunkPos.getMinBlockX());
        int maxX = Math.min(Math.min(box.maxX(), this.boundingBox.maxX()), chunkPos.getMaxBlockX());
        int minY = Math.max(box.minY(), this.boundingBox.minY());
        int maxY = Math.min(box.maxY(), this.boundingBox.maxY());
        int minZ = Math.max(Math.max(box.minZ(), this.boundingBox.minZ()), chunkPos.getMinBlockZ());
        int maxZ = Math.min(Math.min(box.maxZ(), this.boundingBox.maxZ()), chunkPos.getMaxBlockZ());
        if (minX > maxX || minY > maxY || minZ > maxZ) return;
        BoundingBox slice = new BoundingBox(minX, minY, minZ, maxX, maxY, maxZ);

        int cx = this.boundingBox.minX() + HALF_X;
        int baseY = this.boundingBox.minY() + DEPTH;
        int cz = this.boundingBox.minZ() + FRONT;
"""
if method.count(anchor) != 1:
    raise SystemExit(f"Expected one Citadel postProcess origin anchor, found {method.count(anchor)}")
method = method.replace(anchor, replacement, 1)
if method.count("cTouches(box,") != 4:
    raise SystemExit(f"Expected 4 horizontal feature checks before clipping, found {method.count('cTouches(box,')}")
method = method.replace("cTouches(box,", "cTouches(slice,")
if method.count("context(level, box,") != 14:
    raise SystemExit(f"Expected 14 feature contexts before clipping, found {method.count('context(level, box,')}")
method = method.replace("context(level, box,", "context(level, slice,")
# Vertical feature gates must use the clipped slice too; only the initial
# intersection calculations above may read the original caller box.
clip_index = method.find("int cx =")
if clip_index < 0:
    raise SystemExit("Citadel slice origin anchor disappeared")
clip_tail = method[clip_index:]
clip_tail = clip_tail.replace("box.maxY()", "slice.maxY()").replace("box.minY()", "slice.minY()")
method = method[:clip_index] + clip_tail
if "box.maxY()" in clip_tail or "box.minY()" in clip_tail:
    raise SystemExit("An unclipped vertical feature test remains in Citadel postProcess")
if "context(level, box," in method or "cTouches(box," in method:
    raise SystemExit("A feature still uses the original unbounded Citadel box")
source = source[:brace] + method + source[end + 1:]
path.write_text(source, encoding="utf-8")
print("Citadel generation is hard-clipped to the current 16x16 chunk and piece Y bounds.")
