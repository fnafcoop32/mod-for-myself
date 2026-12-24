from pathlib import Path

ROOT = Path("src/main/java/com/example/riftlord")
client_path = ROOT / "Client.java"
manager_path = ROOT / "AbyssalAbilityManager.java"
storm_path = ROOT / "StormClient.java"

# Pick portals with our own view ray instead of trusting Minecraft's global
# hitResult, which often selects the caged mob behind/inside the portal ring.
client = client_path.read_text(encoding="utf-8")
old_input = '''            while (ABYSSAL_PICK.consumeClick()) {
                if (mc.hitResult instanceof EntityHitResult hit && hit.getEntity() instanceof RiftWolfRift portal
                        && portal.getVisualType() == RiftWolfRift.TYPE_ABYSSAL)
                    PacketDistributor.sendToServer(new AbyssalAbilityPayload(1, portal.getId()));
            }'''
new_input = '''            while (ABYSSAL_PICK.consumeClick()) {
                RiftWolfRift portal = getAimedAbyssalPortal(mc);
                PacketDistributor.sendToServer(new AbyssalAbilityPayload(1, portal == null ? -1 : portal.getId()));
            }'''
if client.count(old_input) != 1:
    raise SystemExit(f"Expected exactly one Abyssal portal key handler; found {client.count(old_input)}")
client = client.replace(old_input, new_input, 1)
helper_anchor = "    private static final int CHARGE = 30; // 1,5 секунды"
helper = '''    /**
     * Picks the closest owned Abyssal rift along the player's view ray.
     * This deliberately ignores the global hitResult, which may point at the
     * trapped mob instead of one of the portals surrounding it.
     */
    private static RiftWolfRift getAimedAbyssalPortal(Minecraft mc) {
        if (mc.player == null || mc.level == null) return null;
        Vec3 from = mc.player.getEyePosition();
        Vec3 direction = mc.player.getLookAngle().normalize();
        Vec3 to = from.add(direction.scale(48.0));
        net.minecraft.world.phys.BlockHitResult blockHit = mc.level.clip(
                new net.minecraft.world.level.ClipContext(from, to,
                        net.minecraft.world.level.ClipContext.Block.COLLIDER,
                        net.minecraft.world.level.ClipContext.Fluid.NONE, mc.player));
        double maxDistance = blockHit.getType() == net.minecraft.world.phys.HitResult.Type.MISS
                ? from.distanceToSqr(to) : from.distanceToSqr(blockHit.getLocation()) + 0.04;
        net.minecraft.world.phys.AABB search = mc.player.getBoundingBox()
                .expandTowards(direction.scale(48.0)).inflate(3.0, 3.0, 3.0);
        RiftWolfRift best = null;
        double bestDistance = maxDistance;
        for (RiftWolfRift portal : mc.level.getEntitiesOfClass(RiftWolfRift.class, search,
                entity -> entity.isAlive()
                        && entity.getVisualType() == RiftWolfRift.TYPE_ABYSSAL
                        && entity.getAbyssalOwner() == mc.player.getId())) {
            var intersection = portal.getBoundingBox().inflate(0.55, 0.55, 0.55).clip(from, to);
            if (intersection.isEmpty()) continue;
            double distance = from.distanceToSqr(intersection.get());
            if (distance < bestDistance) {
                bestDistance = distance;
                best = portal;
            }
        }
        return best;
    }

'''
if client.count(helper_anchor) != 1:
    raise SystemExit("Could not find unique Client.java helper insertion point")
client = client.replace(helper_anchor, helper + helper_anchor, 1)
client_path.write_text(client, encoding="utf-8")

# Give server feedback for misses and invalid/stale portal IDs instead of
# silently doing nothing when a user tries to select a portal.
manager = manager_path.read_text(encoding="utf-8")
start = manager.find("    private static void choosePortal(ServerPlayer owner, State state, int entityId) {")
end = manager.find("    private static void launchBlade(State state, int entry, int exit) {", start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate choosePortal() method boundaries")
new_method = '''    private static void choosePortal(ServerPlayer owner, State state, int entityId) {
        if (state == null || state.owner != owner || state.level != owner.level()) {
            owner.displayClientMessage(Component.literal("Сначала активируй способность «Изнанка»."), true);
            return;
        }
        if (state.flight != null) {
            owner.displayClientMessage(Component.literal("Дождись, пока меч пройдёт сквозь выходной разлом."), true);
            return;
        }
        if (entityId < 0 || !(state.level.getEntity(entityId) instanceof RiftWolfRift portal)
                || portal.getVisualType() != RiftWolfRift.TYPE_ABYSSAL
                || portal.getAbyssalOwner() != owner.getId()) {
            owner.displayClientMessage(Component.literal("Наведи прицел на один из восьми разломов барьера и нажми клавишу выбора."), true);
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
        if (state.firstPortal < 0) {
            state.firstPortal = index;
            portal.setAbyssalState(false, true);
            owner.displayClientMessage(Component.literal("Вход выбран. Теперь наведи прицел на другой разлом и нажми клавишу выбора."), true);
            state.level.playSound(null, portal.blockPosition(), SoundEvents.AMETHYST_BLOCK_CHIME,
                    SoundSource.PLAYERS, 0.45F, 0.7F);
            return;
        }
        if (state.firstPortal == index) {
            owner.displayClientMessage(Component.literal("Выход должен быть другим разломом."), true);
            return;
        }
        int entry = state.firstPortal;
        int exit = index;
        state.firstPortal = -1;
        state.used[entry] = true;
        state.used[exit] = true;
        state.portals[entry].setAbyssalState(true, false);
        state.portals[exit].setAbyssalState(true, false);
        launchBlade(state, entry, exit);
        owner.displayClientMessage(Component.literal("Связь создана. Меч пронзает пространство!"), true);
    }

'''
manager = manager[:start] + new_method + manager[end:]
manager_path.write_text(manager, encoding="utf-8")

# Merge the uploaded source archive's visual queue and world lifecycle fixes,
# while preserving the newer X-shaped rift geometry already in this project.
storm = storm_path.read_text(encoding="utf-8")
if "net.minecraft.client.multiplayer.ClientLevel;" not in storm:
    storm = storm.replace(
        "import net.minecraft.client.Minecraft;\n",
        "import net.minecraft.client.Minecraft;\nimport net.minecraft.client.multiplayer.ClientLevel;\n",
        1,
    )
if "private static final int MAX_ACTIVE_FX = 128;" not in storm:
    field_anchor = "    private static final List<Active> ACTIVE = new ArrayList<>();"
    if storm.count(field_anchor) != 1:
        raise SystemExit("Could not locate unique StormClient active list")
    storm = storm.replace(
        field_anchor,
        field_anchor + "\n    private static final int MAX_ACTIVE_FX = 128;\n    private static ClientLevel activeLevel;",
        1,
    )
old_accept = '''        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || fx.life() <= 0) return;
        // Called from ctx.enqueueWork in RiftLord: all list access stays on the client thread.
        ACTIVE.add(new Active(fx, mc.level.getGameTime()));
        if (ACTIVE.size() > 96) ACTIVE.remove(0);'''
new_accept = '''        ClientLevel level = Minecraft.getInstance().level;
        if (level == null || fx.life() <= 0) return;
        // Do not leak visual events from a previous world or dimension.
        if (activeLevel != level) {
            ACTIVE.clear();
            activeLevel = level;
        }
        // Bound memory and render work during large effect bursts.
        if (ACTIVE.size() >= MAX_ACTIVE_FX) ACTIVE.remove(0);
        ACTIVE.add(new Active(fx, level.getGameTime()));'''
if old_accept in storm:
    storm = storm.replace(old_accept, new_accept, 1)
elif "activeLevel != level" not in storm:
    raise SystemExit("Could not safely patch StormClient.accept()")
old_render_null = '''        if (mc.level == null) { ACTIVE.clear(); return; }
        long now = mc.level.getGameTime();'''
new_render_null = '''        if (mc.level == null) { ACTIVE.clear(); activeLevel = null; return; }
        if (activeLevel != mc.level) {
            ACTIVE.clear();
            activeLevel = mc.level;
        }
        long now = mc.level.getGameTime();'''
if old_render_null in storm:
    storm = storm.replace(old_render_null, new_render_null, 1)
elif "activeLevel != mc.level" not in storm:
    raise SystemExit("Could not safely patch StormClient.render() world lifecycle")
storm_path.write_text(storm, encoding="utf-8")

print("Applied robust Abyssal portal ray selection, server feedback, and bounded StormClient effects.")
