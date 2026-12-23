from pathlib import Path
from PIL import Image, ImageDraw
import math

JAVA = Path("src/main/java/com/example/riftlord")
ARMOR = JAVA / "BloodMonarchArmorLayer.java"
ASSETS = Path("src/main/resources/assets/riftlord/textures/models/armor")
GEOMETRY = ASSETS / "blood_monarch_geometry.png"
GLOW = ASSETS / "blood_monarch_geometry_glow.png"


def insert_once(source: str, anchor: str, addition: str, label: str) -> str:
    count = source.count(anchor)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor, found {count}.")
    return source.replace(anchor, anchor + addition, 1)


source = ARMOR.read_text(encoding="utf-8")
if "monarch_detail_pass_v1" in source:
    raise SystemExit("Blood Monarch detail pass is already applied.")

# ---------------------------------------------------------------------------
# Helmet: a layered brow crest, temple guards and segmented jaw plates.
# Every part is built as real geometry, not painted pixels.
# ---------------------------------------------------------------------------
source = insert_once(
    source,
    """        head.addOrReplaceChild("crown_side_fins", CubeListBuilder.create()
                .texOffs(36, 40).addBox(-5.0F, -8.0F, -0.8F, 1.0F, 3.0F, 1.3F)
                .texOffs(36, 40).addBox(4.0F, -8.0F, -0.8F, 1.0F, 3.0F, 1.3F), PartPose.ZERO);
""",
    """
        // monarch_detail_pass_v1: stepped face armour and layered crown silhouette.
        head.addOrReplaceChild("brow_crest", CubeListBuilder.create()
                .texOffs(24, 0).addBox(-3.6F, -5.75F, -4.92F, 7.2F, 1.15F, 0.62F)
                .texOffs(32, 0).addBox(-0.75F, -10.15F, -4.72F, 1.5F, 2.0F, 0.85F),
                PartPose.ZERO);
        head.addOrReplaceChild("temple_armour", CubeListBuilder.create()
                .texOffs(36, 40).addBox(-4.75F, -6.8F, -3.55F, 0.8F, 3.8F, 1.4F)
                .texOffs(36, 40).addBox(3.95F, -6.8F, -3.55F, 0.8F, 3.8F, 1.4F),
                PartPose.ZERO);
        head.addOrReplaceChild("jaw_lamellae", CubeListBuilder.create()
                .texOffs(0, 40).addBox(-3.0F, -2.45F, -4.42F, 2.0F, 1.15F, 0.85F)
                .texOffs(12, 40).addBox(1.0F, -2.45F, -4.42F, 2.0F, 1.15F, 0.85F)
                .texOffs(24, 40).addBox(-0.55F, -2.65F, -4.58F, 1.1F, 1.2F, 0.65F),
                PartPose.ZERO);
        head.addOrReplaceChild("crown_ridge_spines", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-0.35F, -10.8F, -2.2F, 0.7F, 2.0F, 1.1F)
                .texOffs(32, 0).addBox(-4.6F, -8.8F, -0.35F, 1.1F, 1.0F, 0.7F)
                .texOffs(32, 0).addBox(3.5F, -8.8F, -0.35F, 1.1F, 1.0F, 0.7F),
                PartPose.ZERO);
""",
    "helmet geometry detail insertion",
)

source = insert_once(
    source,
    """        headGlow.addOrReplaceChild("crown_gem", CubeListBuilder.create()
                .texOffs(16, 0).addBox(-1.0F, -7.5F, -5.0F, 2.0F, 2.0F, 0.5F), PartPose.ZERO);
""",
    """
        headGlow.addOrReplaceChild("brow_rune", CubeListBuilder.create()
                .texOffs(0, 24).addBox(-1.7F, -6.35F, -5.12F, 3.4F, 0.28F, 0.12F), PartPose.ZERO);
        headGlow.addOrReplaceChild("temple_runes", CubeListBuilder.create()
                .texOffs(8, 24).addBox(-4.35F, -6.0F, -4.02F, 0.16F, 2.0F, 0.12F)
                .texOffs(8, 24).addBox(4.19F, -6.0F, -4.02F, 0.16F, 2.0F, 0.12F), PartPose.ZERO);
""",
    "helmet emissive detail insertion",
)

# ---------------------------------------------------------------------------
# Chest: overlapping pectoral scales, a central sternum guard, abdomen
# lamellae, a waist belt, hanging tassets and layered back plates.
# ---------------------------------------------------------------------------
source = insert_once(
    source,
    """        body.addOrReplaceChild("back_spine", CubeListBuilder.create()
                .texOffs(30, 52).addBox(-1.0F, -10.0F, 2.0F, 2.0F, 8.5F, 0.8F)
                .texOffs(30, 52).addBox(-2.0F, -9.0F, 2.1F, 4.0F, 1.1F, 0.6F), PartPose.ZERO);
""",
    """
        body.addOrReplaceChild("left_pectoral_lamella", CubeListBuilder.create()
                .texOffs(0, 20).addBox(-3.65F, -9.7F, -3.48F, 2.9F, 2.55F, 0.62F)
                .texOffs(20, 20).addBox(-3.25F, -9.25F, -3.78F, 2.15F, 1.75F, 0.38F),
                PartPose.ZERO);
        body.addOrReplaceChild("right_pectoral_lamella", CubeListBuilder.create()
                .texOffs(0, 30).addBox(0.75F, -9.7F, -3.48F, 2.9F, 2.55F, 0.62F)
                .texOffs(20, 30).addBox(1.10F, -9.25F, -3.78F, 2.15F, 1.75F, 0.38F),
                PartPose.ZERO);
        body.addOrReplaceChild("sternum_keel", CubeListBuilder.create()
                .texOffs(48, 40).addBox(-0.7F, -10.1F, -3.72F, 1.4F, 6.7F, 0.55F)
                .texOffs(48, 40).addBox(-1.05F, -5.1F, -3.5F, 2.1F, 1.0F, 0.5F),
                PartPose.ZERO);
        body.addOrReplaceChild("abdominal_lamellae", CubeListBuilder.create()
                .texOffs(0, 52).addBox(-2.65F, -2.45F, -3.0F, 5.3F, 0.72F, 0.72F)
                .texOffs(0, 52).addBox(-2.35F, -1.48F, -3.12F, 4.7F, 0.68F, 0.62F)
                .texOffs(30, 52).addBox(-1.95F, -0.58F, -3.05F, 3.9F, 0.62F, 0.55F),
                PartPose.ZERO);
        body.addOrReplaceChild("waist_cincture", CubeListBuilder.create()
                .texOffs(20, 30).addBox(-3.7F, -0.25F, -2.72F, 7.4F, 0.82F, 0.82F)
                .texOffs(20, 20).addBox(-1.1F, -0.55F, -3.12F, 2.2F, 1.42F, 0.52F),
                PartPose.ZERO);
        body.addOrReplaceChild("left_tasset", CubeListBuilder.create()
                .texOffs(0, 51).addBox(-3.65F, 0.35F, -2.52F, 1.45F, 2.65F, 0.62F)
                .texOffs(15, 51).addBox(-3.45F, 0.72F, -2.83F, 1.05F, 1.85F, 0.38F),
                PartPose.offsetAndRotation(0.0F, 0.0F, 0.0F, 0.0F, 0.0F, -0.10F));
        body.addOrReplaceChild("right_tasset", CubeListBuilder.create()
                .texOffs(0, 51).addBox(2.2F, 0.35F, -2.52F, 1.45F, 2.65F, 0.62F)
                .texOffs(15, 51).addBox(2.4F, 0.72F, -2.83F, 1.05F, 1.85F, 0.38F),
                PartPose.offsetAndRotation(0.0F, 0.0F, 0.0F, 0.0F, 0.0F, 0.10F));
        body.addOrReplaceChild("back_scapulae", CubeListBuilder.create()
                .texOffs(0, 30).addBox(-3.7F, -9.5F, 2.25F, 2.8F, 2.0F, 0.75F)
                .texOffs(0, 30).addBox(0.9F, -9.5F, 2.25F, 2.8F, 2.0F, 0.75F),
                PartPose.ZERO);
        body.addOrReplaceChild("back_rib_lamellae", CubeListBuilder.create()
                .texOffs(30, 52).addBox(-2.85F, -5.8F, 2.2F, 1.75F, 1.0F, 0.55F)
                .texOffs(30, 52).addBox(1.1F, -5.8F, 2.2F, 1.75F, 1.0F, 0.55F)
                .texOffs(30, 52).addBox(-2.0F, -3.9F, 2.25F, 4.0F, 0.8F, 0.5F),
                PartPose.ZERO);
""",
    "chest and back armour detail insertion",
)

source = insert_once(
    source,
    """        bodyGlow.addOrReplaceChild("collar_runes", CubeListBuilder.create()
                .texOffs(16, 8).addBox(-2.6F, -10.0F, -2.78F, 0.55F, 0.65F, 0.18F)
                .texOffs(16, 8).addBox(2.05F, -10.0F, -2.78F, 0.55F, 0.65F, 0.18F), PartPose.ZERO);
""",
    """
        bodyGlow.addOrReplaceChild("pectoral_sigils", CubeListBuilder.create()
                .texOffs(16, 24).addBox(-2.25F, -9.0F, -3.92F, 0.22F, 1.55F, 0.10F)
                .texOffs(16, 24).addBox(2.03F, -9.0F, -3.92F, 0.22F, 1.55F, 0.10F), PartPose.ZERO);
        bodyGlow.addOrReplaceChild("sternum_vein", CubeListBuilder.create()
                .texOffs(24, 24).addBox(-0.16F, -9.7F, -4.02F, 0.32F, 4.8F, 0.10F), PartPose.ZERO);
        bodyGlow.addOrReplaceChild("belt_core", CubeListBuilder.create()
                .texOffs(32, 24).addBox(-0.42F, -0.42F, -3.70F, 0.84F, 0.84F, 0.12F), PartPose.ZERO);
        bodyGlow.addOrReplaceChild("abdominal_runes", CubeListBuilder.create()
                .texOffs(40, 24).addBox(-1.65F, -1.85F, -3.78F, 0.55F, 0.14F, 0.10F)
                .texOffs(40, 24).addBox(1.10F, -1.85F, -3.78F, 0.55F, 0.14F, 0.10F)
                .texOffs(40, 24).addBox(-1.15F, -0.95F, -3.72F, 2.3F, 0.13F, 0.10F), PartPose.ZERO);
        bodyGlow.addOrReplaceChild("back_spine_rune", CubeListBuilder.create()
                .texOffs(48, 24).addBox(-0.16F, -8.0F, 3.0F, 0.32F, 4.4F, 0.10F), PartPose.ZERO);
""",
    "chest emissive detail insertion",
)

# ---------------------------------------------------------------------------
# Arms: overlapping bicep shell, elbow cap, raised forearm ridge and wrist
# lamella. These are rendered against the animated arm pivot.
# ---------------------------------------------------------------------------
source = insert_once(
    source,
    """        arms.addOrReplaceChild("forearm_spurs", CubeListBuilder.create()
                .texOffs(36, 40).addBox(-2.2F, 3.8F, -1.0F, 0.7F, 2.4F, 1.5F)
                .texOffs(36, 40).addBox(1.5F, 3.8F, -1.0F, 0.7F, 2.4F, 1.5F), PartPose.ZERO);
""",
    """
        arms.addOrReplaceChild("bicep_shell", CubeListBuilder.create()
                .texOffs(0, 40).addBox(-1.7F, 0.15F, -2.35F, 3.4F, 2.05F, 0.62F)
                .texOffs(12, 40).addBox(-1.35F, 0.48F, -2.68F, 2.7F, 1.3F, 0.42F),
                PartPose.ZERO);
        arms.addOrReplaceChild("elbow_crown", CubeListBuilder.create()
                .texOffs(24, 40).addBox(-1.95F, 5.8F, -2.92F, 3.9F, 1.25F, 0.78F)
                .texOffs(36, 40).addBox(-1.1F, 5.55F, -3.12F, 2.2F, 0.82F, 0.42F),
                PartPose.ZERO);
        arms.addOrReplaceChild("forearm_ridge_rails", CubeListBuilder.create()
                .texOffs(12, 40).addBox(-1.15F, 3.1F, -3.08F, 0.38F, 3.9F, 0.34F)
                .texOffs(12, 40).addBox(0.77F, 3.1F, -3.08F, 0.38F, 3.9F, 0.34F),
                PartPose.ZERO);
        arms.addOrReplaceChild("wrist_lamella", CubeListBuilder.create()
                .texOffs(24, 40).addBox(-1.95F, 7.65F, -2.72F, 3.9F, 0.82F, 0.92F)
                .texOffs(36, 40).addBox(-1.45F, 7.42F, -2.92F, 2.9F, 0.38F, 0.44F),
                PartPose.ZERO);
""",
    "arm armour detail insertion",
)

source = insert_once(
    source,
    """        armGlow.addOrReplaceChild("wrist_line", CubeListBuilder.create()
                .texOffs(32, 16).addBox(-1.1F, 7.35F, -2.78F, 2.2F, 0.18F, 0.12F), PartPose.ZERO);
""",
    """
        armGlow.addOrReplaceChild("elbow_core", CubeListBuilder.create()
                .texOffs(56, 24).addBox(-0.42F, 6.0F, -3.18F, 0.84F, 0.72F, 0.10F), PartPose.ZERO);
        armGlow.addOrReplaceChild("forearm_double_inlay", CubeListBuilder.create()
                .texOffs(0, 32).addBox(-0.72F, 3.75F, -3.20F, 0.16F, 2.45F, 0.10F)
                .texOffs(0, 32).addBox(0.56F, 3.75F, -3.20F, 0.16F, 2.45F, 0.10F), PartPose.ZERO);
""",
    "arm emissive detail insertion",
)

# ---------------------------------------------------------------------------
# Legs and boots: thigh side plates, knee wings, a raised shin keel, ankle
# banding, layered toe armour and heel reinforcement.
# ---------------------------------------------------------------------------
source = insert_once(
    source,
    """        leg.addOrReplaceChild("outer_shin_spikes", CubeListBuilder.create()
                .texOffs(47, 51).addBox(-2.8F, 6.6F, -1.5F, 1.0F, 2.8F, 1.4F)
                .texOffs(47, 51).addBox(1.8F, 6.6F, -1.5F, 1.0F, 2.8F, 1.4F), PartPose.ZERO);
""",
    """
        leg.addOrReplaceChild("outer_thigh_lamellae", CubeListBuilder.create()
                .texOffs(0, 51).addBox(-2.85F, 1.45F, -2.12F, 0.82F, 3.5F, 1.15F)
                .texOffs(0, 51).addBox(2.03F, 1.45F, -2.12F, 0.82F, 3.5F, 1.15F),
                PartPose.ZERO);
        leg.addOrReplaceChild("knee_wings", CubeListBuilder.create()
                .texOffs(15, 51).addBox(-3.0F, 5.1F, -2.65F, 1.15F, 1.55F, 1.25F)
                .texOffs(15, 51).addBox(1.85F, 5.1F, -2.65F, 1.15F, 1.55F, 1.25F),
                PartPose.ZERO);
        leg.addOrReplaceChild("shin_keel", CubeListBuilder.create()
                .texOffs(30, 51).addBox(-0.78F, 7.2F, -3.12F, 1.56F, 4.0F, 0.46F)
                .texOffs(47, 51).addBox(-1.2F, 7.5F, -3.02F, 0.36F, 3.3F, 0.32F)
                .texOffs(47, 51).addBox(0.84F, 7.5F, -3.02F, 0.36F, 3.3F, 0.32F),
                PartPose.ZERO);
        leg.addOrReplaceChild("rear_calf_plates", CubeListBuilder.create()
                .texOffs(30, 51).addBox(-1.85F, 7.1F, 2.0F, 3.7F, 3.8F, 0.55F),
                PartPose.ZERO);
""",
    "leg armour detail insertion",
)

source = insert_once(
    source,
    """        legGlow.addOrReplaceChild("shin_inlay", CubeListBuilder.create()
                .texOffs(8, 16).addBox(-0.22F, 7.5F, -3.02F, 0.44F, 3.1F, 0.12F), PartPose.ZERO);
""",
    """
        legGlow.addOrReplaceChild("knee_wing_runes", CubeListBuilder.create()
                .texOffs(8, 32).addBox(-2.65F, 5.55F, -2.82F, 0.38F, 0.50F, 0.10F)
                .texOffs(8, 32).addBox(2.27F, 5.55F, -2.82F, 0.38F, 0.50F, 0.10F), PartPose.ZERO);
        legGlow.addOrReplaceChild("shin_side_veins", CubeListBuilder.create()
                .texOffs(16, 32).addBox(-1.42F, 7.8F, -3.18F, 0.12F, 2.8F, 0.10F)
                .texOffs(16, 32).addBox(1.30F, 7.8F, -3.18F, 0.12F, 2.8F, 0.10F), PartPose.ZERO);
""",
    "leg emissive detail insertion",
)

source = insert_once(
    source,
    """        boots.addOrReplaceChild("heel_spurs", CubeListBuilder.create()
                .texOffs(47, 51).addBox(-2.45F, 10.1F, 1.45F, 0.9F, 1.3F, 1.5F)
                .texOffs(47, 51).addBox(1.55F, 10.1F, 1.45F, 0.9F, 1.3F, 1.5F), PartPose.ZERO);
""",
    """
        boots.addOrReplaceChild("ankle_cuff", CubeListBuilder.create()
                .texOffs(30, 51).addBox(-2.25F, 8.85F, -2.72F, 4.5F, 0.82F, 4.8F)
                .texOffs(47, 51).addBox(-1.75F, 8.65F, -2.95F, 3.5F, 0.42F, 0.48F),
                PartPose.ZERO);
        boots.addOrReplaceChild("toe_ridge_lamellae", CubeListBuilder.create()
                .texOffs(0, 51).addBox(-1.85F, 10.0F, -3.72F, 3.7F, 0.55F, 0.42F)
                .texOffs(15, 51).addBox(-1.4F, 10.75F, -3.62F, 2.8F, 0.38F, 0.32F),
                PartPose.ZERO);
        boots.addOrReplaceChild("outer_toe_spurs", CubeListBuilder.create()
                .texOffs(47, 51).addBox(-2.65F, 10.25F, -2.2F, 0.65F, 1.3F, 1.7F)
                .texOffs(47, 51).addBox(2.0F, 10.25F, -2.2F, 0.65F, 1.3F, 1.7F),
                PartPose.ZERO);
""",
    "boot armour detail insertion",
)

source = insert_once(
    source,
    """        bootGlow.addOrReplaceChild("toe_rune", CubeListBuilder.create()
                .texOffs(16, 16).addBox(-0.65F, 9.55F, -3.48F, 1.3F, 0.38F, 0.12F), PartPose.ZERO);
""",
    """
        bootGlow.addOrReplaceChild("ankle_vein", CubeListBuilder.create()
                .texOffs(24, 32).addBox(-1.35F, 9.05F, -3.08F, 2.7F, 0.13F, 0.10F), PartPose.ZERO);
""",
    "boot emissive detail insertion",
)

# Give the levitating shoulder shards a restrained idle motion.
old_motion = """            leftShard.setPos(-6.5F, -2.0F, 0.0F);
            leftShard.setRotation(0.10F, 0.12F, -0.20F);
            rightShard.setPos(6.5F, -2.0F, 0.0F);
            rightShard.setRotation(-0.10F, -0.12F, 0.20F);
            backShard.setPos(0.0F, -4.0F, 3.2F);
            backShard.setRotation(0.12F, 0.0F, 0.0F);"""
new_motion = """            float shardWave = Mth.sin(ageInTicks * 0.075F);
            leftShard.setPos(-6.5F, -2.0F + shardWave * 0.16F, 0.0F);
            leftShard.setRotation(0.10F + shardWave * 0.035F, 0.12F + shardWave * 0.08F, -0.20F);
            rightShard.setPos(6.5F, -2.0F - shardWave * 0.16F, 0.0F);
            rightShard.setRotation(-0.10F - shardWave * 0.035F, -0.12F - shardWave * 0.08F, 0.20F);
            backShard.setPos(0.0F, -4.0F + shardWave * 0.10F, 3.2F);
            backShard.setRotation(0.12F, shardWave * 0.04F, 0.0F);"""
if source.count(old_motion) != 1:
    raise SystemExit("Could not locate exact shoulder shard animation block.")
source = source.replace(old_motion, new_motion, 1)

# Draw additional emissive markings only in the unused lower half of the 64x64
# glow atlas. Existing helmet/chest/limb glow UV islands remain untouched.
if not GEOMETRY.is_file() or not GLOW.is_file():
    raise SystemExit("Blood Monarch geometry or emissive texture is missing.")
with Image.open(GEOMETRY) as image:
    if image.size != (64, 64):
        raise SystemExit(f"Blood Monarch base atlas must be 64x64, got {image.size}.")
with Image.open(GLOW) as image:
    if image.size != (64, 64):
        raise SystemExit(f"Blood Monarch glow atlas must be 64x64, got {image.size}.")
    glow = image.convert("RGBA")

draw = ImageDraw.Draw(glow)
# Small independent UV tiles; each motif is kept inside its own 8x8 cell.
tiles = [
    (0, 24, "diamond"), (8, 24, "line"), (16, 24, "rune"), (24, 24, "line"),
    (32, 24, "diamond"), (40, 24, "rune"), (48, 24, "line"), (56, 24, "diamond"),
    (0, 32, "line"), (8, 32, "diamond"), (16, 32, "line"), (24, 32, "rune"),
]
hot = (255, 54, 118, 255)
bright = (255, 188, 218, 255)
deep = (166, 10, 58, 255)
for x, y, style in tiles:
    # Thin dark-red outer stroke gives the emissive core a defined edge.
    draw.rectangle((x, y, x + 7, y + 7), outline=deep)
    if style == "diamond":
        draw.polygon(
            [(x + 3, y + 1), (x + 6, y + 3), (x + 3, y + 6), (x + 1, y + 3)],
            fill=hot, outline=bright
        )
        draw.line((x + 3, y + 2, x + 3, y + 5), fill=bright, width=1)
    elif style == "line":
        draw.line((x + 2, y + 1, x + 2, y + 6), fill=deep, width=3)
        draw.line((x + 3, y + 1, x + 3, y + 6), fill=hot, width=1)
        draw.line((x + 4, y + 2, x + 4, y + 5), fill=bright, width=1)
    else:
        draw.line((x + 1, y + 2, x + 6, y + 2), fill=hot, width=1)
        draw.line((x + 2, y + 4, x + 5, y + 4), fill=bright, width=1)
        draw.point((x + 3, y + 6), fill=hot)

glow.save(GLOW)
ARMOR.write_text(source, encoding="utf-8")

# Static checks make accidental detachment or incomplete additions fail early.
required = (
    "brow_crest", "jaw_lamellae", "left_pectoral_lamella", "right_pectoral_lamella",
    "sternum_keel", "abdominal_lamellae", "waist_cincture", "left_tasset", "right_tasset",
    "back_scapulae", "bicep_shell", "elbow_crown", "forearm_ridge_rails",
    "wrist_lamella", "outer_thigh_lamellae", "knee_wings", "shin_keel",
    "ankle_cuff", "toe_ridge_lamellae", "pectoral_sigils", "sternum_vein",
    "belt_core", "elbow_core", "knee_wing_runes", "ankle_vein",
    "anchor.translateAndRotate(poseStack)",
)
for marker in required:
    if marker not in source:
        raise SystemExit(f"Blood Monarch detail audit failed: missing {marker!r}.")
if source.count(".addBox(") < 105:
    raise SystemExit("Blood Monarch detail audit failed: expected at least 105 geometry cubes.")
print("Blood Monarch detail pass applied: layered helm, chest/back plates, gauntlets, greaves, boots and emissive runes.")
