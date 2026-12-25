#!/usr/bin/env python3
"""Avoid forcing remote chunk generation while naturally spawning rifts."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: fix_natural_rift_chunk_loading.py <src/main directory>")

root = Path(sys.argv[1])
path = root / "java/com/example/riftlord/RiftArenaManager.java"
source = path.read_text(encoding="utf-8")

old_height = """            int y = overworld.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
"""
new_height = """            // Natural rifts may only use already-loaded terrain. Querying the height
            // map in an unloaded column can synchronously generate distant chunks here.
            BlockPos candidateColumn = new BlockPos(x, target.blockPosition().getY(), z);
            if (!overworld.hasChunkAt(candidateColumn)) continue;
            int y = overworld.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
"""
if source.count(old_height) != 1:
    raise SystemExit(f"Expected one natural-rift height lookup, found {source.count(old_height)}")
source = source.replace(old_height, new_height, 1)

old_portal = """                    BlockPos portalPos = base.relative(right, dx).above(dy);
                    if (!overworld.getBlockState(portalPos).canBeReplaced()
"""
new_portal = """                    BlockPos portalPos = base.relative(right, dx).above(dy);
                    BlockPos ground = portalPos.below();
                    if (!overworld.hasChunkAt(portalPos) || !overworld.hasChunkAt(ground)) {
                        clear = false;
                        break;
                    }
                    if (!overworld.getBlockState(portalPos).canBeReplaced()
"""
if source.count(old_portal) != 1:
    raise SystemExit(f"Expected one natural-rift cell validation anchor, found {source.count(old_portal)}")
source = source.replace(old_portal, new_portal, 1)

old_ground = """                    if (dy == 0) {
                        BlockPos ground = portalPos.below();
                        if (!overworld.getFluidState(ground).isEmpty()
"""
new_ground = """                    if (dy == 0) {
                        if (!overworld.getFluidState(ground).isEmpty()
"""
if source.count(old_ground) != 1:
    raise SystemExit(f"Expected one ground-position declaration, found {source.count(old_ground)}")
source = source.replace(old_ground, new_ground, 1)

if "if (!overworld.hasChunkAt(candidateColumn)) continue;" not in source:
    raise SystemExit("Missing unloaded-column guard")
if "if (!overworld.hasChunkAt(portalPos) || !overworld.hasChunkAt(ground))" not in source:
    raise SystemExit("Missing portal-cell loaded-chunk guard")

path.write_text(source, encoding="utf-8")
print("Natural rift placement now skips unloaded chunks; no remote chunk generation is forced.")
