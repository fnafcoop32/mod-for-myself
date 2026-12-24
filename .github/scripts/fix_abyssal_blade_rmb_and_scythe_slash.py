from pathlib import Path

ROOT = Path("src/main/java/com/example/riftlord")
manager_path = ROOT / "AbyssalAbilityManager.java"
client_path = ROOT / "Client.java"
rift_path = ROOT / "RiftWolfRift.java"
renderer_path = ROOT / "RiftWolfRiftRenderer.java"
abilities_path = ROOT / "Abilities.java"
slash_path = ROOT / "SlashFx.java"

# Widen the Abyssal ring and replace the billboarded dropped item with a
# direction-aligned 3D blade rendered by the synchronized rift entity.
manager = manager_path.read_text(encoding="utf-8")
replacements = [
    ("private static final double PORTAL_RING = 4.65;", "private static final double PORTAL_RING = 5.25;"),
    ("private static final double BARRIER_RADIUS = 6.1;", "private static final double BARRIER_RADIUS = 7.0;"),
    ("private static final class Flight {\n        final ItemEntity blade;",
     "private static final class Flight {\n        final RiftWolfRift blade;"),
    ("        Flight(ItemEntity blade, Vec3 from, Vec3 to) { this.blade = blade; this.from = from; this.to = to; }",
     "        Flight(RiftWolfRift blade, Vec3 from, Vec3 to) { this.blade = blade; this.from = from; this.to = to; }"),
    ("owner.displayClientMessage(Component.literal(\"Изнанка раскрыта. Наведи прицел на разлом и нажми P — выбери вход, затем выход.\"), true);",
     "owner.displayClientMessage(Component.literal(\"Изнанка раскрыта. Наводи прицел на разлом и нажимай ПКМ: сначала вход, затем другой разлом на выход.\"), true);"),
    ("if (radial > 4.85 && radial > 0.001) {", "if (radial > 5.55 && radial > 0.001) {"),
]
for old, new in replacements:
    if manager.count(old) != 1:
        raise SystemExit(f"AbyssalAbilityManager expected one anchor: {old!r}; found {manager.count(old)}")
    manager = manager.replace(old, new, 1)

# Accept picks only while the server-side Abyssal Reverse state is active.
old = '''        if (state == null || state.owner != owner || state.level != owner.level()) {
            owner.displayClientMessage(Component.literal("Сначала активируй способность «Изнанка»."), true);
            return;
        }'''
new = '''        if (state == null || state.owner != owner || state.level != owner.level() || !owner.isInvisible()) {
            owner.displayClientMessage(Component.literal("Выбирать разломы можно только находясь в Изнанке."), true);
            return;
        }'''
if manager.count(old) != 1:
    raise SystemExit("Could not locate unique server-side portal-pick state guard")
manager = manager.replace(old, new, 1)
manager = manager.replace(
    'owner.displayClientMessage(Component.literal("Наведи прицел на один из восьми разломов барьера и нажми клавишу выбора."), true);',
    'owner.displayClientMessage(Component.literal("Наведи прицел на один из восьми разломов барьера и нажми ПКМ."), true);',
    1)
manager = manager.replace(
    'owner.displayClientMessage(Component.literal("Вход выбран. Теперь наведи прицел на другой разлом и нажми клавишу выбора."), true);',
    'owner.displayClientMessage(Component.literal("Вход выбран. Теперь наведи прицел на другой разлом и нажми ПКМ."), true);',
    1)

start = manager.find("    private static void launchBlade(State state, int entry, int exit) {")
end = manager.find("    static void tick(Player player) {", start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate launchBlade() method boundaries")
new_launch = '''    private static void orientBlade(RiftWolfRift blade, Vec3 direction) {
        Vec3 dir = direction.normalize();
        float yaw = (float) Math.toDegrees(Math.atan2(-dir.x, dir.z));
        float pitch = (float) -Math.toDegrees(Math.atan2(dir.y,
                Math.sqrt(dir.x * dir.x + dir.z * dir.z)));
        blade.setYRot(yaw);
        blade.setXRot(pitch);
    }

    private static Vec3 portalCenter(RiftWolfRift portal) {
        // RiftWolfRiftRenderer draws the Abyssal portal quad at y + 1.62.
        return portal.position().add(0.0, 1.62, 0.0);
    }

    private static void launchBlade(State state, int entry, int exit) {
        RiftWolfRift a = state.portals[entry];
        RiftWolfRift b = state.portals[exit];
        if (a == null || b == null || !a.isAlive() || !b.isAlive()) return;

        Vec3 from = portalCenter(a);
        Vec3 visualExit = portalCenter(b);
        // All eight portals form one horizontal ring: keep the complete flight on one Y level.
        Vec3 to = new Vec3(visualExit.x, from.y, visualExit.z);
        Vec3 direction = to.subtract(from);
        if (direction.lengthSqr() < 1.0E-5) return;

        RiftWolfRift blade = RiftLord.RIFT_WOLF_RIFT.get().create(state.level);
        if (blade == null) return;
        blade.setVisualType(RiftWolfRift.TYPE_ABYSSAL_BLADE);
        blade.setLifetime(FLIGHT_TICKS + 4);
        blade.setNoGravity(true);
        blade.setInvulnerable(true);
        blade.moveTo(from.x, from.y, from.z, 0.0F, 0.0F);
        orientBlade(blade, direction);
        if (!state.level.addFreshEntity(blade)) return;

        state.flight = new Flight(blade, from, to);
        state.level.playSound(null, BlockPos.containing(from), SoundEvents.TRIDENT_THROW.value(),
                SoundSource.PLAYERS, 0.9F, 0.65F);
        state.level.sendParticles(ParticleTypes.REVERSE_PORTAL, from.x, from.y, from.z,
                28, 0.25, 0.30, 0.25, 0.06);
    }

'''
manager = manager[:start] + new_launch + manager[end:]

old_tick_pos = '''        f.blade.setPos(next.x, next.y, next.z);
        Vec3 dir = f.to.subtract(f.from).normalize();
        f.blade.setYRot((float)(Math.atan2(dir.z, dir.x) * (180.0 / Math.PI)) + 90.0F);
        f.blade.setXRot((float)(-Math.atan2(dir.y, Math.sqrt(dir.x*dir.x + dir.z*dir.z)) * (180.0 / Math.PI)));
        f.blade.setDeltaMovement(Vec3.ZERO);'''
new_tick_pos = '''        Vec3 dir = f.to.subtract(f.from).normalize();
        float yaw = (float) Math.toDegrees(Math.atan2(-dir.x, dir.z));
        float pitch = (float) -Math.toDegrees(Math.atan2(dir.y,
                Math.sqrt(dir.x * dir.x + dir.z * dir.z)));
        f.blade.moveTo(next.x, next.y, next.z, yaw, pitch);'''
if manager.count(old_tick_pos) != 1:
    raise SystemExit("Could not locate unique blade flight positioning block")
manager = manager.replace(old_tick_pos, new_tick_pos, 1)
manager_path.write_text(manager, encoding="utf-8")

# A little more escape room both horizontally and vertically.
manager = manager_path.read_text(encoding="utf-8")
old = "if (radial > BARRIER_RADIUS || dy > 4.5) {"
if manager.count(old) != 1:
    raise SystemExit("Could not locate unique barrier vertical escape limit")
manager_path.write_text(manager.replace(old, "if (radial > BARRIER_RADIUS || dy > 5.0) {", 1), encoding="utf-8")

# The visual blade uses an existing synced entity type; it does not spawn a
# pickup-capable ItemEntity.
rift = rift_path.read_text(encoding="utf-8")
old = "    static final int TYPE_ABYSSAL = 2;"
new = "    static final int TYPE_ABYSSAL = 2;\n    static final int TYPE_ABYSSAL_BLADE = 3;"
if rift.count(old) != 1:
    raise SystemExit("Could not add unique Abyssal blade visual type")
rift_path.write_text(rift.replace(old, new, 1), encoding="utf-8")

# Render the actual Wolf's Gravestone item model, aligned with the portal-to-portal vector.
renderer = renderer_path.read_text(encoding="utf-8")
imports = "import net.minecraft.client.renderer.entity.EntityRendererProvider;\n"
if imports not in renderer:
    raise SystemExit("RiftWolfRiftRenderer import anchor missing")
renderer = renderer.replace(imports, imports +
    "import net.minecraft.client.renderer.entity.ItemRenderer;\n"
    "import net.minecraft.world.item.ItemDisplayContext;\n"
    "import net.minecraft.world.item.ItemStack;\n"
    "import net.minecraft.world.phys.Vec3;\n"
    "import org.joml.Quaternionf;\n"
    "import org.joml.Vector3f;\n", 1)
old_ctor = '''    RiftWolfRiftRenderer(EntityRendererProvider.Context context) { super(context); }'''
new_ctor = '''    private final ItemRenderer itemRenderer;

    RiftWolfRiftRenderer(EntityRendererProvider.Context context) {
        super(context);
        this.itemRenderer = context.getItemRenderer();
    }'''
if renderer.count(old_ctor) != 1:
    raise SystemExit("Could not locate unique RiftWolfRiftRenderer constructor")
renderer = renderer.replace(old_ctor, new_ctor, 1)
old_render_start = '''        float age = entity.tickCount + partialTick;
        float life = Math.max(1.0F, entity.getLifetime());
        int type = entity.getVisualType();'''
new_render_start = '''        int type = entity.getVisualType();
        if (type == RiftWolfRift.TYPE_ABYSSAL_BLADE) {
            Vec3 direction = entity.getViewVector(partialTick);
            if (direction.lengthSqr() < 1.0E-6) direction = new Vec3(0.0, 0.0, 1.0);
            direction = direction.normalize();
            Vector3f forward = new Vector3f((float) direction.x, (float) direction.y, (float) direction.z);
            Quaternionf alignment = new Quaternionf().rotationTo(
                    0.0F, 1.0F, 0.0F, forward.x, forward.y, forward.z);
            poseStack.pushPose();
            poseStack.mulPose(alignment);
            poseStack.mulPose(new Quaternionf().rotationY((entity.tickCount + partialTick) * 0.075F));
            itemRenderer.renderStatic(new ItemStack(RiftLord.WOLF_GRAVESTONE.get()), ItemDisplayContext.GROUND,
                    packedLight, OverlayTexture.NO_OVERLAY, poseStack, buffer, entity.level(), entity.getId());
            poseStack.popPose();
            super.render(entity, entityYaw, partialTick, poseStack, buffer, packedLight);
            return;
        }
        float age = entity.tickCount + partialTick;
        float life = Math.max(1.0F, entity.getLifetime());'''
if renderer.count(old_render_start) != 1:
    raise SystemExit("Could not locate unique RiftWolfRiftRenderer render anchor")
renderer_path.write_text(renderer.replace(old_render_start, new_render_start, 1), encoding="utf-8")

# Remove the P-key action; right mouse button is the only selection input.
client = client_path.read_text(encoding="utf-8")
old = "    private static final KeyMapping ABYSSAL_PICK = key(\"abyssal_pick\", InputConstants.KEY_P);\n"
if client.count(old) != 1:
    raise SystemExit("Could not find Abyssal P key declaration")
client = client.replace(old, "", 1)
old_hud = '''            g.drawString(mc.font, ABYSSAL_PICK.getTranslatedKeyMessage().copy().append(" Выбрать разлом"),
                    2, baseY + row * lineHeight, 0xFFB88CFF, true);'''
new_hud = '''            g.drawString(mc.font, Component.literal("ПКМ Выбрать разлом (только в Изнанке)"),
                    2, baseY + row * lineHeight, 0xFFB88CFF, true);'''
if client.count(old_hud) != 1:
    raise SystemExit("Could not find unique Abyssal HUD pick line")
client = client.replace(old_hud, new_hud, 1)
for old, new in [
    ("Vec3 to = from.add(direction.scale(48.0));", "Vec3 to = from.add(direction.scale(96.0));"),
    ("expandTowards(direction.scale(48.0))", "expandTowards(direction.scale(96.0))"),
    ("getBoundingBox().inflate(0.55, 0.55, 0.55).clip(from, to)",
     "getBoundingBox().inflate(0.90, 0.90, 0.90).clip(from, to)"),
]:
    if client.count(old) != 1:
        raise SystemExit(f"Client ray selection anchor missing or ambiguous: {old!r}")
    client = client.replace(old, new, 1)
old_pick = '''            while (ABYSSAL_PICK.consumeClick()) {
                RiftWolfRift portal = getAimedAbyssalPortal(mc);
                PacketDistributor.sendToServer(new AbyssalAbilityPayload(1, portal == null ? -1 : portal.getId()));
            }
'''
if client.count(old_pick) != 1:
    raise SystemExit("Could not locate unique P-key polling block")
client = client.replace(old_pick, "", 1)
old_register = "            e.register(ABYSSAL_PICK);\n"
if client.count(old_register) != 1:
    raise SystemExit("Could not locate Abyssal P-key registration")
client = client.replace(old_register, "", 1)

old_listener = '''        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.client.event.InputEvent.InteractionKeyMappingTriggered e) -> {
            if (!e.isAttack() || e.getHand() != net.minecraft.world.InteractionHand.MAIN_HAND) return;'''
new_listener = '''        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.client.event.InputEvent.InteractionKeyMappingTriggered e) -> {
            net.minecraft.client.Minecraft minecraft = net.minecraft.client.Minecraft.getInstance();
            if (e.isUseItem() && minecraft.player != null && minecraft.level != null
                    && AbyssalAbilityManager.fullSet(minecraft.player) && minecraft.player.isInvisible()) {
                RiftWolfRift portal = getAimedAbyssalPortal(minecraft);
                if (portal != null) {
                    e.setCanceled(true);
                    e.setSwingHand(false);
                    PacketDistributor.sendToServer(new AbyssalAbilityPayload(1, portal.getId()));
                }
                return;
            }
            if (!e.isAttack() || e.getHand() != net.minecraft.world.InteractionHand.MAIN_HAND) return;'''
if client.count(old_listener) != 1:
    raise SystemExit("Could not locate unique InteractionKeyMappingTriggered listener")
client = client.replace(old_listener, new_listener, 1)
old_dup = '''            net.minecraft.client.Minecraft minecraft = net.minecraft.client.Minecraft.getInstance();
            if (minecraft.player == null || minecraft.hitResult == null) return;'''
new_dup = '''            if (minecraft.player == null || minecraft.hitResult == null) return;'''
if client.count(old_dup) != 1:
    raise SystemExit("Could not safely remove duplicate client variable declaration")
client_path.write_text(client.replace(old_dup, new_dup, 1), encoding="utf-8")

# Restore the scythe air slash's clean crimson arc instead of the jagged purple
# wandering effect. The 99 marker remains only for its custom travel speed.
abilities = abilities_path.read_text(encoding="utf-8")
old = "        slash.chaotic = true;"
if abilities.count(old) != 1:
    raise SystemExit("Could not locate unique chaotic scythe slash toggle")
abilities_path.write_text(abilities.replace(old, "        slash.chaotic = false;", 1), encoding="utf-8")

slash = slash_path.read_text(encoding="utf-8")
old_roll = "            double roll = fx.tilt() == 99 ? 0.0 : (fx.tilt() == 0 ? 0.25 : fx.tilt() * 0.32);"
new_roll = "            double roll = fx.tilt() == 0 || fx.tilt() == 99 ? 0.25 : fx.tilt() * 0.32;"
if slash.count(old_roll) != 1:
    raise SystemExit("Could not locate special slash roll expression")
slash = slash.replace(old_roll, new_roll, 1)
old_center = "            if (fx.tilt() == 99) center = center.add(side.scale(lateral)).add(slashUp.scale(vertical));"
if slash.count(old_center) != 1:
    raise SystemExit("Could not locate chaotic slash path expression")
slash = slash.replace(old_center, "", 1)
old_branch = '''            if (fx.tilt() == 99) {
                double width = (3.15 + 0.75 * Math.sin(age * 0.92)) * (0.90 + 0.10 * Math.sin(age * 0.37));
                chaoticArc(vc, m, center, across, f, width, age, chaosPhase, alpha);
            } else if (!fx.big()) {'''
new_branch = '''            if (fx.tilt() == 99) {
                // Restored classic crimson scythe slash: clean arc silhouette,
                // dark red depth, scarlet edge and a restrained hot inner line.
                double progress = Math.min(1.0, dist / 8.0);
                double ease = progress * progress * (3.0 - 2.0 * progress);
                double width = (3.0 + 1.8 * ease) * (0.96 + 0.04 * Math.sin(age * 1.1));
                arc(vc, m, center, across, f, width * 1.13, 1.25, 100, 4, 15, alpha / 3);
                arc(vc, m, center, across, f, width, 0.82, 205, 8, 28, alpha * 3 / 4);
                arc(vc, m, center, across, f, width * 0.91, 0.32, 255, 48, 34, alpha);
                arc(vc, m, center, across, f, width * 0.76, 0.12, 255, 210, 185, alpha * 4 / 5);
            } else if (!fx.big()) {'''
if slash.count(old_branch) != 1:
    raise SystemExit("Could not locate unique chaotic slash renderer branch")
slash = slash.replace(old_branch, new_branch, 1)
start = slash.find("    private static void chaoticArc(")
if start >= 0:
    end = slash.find("    private static void arc(", start)
    if end < 0:
        raise SystemExit("Could not locate end of chaoticArc method")
    slash = slash[:start] + slash[end:]
# Remove stale variables that existed exclusively for the removed wandering slash.
old_jitter = '''            double chaosPhase = (Math.sin(fx.start().x * 11.7 + fx.start().y * 7.9 + fx.start().z * 5.3)
                    * 0.5 + 0.5) * Math.PI * 2.0;
            Vec3 slashUp = f.cross(side).normalize();
            double lateral = Math.sin(dist * 0.58 + chaosPhase) * 0.78
                    + Math.sin(dist * 1.31 - chaosPhase * 1.7) * 0.24;
            double vertical = Math.sin(dist * 0.83 + chaosPhase * 0.63) * 0.36
                    + Math.cos(dist * 1.73 - chaosPhase) * 0.13;
            Vec3 center = fx.start().add(f.scale(dist));


'''
new_jitter = '''            Vec3 center = fx.start().add(f.scale(dist));

'''
if slash.count(old_jitter) != 1:
    raise SystemExit("Could not locate obsolete scythe slash jitter calculations")
slash_path.write_text(slash.replace(old_jitter, new_jitter, 1), encoding="utf-8")

print("Applied wider Abyssal barrier, long-range RMB portal selection while in the Reverse, aligned 3D blade flight, and restored crimson scythe slash.")
