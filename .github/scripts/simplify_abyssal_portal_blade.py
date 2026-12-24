#!/usr/bin/env python3
"""Make one RMB portal click launch the Abyssal blade directly toward its trapped target."""
from pathlib import Path

path = Path("src/main/java/com/example/riftlord/AbyssalAbilityManager.java")
source = path.read_text(encoding="utf-8")


def replace_once(old: str, new: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"AbyssalAbilityManager: expected one anchor, found {count}: {old[:140]!r}")
    source = source.replace(old, new, 1)


replace_once("private static final int FLIGHT_TICKS = 12;", "private static final int FLIGHT_TICKS = 8;")
replace_once("private static final float BLADE_DAMAGE = 10.0F; // 5 hearts per pass, at most four passes.",
              "private static final float BLADE_DAMAGE = 5.0F; // One portal click = one balanced blade strike.")
replace_once("        int firstPortal = -1;\n", "")
replace_once(
    'owner.displayClientMessage(Component.literal("Изнанка раскрыта. Наводи прицел на разлом и нажимай ПКМ: сначала вход, затем другой разлом на выход."), true);',
    'owner.displayClientMessage(Component.literal("Изнанка раскрыта. Нажми ПКМ по любому разлому — меч вылетит из него прямо к цели."), true);')

# Selecting one portal now launches the sword. No second portal or pair selection is needed.
start = source.find("    private static void choosePortal(ServerPlayer owner, State state, int entityId) {")
end = source.find("    private static void orientBlade(RiftWolfRift blade, Vec3 direction) {", start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate choosePortal() method boundaries")
choose = '''    private static void choosePortal(ServerPlayer owner, State state, int entityId) {
        if (state == null || state.owner != owner || state.level != owner.level() || !owner.isInvisible()) {
            owner.displayClientMessage(Component.literal("Использовать разломы можно только находясь в Изнанке."), true);
            return;
        }
        if (state.flight != null) {
            owner.displayClientMessage(Component.literal("Меч ещё летит. Дождись завершения удара."), true);
            return;
        }
        if (entityId < 0 || !(state.level.getEntity(entityId) instanceof RiftWolfRift portal)
                || portal.getVisualType() != RiftWolfRift.TYPE_ABYSSAL
                || portal.getAbyssalOwner() != owner.getId()) {
            owner.displayClientMessage(Component.literal("Наведи прицел на один из восьми разломов и нажми ПКМ."), true);
            return;
        }
        int index = portal.getPortalIndex();
        if (index < 0 || index >= PORTAL_COUNT || state.portals[index] != portal) {
            owner.displayClientMessage(Component.literal("Этот разлом больше не связан с твоей Изнанкой."), true);
            return;
        }
        if (state.used[index]) {
            owner.displayClientMessage(Component.literal("Этот разлом уже использован. Выбери другой."), true);
            return;
        }
        if (!launchBlade(state, index)) {
            owner.displayClientMessage(Component.literal("Не удалось открыть траекторию меча. Попробуй другой разлом."), true);
            return;
        }
        state.used[index] = true;
        portal.setAbyssalState(true, false);
        owner.displayClientMessage(Component.literal("Разлом выстрелил мечом прямо в цель!"), true);
    }

'''
source = source[:start] + choose + source[end:]

# Fire from the chosen ring portal toward the living target's current center.
start = source.find("    private static void launchBlade(State state, int entry, int exit) {")
end = source.find("    static void tick(Player player) {", start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate launchBlade() method boundaries")
launch = '''    private static boolean launchBlade(State state, int entry) {
        RiftWolfRift portal = state.portals[entry];
        if (portal == null || !portal.isAlive() || state.target == null || !state.target.isAlive()) return false;

        Vec3 from = portalCenter(portal);
        Vec3 to = state.target.position().add(0.0,
                Math.max(0.8, state.target.getBbHeight() * 0.55), 0.0);
        Vec3 direction = to.subtract(from);
        if (direction.lengthSqr() < 1.0E-5) return false;

        RiftWolfRift blade = RiftLord.RIFT_WOLF_RIFT.get().create(state.level);
        if (blade == null) return false;
        blade.setVisualType(RiftWolfRift.TYPE_ABYSSAL_BLADE);
        blade.setLifetime(FLIGHT_TICKS + 4);
        blade.setNoGravity(true);
        blade.setInvulnerable(true);
        blade.moveTo(from.x, from.y, from.z, 0.0F, 0.0F);
        orientBlade(blade, direction);
        if (!state.level.addFreshEntity(blade)) return false;

        state.flight = new Flight(blade, from, to);
        state.level.playSound(null, BlockPos.containing(from), SoundEvents.TRIDENT_THROW.value(),
                SoundSource.PLAYERS, 0.9F, 0.72F);
        state.level.sendParticles(ParticleTypes.REVERSE_PORTAL, from.x, from.y, from.z,
                28, 0.25, 0.30, 0.25, 0.06);
        return true;
    }

'''
source = source[:start] + launch + source[end:]

replace_once(
    'state.owner.displayClientMessage(Component.literal("Меч прошёл через пару разломов. Выбери следующую пару."), true);',
    'state.owner.displayClientMessage(Component.literal("Меч прошил цель. Можешь запустить следующий из оставшихся разломов."), true);')

path.write_text(source, encoding="utf-8")

# Final guard: pair-selection logic must be completely gone.
if "firstPortal" in source or "launchBlade(state, entry, exit)" in source:
    raise SystemExit("Abyssal portal pair-selection code remains")
if "launchBlade(state, index)" not in source:
    raise SystemExit("One-click blade launch is not wired to portal selection")
print("Abyssal blade now launches from one clicked portal directly toward the trapped target; no second portal selection.")
