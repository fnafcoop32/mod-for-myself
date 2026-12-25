#!/usr/bin/env python3
from pathlib import Path
import re, sys

root = Path(sys.argv[1])
out = Path(sys.argv[2])
java = root / "java/com/example/riftlord"
res = root / "resources/assets/riftlord"
if not java.is_dir():
    raise SystemExit(f"missing Java source root: {java}")
all_java = sorted(java.rglob("*.java"))
lines = ["# RiftLord final-source audit", "", f"Java files: {len(all_java)}", ""]

def add(title, body):
    lines.extend([f"## {title}", "", body.rstrip(), ""])

def code(path, limit=50000):
    if not path.is_file():
        return f"[MISSING] {path.relative_to(root)}"
    raw = path.read_text(encoding="utf-8", errors="replace")
    if len(raw) > limit:
        raw = raw[:limit] + "\n... [truncated]"
    return f"### {path.relative_to(root)} ({path.stat().st_size} bytes)\n\n{raw}"

entity_files, renderer_files = [], []
for p in all_java:
    s = p.read_text(encoding="utf-8", errors="replace")
    rel = str(p.relative_to(java))
    if re.search(r"\b(class|record|enum)\s+\w*(Entity|Mob|Monster|Boss|Stalker|Herald|Wolf)\w*", s) or re.search(r"EntityType<|DeferredHolder<EntityType|EntityRenderers\.register|RegisterLayerDefinitions", s):
        entity_files.append((rel, p.stat().st_size))
    if re.search(r"extends\s+(MobRenderer|EntityRenderer|LivingEntityRenderer)|extends\s+HierarchicalModel|extends\s+EntityModel", s):
        renderer_files.append((rel, p.stat().st_size))
add("Entity and renderer inventory",
    "### Entity / registration candidates\n" + "\n".join(f"- {n} ({z} bytes)" for n,z in entity_files) +
    "\n\n### Renderer / model candidates\n" + "\n".join(f"- {n} ({z} bytes)" for n,z in renderer_files))

for filename in ("RiftLord.java", "Client.java"):
    p = java / filename
    if not p.is_file(): continue
    src = p.read_text(encoding="utf-8", errors="replace").splitlines()
    hits = []
    terms = re.compile(r"RIFT_|EntityRenderers|registerLayerDefinition|ModelLayerLocation|Renderer|Rift(Herald|Monster|Stalker|Mage|Wolf|Wanderer|Boss)", re.I)
    for i, line in enumerate(src):
        if terms.search(line):
            lo, hi = max(0, i-2), min(len(src), i+3)
            hits.append(f"\n[{i+1}]\n" + "\n".join(f"{k+1}: {src[k]}" for k in range(lo,hi)))
    add(f"{filename} entity/client registration excerpts", "\n".join(hits[:180]) or "[no matching registrations]")

priority_names = (
    "RiftHerald.java", "HeraldModel.java", "HeraldRenderer.java", "HeraldMove.java",
    "RiftMonster.java", "RiftStalker.java", "RiftMage.java", "RiftWolf.java",
    "RiftMobClientModels.java", "AbyssalArmorLayer.java",
    "RiftMonsterModel.java", "RiftStalkerModel.java", "RiftMageModel.java",
    "Devourer.java", "Fx.java", "DomainRender.java", "WolfGravestoneItem.java",
    "AbyssalAbilityManager.java", "Abilities.java", "RiftLord.java", "Client.java",
    "RiftBoss.java", "RiftWarden.java",
    "CitadelArchitecture.java", "GrandCitadelPiece.java",
    "RiftCitadelStructure.java", "RiftCitadelPiece.java", "RiftWorldgen.java",
)
for name in priority_names:
    for p in java.rglob(name):
        add(f"Source: {name}", code(p, 65000))

covered = set(priority_names)
for rel, _ in entity_files:
    name = Path(rel).name
    if name not in covered and any(x in name.lower() for x in ("entity","mob","monster","boss","stalker","herald","wolf","wanderer")):
        add(f"Additional entity source: {rel}", code(java / rel, 30000))

hud_hits = []
for p in all_java:
    src = p.read_text(encoding="utf-8", errors="replace").splitlines()
    for i, line in enumerate(src):
        if re.search(r"GuiGraphics|RenderGuiEvent|renderGui|renderHud|renderOverlay|blit\(|fill\(", line):
            lo, hi = max(0, i-2), min(len(src), i+4)
            hud_hits.append((str(p.relative_to(java)), i+1, "\n".join(f"{k+1}: {src[k]}" for k in range(lo,hi))))
hud_body = "\n\n".join(f"### {p}:{n}\n{chunk}" for p,n,chunk in hud_hits[:100])
add("HUD / overlay drawing candidates", hud_body or "[no HUD draw calls found]")

asset_hits = []
for base in (res / "textures/entity", res / "models/entity", res / "geo", res / "animations"):
    if base.exists():
        for p in sorted(base.rglob("*")):
            if p.is_file(): asset_hits.append(f"- {p.relative_to(root)} ({p.stat().st_size} bytes)")
add("Entity assets", "\n".join(asset_hits) or "[no conventional entity asset folders]")

for candidate in ("CitadelArchitecture.java", "GrandCitadelPiece.java", "RiftCitadelStructure.java", "RiftCitadelPiece.java", "RiftWorldgen.java"):
    for p in java.rglob(candidate):
        add(f"Citadel / worldgen source: {candidate}", code(p, 90000))

worldgen = root / "resources/data/riftlord/worldgen"
if worldgen.exists():
    for p in sorted(worldgen.rglob("*.json")):
        if "citadel" in p.name.lower() or "citadel" in str(p).lower():
            add(f"Worldgen JSON: {p.relative_to(root)}", p.read_text(encoding="utf-8", errors="replace"))

out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("\n".join(lines), encoding="utf-8")
print(f"Audit report: {out} ({out.stat().st_size} bytes), java_files={len(all_java)}, entity_candidates={len(entity_files)}, renderer_candidates={len(renderer_files)}, hud_hits={len(hud_hits)}")
