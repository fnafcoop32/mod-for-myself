from pathlib import Path

path = Path("src/main/java/com/example/riftlord/RiftWolfModel.java")
source = path.read_text(encoding="utf-8")


def replace_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"RiftWolfModel: expected one {label} anchor, found {count}")
    source = source.replace(old, new, 1)


# The final model is produced by the later Abyssal/Stalker integration pass.
# Replace its long wedge muzzle with a short, broad upper muzzle and a separate
# lower jaw that can visibly open without changing the skull or neck geometry.
replace_once(
    "    private final ModelPart root, head, body, neck, leftFront, rightFront, leftBack, rightBack;\n"
    "    private final ModelPart tail, tailTip, mane, crest, leftShoulder, rightShoulder;\n",
    "    private final ModelPart root, head, jaw, body, neck, leftFront, rightFront, leftBack, rightBack;\n"
    "    private final ModelPart tail, tailTip, mane, crest, leftShoulder, rightShoulder;\n",
    "model part fields",
)
replace_once(
    '        head = root.getChild("head");\n',
    '        head = root.getChild("head");\n'
    '        jaw = head.getChild("jaw");\n',
    "jaw model-part binding",
)
replace_once(
    '        root.addOrReplaceChild("head", CubeListBuilder.create()\n',
    '        PartDefinition headPart = root.addOrReplaceChild("head", CubeListBuilder.create()\n',
    "head part definition",
)
replace_once(
    '.texOffs(42, 0).addBox(-2.9F, -2.4F, -17.0F, 5.8F, 4.8F, 12.5F)',
    '.texOffs(42, 0).addBox(-3.1F, -2.5F, -11.5F, 6.2F, 4.5F, 7.0F)\n'
    '                .texOffs(64, 18).addBox(-1.7F, -2.2F, -12.1F, 3.4F, 2.3F, 1.0F)',
    "shorter broader muzzle and nose",
)
replace_once(
    '                .texOffs(44, 18).addBox(-2.1F, 1.0F, -13.2F, 4.2F, 1.8F, 7.5F)\n',
    "",
    "old fixed long lower jaw",
)
replace_once(
    '                PartPose.offset(0.0F, 7.8F, -18.0F));\n\n        // Long front legs, separate elbow guards and compact claws.\n',
    '                PartPose.offset(0.0F, 7.8F, -18.0F));\n'
    '        headPart.addOrReplaceChild("jaw", CubeListBuilder.create()\n'
    '                .texOffs(44, 18).addBox(-2.25F, 0.0F, -5.3F, 4.5F, 1.6F, 5.3F),\n'
    '                PartPose.offset(0.0F, 1.7F, -6.0F));\n\n'
    '        // Long front legs, separate elbow guards and compact claws.\n',
    "separate animated lower jaw",
)

# The breath cycle is slow and weighty. It fades while the wolf is running,
# jumping, recalling, or launching from its rune, so it never fights locomotion.
replace_once(
    '        float recallLeap = recallTicks >= 7 && recallTicks < 17\n'
    '                ? Mth.sin(((recallTicks - 7.0F) / 10.0F) * (float)Math.PI * 0.5F) : 0.0F;\n\n'
    '        body.xRot = -leap * 0.16F + runeCrouch * 0.22F - runeKick * 0.40F\n',
    '        float recallLeap = recallTicks >= 7 && recallTicks < 17\n'
    '                ? Mth.sin(((recallTicks - 7.0F) / 10.0F) * (float)Math.PI * 0.5F) : 0.0F;\n\n'
    '        float horizontalSpeed = (float) entity.getDeltaMovement().horizontalDistance();\n'
    '        float movement = Mth.clamp(Math.max(limbSwingAmount, horizontalSpeed * 2.2F), 0.0F, 1.0F);\n'
    '        float breathingWeight = (1.0F - movement * 0.82F) * (1.0F - leap);\n'
    '        if (runeTicks > 0.0F || recallTicks > 0.0F) breathingWeight = 0.0F;\n'
    '        float breath = Mth.sin(ageInTicks * 0.055F);\n'
    '        float inhale = Math.max(0.0F, Mth.sin(ageInTicks * 0.055F - 0.65F));\n'
    '        jaw.xRot = inhale * 0.17F * breathingWeight;\n'
    '        body.y = 12.0F - breath * 0.18F * breathingWeight;\n'
    '        neck.y = 11.0F - breath * 0.12F * breathingWeight;\n'
    '        head.y = 7.8F - breath * 0.07F * breathingWeight;\n'
    '        head.xRot += breath * 0.012F * breathingWeight;\n\n'
    '        body.xRot = -leap * 0.16F + runeCrouch * 0.22F - runeKick * 0.40F\n',
    "idle breathing animation block",
)
replace_once(
    '                + 0.018F * Mth.sin(ageInTicks * 0.08F);\n'
    '        neck.xRot = -body.xRot * 0.52F;\n'
    '        mane.xRot = -leap * 0.08F - runeKick * 0.13F;\n',
    '                + 0.018F * Mth.sin(ageInTicks * 0.08F)\n'
    '                + breath * 0.014F * breathingWeight;\n'
    '        neck.xRot = -body.xRot * 0.52F;\n'
    '        mane.xRot = -leap * 0.08F - runeKick * 0.13F + breath * 0.009F * breathingWeight;\n',
    "breathing chest and mane movement",
)

if "headPart.addOrReplaceChild(\"jaw\"" not in source or "jaw.xRot = inhale" not in source:
    raise SystemExit("RiftWolf model final audit failed: animated jaw is not wired.")
if "-17.0F" in source:
    raise SystemExit("RiftWolf model final audit failed: old elongated muzzle remains.")

path.write_text(source, encoding="utf-8")
print("Rift Wolf face shortened; lower jaw now opens with a slow idle breathing animation.")
