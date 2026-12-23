from pathlib import Path

path = Path("src/main/java/com/example/riftlord/RiftMobClientModels.java")
source = path.read_text(encoding="utf-8")

start = source.find("    static final class StalkerModel extends HierarchicalModel<RiftMobs.RiftStalker> {")
end = source.find("    static final class StalkerRenderer", start)
if start < 0 or end < 0 or end <= start:
    raise SystemExit("Stalker model/renderer block not found.")

model = source[start:end]
changes = [
    ("PartPose.offset(0.0F, -29.0F, 0.0F)", "PartPose.offset(0.0F, -4.0F, 0.0F)", 1, "head"),
    ("PartPose.offset(0.0F, -20.0F, 0.0F)", "PartPose.offset(0.0F, 5.0F, 0.0F)", 1, "body"),
    ("PartPose.offset(0.0F, -20.0F, 4.5F)", "PartPose.offset(0.0F, 5.0F, 4.5F)", 1, "spines"),
    ("PartPose.offset(8.0F, -25.0F, 0.0F)", "PartPose.offset(8.0F, 0.0F, 0.0F)", 1, "left arm"),
    ("PartPose.offset(-8.0F, -25.0F, 0.0F)", "PartPose.offset(-8.0F, 0.0F, 0.0F)", 1, "right arm"),
    ("PartPose.offset(3.0F, -12.0F, 0.0F)", "PartPose.offset(3.0F, 13.0F, 0.0F)", 1, "left leg"),
    ("PartPose.offset(-3.0F, -12.0F, 0.0F)", "PartPose.offset(-3.0F, 13.0F, 0.0F)", 1, "right leg"),
    ("PartPose.offset(0.0F, -15.0F, 0.0F)", "PartPose.offset(0.0F, 10.0F, 0.0F)", 1, "mantle"),
]
for old, new, expected, label in changes:
    count = model.count(old)
    if count != expected:
        raise SystemExit(f"Stalker alignment: expected {expected} {label} anchor(s), found {count}.")
    model = model.replace(old, new)

source = source[:start] + model + source[end:]

renderer_start = source.find("    static final class StalkerRenderer", start)
renderer_end = source.find("\n    }", renderer_start)
if renderer_start < 0 or renderer_end < 0:
    raise SystemExit("Stalker renderer class not found.")
renderer = source[renderer_start:renderer_end]
if "poseStack.scale(0.84F, 0.84F, 0.84F)" not in renderer:
    texture_method = "        @Override public ResourceLocation getTextureLocation(RiftMobs.RiftStalker entity) { return TEXTURE; }"
    if renderer.count(texture_method) != 1:
        raise SystemExit("Stalker renderer texture method anchor not found exactly once.")
    scale_method = """        @Override protected void scale(RiftMobs.RiftStalker entity,
                                       com.mojang.blaze3d.vertex.PoseStack poseStack,
                                       float partialTick) {
            // 39 model pixels × 0.84 = 32.76 px, matching the 2.05-block hitbox.
            poseStack.scale(0.84F, 0.84F, 0.84F);
        }

"""
    source = source.replace(texture_method, scale_method + texture_method, 1)

if "poseStack.scale(0.84F, 0.84F, 0.84F)" not in source:
    raise SystemExit("Stalker renderer scale was not applied.")
for marker in (
    "PartPose.offset(0.0F, -4.0F, 0.0F)",
    "PartPose.offset(0.0F, 5.0F, 0.0F)",
    "PartPose.offset(3.0F, 13.0F, 0.0F)",
):
    if marker not in source:
        raise SystemExit(f"Stalker alignment marker missing: {marker}")

path.write_text(source, encoding="utf-8")
print("Stalker model aligned to the mob root and scaled to its 2.05-block hitbox.")
