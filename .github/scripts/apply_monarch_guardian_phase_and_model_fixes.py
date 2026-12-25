#!/usr/bin/env python3
"""Final gameplay and crash fixes for Rift Lord. Run with the mdk/src/main path."""
from pathlib import Path
import sys

ROOT = Path(sys.argv[1])
JAVA = ROOT / "java/com/example/riftlord"


# 1–2. The Monarch phase consumes a little more food; Guardian phase gets the
# same invisibility/invulnerability/flight but remains inside a small invisible sphere.
phase_path = JAVA / "Phase.java"
phase = phase_path.read_text(encoding="utf-8")
patches = [
    (
        "        boolean flightApplied;\n        boolean previousMayfly;\n",
        "        boolean flightApplied;\n        boolean guardianBounded;\n        Vec3 origin;\n        boolean previousMayfly;\n",
        "Phase state stores its origin and armor-set mode",
    ),
    (
        "        if (p.level().isClientSide || !p.isAlive() || p.isSpectator() || !Abilities.fullSet(p)) return;\n",
        "        if (p.level().isClientSide || !p.isAlive() || p.isSpectator()\n"
        "                || (!Abilities.fullSet(p) && !AbyssalAbilityManager.fullSet(p))) return;\n",
        "Phase activation accepts either complete armor set",
    ),
    (
        "        s = new State();\n        STATES.put(p.getUUID(), s);\n",
        "        s = new State();\n"
        "        s.guardianBounded = AbyssalAbilityManager.fullSet(p);\n"
        "        s.origin = p.position();\n"
        "        STATES.put(p.getUUID(), s);\n",
        "Phase captures Guardian mode and its starting position",
    ),
    (
        "        if (!p.isAlive() || !Abilities.fullSet(p)) { end(p); return; }\n",
        "        if (!p.isAlive() || (s.guardianBounded\n"
        "                ? !AbyssalAbilityManager.fullSet(p) : !Abilities.fullSet(p))) { end(p); return; }\n",
        "Phase remains tied to the armor set that activated it",
    ),
    (
        "        if (s.stage == INSIDE) {\n            enablePhaseFlight(p, s);\n",
        "        if (s.stage == INSIDE) {\n"
        "            if (s.guardianBounded) confineGuardian(p, s);\n"
        "            else p.causeFoodExhaustion(0.003F);\n"
        "            enablePhaseFlight(p, s);\n",
        "Guardian boundary and Monarch-only hunger drain",
    ),
]
for old, new, label in patches:
    count = phase.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor in Phase.java, found {count}")
    phase = phase.replace(old, new, 1)

method_anchor = "    private static void tick(Player p) {\n"
confine_method = '''    /** Невидимая сферическая граница не даёт использовать Фазу Стража для дальнего перемещения. */
    private static void confineGuardian(Player p, State s) {
        if (s.origin == null) return;
        Vec3 offset = p.position().subtract(s.origin);
        double distance = offset.length();
        final double radius = 3.5D;
        if (distance <= radius || distance < 1.0E-6D) return;

        Vec3 normal = offset.scale(1.0D / distance);
        Vec3 bounded = s.origin.add(normal.scale(radius));
        p.setPos(bounded.x, bounded.y, bounded.z);

        Vec3 velocity = p.getDeltaMovement();
        double outward = velocity.dot(normal);
        if (outward > 0.0D) velocity = velocity.subtract(normal.scale(outward));
        p.setDeltaMovement(velocity);
        p.hurtMarked = true;
    }

'''
if phase.count(method_anchor) != 1:
    raise SystemExit("Cannot find Phase.tick insertion point")
phase = phase.replace(method_anchor, confine_method + method_anchor, 1)
phase_path.write_text(phase, encoding="utf-8")

# 3. Guardian/Beyond armor receives weaker passive bonuses than the Monarch:
# Strength I, Speed I, Jump I and Health Boost I, without Resistance.
abilities_path = JAVA / "Abilities.java"
abilities = abilities_path.read_text(encoding="utf-8")
monarch_block = '''        if (now % 20 == 0 && fullSet(p)) {
            var effects = List.of(MobEffects.DAMAGE_BOOST, MobEffects.MOVEMENT_SPEED,
                    MobEffects.JUMP, MobEffects.DAMAGE_RESISTANCE, MobEffects.HEALTH_BOOST);
            int[] power = {1, 1, 1, 0, 4};
            for (int i = 0; i < power.length; i++)
                p.addEffect(new MobEffectInstance(effects.get(i), 60, power[i], true, false));
        }
'''
guardian_block = monarch_block + '''        if (now % 20 == 0 && AbyssalAbilityManager.fullSet(p)) {
            p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 60, 0, true, false));
            p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 60, 0, true, false));
            p.addEffect(new MobEffectInstance(MobEffects.JUMP, 60, 0, true, false));
            p.addEffect(new MobEffectInstance(MobEffects.HEALTH_BOOST, 60, 0, true, false));
        }
'''
count = abilities.count(monarch_block)
if count != 1:
    raise SystemExit(f"Monarch passive buff block anchor missing or duplicated: {count}")
abilities_path.write_text(abilities.replace(monarch_block, guardian_block, 1), encoding="utf-8")

# 4. Some models (notably Fallen Blade) do not have humanoid parts.
# Guard every optional part so animation cannot crash the client.
model_path = JAVA / "RiftMobClientModels.java"
model = model_path.read_text(encoding="utf-8")
start = model.find("        @Override\n        public void setupAnim(")
end_marker = "\n    }\n\n    static final class MageModel"
end = model.find(end_marker, start)
if start < 0 or end < 0:
    raise SystemExit("RiftModel.setupAnim replacement boundaries not found")
new_method = '''        @Override
        public void setupAnim(T entity, float swing, float amount, float age, float yaw, float pitch) {
            root.getAllParts().forEach(ModelPart::resetPose);
            ModelPart head = part("head"), right = part("right_arm"), left = part("left_arm");
            ModelPart rightLeg = part("right_leg"), leftLeg = part("left_leg");
            ModelPart orbit = part("orbit"), cape = part("cape"), body = part("body");
            float breathe = Mth.sin(age * 0.08f);
            if (head != null) {
                head.yRot = yaw * Mth.DEG_TO_RAD;
                head.xRot = pitch * Mth.DEG_TO_RAD;
            }
            float step = Mth.cos(swing * 0.6f) * amount;
            if (right != null) {
                right.xRot = -step * 0.6f;
                right.zRot = 0.07f + breathe * 0.04f;
            }
            if (left != null) {
                left.xRot = step * 0.6f;
                left.zRot = right != null ? -right.zRot : -0.07f - breathe * 0.04f;
            }
            if (rightLeg != null) rightLeg.xRot = step;
            if (leftLeg != null) leftLeg.xRot = -step;
            if (orbit != null) { // маг парит, осколки вращаются
                root.getAllParts().forEach(p -> { if (p != root) p.y += breathe * 0.12f; });
                orbit.yRot = age * 0.05f;
                if (right != null) right.xRot = -0.5f + breathe * 0.15f;
                if (left != null) left.xRot = -0.5f - breathe * 0.15f;
            }
            if (cape != null) cape.xRot = 0.12f + amount * 0.8f + breathe * 0.05f;
            if (entity instanceof RiftMonster mob && mob.windingUp()) { // телеграф: оружие поднято и дрожит
                if (right != null) right.xRot = -2.6f + Mth.sin(age * 1.7f) * 0.08f;
                if (left != null) left.xRot = -2.2f - Mth.sin(age * 1.7f) * 0.08f;
            }
            if (attackTime > 0) { // тяжёлый замах сверху вниз
                float hit = Mth.sin(Mth.sqrt(attackTime) * Mth.PI);
                if (right != null) right.xRot = -2.4f * hit;
                if (left != null) left.xRot = -0.9f * hit;
                if (body != null) body.yRot = 0.25f * hit;
            }
        }'''
model = model[:start] + new_method + model[end:]
model_path.write_text(model, encoding="utf-8")

assert "if (inside(e.getEntity()) && !e.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY)) e.setCanceled(true);" in phase
assert "if (s.guardianBounded) confineGuardian(p, s);" in phase
assert "else p.causeFoodExhaustion(0.003F);" in phase
assert "AbyssalAbilityManager.fullSet(p)" in abilities
assert "if (right != null) {" in model and "right.xRot = -step * 0.6f;" in model
print("Applied Monarch hunger drain, bounded Guardian phase, weaker Guardian buffs, and null-safe Rift Mob animation.")
