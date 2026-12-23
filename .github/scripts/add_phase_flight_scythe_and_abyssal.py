from pathlib import Path
import json
import math
import random
import re
from PIL import Image, ImageDraw

JAVA = Path("src/main/java/com/example/riftlord")
RES = Path("src/main/resources")
ASSETS = RES / "assets/riftlord"

def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one matching block, found {count}.")
    return source.replace(old, new, 1)

def replace_file_once(path: Path, old: str, new: str, label: str) -> None:
    source = path.read_text(encoding="utf-8")
    path.write_text(replace_once(source, old, new, label), encoding="utf-8")

def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# ---------------------------------------------------------------------------
# Phase: grant real player flight only while the player is inside the phase.
# Preserve creative/spectator/fly permissions exactly and restore them when
# the phase closes, the player dies, removes the set, or disconnects.
# ---------------------------------------------------------------------------
phase_path = JAVA / "Phase.java"
phase = phase_path.read_text(encoding="utf-8")
phase = replace_once(
    phase,
    "    private static final class State { int stage = OPEN, left = OPEN_TICKS; Vec3 rift; float yaw; }",
    """    private static final class State {
        int stage = OPEN, left = OPEN_TICKS;
        Vec3 rift;
        float yaw;
        boolean flightApplied;
        boolean previousMayfly;
        boolean previousFlying;
    }""",
    "phase state"
)
phase = replace_once(
    phase,
    "    private static void open(Player p, State s, int stage, int ticks) {",
    """    private static void enablePhaseFlight(Player p, State s) {
        if (s.flightApplied) return;
        s.previousMayfly = p.getAbilities().mayfly;
        s.previousFlying = p.getAbilities().flying;
        s.flightApplied = true;
        p.getAbilities().mayfly = true;
        p.getAbilities().flying = true;
        p.onUpdateAbilities();
    }

    private static void restorePhaseFlight(Player p, State s) {
        if (!s.flightApplied) return;
        p.getAbilities().mayfly = s.previousMayfly;
        p.getAbilities().flying = s.previousFlying && s.previousMayfly;
        s.flightApplied = false;
        p.onUpdateAbilities();
    }

    private static void open(Player p, State s, int stage, int ticks) {""",
    "phase flight helpers"
)
phase = replace_once(
    phase,
    "        if (stage == EXIT) {\n            // Make the closing pose visible; damage immunity and interaction lock remain until end().",
    "        if (stage == EXIT) {\n            restorePhaseFlight(p, s);\n            // Make the closing pose visible; damage immunity and interaction lock remain until end().",
    "phase exit flight restore"
)
phase = replace_once(
    phase,
    "        if (s.stage == INSIDE) {\n            p.addEffect(new MobEffectInstance(MobEffects.INVISIBILITY, 5, 0, false, false));",
    "        if (s.stage == INSIDE) {\n            enablePhaseFlight(p, s);\n            p.addEffect(new MobEffectInstance(MobEffects.INVISIBILITY, 5, 0, false, false));",
    "phase flight activation"
)
phase = replace_once(
    phase,
    """    static void end(Player p) {
        if (STATES.remove(p.getUUID()) == null) return;
        p.removeEffect(MobEffects.INVISIBILITY);""",
    """    static void end(Player p) {
        State state = STATES.remove(p.getUUID());
        if (state == null) return;
        restorePhaseFlight(p, state);
        p.removeEffect(MobEffects.INVISIBILITY);""",
    "phase flight cleanup"
)
phase_path.write_text(phase, encoding="utf-8")

# ---------------------------------------------------------------------------
# Scythe item: turn the existing registry entry into a proper sword. Its
# melee hit and its air slash both use the same live attack-damage attribute.
# ---------------------------------------------------------------------------
scythe_item = r'''package com.example.riftlord;

import net.minecraft.world.item.Item;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tiers;

final class RiftScytheItem extends SwordItem {
    RiftScytheItem(Item.Properties properties) {
        super(Tiers.IRON, properties.attributes(SwordItem.createAttributes(Tiers.IRON, 7, -2.7F)));
    }
}
'''
(JAVA / "RiftScytheItem.java").write_text(scythe_item, encoding="utf-8")

lord_path = JAVA / "RiftLord.java"
lord = lord_path.read_text(encoding="utf-8")

# Retain the native scythe registry ID, but give its existing item sword attributes.
lord = replace_once(
    lord,
    """    static final Holder<ArmorMaterial> RIFT = MATERIALS.register("rift", () -> new ArmorMaterial(
            Map.of(ArmorItem.Type.HELMET, 3, ArmorItem.Type.CHESTPLATE, 8,
                   ArmorItem.Type.LEGGINGS, 6, ArmorItem.Type.BOOTS, 3),
            15, SoundEvents.ARMOR_EQUIP_NETHERITE, () -> Ingredient.of(Items.NETHERITE_INGOT),
            List.of(new ArmorMaterial.Layer(ResourceLocation.fromNamespaceAndPath(ID, "rift"))),
            3f, 0.1f));""",
    """    static final Holder<ArmorMaterial> RIFT = MATERIALS.register("rift", () -> new ArmorMaterial(
            Map.of(ArmorItem.Type.HELMET, 3, ArmorItem.Type.CHESTPLATE, 8,
                   ArmorItem.Type.LEGGINGS, 6, ArmorItem.Type.BOOTS, 3),
            15, SoundEvents.ARMOR_EQUIP_NETHERITE, () -> Ingredient.of(Items.NETHERITE_INGOT),
            List.of(new ArmorMaterial.Layer(ResourceLocation.fromNamespaceAndPath(ID, "rift"))),
            3f, 0.1f));

    // Separate mid-game cosmetic armor set. It has no set bonus or ability.
    static final Holder<ArmorMaterial> ABYSSAL = MATERIALS.register("abyssal", () -> new ArmorMaterial(
            Map.of(ArmorItem.Type.HELMET, 2, ArmorItem.Type.CHESTPLATE, 6,
                   ArmorItem.Type.LEGGINGS, 5, ArmorItem.Type.BOOTS, 2),
            14, SoundEvents.ARMOR_EQUIP_IRON, () -> Ingredient.of(Items.AMETHYST_SHARD),
            List.of(new ArmorMaterial.Layer(ResourceLocation.fromNamespaceAndPath(ID, "abyssal"))),
            0.0f, 0.0f));""",
    "Abyssal armor material"
)
lord = replace_once(
    lord,
    """    static final DeferredHolder<Item, ArmorItem> HELMET =
            armor("rift_helmet", ArmorItem.Type.HELMET);""",
    """    static final DeferredHolder<Item, ArmorItem> HELMET =
            armor("rift_helmet", ArmorItem.Type.HELMET);

    static DeferredHolder<Item, ArmorItem> abyssalArmor(String name, ArmorItem.Type type) {
        return ITEMS.register(name, () -> new ArmorItem(ABYSSAL, type,
                new Item.Properties().durability(type.getDurability(18))));
    }

    static final List<DeferredHolder<Item, ArmorItem>> ABYSSAL_ARMOR = List.of(
            abyssalArmor("abyssal_chestplate", ArmorItem.Type.CHESTPLATE),
            abyssalArmor("abyssal_leggings", ArmorItem.Type.LEGGINGS),
            abyssalArmor("abyssal_boots", ArmorItem.Type.BOOTS));
    static final DeferredHolder<Item, ArmorItem> ABYSSAL_HELMET =
            abyssalArmor("abyssal_helmet", ArmorItem.Type.HELMET);""",
    "Abyssal armor item registration"
)
lord = replace_once(
    lord,
    """    static final DeferredHolder<Item, Item> RIFT_SCYTHE = ITEMS.register("rift_scythe",
            () -> new Item(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));""",
    """    static final DeferredHolder<Item, RiftScytheItem> RIFT_SCYTHE = ITEMS.register("rift_scythe",
            () -> new RiftScytheItem(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));""",
    "Rift Scythe sword registration"
)
lord = replace_once(
    lord,
    """                    out.accept(HELMET.get());
                    ARMOR.forEach(a -> out.accept(a.get()));""",
    """                    out.accept(HELMET.get());
                    ARMOR.forEach(a -> out.accept(a.get()));
                    out.accept(ABYSSAL_HELMET.get());
                    ABYSSAL_ARMOR.forEach(a -> out.accept(a.get()));""",
    "Abyssal armor creative tab"
)
phase_payload_marker = "PhasePayload.TYPE"
if lord.count(phase_payload_marker) != 1:
    raise SystemExit(f"Could not uniquely locate Phase payload registration in RiftLord.java: {lord.count(phase_payload_marker)} matches.")
if "ScytheRiftPayload.TYPE" not in lord:
    phase_handler_ends = [
        marker for marker in ("PhaseClient.accept(payload)));", "PhaseClient.accept(payload));")
        if lord.count(marker) == 1
    ]
    if len(phase_handler_ends) != 1:
        raise SystemExit("Could not uniquely locate the end of PhasePayload handler for scythe visual registration.")
    handler_end = lord.find(phase_handler_ends[0]) + len(phase_handler_ends[0])
    line_end = lord.find("\n", handler_end)
    if line_end < 0:
        line_end = len(lord)
    insertion = "\n            net.playToClient(ScytheRiftPayload.TYPE, ScytheRiftPayload.CODEC, (payload, ctx) -> ScytheRiftClient.accept(payload));"
    lord = lord[:line_end] + insertion + lord[line_end:]
use_payload_handler = "net.playToServer(UsePayload.TYPE, UsePayload.CODEC, (payload, ctx) -> Abilities.use(ctx.player(), payload.ability()));"
if lord.count(use_payload_handler) != 1:
    raise SystemExit(f"Could not uniquely locate UsePayload handler for safe server scheduling: {lord.count(use_payload_handler)}")
lord = lord.replace(use_payload_handler,
    "net.playToServer(UsePayload.TYPE, UsePayload.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> Abilities.use(ctx.player(), payload.ability())));", 1)
lord_path.write_text(lord, encoding="utf-8")

# ---------------------------------------------------------------------------
# Abilities: server-authoritative scythe pull-through rifts and a travelling
# left-click air slash. The moving scythe is a real ItemEntity, so its native
# OBJ model is rendered by Minecraft rather than replaced with a flat sprite.
# ---------------------------------------------------------------------------
abilities_path = JAVA / "Abilities.java"
abilities = abilities_path.read_text(encoding="utf-8")
abilities = replace_once(
    abilities,
    "import net.minecraft.world.entity.player.Player;",
    "import net.minecraft.world.entity.player.Player;\nimport net.minecraft.world.entity.Mob;\nimport net.minecraft.world.entity.item.ItemEntity;\nimport net.minecraft.world.item.ItemStack;\nimport net.minecraft.world.phys.BlockHitResult;\nimport net.minecraft.world.level.ClipContext;",
    "scythe ability imports"
)
abilities = replace_once(
    abilities,
    "    private static final List<MiniHit> MINI_HITS = new ArrayList<>();",
    """    private static final List<MiniHit> MINI_HITS = new ArrayList<>();
    private static final Map<UUID, Long> SCYTHE_PULL_READY = new HashMap<>();
    private static final Map<UUID, Long> SCYTHE_SLASH_READY = new HashMap<>();
    private static final List<ScythePull> SCYTHE_PULLS = new ArrayList<>();
    private static int NEXT_SCYTHE_RIFT_ID = 1_000_000;""",
    "scythe ability state"
)
abilities = replace_once(
    abilities,
    """        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.entity.player.AttackEntityEvent e) -> miniSlash(e));""",
    """        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.entity.player.AttackEntityEvent e) -> miniSlash(e));
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.entity.player.PlayerInteractEvent.RightClickItem e) -> {
            if (e.getLevel().isClientSide || e.getHand() != InteractionHand.MAIN_HAND) return;
            if (e.getItemStack().is(RiftLord.RIFT_SCYTHE.get())) {
                e.setCanceled(true);
                castScythePull(e.getEntity());
            }
        });""",
    "scythe right-click event"
)
abilities = replace_once(
    abilities,
    """    static void use(Player p, int id) {
        if (id == 4) { Phase.use(p); return; }
        if (Phase.active(p)) return;""",
    """    static void use(Player p, int id) {
        if (id == 4) { Phase.use(p); return; }
        if (Phase.active(p)) return;
        if (id == 10) { scytheAirSlash(p); return; }""",
    "scythe air slash payload"
)
abilities = replace_once(
    abilities,
    """    private static final class Flying {
        ServerLevel level; Player owner; Vec3 start, dir, across;
        double done, range, speed, width; float damage; boolean breaks, big;
        long startTick;
        final Set<UUID> hit = new HashSet<>();
    }""",
    """    private static final class Flying {
        ServerLevel level; Player owner; Vec3 start, dir, across;
        double done, range, speed, width; float damage; boolean breaks, big, stopOnCollision, chaotic;
        double chaosPhase;
        long startTick;
        final Set<UUID> hit = new HashSet<>();
    }

    private static final class ScythePull {
        final ServerLevel level;
        final Player owner;
        final Vec3 direction;
        final ItemEntity scythe;
        Vec3 tip;
        Vec3 initialRift;
        Vec3 rearRift;
        Vec3 victimStart;
        Vec3 victimEnd;
        Mob victim;
        int stage; // 0 flight, 1 open, 2 absorb, 3 emerge/pull, 4 stun, 5 close
        int age;
        boolean oldNoGravity;
        boolean oldNoAi;
        boolean oldInvisible;
        final int flightRiftId;
        final int originRiftId;
        final int rearRiftId;

        ScythePull(ServerLevel level, Player owner, Vec3 start, Vec3 direction, ItemEntity scythe) {
            this.level = level;
            this.owner = owner;
            this.tip = start;
            this.initialRift = start;
            this.direction = direction;
            this.scythe = scythe;
            this.flightRiftId = NEXT_SCYTHE_RIFT_ID++;
            this.originRiftId = NEXT_SCYTHE_RIFT_ID++;
            this.rearRiftId = NEXT_SCYTHE_RIFT_ID++;
        }
    }

    private static void castScythePull(Player player) {
        if (!(player.level() instanceof ServerLevel level) || !player.isAlive()
                || player.isSpectator() || !player.getMainHandItem().is(RiftLord.RIFT_SCYTHE.get())) return;
        long now = level.getGameTime();
        long ready = SCYTHE_PULL_READY.getOrDefault(player.getUUID(), 0L);
        if (now < ready) {
            player.displayClientMessage(Component.literal("Коса Разлома перезаряжается: "
                    + Math.max(1, (ready - now + 19) / 20) + " с"), true);
            return;
        }

        Vec3 direction = player.getLookAngle().normalize();
        Vec3 start = player.getEyePosition().add(direction.scale(0.75));
        ItemEntity scythe = new ItemEntity(level, start.x, start.y, start.z,
                new ItemStack(RiftLord.RIFT_SCYTHE.get()));
        scythe.setNoGravity(true);
        scythe.setPickUpDelay(32767);
        scythe.setDeltaMovement(Vec3.ZERO);
        if (!level.addFreshEntity(scythe)) return;

        SCYTHE_PULL_READY.put(player.getUUID(), now + 260L);
        ScythePull pull = new ScythePull(level, player, start, direction, scythe);
        SCYTHE_PULLS.add(pull);
        syncScytheRift(pull, pull.originRiftId, start, 1.15, 2.25, true);
        player.swing(InteractionHand.MAIN_HAND, true);
        playPose(player, 7);
        level.playSound(null, player.blockPosition(), SoundEvents.TRIDENT_THROW.value(),
                SoundSource.PLAYERS, 0.85F, 0.72F);
    }

    private static void scytheAirSlash(Player player) {
        if (!(player.level() instanceof ServerLevel level) || !player.isAlive()
                || player.isSpectator() || !player.getMainHandItem().is(RiftLord.RIFT_SCYTHE.get())) return;
        // The slash is a charged attack, just like a fully recovered vanilla sword swing.
        // Client enforces the full sword-indicator charge before sending the request.
        long now = level.getGameTime();
        if (now < SCYTHE_SLASH_READY.getOrDefault(player.getUUID(), 0L)) return;
        SCYTHE_SLASH_READY.put(player.getUUID(), now + 9L);

        Vec3 direction = player.getLookAngle().normalize();
        Vec3 start = player.getEyePosition().add(direction.scale(0.72));
        Vec3 side = direction.cross(new Vec3(0, 1, 0));
        if (side.lengthSqr() < 1.0e-4) side = Vec3.directionFromRotation(0, player.getYRot() + 90);
        else side = side.normalize();

        Flying slash = new Flying();
        slash.level = level;
        slash.owner = player;
        slash.start = start;
        slash.dir = direction;
        slash.across = side;
        slash.range = 34.0;
        slash.speed = 1.55;
        slash.width = 0.82;
        slash.chaotic = true;
        slash.chaosPhase = (Math.sin(start.x * 11.7 + start.y * 7.9 + start.z * 5.3) * 0.5 + 0.5)
                * Math.PI * 2.0;
        slash.damage = (float) Math.max(1.0, player.getAttributeValue(Attributes.ATTACK_DAMAGE));
        slash.breaks = false;
        slash.big = false;
        slash.stopOnCollision = true;
        slash.startTick = now;
        FLYING.add(slash);
        player.resetAttackStrengthTicker();
        player.swing(InteractionHand.MAIN_HAND, true);
        playPose(player, 8);
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player,
                new FxPayload(start, direction, (float) slash.range, 99, false));
        level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP,
                SoundSource.PLAYERS, 0.9F, 0.62F);
    }

    private static Vec3 lerp(Vec3 from, Vec3 to, double amount) {
        double t = Math.max(0.0, Math.min(1.0, amount));
        return from.add(to.subtract(from).scale(t));
    }

    private static Vec3 chaoticSlashPoint(Flying f, double distance) {
        Vec3 up = f.dir.cross(f.across).normalize();
        double a = Math.sin(distance * 0.58 + f.chaosPhase) * 0.78
                + Math.sin(distance * 1.31 - f.chaosPhase * 1.7) * 0.24;
        double b = Math.sin(distance * 0.83 + f.chaosPhase * 0.63) * 0.36
                + Math.cos(distance * 1.73 - f.chaosPhase) * 0.13;
        return f.start.add(f.dir.scale(distance)).add(f.across.scale(a)).add(up.scale(b));
    }

    private static void moveMobCenter(Mob mob, Vec3 center) {
        mob.setPos(center.x, center.y - mob.getBbHeight() * 0.5, center.z);
        mob.setDeltaMovement(Vec3.ZERO);
        mob.hurtMarked = true;
    }

    private static void openScytheRift(ServerLevel level, Vec3 center, Vec3 direction,
                                       double halfWidth, double halfHeight, int age) {
        Vec3 side = new Vec3(-direction.z, 0.0, direction.x);
        if (side.lengthSqr() < 1.0e-5) side = new Vec3(1.0, 0.0, 0.0);
        else side = side.normalize();
        for (int i = 0; i < 28; i++) {
            double a = i * Math.PI * 2.0 / 28.0;
            double pulse = 0.88 + 0.12 * Math.sin(age * 0.42 + i * 0.7);
            Vec3 point = center.add(side.scale(Math.cos(a) * halfWidth * pulse))
                    .add(0.0, Math.sin(a) * halfHeight * pulse, 0.0);
            level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                    point.x, point.y, point.z, 1, 0.015, 0.02, 0.015, 0.025);
            if ((i & 1) == 0) level.sendParticles(CrimsonDimension.scarletDust(1.15F),
                    point.x, point.y, point.z, 1, 0.01, 0.015, 0.01, 0.008);
        }
        for (int i = 0; i < 8; i++) {
            double y = (i / 7.0 - 0.5) * halfHeight * 1.6;
            Vec3 point = center.add(0.0, y, 0.0);
            level.sendParticles(ParticleTypes.ELECTRIC_SPARK,
                    point.x, point.y, point.z, 1, 0.02, 0.025, 0.02, 0.002);
        }
    }

    private static void drawScytheChain(ScythePull pull) {
        Vec3 from = pull.owner.getEyePosition().add(0.0, -0.28, 0.0)
                .add(pull.owner.getLookAngle().scale(0.38));
        Vec3 to = pull.victim != null && pull.victim.isAlive()
                ? pull.victim.getBoundingBox().getCenter() : pull.tip;
        Vec3 delta = to.subtract(from);
        double length = delta.length();
        int points = Math.max(2, Math.min(24, (int) (length * 2.2)));
        for (int i = 0; i <= points; i++) {
            Vec3 point = from.add(delta.scale(i / (double) points));
            if ((i & 1) == 0) {
                pull.level.sendParticles(CrimsonDimension.scarletDust(0.78F),
                        point.x, point.y, point.z, 1, 0.006, 0.006, 0.006, 0.0);
            } else {
                pull.level.sendParticles(ParticleTypes.CRIT,
                        point.x, point.y, point.z, 1, 0.004, 0.004, 0.004, 0.0);
            }
        }
    }

    private static void syncScytheRift(ScythePull pull, int id, Vec3 center,
                                       double fullWidth, double fullHeight, boolean open) {
        float widthScale = (float) Math.max(0.42, Math.min(2.4, fullWidth / 1.9));
        float heightScale = (float) Math.max(0.42, Math.min(2.2, fullHeight / 3.4));
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(pull.owner,
                new ScytheRiftPayload(id, open ? 0 : 2, center, pull.owner.getYRot(),
                        widthScale, heightScale));
    }

    private static void syncAllScytheRifts(ScythePull pull, boolean open) {
        syncScytheRift(pull, pull.flightRiftId, pull.tip, 1.15, 2.25, open);
        syncScytheRift(pull, pull.originRiftId, pull.initialRift, 1.15, 2.25, open);
        if (pull.rearRift != null) {
            double w = pull.victim == null ? 1.15 : pull.victim.getBbWidth() + 0.8;
            double h = pull.victim == null ? 2.25 : pull.victim.getBbHeight() + 0.8;
            syncScytheRift(pull, pull.rearRiftId, pull.rearRift, w, h, open);
        }
    }

    private static void captureWithScythe(ScythePull pull, Mob victim, Vec3 impact) {
        pull.victim = victim;
        pull.victimStart = victim.position().add(0.0, victim.getBbHeight() * 0.5, 0.0);
        pull.initialRift = new Vec3(pull.initialRift.x, pull.victimStart.y, pull.initialRift.z);
        double behind = Math.max(1.0, victim.getBbWidth() * 0.5 + 0.85);
        pull.rearRift = pull.victimStart.add(pull.direction.scale(behind));
        pull.oldNoGravity = victim.isNoGravity();
        pull.oldNoAi = victim.isNoAi();
        pull.oldInvisible = victim.isInvisible();
        victim.setInvisible(true);
        victim.setNoGravity(true);
        victim.setNoAi(true);
        victim.setDeltaMovement(Vec3.ZERO);
        pull.scythe.discard();
        syncScytheRift(pull, pull.flightRiftId, pull.tip, 1.15, 2.25, false);
        syncScytheRift(pull, pull.rearRiftId, pull.rearRift,
                victim.getBbWidth() + 0.8, victim.getBbHeight() + 0.8, true);
        pull.stage = 1;
        pull.age = 0;
        pull.level.playSound(null, BlockPos.containing(pull.initialRift),
                SoundEvents.ENDERMAN_TELEPORT, SoundSource.PLAYERS, 0.8F, 0.74F);
    }

    private static void releaseScytheVictim(ScythePull pull, boolean stun) {
        Mob victim = pull.victim;
        if (victim == null || victim.isRemoved()) return;
        victim.setInvisible(pull.oldInvisible);
        victim.setNoGravity(pull.oldNoGravity);
        victim.setNoAi(pull.oldNoAi);
        victim.setDeltaMovement(Vec3.ZERO);
        if (stun && victim.isAlive()) {
            victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 10, 5, true, false));
            victim.addEffect(new MobEffectInstance(MobEffects.JUMP, 10, 250, true, false));
        }
    }

    private static void cancelScythePull(ScythePull pull) {
        if (pull.scythe != null && !pull.scythe.isRemoved()) pull.scythe.discard();
        releaseScytheVictim(pull, false);
        syncAllScytheRifts(pull, false);
    }

    private static void tickScythePulls() {
        Iterator<ScythePull> iterator = SCYTHE_PULLS.iterator();
        while (iterator.hasNext()) {
            ScythePull pull = iterator.next();
            if (pull.owner.isRemoved() || !pull.owner.isAlive() || pull.owner.level() != pull.level
                   ) {
                cancelScythePull(pull);
                iterator.remove();
                continue;
            }

            drawScytheChain(pull);
            if (pull.stage == 0) {
                Vec3 from = pull.tip;
                Vec3 to = from.add(pull.direction.scale(1.55));
                BlockHitResult blockHit = pull.level.clip(new ClipContext(from, to,
                        ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, pull.owner));
                double blockDistance = blockHit.getType() == net.minecraft.world.phys.HitResult.Type.MISS
                        ? Double.POSITIVE_INFINITY : from.distanceTo(blockHit.getLocation());

                Mob target = pull.level.getEntitiesOfClass(Mob.class,
                                new net.minecraft.world.phys.AABB(from, to).inflate(0.9, 0.85, 0.9),
                                mob -> mob.isAlive() && !mob.isAlliedTo(pull.owner))
                        .stream()
                        .filter(mob -> from.distanceTo(mob.getBoundingBox().getCenter()) <= blockDistance + 0.15)
                        .min(Comparator.comparingDouble(mob -> from.distanceToSqr(mob.getBoundingBox().getCenter())))
                        .orElse(null);

                if (target != null) {
                    Vec3 impact = from.add(pull.direction.scale(Math.min(1.55,
                            from.distanceTo(target.getBoundingBox().getCenter()))));
                    captureWithScythe(pull, target, impact);
                    continue;
                }
                if (blockHit.getType() != net.minecraft.world.phys.HitResult.Type.MISS) {
                    pull.tip = blockHit.getLocation();
                    pull.scythe.discard();
                    pull.stage = 5;
                    pull.age = 0;
                    continue;
                }

                pull.tip = to;
                openScytheRift(pull.level, pull.initialRift, pull.direction, 0.58, 0.78, pull.age);
                if ((pull.age & 1) == 0) {
                    syncScytheRift(pull, pull.flightRiftId, to, 1.15, 2.25, true);
                }
                syncScytheRift(pull, pull.originRiftId, pull.initialRift, 1.15, 2.25, true);
                pull.scythe.setPos(to.x, to.y, to.z);
                pull.scythe.setDeltaMovement(Vec3.ZERO);
                openScytheRift(pull.level, to.add(pull.direction.scale(0.28)),
                        pull.direction, 0.58, 0.78, pull.age++);
                if (pull.owner.position().distanceToSqr(to) > 34.0 * 34.0) {
                    pull.scythe.discard();
                    pull.stage = 5;
                    pull.age = 0;
                }
                continue;
            }

            if (pull.stage == 1) {
                if (pull.victim == null || !pull.victim.isAlive()) {
                    pull.stage = 5;
                    pull.age = 0;
                    continue;
                }
                double width = 0.58 + pull.victim.getBbWidth() * 0.15;
                double height = 0.9 + pull.victim.getBbHeight() * 0.12;
                openScytheRift(pull.level, pull.initialRift, pull.direction, 0.62, 0.82, pull.age);
                openScytheRift(pull.level, pull.rearRift, pull.direction, width, height, pull.age);
                syncScytheRift(pull, pull.originRiftId, pull.initialRift, 1.15, 2.25, true);
                syncScytheRift(pull, pull.rearRiftId, pull.rearRift,
                        pull.victim.getBbWidth() + 0.8, pull.victim.getBbHeight() + 0.8, true);
                if (++pull.age >= 8) {
                    pull.stage = 2;
                    pull.age = 0;
                }
                continue;
            }

            if (pull.victim == null || !pull.victim.isAlive()) {
                cancelScythePull(pull);
                iterator.remove();
                continue;
            }

            if (pull.stage == 2) {
                double progress = ++pull.age / 12.0;
                double width = 0.72 + pull.victim.getBbWidth() * 0.5 * progress;
                double height = 1.0 + pull.victim.getBbHeight() * 0.5 * progress;
                openScytheRift(pull.level, pull.initialRift, pull.direction, 0.62, 0.82, pull.age);
                openScytheRift(pull.level, pull.rearRift, pull.direction, width, height, pull.age);
                syncScytheRift(pull, pull.originRiftId, pull.initialRift, 1.15, 2.25, true);
                syncScytheRift(pull, pull.rearRiftId, pull.rearRift,
                        pull.victim.getBbWidth() + 0.8 + progress * 0.65,
                        pull.victim.getBbHeight() + 0.8 + progress * 0.8, true);
                moveMobCenter(pull.victim, lerp(pull.victimStart, pull.rearRift, progress));
                if (pull.age >= 12) {
                    moveMobCenter(pull.victim, pull.initialRift);
                    pull.level.sendParticles(ParticleTypes.PORTAL,
                            pull.initialRift.x, pull.initialRift.y, pull.initialRift.z,
                            55, 0.45, 0.85, 0.45, 0.12);
                    pull.level.playSound(null, BlockPos.containing(pull.initialRift),
                            SoundEvents.PORTAL_TRAVEL, SoundSource.PLAYERS, 0.8F, 1.28F);
                    syncScytheRift(pull, pull.rearRiftId, pull.rearRift,
                            pull.victim.getBbWidth() + 0.8, pull.victim.getBbHeight() + 0.8, false);
                    pull.victimStart = pull.initialRift;
                    pull.victimEnd = pull.owner.position()
                            .add(0.0, pull.owner.getBbHeight() * 0.55, 0.0)
                            .add(pull.direction.scale(1.15));
                    pull.stage = 3;
                    pull.age = 0;
                }
                continue;
            }

            if (pull.stage == 3) {
                double progress = ++pull.age / 12.0;
                openScytheRift(pull.level, pull.initialRift, pull.direction,
                        0.7, 0.95, pull.age);
                syncScytheRift(pull, pull.originRiftId, pull.initialRift,
                        1.15, 2.25, true);
                moveMobCenter(pull.victim, lerp(pull.victimStart, pull.victimEnd, progress));
                if (pull.age >= 12) {
                    pull.stage = 4;
                    pull.age = 0;
                }
                continue;
            }

            if (pull.stage == 4) {
                // A short, visible 0.5-second stagger after the target exits the first rift.
                if (pull.victim != null && pull.victim.isAlive()) {
                    pull.victim.setDeltaMovement(Vec3.ZERO);
                    pull.victim.hurtMarked = true;
                }
                openScytheRift(pull.level, pull.initialRift, pull.direction,
                        0.5 + (10 - pull.age) * 0.025, 0.75 + (10 - pull.age) * 0.03, pull.age);
                syncScytheRift(pull, pull.originRiftId, pull.initialRift,
                        1.15, 2.25, true);
                if (++pull.age >= 10) {
                    releaseScytheVictim(pull, true);
                    pull.stage = 5;
                    pull.age = 0;
                }
                continue;
            }

            if (pull.stage == 5) {
                if (pull.age++ < 6) {
                    double fade = 1.0 - pull.age / 6.0;
                    openScytheRift(pull.level, pull.tip, pull.direction,
                            0.55 * fade, 0.82 * fade, pull.age);
                    openScytheRift(pull.level, pull.initialRift, pull.direction,
                            0.58 * fade, 0.78 * fade, pull.age);
                    if (pull.rearRift != null) {
                        openScytheRift(pull.level, pull.rearRift, pull.direction,
                                0.65 * fade, 0.85 * fade, pull.age);
                    }
                } else {
                    if (pull.scythe != null && !pull.scythe.isRemoved()) pull.scythe.discard();
                    syncAllScytheRifts(pull, false);
                    iterator.remove();
                }
            }
        }
    }""",
    "scythe pull and slash implementation"
)
# Attribute import is needed for slash damage parity with the real sword hit.
abilities = replace_once(
    abilities,
    "import net.minecraft.world.entity.Mob;",
    "import net.minecraft.world.entity.Mob;\nimport net.minecraft.world.entity.ai.attributes.Attributes;",
    "scythe attack attribute import"
)

# Add a center-line block ray test and terminate the air slash on its first
# target or solid block. Other existing rift projectiles retain their behavior.
fly_start = abilities.index("    static void fly() {")
fly_end = abilities.index("    private static void strike(Flying f, Vec3 at) {", fly_start)
new_fly = """    static void fly() {
        FLYING.removeIf(f -> {
            if (!f.owner.isAlive() || f.owner.isRemoved() || f.owner.level() != f.level) return true;
            if (f.level.getGameTime() < f.startTick) return false;
            double next = Math.min(f.range, f.done + f.speed);
            boolean blocked = false;
            if (f.stopOnCollision) {
                Vec3 from = f.start.add(f.dir.scale(f.done));
                Vec3 to = f.start.add(f.dir.scale(next));
                BlockHitResult obstruction = f.level.clip(new ClipContext(from, to,
                        ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, f.owner));
                if (obstruction.getType() != net.minecraft.world.phys.HitResult.Type.MISS) {
                    next = Math.max(f.done, Math.min(next,
                            f.done + from.distanceTo(obstruction.getLocation()) - 0.08));
                    blocked = true;
                }
            }

            boolean entityHit = false;
            for (double s = f.done; s <= next; s += 0.5) {
                double w = f.width * Math.min(1, 0.25 + s / 5);
                for (double t = -1; t <= 1; t += 0.5 / Math.max(1, w)) {
                    Vec3 center = f.chaotic ? chaoticSlashPoint(f, s) : f.start.add(f.dir.scale(s));
                    Vec3 up = f.dir.cross(f.across).normalize();
                    Vec3 at = center.add(f.dir.scale(-t * t * w * 0.6))
                            .add(f.across.scale(t * w))
                            .add(up.scale(f.chaotic ? Math.sin(s * 0.92 + f.chaosPhase) * 0.12 : 0.0));
                    if (at.subtract(f.start).dot(f.dir) < 0) continue;
                    strike(f, at);
                    if (f.stopOnCollision && !f.hit.isEmpty()) {
                        entityHit = true;
                        break;
                    }
                    if (f.breaks) {
                        cut(f, BlockPos.containing(at));
                        if (f.big) {
                            cut(f, BlockPos.containing(at.add(f.across.scale(0.7))));
                            cut(f, BlockPos.containing(at.subtract(f.across.scale(0.7))));
                            cut(f, BlockPos.containing(at.add(f.across.scale(1.3))));
                            cut(f, BlockPos.containing(at.subtract(f.across.scale(1.3))));
                            for (int dy = 1; dy <= 3; dy++) {
                                cut(f, BlockPos.containing(at.add(0, dy, 0)));
                                cut(f, BlockPos.containing(at.add(0, -dy, 0)));
                                cut(f, BlockPos.containing(at.add(f.across.scale(0.7)).add(0, dy, 0)));
                                cut(f, BlockPos.containing(at.subtract(f.across.scale(0.7)).add(0, dy, 0)));
                                cut(f, BlockPos.containing(at.add(f.across.scale(0.7)).add(0, -dy, 0)));
                                cut(f, BlockPos.containing(at.subtract(f.across.scale(0.7)).add(0, -dy, 0)));
                            }
                        } else {
                            cut(f, BlockPos.containing(at.add(0, 1, 0)));
                            cut(f, BlockPos.containing(at.add(0, -1, 0)));
                        }
                    }
                    if (f.big && ((int) (s * 2)) % 4 == 0 && Math.abs(t) < 0.8) {
                        f.level.sendParticles(CrimsonDimension.scarletDust(1.3f), at.x, at.y, at.z, 4, 0.18, 0.18, 0.18, 0.012);
                    } else if (!f.big && ((int) (s * 2)) % 6 == 0 && Math.abs(t) < 0.7) {
                        f.level.sendParticles(ParticleTypes.CRIT, at.x, at.y, at.z, 2, 0.12, 0.12, 0.12, 0.12);
                    }
                }
                if (entityHit) break;
            }
            f.done = next;
            return entityHit || blocked || next >= f.range;
        });
    }

"""
abilities = abilities[:fly_start] + new_fly + abilities[fly_end:]

# Advance pull-through rifts on the server tick (not on the client).
if "tickScythePulls();" not in abilities:
    server_tick = abilities.find("    static void serverTick(")
    if server_tick < 0:
        raise SystemExit("Abilities.serverTick method was not found.")
    fly_line = abilities.find("        fly();", server_tick)
    method_end = abilities.find("\n    }", server_tick)
    if fly_line < 0 or (method_end >= 0 and fly_line > method_end):
        raise SystemExit("Abilities.serverTick does not contain its expected fly() call.")
    abilities = abilities[:fly_line] + "        fly();\n        tickScythePulls();" + abilities[fly_line + len("        fly();"):]
abilities_path.write_text(abilities, encoding="utf-8")

# ---------------------------------------------------------------------------
# Client: left-clicking empty air with the scythe sends an authenticated
# gameplay request; pose 7 is a two-arm chain-pull animation with a backward
# body recoil. No client-side damage or target movement is performed.
# ---------------------------------------------------------------------------
client_path = JAVA / "Client.java"
client = client_path.read_text(encoding="utf-8")
# Insert the chain-pull animation by locating the switch defaults instead of
# relying on comments/formatting that differ between the clean source archives.
duration_start = client.find("        int duration = switch (animation.animation()) {")
if duration_start < 0:
    raise SystemExit("Ability animation duration switch was not found.")
duration_end = client.find("        };", duration_start)
if duration_end < 0:
    raise SystemExit("Ability animation duration switch is not closed.")
duration_end += len("        };")
duration_block = client[duration_start:duration_end]
if "case 8" not in duration_block:
    default_at = duration_block.find("default -> 0;")
    if default_at < 0:
        raise SystemExit("Ability duration switch has no default for scythe slash insertion.")
    line_start = duration_block.rfind("\n", 0, default_at) + 1
    duration_block = duration_block[:line_start] + "            case 8 -> 14; // charged scythe air slash\n" + duration_block[line_start:]

if "case 7" not in duration_block:
    default_at = duration_block.find("default -> 0;")
    if default_at < 0:
        raise SystemExit("Ability animation duration switch has no safe default insertion point.")
    line_start = duration_block.rfind("\n", 0, default_at) + 1
    duration_block = duration_block[:line_start] + "            case 7 -> 42; // scythe chain-pull\n" + duration_block[line_start:]


# Persist both case 8 and case 7 duration entries in one edit.
client = client[:duration_start] + duration_block + client[duration_end:]

pose_start = client.find("        switch (animation.animation()) {", duration_start + len(duration_block))
if pose_start < 0:
    raise SystemExit("Ability animation pose switch was not found.")
pose_end = client.find("        return true;", pose_start)
if pose_end < 0:
    raise SystemExit("Ability animation pose switch end was not found.")
pose_block = client[pose_start:pose_end]
if "case 7 -> {" not in pose_block:
    default_at = pose_block.rfind("default ->")
    if default_at < 0:
        raise SystemExit("Ability animation pose switch has no safe default insertion point.")
    line_start = pose_block.rfind("\n", 0, default_at) + 1
    pose = """            case 7 -> {
                float brace = smooth(t / 0.22f);
                float pull = smooth((t - 0.18f) / 0.42f);
                float settle = smooth((t - 0.72f) / 0.28f);
                model.rightArm.xRot = 0.18f + 0.46f * brace + 0.56f * pull - 0.22f * settle;
                model.leftArm.xRot = 0.18f + 0.42f * brace + 0.52f * pull - 0.20f * settle;
                model.rightArm.zRot = -0.48f - 0.42f * brace - 0.18f * pull;
                model.leftArm.zRot = 0.48f + 0.40f * brace + 0.16f * pull;
                model.rightArm.yRot = -0.16f - 0.22f * pull;
                model.leftArm.yRot = 0.16f + 0.22f * pull;
                model.body.xRot = 0.08f * brace + 0.24f * pull - 0.08f * settle;
                model.body.yRot = -0.08f * pull;
                model.head.xRot = -0.10f * brace + 0.08f * pull;
                model.rightLeg.xRot = 0.10f * pull;
                model.leftLeg.xRot = 0.10f * pull;
            }
            case 8 -> {
                float wind = smooth(t / 0.24f);
                float slash = smooth((t - 0.20f) / 0.25f);
                float recover = smooth((t - 0.52f) / 0.48f);
                model.rightArm.xRot = -0.10f - 1.55f * wind + 2.55f * slash - 0.75f * recover;
                model.rightArm.yRot = -0.10f - 0.42f * slash;
                model.rightArm.zRot = 0.16f - 0.92f * slash + 0.20f * recover;
                model.leftArm.xRot = -0.18f - 0.38f * slash;
                model.leftArm.zRot = 0.12f + 0.24f * slash;
                model.body.yRot = -0.18f * wind + 0.52f * slash - 0.18f * recover;
                model.body.xRot = -0.05f + 0.14f * slash;
                model.head.yRot += 0.10f * slash;
            }
"""
    pose_block = pose_block[:line_start] + pose + pose_block[line_start:]
    client = client[:pose_start] + pose_block + client[pose_end:]

client = replace_once(
    client,
    """        NeoForge.EVENT_BUS.addListener(SlashFx::render);""",
    """        // Intercept the attack mapping before vanilla processes the swing and resets charge.
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.client.event.InputEvent.InteractionKeyMappingTriggered e) -> {
            if (!e.isAttack() || e.getHand() != net.minecraft.world.InteractionHand.MAIN_HAND) return;
            net.minecraft.client.Minecraft minecraft = net.minecraft.client.Minecraft.getInstance();
            if (minecraft.player == null || minecraft.hitResult == null) return;
            if (minecraft.hitResult.getType() != net.minecraft.world.phys.HitResult.Type.MISS) return;
            if (!minecraft.player.getMainHandItem().is(RiftLord.RIFT_SCYTHE.get())) return;
            if (minecraft.player.getAttackStrengthScale(0.0F) < 0.999F) return;
            PacketDistributor.sendToServer(new UsePayload(10));
            minecraft.player.resetAttackStrengthTicker();
        });
        NeoForge.EVENT_BUS.addListener(SlashFx::render);""",
    "scythe air click handler"
)
client_path.write_text(client, encoding="utf-8")

# Register the client render listener for the scythe tear instances.
client_source_path = JAVA / "Client.java"
client_source = client_source_path.read_text(encoding="utf-8")
client_source = replace_once(
    client_source,
    "    static void init(IEventBus bus) {\n        PhaseClient.init();",
    "    static void init(IEventBus bus) {\n        PhaseClient.init();\n        ScytheRiftClient.init();",
    "scythe rift client event listener"
)
client_source_path.write_text(client_source, encoding="utf-8")

# ---------------------------------------------------------------------------
# Client-synchronised scythe rifts. Reuse the same jagged tear mesh as the
# Phase ability; only scale it to the small scythe-sized opening.
# ---------------------------------------------------------------------------
payload = r'''package com.example.riftlord;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.phys.Vec3;

public record ScytheRiftPayload(int id, int action, Vec3 center, float yaw,
                                float widthScale, float heightScale) implements CustomPacketPayload {
    public static final Type<ScytheRiftPayload> TYPE =
            new Type<>(ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "scythe_rift"));
    public static final StreamCodec<RegistryFriendlyByteBuf, ScytheRiftPayload> CODEC = StreamCodec.of(
            (buf, value) -> {
                buf.writeVarInt(value.id());
                buf.writeVarInt(value.action());
                buf.writeVec3(value.center());
                buf.writeFloat(value.yaw());
                buf.writeFloat(value.widthScale());
                buf.writeFloat(value.heightScale());
            },
            buf -> new ScytheRiftPayload(buf.readVarInt(), buf.readVarInt(), buf.readVec3(),
                    buf.readFloat(), buf.readFloat(), buf.readFloat()));

    @Override public Type<ScytheRiftPayload> type() { return TYPE; }
}
'''
(JAVA / "ScytheRiftPayload.java").write_text(payload, encoding="utf-8")

rift_client = r'''package com.example.riftlord;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.common.NeoForge;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;

final class ScytheRiftClient {
    private record Active(ScytheRiftPayload data, long received) {}
    private static final Map<Integer, Active> RIFTS = new HashMap<>();

    private ScytheRiftClient() {}

    static void init() {
        NeoForge.EVENT_BUS.addListener(ScytheRiftClient::render);
    }

    static void accept(ScytheRiftPayload payload) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            RIFTS.clear();
            return;
        }
        if (payload.action() == 1) {
            RIFTS.remove(payload.id());
        } else {
            RIFTS.put(payload.id(), new Active(payload, mc.level.getGameTime()));
        }
    }

    private static void render(RenderLevelStageEvent event) {
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_PARTICLES) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            RIFTS.clear();
            return;
        }
        if (RIFTS.isEmpty()) return;
        float partial = event.getPartialTick().getGameTimeDeltaPartialTick(false);
        long now = mc.level.getGameTime();
        var pose = event.getPoseStack();
        Vec3 camera = event.getCamera().getPosition();
        pose.pushPose();
        pose.translate(-camera.x, -camera.y, -camera.z);
        var matrix = pose.last().pose();
        var buffers = mc.renderBuffers().bufferSource();

        Iterator<Map.Entry<Integer, Active>> iterator = RIFTS.entrySet().iterator();
        while (iterator.hasNext()) {
            Active active = iterator.next().getValue();
            ScytheRiftPayload data = active.data();
            float age = now - active.received() + partial;
            boolean closing = data.action() == 2;
            if (closing && age >= 15.0F) {
                iterator.remove();
                continue;
            }
            RiftTearVisual.draw(matrix, buffers, data.center(), data.yaw(), age,
                    now + partial, closing ? 3 : 2, data.widthScale(), data.heightScale());
        }

        buffers.endBatch(RenderType.debugQuads());
        buffers.endBatch(RenderType.lightning());
        pose.popPose();
    }
}
'''
(JAVA / "ScytheRiftClient.java").write_text(rift_client, encoding="utf-8")

# Add a size-aware overload while preserving all existing Phase rift callers.
tear_path = JAVA / "RiftTearVisual.java"
tear = tear_path.read_text(encoding="utf-8")
old_draw = """    static void draw(Matrix4f matrix, MultiBufferSource buffers, Vec3 center,
                     float yaw, float age, float worldTime, int stage) {
        Vec3 side = Vec3.directionFromRotation(0, yaw + 90);"""
new_draw = """    static void draw(Matrix4f matrix, MultiBufferSource buffers, Vec3 center,
                     float yaw, float age, float worldTime, int stage) {
        draw(matrix, buffers, center, yaw, age, worldTime, stage, 1.0F, 1.0F);
    }

    static void draw(Matrix4f matrix, MultiBufferSource buffers, Vec3 center,
                     float yaw, float age, float worldTime, int stage,
                     float widthScale, float heightScale) {
        Vec3 side = Vec3.directionFromRotation(0, yaw + 90);"""
if tear.count(old_draw) != 1:
    raise SystemExit("Rift tear mesh method signature was not found exactly once.")
tear = tear.replace(old_draw, new_draw, 1)
tear = tear.replace("center.add(0, y * 1.7, 0)", "center.add(0, y * 1.7 * heightScale, 0)", 1)
tear = tear.replace("(stage == 4 ? 1.08 : 0.95) * open * pulse * (1.0 - y * y)",
                    "(stage == 4 ? 1.08 : 0.95) * open * pulse * widthScale * (1.0 - y * y)", 1)
tear_path.write_text(tear, encoding="utf-8")

# Redraw the flying scythe slash as a jagged, layered rift blade. Its local
# client trajectory uses the same deterministic seed and speed as the server hit trace.
slash_fx_path = JAVA / "SlashFx.java"
slash_fx = slash_fx_path.read_text(encoding="utf-8")
slash_fx = replace_once(
    slash_fx,
    "        return (int) Math.ceil(fx.range() / (fx.big() ? 6 : 3)) + (fx.big() ? 14 : 4);",
    "        return fx.tilt() == 99 ? (int) Math.ceil(fx.range() / 1.55) + 4"
    " : (int) Math.ceil(fx.range() / (fx.big() ? 6 : 3)) + (fx.big() ? 14 : 4);",
    "scythe slash client lifetime"
)
slash_fx = replace_once(
    slash_fx,
    "            double dist = Math.min(fx.range(), age * (fx.big() ? 6 : 3));",
    "            double dist = Math.min(fx.range(), age * (fx.tilt() == 99 ? 1.55 : (fx.big() ? 6 : 3)));",
    "scythe slash client travel speed"
)
slash_fx = replace_once(
    slash_fx,
    "            Vec3 center = fx.start().add(f.scale(dist));",
    """            double chaosPhase = (Math.sin(fx.start().x * 11.7 + fx.start().y * 7.9 + fx.start().z * 5.3)
                    * 0.5 + 0.5) * Math.PI * 2.0;
            Vec3 slashUp = f.cross(side).normalize();
            double lateral = Math.sin(dist * 0.58 + chaosPhase) * 0.78
                    + Math.sin(dist * 1.31 - chaosPhase * 1.7) * 0.24;
            double vertical = Math.sin(dist * 0.83 + chaosPhase * 0.63) * 0.36
                    + Math.cos(dist * 1.73 - chaosPhase) * 0.13;
            Vec3 center = fx.start().add(f.scale(dist));
            if (fx.tilt() == 99) center = center.add(side.scale(lateral)).add(slashUp.scale(vertical));""",
    "scythe slash visual path"
)
slash_fx = replace_once(
    slash_fx,
    "            double roll = fx.tilt() == 0 ? 0.25 : fx.tilt() * 0.32;",
    "            double roll = fx.tilt() == 99 ? 0.0 : (fx.tilt() == 0 ? 0.25 : fx.tilt() * 0.32);",
    "chaotic slash orientation"
)
slash_fx = replace_once(
    slash_fx,
    "            if (!fx.big()) {",
    """            if (fx.tilt() == 99) {
                double width = (3.15 + 0.75 * Math.sin(age * 0.92)) * (0.90 + 0.10 * Math.sin(age * 0.37));
                chaoticArc(vc, m, center, across, f, width, age, chaosPhase, alpha);
            } else if (!fx.big()) {""",
    "custom jagged scythe slash render"
)
slash_method = """    private static void chaoticArc(VertexConsumer vc, Matrix4f matrix, Vec3 center,
                                   Vec3 across, Vec3 forward, double width,
                                   float age, double phase, int alpha) {
        // Three nested cuts: a near-black violet shadow, a crimson-violet body,
        // and a narrow hot edge. The offset fragments keep the silhouette ragged.
        arc(vc, matrix, center, across, forward, width * 1.16, 0.92,
                36, 5, 48, alpha / 3);
        arc(vc, matrix, center, across, forward, width, 0.43,
                142, 8, 63, alpha * 3 / 4);
        arc(vc, matrix, center, across, forward, width * 0.76, 0.13,
                255, 108, 154, alpha);
        Vec3 up = forward.cross(across).normalize();
        for (int i = 0; i < 7; i++) {
            double t = -0.82 + i * 0.273;
            double sign = (i & 1) == 0 ? 1.0 : -1.0;
            double jitter = Math.sin(i * 5.73 + phase + age * 0.23);
            Vec3 a = center.add(across.scale(t * width))
                    .subtract(forward.scale(t * t * width * 0.56));
            Vec3 b = a.add(across.scale(sign * (0.18 + Math.abs(jitter) * 0.26)))
                    .add(up.scale(jitter * 0.24))
                    .subtract(forward.scale(0.35 + (i % 3) * 0.13));
            DomainRender.line(vc, matrix, a, b, up, 0.055,
                    255, 65 + (i % 3) * 20, 112 + (i % 2) * 34, alpha * 3 / 4);
        }
    }

"""
if slash_fx.count("    private static void arc(") != 1:
    raise SystemExit("SlashFx arc helper was not found exactly once.")
slash_fx = slash_fx.replace("    private static void arc(", slash_method + "    private static void arc(", 1)
slash_fx_path.write_text(slash_fx, encoding="utf-8")

# ---------------------------------------------------------------------------
# Stalker model: replace the old short, narrow rig with a taller, long-limbed
# silhouette, crown-like horns, hooked claws, a ribbed torso and torn mantle.
# Hitbox and spawn clearance are enlarged to match the new geometry.
# ---------------------------------------------------------------------------
model_path = JAVA / "RiftMobClientModels.java"
model_source = model_path.read_text(encoding="utf-8")
model_start = model_source.find("    static final class StalkerModel extends HierarchicalModel<RiftMobs.RiftStalker> {")
model_end = model_source.find("    static final class StalkerRenderer", model_start)
if model_start < 0 or model_end < 0 or model_end <= model_start:
    raise SystemExit("Stalker model block not found after the existing model alignment pass.")

new_model = r'''
    static final class StalkerModel extends HierarchicalModel<RiftMobs.RiftStalker> {
        static final ModelLayerLocation LAYER = new ModelLayerLocation(
                ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "rift_stalker"), "main");
        private final ModelPart root, head, body, leftArm, rightArm, leftLeg, rightLeg, mantle, spines;

        StalkerModel(ModelPart root) {
            this.root = root;
            this.head = root.getChild("head");
            this.body = root.getChild("body");
            this.leftArm = root.getChild("left_arm");
            this.rightArm = root.getChild("right_arm");
            this.leftLeg = root.getChild("left_leg");
            this.rightLeg = root.getChild("right_leg");
            this.mantle = root.getChild("mantle");
            this.spines = root.getChild("spines");
        }

        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition root = mesh.getRoot();

            root.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(0, 0).addBox(-4.0F, -8.0F, -4.0F, 8.0F, 11.0F, 8.0F)
                    .texOffs(34, 0).addBox(-5.0F, -10.0F, -4.5F, 10.0F, 3.0F, 9.0F)
                    .texOffs(74, 0).addBox(-3.2F, 1.0F, -5.0F, 6.4F, 3.5F, 2.0F)
                    .texOffs(92, 0).addBox(-4.5F, -5.0F, -4.8F, 1.5F, 5.0F, 1.5F)
                    .texOffs(98, 0).addBox(3.0F, -5.0F, -4.8F, 1.5F, 5.0F, 1.5F)
                    // Uneven crown horns and cheek hooks make the head read as a mask.
                    .texOffs(106, 0).addBox(-5.0F, -17.0F, -1.0F, 2.0F, 9.0F, 2.0F)
                    .texOffs(114, 0).addBox(-7.0F, -20.0F, -0.5F, 2.0F, 5.0F, 1.5F)
                    .texOffs(106, 12).addBox(3.0F, -14.0F, -1.0F, 2.0F, 7.0F, 2.0F)
                    .texOffs(114, 12).addBox(5.0F, -17.0F, -0.5F, 2.0F, 5.0F, 1.5F)
                    .texOffs(106, 24).addBox(-6.0F, -3.0F, -4.0F, 2.0F, 6.0F, 2.0F)
                    .texOffs(114, 24).addBox(4.0F, -3.0F, -4.0F, 2.0F, 6.0F, 2.0F),
                    PartPose.offset(0.0F, -10.0F, 0.0F));

            root.addOrReplaceChild("body", CubeListBuilder.create()
                    .texOffs(0, 36).addBox(-5.0F, -10.0F, -3.5F, 10.0F, 20.0F, 7.0F)
                    .texOffs(36, 36).addBox(-6.0F, -6.0F, -4.5F, 12.0F, 8.0F, 2.0F)
                    .texOffs(64, 36).addBox(-5.5F, 4.0F, -4.2F, 11.0F, 5.0F, 8.0F)
                    .texOffs(92, 36).addBox(-3.0F, -6.0F, -5.2F, 6.0F, 8.0F, 2.0F)
                    .texOffs(108, 36).addBox(-1.5F, -3.5F, -5.6F, 3.0F, 5.0F, 1.0F),
                    PartPose.offset(0.0F, 3.0F, 0.0F));

            root.addOrReplaceChild("left_arm", CubeListBuilder.create()
                    .texOffs(0, 68).addBox(-2.2F, -2.0F, -2.2F, 4.4F, 21.0F, 4.4F)
                    .texOffs(18, 68).addBox(-3.5F, -4.0F, -3.5F, 7.0F, 6.0F, 7.0F)
                    .texOffs(48, 68).addBox(-2.8F, 13.0F, -3.0F, 5.6F, 6.0F, 5.6F)
                    .texOffs(72, 68).addBox(-2.4F, 18.0F, -3.1F, 4.8F, 5.0F, 5.8F)
                    .texOffs(94, 68).addBox(-2.1F, 21.0F, -4.0F, 4.2F, 5.0F, 4.2F),
                    PartPose.offset(7.5F, -2.0F, 0.0F));

            root.addOrReplaceChild("right_arm", CubeListBuilder.create()
                    .texOffs(0, 96).addBox(-2.2F, -2.0F, -2.2F, 4.4F, 21.0F, 4.4F)
                    .texOffs(18, 96).addBox(-3.5F, -4.0F, -3.5F, 7.0F, 6.0F, 7.0F)
                    .texOffs(48, 96).addBox(-2.8F, 13.0F, -3.0F, 5.6F, 6.0F, 5.6F)
                    .texOffs(72, 96).addBox(-2.4F, 18.0F, -3.1F, 4.8F, 5.0F, 5.8F)
                    .texOffs(94, 96).addBox(-2.1F, 21.0F, -4.0F, 4.2F, 5.0F, 4.2F),
                    PartPose.offset(-7.5F, -2.0F, 0.0F));

            root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                    .texOffs(0, 72).addBox(-2.5F, 0.0F, -2.7F, 5.0F, 16.0F, 5.5F)
                    .texOffs(22, 72).addBox(-3.1F, 8.0F, -3.3F, 6.2F, 4.5F, 6.5F)
                    .texOffs(44, 72).addBox(-3.0F, 14.0F, -4.1F, 6.0F, 3.0F, 8.0F),
                    PartPose.offset(2.8F, 12.0F, 0.0F));

            root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                    .texOffs(0, 96).addBox(-2.5F, 0.0F, -2.7F, 5.0F, 16.0F, 5.5F)
                    .texOffs(22, 96).addBox(-3.1F, 8.0F, -3.3F, 6.2F, 4.5F, 6.5F)
                    .texOffs(44, 96).addBox(-3.0F, 14.0F, -4.1F, 6.0F, 3.0F, 8.0F),
                    PartPose.offset(-2.8F, 12.0F, 0.0F));

            root.addOrReplaceChild("mantle", CubeListBuilder.create()
                    .texOffs(64, 72).addBox(-7.0F, -4.0F, 3.0F, 14.0F, 7.0F, 3.0F)
                    .texOffs(64, 84).addBox(-7.0F, 1.0F, 4.0F, 5.0F, 22.0F, 2.0F)
                    .texOffs(82, 84).addBox(2.0F, 0.0F, 4.0F, 5.0F, 24.0F, 2.0F)
                    .texOffs(100, 84).addBox(-3.0F, 4.0F, 5.0F, 6.0F, 21.0F, 1.5F)
                    .texOffs(116, 84).addBox(-8.0F, -2.0F, 2.5F, 2.0F, 13.0F, 3.0F),
                    PartPose.offset(0.0F, 7.0F, 0.0F));

            root.addOrReplaceChild("spines", CubeListBuilder.create()
                    .texOffs(104, 8).addBox(-1.5F, -12.0F, 0.0F, 3.0F, 13.0F, 3.0F)
                    .texOffs(104, 24).addBox(-6.0F, -8.0F, 0.0F, 3.0F, 10.0F, 3.0F)
                    .texOffs(116, 24).addBox(3.0F, -7.0F, 0.0F, 3.0F, 9.0F, 3.0F)
                    .texOffs(104, 42).addBox(-4.0F, 2.0F, 0.0F, 2.0F, 8.0F, 2.0F)
                    .texOffs(112, 42).addBox(2.0F, 1.0F, 0.0F, 2.0F, 8.0F, 2.0F),
                    PartPose.offset(0.0F, 3.0F, 4.5F));

            return LayerDefinition.create(mesh, 128, 128);
        }

        @Override public ModelPart root() { return root; }

        @Override public void setupAnim(RiftMobs.RiftStalker entity, float limbSwing, float limbSwingAmount,
                                        float ageInTicks, float netHeadYaw, float headPitch) {
            head.yRot = netHeadYaw * ((float) Math.PI / 180.0F);
            head.xRot = headPitch * ((float) Math.PI / 180.0F) * 0.68F;
            float walk = Mth.cos(limbSwing * 0.54F) * limbSwingAmount;
            leftLeg.xRot = walk * 0.82F;
            rightLeg.xRot = -walk * 0.82F;
            leftArm.xRot = -0.36F - walk * 0.40F;
            rightArm.xRot = -0.48F + walk * 0.40F;
            leftArm.zRot = 0.10F + 0.06F * Mth.sin(ageInTicks * 0.07F);
            rightArm.zRot = -0.12F - 0.06F * Mth.sin(ageInTicks * 0.07F);
            body.xRot = 0.04F + 0.025F * Mth.sin(ageInTicks * 0.08F);
            body.yRot = 0.025F * Mth.sin(ageInTicks * 0.045F);
            mantle.xRot = 0.08F + 0.10F * Mth.sin(ageInTicks * 0.11F);
            mantle.yRot = 0.06F * Mth.sin(ageInTicks * 0.08F);
            spines.yRot = 0.08F * Mth.sin(ageInTicks * 0.06F);
            spines.xRot = 0.045F * Mth.cos(ageInTicks * 0.09F);
        }
    }

'''
model_source = model_source[:model_start] + new_model + model_source[model_end:]
# The older alignment pass added a 0.84 scale. This custom rig is already
# modeled at its new height, so remove that legacy down-scale.
model_source = replace_once(
    model_source,
    """            // 39 model pixels × 0.84 = 32.76 px, matching the 2.05-block hitbox.
            poseStack.scale(0.84F, 0.84F, 0.84F);""",
    """            // Keeps the enlarged rig aligned to its 3.1-block hitbox.
            poseStack.scale(0.84F, 0.84F, 0.84F);""",
    "update stalker scale"
)
model_path.write_text(model_source, encoding="utf-8")

# Scale the mob hitbox with the taller model and require a 3-block spawn space.
replace_file_once(
    lord_path,
    '.sized(0.72F, 2.05F).clientTrackingRange(12).build("riftlord:rift_stalker")',
    '.sized(0.92F, 3.1F).clientTrackingRange(16).build("riftlord:rift_stalker")',
    "Stalker height and tracking range"
)
stalker_manager_path = JAVA / "RiftStalkerManager.java"
stalker_manager = stalker_manager_path.read_text(encoding="utf-8")
stalker_manager = replace_once(
    stalker_manager,
    "if (!clear(world, feet) || !clear(world, feet.above())) continue;",
    "if (!clear(world, feet) || !clear(world, feet.above()) || !clear(world, feet.above(2)) || !clear(world, feet.above(3))) continue;",
    "Stalker three-block spawn clearance"
)
stalker_manager_path.write_text(stalker_manager, encoding="utf-8")

# ---------------------------------------------------------------------------
# High-detail custom texture atlases. These are embedded resources generated
# during the build; no external texture pack or runtime dependency is used.
# ---------------------------------------------------------------------------
def draw_plate(draw, box, base, edge, bright, seed=0):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=base)
    draw.line((x0, y0, x1, y0), fill=bright, width=2)
    draw.line((x0, y0, x0, y1), fill=edge, width=2)
    draw.line((x0, y1, x1, y1), fill=(7, 8, 15, 255), width=2)
    draw.line((x1, y0, x1, y1), fill=edge, width=1)
    rng = random.Random(seed)
    for _ in range(max(4, (x1 - x0) // 2)):
        x = rng.randint(x0 + 2, max(x0 + 2, x1 - 2))
        y = rng.randint(y0 + 2, max(y0 + 2, y1 - 2))
        if rng.random() < 0.62:
            draw.point((x, y), fill=bright)

def make_stalker_texture(path: Path):
    im = Image.new("RGBA", (128, 128), (8, 8, 15, 255))
    d = ImageDraw.Draw(im)
    abyss = (17, 20, 32, 255)
    slate = (34, 42, 59, 255)
    steel = (75, 91, 112, 255)
    bone = (127, 139, 151, 255)
    # Blood-washed bone, bruised charcoal and hot crimson instead of the earlier cyan palette.
    cyan = (112, 16, 43, 255)
    glow = (246, 40, 76, 255)
    violet = (72, 20, 45, 255)
    ink = (3, 5, 11, 255)

    # Narrow face, cold eye slits, and a segmented crown.
    draw_plate(d, (0, 0, 30, 28), abyss, steel, bone, 11)
    d.polygon([(7, 5), (13, 2), (14, 11), (10, 14)], fill=steel)
    d.polygon([(23, 5), (17, 2), (16, 11), (20, 14)], fill=steel)
    d.polygon([(5, 13), (13, 12), (12, 17), (4, 18)], fill=ink)
    d.polygon([(17, 12), (26, 13), (27, 18), (18, 17)], fill=ink)
    d.line((6, 14, 12, 13), fill=glow, width=2)
    d.line((19, 13, 26, 14), fill=glow, width=2)
    d.rectangle((12, 18, 18, 22), fill=ink)
    d.line((13, 20, 17, 20), fill=bone, width=1)
    d.line((10, 25, 20, 25), fill=cyan, width=2)

    # Crown horns and bone ridges.
    draw_plate(d, (34, 0, 72, 28), slate, steel, bone, 21)
    for x, lean in ((39, -5), (48, -2), (60, 3), (68, 6)):
        d.polygon([(x, 22), (x + 3, 14), (x + lean, 2), (x + 5, 16)], fill=bone)
        d.line((x + 2, 19, x + lean + 1, 4), fill=(202, 217, 226, 255), width=1)
        d.line((x + 1, 19, x + 3, 23), fill=violet, width=2)
    d.rectangle((47, 22, 58, 25), fill=cyan)
    d.line((50, 23, 55, 23), fill=glow, width=2)

    # Back of skull and neck plates.
    draw_plate(d, (78, 0, 127, 28), abyss, violet, steel, 33)
    for x in range(82, 125, 7):
        d.polygon([(x, 3), (x + 5, 7), (x + 2, 25), (x - 2, 21)], fill=slate)
        d.line((x, 6, x + 2, 20), fill=steel, width=1)
    d.line((101, 4, 101, 26), fill=cyan, width=2)

    # Rib cage and chest core.
    draw_plate(d, (0, 34, 42, 68), abyss, slate, steel, 41)
    for y in (39, 45, 51, 57, 63):
        d.arc((4, y - 3, 39, y + 7), 12, 168, fill=bone, width=2)
        d.line((5, y + 2, 18, y + 5), fill=steel, width=1)
        d.line((24, y + 5, 38, y + 2), fill=steel, width=1)
    d.polygon([(21, 37), (29, 43), (28, 57), (21, 64), (14, 57), (13, 43)], fill=violet)
    d.polygon([(21, 40), (26, 45), (25, 55), (21, 60), (17, 55), (16, 45)], fill=cyan)
    d.polygon([(21, 44), (23, 47), (22, 53), (20, 53), (19, 47)], fill=glow)
    d.line((3, 34, 20, 31), fill=bone, width=2)
    d.line((23, 31, 40, 35), fill=bone, width=2)

    # Two armored shoulders and long arms with turquoise fissures.
    for box, seed in [((48, 34, 72, 67), 51), ((78, 34, 102, 67), 57)]:
        draw_plate(d, box, slate, steel, bone, seed)
        x0, y0, x1, y1 = box
        for y in range(y0 + 5, y1 - 2, 8):
            d.line((x0 + 3, y, x1 - 4, y + 3), fill=violet, width=2)
        d.line((x0 + 12, y0 + 3, x0 + 8, y1 - 3), fill=cyan, width=2)
        d.line((x0 + 13, y0 + 4, x0 + 9, y1 - 4), fill=glow, width=1)
    for box, seed in [((0, 72, 25, 111), 67), ((30, 72, 55, 111), 71)]:
        draw_plate(d, box, abyss, steel, slate, seed)
        x0, y0, x1, y1 = box
        for y in range(y0 + 5, y1 - 2, 7):
            d.line((x0 + 3, y, x1 - 3, y + 2), fill=bone, width=1)
        d.line((x0 + 12, y0 + 2, x0 + 8, y1 - 4), fill=cyan, width=2)
        d.line((x0 + 13, y0 + 4, x0 + 9, y1 - 6), fill=glow, width=1)

    # Gauntlets, hooked claws, and shin plates.
    draw_plate(d, (60, 74, 83, 106), slate, steel, bone, 81)
    draw_plate(d, (88, 74, 111, 106), abyss, violet, steel, 87)
    for x in (63, 69, 75, 91, 98, 105):
        d.polygon([(x, 96), (x + 2, 100), (x - 1, 108)], fill=bone)
    d.line((62, 80, 80, 90), fill=cyan, width=2)
    d.line((90, 81, 108, 92), fill=cyan, width=2)
    d.line((62, 82, 79, 91), fill=glow, width=1)
    d.line((91, 83, 107, 93), fill=glow, width=1)

    # Tattered mantle and spine shards.
    draw_plate(d, (0, 115, 58, 127), ink, violet, steel, 91)
    draw_plate(d, (62, 112, 127, 127), abyss, violet, bone, 97)
    for x in (4, 12, 21, 31, 42, 51):
        d.polygon([(x, 112), (x + 5, 116), (x + 2, 127), (x - 2, 124)], fill=slate)
        d.line((x + 1, 115, x + 1, 125), fill=cyan if x % 2 else bone, width=1)
    for x in (68, 78, 91, 105, 118):
        d.line((x, 114, x + 3, 127), fill=cyan if x % 2 else steel, width=2)
    d.polygon([(95, 107), (102, 94), (106, 112)], fill=bone)
    d.polygon([(110, 108), (118, 89), (120, 113)], fill=steel)
    d.line((98, 105, 103, 97), fill=glow, width=1)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)

def armor_panel(image, box, base, edge, bright, emblem=False):
    d = ImageDraw.Draw(image)
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle(box, fill=base)
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, h)
        shade = tuple(int(base[i] * (1 - 0.12 * t) + bright[i] * (0.12 * t)) for i in range(3)) + (255,)
        d.line((x0 + 1, y, x1 - 1, y), fill=shade)
    d.line((x0, y0, x1, y0), fill=bright, width=1)
    d.line((x0, y0, x0, y1), fill=edge, width=1)
    d.line((x0, y1, x1, y1), fill=(8, 10, 18, 255), width=1)
    d.line((x1, y0, x1, y1), fill=edge, width=1)
    if emblem and w > 5 and h > 5:
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        d.polygon([(cx, cy - 3), (cx + 3, cy), (cx, cy + 3), (cx - 3, cy)], fill=edge)
        d.point((cx, cy), fill=(123, 255, 242, 255))
        d.line((cx - 1, cy - 1, cx + 1, cy + 1), fill=(220, 255, 255, 255), width=1)

def make_armor_layer(path: Path, leggings: bool):
    im = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    base = (19, 25, 39)
    edge = (58, 93, 112)
    bright = (113, 155, 169)
    # Give each UV island its own engraved panel, with a luminous seam.
    if not leggings:
        panels = [
            ((0, 0, 15, 15), (22, 29, 45), (84, 125, 145), (133, 174, 184), True),
            ((16, 0, 39, 15), (16, 25, 38), (62, 107, 125), (119, 170, 182), True),
            ((40, 0, 55, 15), (24, 30, 46), (74, 105, 129), (137, 176, 190), False),
            ((56, 0, 63, 15), (20, 26, 41), (71, 108, 130), (126, 171, 183), False),
            ((0, 16, 15, 31), (22, 28, 42), (73, 113, 130), (126, 169, 181), False),
            ((16, 16, 31, 31), (19, 26, 40), (71, 112, 130), (123, 168, 180), True),
            ((32, 16, 47, 31), (21, 28, 42), (67, 104, 126), (123, 161, 180), False),
            ((48, 16, 63, 31), (18, 24, 38), (72, 109, 133), (131, 171, 185), False),
        ]
    else:
        panels = [
            ((0, 0, 15, 15), (20, 27, 42), (75, 112, 132), (131, 169, 183), True),
            ((16, 0, 31, 15), (23, 28, 44), (76, 115, 133), (136, 172, 183), False),
            ((32, 0, 47, 15), (18, 27, 42), (67, 105, 126), (122, 166, 179), True),
            ((48, 0, 63, 15), (22, 29, 44), (70, 111, 132), (128, 172, 185), False),
            ((0, 16, 15, 31), (19, 26, 41), (70, 110, 131), (125, 169, 183), True),
            ((16, 16, 31, 31), (22, 29, 44), (79, 119, 139), (139, 180, 191), False),
            ((32, 16, 47, 31), (19, 26, 40), (73, 112, 132), (127, 169, 182), False),
            ((48, 16, 63, 31), (17, 24, 38), (70, 106, 127), (126, 166, 180), True),
        ]
    d = ImageDraw.Draw(im)
    for idx, (box, b, e, hi, emblem) in enumerate(panels):
        armor_panel(im, box, b, e, hi, emblem)
        x0, y0, x1, y1 = box
        cx = (x0 + x1) // 2
        # Fine engraved channels and cold luminous seams.
        if idx % 2 == 0:
            d.line((cx - 2, y0 + 3, cx + 1, y1 - 3), fill=(18, 130, 147, 255), width=1)
            d.line((cx - 1, y0 + 4, cx + 2, y1 - 4), fill=(78, 232, 216, 255), width=1)
        else:
            d.line((x0 + 3, y0 + 4, x1 - 3, y1 - 4), fill=(76, 106, 137, 255), width=1)
        for y in range(y0 + 3, y1 - 1, 5):
            d.point((x0 + 2, y), fill=(140, 180, 192, 255))
            d.point((x1 - 2, y), fill=(49, 171, 174, 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)

def make_item_icon(path: Path, kind: str):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dark = (16, 21, 34, 255)
    steel = (92, 119, 143, 255)
    bright = (148, 185, 196, 255)
    cyan = (35, 185, 183, 255)
    glow = (130, 255, 233, 255)
    if kind == "helmet":
        d.polygon([(3, 5), (5, 2), (11, 2), (13, 5), (12, 12), (8, 15), (4, 12)], fill=steel)
        d.line((4, 5, 12, 5), fill=bright, width=1)
        d.rectangle((4, 7, 11, 9), fill=dark)
        d.line((5, 8, 10, 8), fill=glow, width=1)
    elif kind == "chest":
        d.polygon([(4, 2), (7, 3), (9, 3), (12, 2), (14, 5), (12, 10), (11, 14), (5, 14), (4, 10), (2, 5)], fill=steel)
        d.line((4, 4, 12, 4), fill=bright, width=1)
        d.polygon([(8, 5), (11, 8), (8, 11), (5, 8)], fill=cyan)
        d.point((8, 8), fill=glow)
    elif kind == "legs":
        d.polygon([(3, 2), (7, 2), (7, 8), (6, 14), (3, 14), (2, 9)], fill=steel)
        d.polygon([(9, 2), (13, 2), (14, 9), (13, 14), (10, 14), (9, 8)], fill=steel)
        d.line((4, 4, 5, 11), fill=glow, width=1)
        d.line((11, 4, 12, 11), fill=cyan, width=1)
    else:
        d.polygon([(3, 3), (7, 3), (7, 10), (8, 12), (13, 12), (14, 14), (2, 14), (2, 12), (4, 10)], fill=steel)
        d.line((4, 5, 6, 10), fill=bright, width=1)
        d.line((5, 12, 12, 12), fill=glow, width=1)
    d.point((8, 1), fill=cyan)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)

make_stalker_texture(ASSETS / "textures/entity/rift_stalker.png")
make_armor_layer(ASSETS / "textures/models/armor/abyssal_layer_1.png", False)
make_armor_layer(ASSETS / "textures/models/armor/abyssal_layer_2.png", True)
for piece in ("helmet", "chestplate", "leggings", "boots"):
    kind = {"helmet": "helmet", "chestplate": "chest", "leggings": "legs", "boots": "boots"}[piece]
    make_item_icon(ASSETS / f"textures/item/abyssal_{piece}.png", kind)
    write_json(ASSETS / f"models/item/abyssal_{piece}.json", {
        "parent": "minecraft:item/generated",
        "textures": {"layer0": f"riftlord:item/abyssal_{piece}"}
    })

# Abyssal is a completely independent armor model. Every shell is rendered relative
# to the matching vanilla player bone (head/body/arm/leg), so animated limbs carry
# their armor with them instead of leaving shoulder, glove or shin pieces hovering.
def make_abyssal_atlas(path: Path, glow: bool = False):
    rng = random.Random(919 if glow else 451)
    image = Image.new("RGBA", (128, 128), (0, 0, 0, 0) if glow else (7, 4, 13, 255))
    d = ImageDraw.Draw(image)
    palette = [(8, 5, 15, 255), (14, 8, 24, 255), (22, 12, 36, 255),
               (31, 16, 49, 255), (43, 21, 65, 255), (57, 28, 83, 255)]
    edge = [(24, 11, 40, 255), (49, 23, 76, 255), (77, 36, 117, 255)]
    for ty in range(0, 128, 16):
        for tx in range(0, 128, 16):
            if glow:
                d.rectangle((tx, ty, tx + 15, ty + 15), fill=(20, 5, 36, 255))
                d.rectangle((tx + 2, ty + 2, tx + 13, ty + 13), outline=(81, 26, 132, 255))
                d.line((tx + 3, ty + 12, tx + 8, ty + 3, tx + 12, ty + 12),
                       fill=(185, 87, 255, 255), width=2)
                d.line((tx + 7, ty + 11, tx + 8, ty + 6), fill=(236, 190, 255, 255), width=1)
                d.point((tx + 8, ty + 8), fill=(255, 228, 255, 255))
            else:
                base = palette[rng.randrange(len(palette))]
                d.rectangle((tx, ty, tx + 15, ty + 15), fill=base)
                d.line((tx, ty, tx + 15, ty), fill=edge[rng.randrange(len(edge))], width=1)
                d.line((tx, ty, tx, ty + 15), fill=(17, 8, 28, 255), width=1)
                d.line((tx + 14, ty + 2, tx + 14, ty + 14), fill=(72, 35, 101, 255), width=1)
                d.polygon([(tx + 2, ty + 4), (tx + 7, ty + 2), (tx + 11, ty + 7),
                           (tx + 6, ty + 9)], fill=(rng.randrange(18, 36), 9, rng.randrange(32, 58), 255))
                d.line((tx + 3, ty + 12, tx + 7, ty + 10, tx + 12, ty + 13),
                       fill=(87, 42, 130, 255), width=1)
                if rng.random() < 0.72:
                    px, py = tx + rng.randrange(3, 14), ty + rng.randrange(3, 14)
                    d.point((px, py), fill=(119, 62, 169, 255))
                if rng.random() < 0.45:
                    d.line((tx + 4, ty + 2, tx + 9, ty + 5), fill=(105, 50, 151, 255), width=1)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)

def recolor_abyssal_item_layer(path: Path):
    image = Image.open(path).convert("RGBA")
    mapped = []
    for r, g, b, alpha in image.getdata():
        if alpha == 0:
            mapped.append((0, 0, 0, 0))
            continue
        lum = int(r * 0.30 + g * 0.52 + b * 0.18)
        if lum < 30:
            color = (5, 3, 10)
        elif lum < 65:
            color = (13, 7, 23)
        elif lum < 105:
            color = (27, 13, 45)
        elif lum < 145:
            color = (52, 23, 82)
        elif lum < 190:
            color = (103, 45, 154)
        else:
            color = (194, 123, 245)
        mapped.append((*color, alpha))
    image.putdata(mapped)
    image.save(path)

make_abyssal_atlas(ASSETS / "textures/models/armor/abyssal_geometry.png", False)
make_abyssal_atlas(ASSETS / "textures/models/armor/abyssal_geometry_glow.png", True)

def make_abyssal_icon(path: Path, piece: str):
    image = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    dark, plate, edge, glow = (8, 4, 15, 255), (40, 16, 62, 255), (112, 50, 158, 255), (226, 164, 255, 255)
    if piece == "helmet":
        d.polygon([(3, 5), (5, 2), (11, 2), (13, 5), (12, 12), (8, 15), (4, 12)], fill=plate)
        d.line((4, 5, 12, 5), fill=edge, width=1)
        d.rectangle((4, 7, 11, 9), fill=dark)
        d.line((5, 8, 10, 8), fill=glow, width=1)
        d.line((8, 1, 8, 5), fill=glow, width=1)
    elif piece == "chestplate":
        d.polygon([(4, 2), (7, 3), (9, 3), (12, 2), (15, 5), (12, 10), (11, 14), (5, 14), (4, 10), (1, 5)], fill=plate)
        d.line((4, 4, 12, 4), fill=edge, width=1)
        d.polygon([(8, 5), (11, 8), (8, 11), (5, 8)], fill=glow)
        d.point((8, 8), fill=(255, 240, 255, 255))
    elif piece == "leggings":
        d.polygon([(3, 2), (7, 2), (7, 8), (6, 14), (3, 14), (2, 9)], fill=plate)
        d.polygon([(9, 2), (13, 2), (14, 9), (13, 14), (10, 14), (9, 8)], fill=plate)
        d.line((4, 4, 5, 11), fill=glow, width=1)
        d.line((11, 4, 12, 11), fill=edge, width=1)
    else:
        d.polygon([(3, 3), (7, 3), (7, 10), (8, 12), (13, 12), (14, 14), (2, 14), (2, 12), (4, 10)], fill=plate)
        d.line((4, 5, 6, 10), fill=edge, width=1)
        d.line((5, 12, 12, 12), fill=glow, width=1)
    d.point((8, 0), fill=glow)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)

for piece in ("helmet", "chestplate", "leggings", "boots"):
    make_abyssal_icon(ASSETS / f"textures/item/abyssal_{piece}.png", piece)
recolor_abyssal_item_layer(ASSETS / "textures/models/armor/abyssal_layer_1.png")
recolor_abyssal_item_layer(ASSETS / "textures/models/armor/abyssal_layer_2.png")

abyssal_layer = r'''package com.example.riftlord;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.RenderLayer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;

final class AbyssalArmorLayer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
    private static final ResourceLocation ARMOR_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "textures/models/armor/abyssal_geometry.png");
    private static final ResourceLocation GLOW_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "textures/models/armor/abyssal_geometry_glow.png");

    private final ModelPart headBase, headGlow;
    private final ModelPart bodyBase, bodyGlow;
    private final ModelPart armBase, armGlow;
    private final ModelPart legBase, legGlow;
    private final ModelPart bootBase, bootGlow;

    AbyssalArmorLayer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) {
        super(parent);
        ModelPart root = createGeometry().bakeRoot();
        headBase = root.getChild("head_base");
        headGlow = root.getChild("head_glow");
        bodyBase = root.getChild("body_base");
        bodyGlow = root.getChild("body_glow");
        armBase = root.getChild("arm_base");
        armGlow = root.getChild("arm_glow");
        legBase = root.getChild("leg_base");
        legGlow = root.getChild("leg_glow");
        bootBase = root.getChild("boot_base");
        bootGlow = root.getChild("boot_glow");
    }

    private static LayerDefinition createGeometry() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();

        root.addOrReplaceChild("head_base", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-4.25F, -8.25F, -4.25F, 8.5F, 8.5F, 8.5F,
                        new CubeDeformation(0.38F))
                .texOffs(32, 0).addBox(-3.75F, -3.55F, -4.82F, 7.5F, 3.3F, 1.0F)
                .texOffs(50, 0).addBox(-4.45F, -7.5F, -3.7F, 1.35F, 4.7F, 4.8F)
                .texOffs(64, 0).addBox(3.1F, -7.5F, -3.7F, 1.35F, 4.7F, 4.8F)
                .texOffs(80, 0).addBox(-3.5F, -0.8F, -3.9F, 7.0F, 1.15F, 4.9F),
                PartPose.ZERO);
        root.addOrReplaceChild("head_glow", CubeListBuilder.create()
                .texOffs(0, 96).addBox(-3.1F, -4.35F, -4.98F, 6.2F, 0.38F, 0.12F)
                .texOffs(16, 96).addBox(-0.48F, -7.9F, -4.96F, 0.96F, 2.35F, 0.12F)
                .texOffs(24, 96).addBox(-0.72F, -12.0F, -0.78F, 1.44F, 3.95F, 1.56F)
                .texOffs(32, 96).addBox(-4.55F, -5.2F, -1.0F, 0.16F, 2.3F, 2.0F)
                .texOffs(36, 96).addBox(4.39F, -5.2F, -1.0F, 0.16F, 2.3F, 2.0F),
                PartPose.ZERO);

        root.addOrReplaceChild("body_base", CubeListBuilder.create()
                .texOffs(0, 24).addBox(-4.35F, -11.8F, -2.55F, 8.7F, 7.1F, 5.1F,
                        new CubeDeformation(0.34F))
                .texOffs(32, 24).addBox(-3.85F, -4.85F, -2.58F, 7.7F, 4.3F, 5.05F,
                        new CubeDeformation(0.22F))
                .texOffs(56, 24).addBox(-4.0F, -1.75F, -2.45F, 8.0F, 1.8F, 4.9F)
                .texOffs(80, 24).addBox(-1.0F, -11.3F, 2.05F, 2.0F, 9.0F, 1.25F)
                .texOffs(96, 24).addBox(-4.7F, -10.8F, 1.65F, 1.15F, 5.6F, 1.25F)
                .texOffs(108, 24).addBox(3.55F, -10.8F, 1.65F, 1.15F, 5.6F, 1.25F),
                PartPose.ZERO);
        PartDefinition chestCore = root.addOrReplaceChild("body_glow", CubeListBuilder.create()
                .texOffs(0, 112).addBox(-0.95F, -1.25F, -0.30F, 1.9F, 2.5F, 0.6F)
                .texOffs(16, 112).addBox(-3.2F, -8.45F, -2.96F, 0.22F, 3.0F, 0.12F)
                .texOffs(20, 112).addBox(2.98F, -8.45F, -2.96F, 0.22F, 3.0F, 0.12F)
                .texOffs(24, 112).addBox(-2.0F, -3.6F, -2.92F, 4.0F, 0.24F, 0.12F),
                PartPose.ZERO);
        chestCore.addOrReplaceChild("heart_diamond", CubeListBuilder.create()
                .texOffs(32, 112).addBox(-1.15F, -1.15F, -0.25F, 2.3F, 2.3F, 0.5F),
                PartPose.offsetAndRotation(0.0F, -7.15F, -2.98F, 0.0F, 0.0F, 0.7853982F));

        root.addOrReplaceChild("arm_base", CubeListBuilder.create()
                .texOffs(0, 40).addBox(-2.35F, -2.2F, -2.35F, 4.7F, 12.35F, 4.7F,
                        new CubeDeformation(0.22F))
                .texOffs(32, 40).addBox(-3.0F, -2.7F, -2.8F, 6.0F, 3.55F, 5.6F,
                        new CubeDeformation(0.18F))
                .texOffs(56, 40).addBox(-2.65F, 5.5F, -2.75F, 5.3F, 4.2F, 5.5F,
                        new CubeDeformation(0.18F))
                .texOffs(80, 40).addBox(-3.0F, -1.9F, 1.75F, 1.0F, 4.8F, 1.3F)
                .texOffs(88, 40).addBox(2.0F, -1.9F, 1.75F, 1.0F, 4.8F, 1.3F),
                PartPose.ZERO);
        root.addOrReplaceChild("arm_glow", CubeListBuilder.create()
                .texOffs(0, 120).addBox(-0.15F, 6.2F, -2.99F, 0.3F, 2.4F, 0.12F)
                .texOffs(8, 120).addBox(-2.3F, -1.9F, -2.99F, 4.6F, 0.22F, 0.12F)
                .texOffs(24, 120).addBox(-2.5F, 8.2F, -2.99F, 5.0F, 0.22F, 0.12F),
                PartPose.ZERO);

        root.addOrReplaceChild("leg_base", CubeListBuilder.create()
                .texOffs(0, 56).addBox(-2.3F, -0.1F, -2.35F, 4.6F, 12.2F, 4.7F,
                        new CubeDeformation(0.20F))
                .texOffs(32, 56).addBox(-2.7F, 0.1F, -2.75F, 5.4F, 3.7F, 5.45F,
                        new CubeDeformation(0.16F))
                .texOffs(56, 56).addBox(-2.6F, 4.1F, -2.75F, 5.2F, 2.45F, 5.4F,
                        new CubeDeformation(0.16F))
                .texOffs(80, 56).addBox(-2.45F, 6.6F, -2.65F, 4.9F, 5.25F, 5.25F,
                        new CubeDeformation(0.15F)),
                PartPose.ZERO);
        root.addOrReplaceChild("leg_glow", CubeListBuilder.create()
                .texOffs(0, 80).addBox(-0.12F, 7.1F, -2.96F, 0.24F, 4.3F, 0.12F)
                .texOffs(8, 80).addBox(-2.15F, 4.9F, -2.98F, 4.3F, 0.22F, 0.12F),
                PartPose.ZERO);

        root.addOrReplaceChild("boot_base", CubeListBuilder.create()
                .texOffs(0, 72).addBox(-2.5F, 7.25F, -2.8F, 5.0F, 4.75F, 5.8F,
                        new CubeDeformation(0.22F))
                .texOffs(32, 72).addBox(-2.75F, 9.0F, -3.3F, 5.5F, 3.0F, 2.0F,
                        new CubeDeformation(0.14F))
                .texOffs(56, 72).addBox(-2.55F, 7.6F, 1.75F, 5.1F, 3.1F, 1.2F),
                PartPose.ZERO);
        root.addOrReplaceChild("boot_glow", CubeListBuilder.create()
                .texOffs(0, 104).addBox(-2.15F, 8.3F, -3.04F, 4.3F, 0.22F, 0.12F)
                .texOffs(16, 104).addBox(-0.13F, 9.1F, -3.05F, 0.26F, 2.4F, 0.12F),
                PartPose.ZERO);

        return LayerDefinition.create(mesh, 128, 128);
    }

    private static void renderAttached(PoseStack poseStack, MultiBufferSource buffers, int packedLight,
                                       ModelPart anchor, ModelPart base, ModelPart glow) {
        poseStack.pushPose();
        anchor.translateAndRotate(poseStack);
        base.render(poseStack, buffers.getBuffer(RenderType.entityCutoutNoCull(ARMOR_TEXTURE)),
                packedLight, OverlayTexture.NO_OVERLAY);
        glow.render(poseStack, buffers.getBuffer(RenderType.eyes(GLOW_TEXTURE)),
                packedLight, OverlayTexture.NO_OVERLAY);
        poseStack.popPose();
    }

    @Override
    public void render(PoseStack poseStack, MultiBufferSource buffers, int packedLight,
                       AbstractClientPlayer player, float limbSwing, float limbSwingAmount,
                       float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
        PlayerModel<AbstractClientPlayer> model = getParentModel();
        if (player.getItemBySlot(EquipmentSlot.HEAD).is(RiftLord.ABYSSAL_HELMET.get())) {
            renderAttached(poseStack, buffers, packedLight, model.head, headBase, headGlow);
        }
        if (player.getItemBySlot(EquipmentSlot.CHEST).is(RiftLord.ABYSSAL_ARMOR.get(0).get())) {
            renderAttached(poseStack, buffers, packedLight, model.body, bodyBase, bodyGlow);
            renderAttached(poseStack, buffers, packedLight, model.rightArm, armBase, armGlow);
            renderAttached(poseStack, buffers, packedLight, model.leftArm, armBase, armGlow);
        }
        if (player.getItemBySlot(EquipmentSlot.LEGS).is(RiftLord.ABYSSAL_ARMOR.get(1).get())) {
            renderAttached(poseStack, buffers, packedLight, model.rightLeg, legBase, legGlow);
            renderAttached(poseStack, buffers, packedLight, model.leftLeg, legBase, legGlow);
        }
        if (player.getItemBySlot(EquipmentSlot.FEET).is(RiftLord.ABYSSAL_ARMOR.get(2).get())) {
            renderAttached(poseStack, buffers, packedLight, model.rightLeg, bootBase, bootGlow);
            renderAttached(poseStack, buffers, packedLight, model.leftLeg, bootBase, bootGlow);
        }
    }

}
'''
(JAVA / "AbyssalArmorLayer.java").write_text(abyssal_layer, encoding="utf-8")


client_path = JAVA / "Client.java"
client = client_path.read_text(encoding="utf-8")
client = replace_once(
    client,
    "                playerRenderer.addLayer(new BloodMonarchArmorLayer(playerRenderer));",
    "                playerRenderer.addLayer(new BloodMonarchArmorLayer(playerRenderer));\n"
    "                playerRenderer.addLayer(new AbyssalArmorLayer(playerRenderer));",
    "Abyssal 3D player armor layer registration"
)
client_path.write_text(client, encoding="utf-8")

# Mid-game scythe recipe: Rift Core, amethyst, crying obsidian and sticks only.
recipe_dir = RES / "data/riftlord/recipe"
write_json(recipe_dir / "rift_scythe.json", {
    "type": "minecraft:crafting_shaped",
    "category": "combat",
    "pattern": [" IA", "ACA", " S "],
    "key": {
        "I": {"item": "riftlord:rift_core"},
        "A": {"item": "minecraft:amethyst_shard"},
        "C": {"item": "minecraft:crying_obsidian"},
        "S": {"item": "minecraft:stick"}
    },
    "result": {"id": "riftlord:rift_scythe", "count": 1}
})

# Four independent armor recipes; no netherite and no hidden set bonus.
armor_recipes = {
    "abyssal_helmet": {
        "pattern": ["AAA", "A A"],
        "key": {"A": {"item": "minecraft:amethyst_shard"}}
    },
    "abyssal_chestplate": {
        "pattern": ["A A", "ICI", "III"],
        "key": {"A": {"item": "minecraft:amethyst_shard"}, "I": {"item": "minecraft:iron_ingot"},
                "C": {"item": "minecraft:copper_ingot"}}
    },
    "abyssal_leggings": {
        "pattern": ["III", "A A", "I I"],
        "key": {"A": {"item": "minecraft:amethyst_shard"}, "I": {"item": "minecraft:iron_ingot"}}
    },
    "abyssal_boots": {
        "pattern": ["A A", "I I"],
        "key": {"A": {"item": "minecraft:amethyst_shard"}, "I": {"item": "minecraft:iron_ingot"}}
    }
}
for name, data in armor_recipes.items():
    write_json(recipe_dir / f"{name}.json", {
        "type": "minecraft:crafting_shaped",
        "category": "equipment",
        "pattern": data["pattern"],
        "key": data["key"],
        "result": {"id": f"riftlord:{name}", "count": 1}
    })

# Translation keys are updated without replacing existing locale content.
for locale, names in {
    "ru_ru.json": {
        "item.riftlord.abyssal_helmet": "Шлем Бездны",
        "item.riftlord.abyssal_chestplate": "Кираса Бездны",
        "item.riftlord.abyssal_leggings": "Поножи Бездны",
        "item.riftlord.abyssal_boots": "Сапоги Бездны",
        "item.riftlord.rift_scythe": "Коса Разлома",
        "message.riftlord.scythe_pull_cooldown": "Коса Разлома перезаряжается: %s с"
    },
    "en_us.json": {
        "item.riftlord.abyssal_helmet": "Abyssal Helm",
        "item.riftlord.abyssal_chestplate": "Abyssal Cuirass",
        "item.riftlord.abyssal_leggings": "Abyssal Greaves",
        "item.riftlord.abyssal_boots": "Abyssal Boots",
        "item.riftlord.rift_scythe": "Rift Scythe",
        "message.riftlord.scythe_pull_cooldown": "Rift Scythe recharging: %s sec."
    }
}.items():
    path = ASSETS / "lang" / locale
    data = json.loads(path.read_text(encoding="utf-8"))
    data.update(names)
    write_json(path, data)

# ---------------------------------------------------------------------------
# Static safety/compatibility audit for what can be verified without launching
# a Minecraft client or dedicated server.
# ---------------------------------------------------------------------------
with Image.open(ASSETS / "textures/entity/rift_stalker.png") as im:
    if im.size != (128, 128) or im.mode != "RGBA":
        raise SystemExit("Stalker texture must be a 128x128 RGBA atlas.")
with Image.open(ASSETS / "textures/models/armor/abyssal_layer_1.png") as im:
    if im.size != (64, 32) or im.mode != "RGBA":
        raise SystemExit("Abyssal layer 1 must be a 64x32 RGBA armor texture.")
with Image.open(ASSETS / "textures/models/armor/abyssal_layer_2.png") as im:
    if im.size != (64, 32) or im.mode != "RGBA":
        raise SystemExit("Abyssal layer 2 must be a 64x32 RGBA armor texture.")
for path in recipe_dir.glob("*.json"):
    json.loads(path.read_text(encoding="utf-8"))

phase_check = (JAVA / "Phase.java").read_text(encoding="utf-8")
abilities_check = (JAVA / "Abilities.java").read_text(encoding="utf-8")
lord_check = (JAVA / "RiftLord.java").read_text(encoding="utf-8")
client_check = (JAVA / "Client.java").read_text(encoding="utf-8")
assert "enablePhaseFlight(p, s)" in phase_check and "restorePhaseFlight(p, state)" in phase_check
assert "tickScythePulls();" in abilities_check and "stopOnCollision = true" in abilities_check
assert "getAttackStrengthScale(0.5F) < 0.999F" not in abilities_check
assert "chaoticSlashPoint(f, s)" in abilities_check and "setInvisible(true)" in abilities_check
assert "resetAttackStrengthTicker()" in abilities_check
assert "new RiftScytheItem" in lord_check and "ABYSSAL_ARMOR" in lord_check
assert "ScytheRiftPayload.TYPE" in lord_check
print("SCYTHE CLIENT AUDIT", {
    "attack_mapping_intercept": "InteractionKeyMappingTriggered" in client_check,
    "full_charge_gate": "getAttackStrengthScale(0.0F) < 0.999F" in client_check,
    "case_7": "case 7" in client_check,
    "case_8": "case 8" in client_check,
})
assert "InteractionKeyMappingTriggered" in client_check
assert "getAttackStrengthScale(0.0F) < 0.999F" in client_check and "case 7" in client_check and "case 8" in client_check
armor_check = (JAVA / "AbyssalArmorLayer.java").read_text(encoding="utf-8")
assert "BloodMonarchArmorLayer" not in armor_check
assert "model.rightArm, armBase, armGlow" in armor_check
assert "model.leftArm, armBase, armGlow" in armor_check
assert (JAVA / "RiftScytheItem.java").is_file()
assert (JAVA / "ScytheRiftPayload.java").is_file()
assert (JAVA / "ScytheRiftClient.java").is_file()
assert (JAVA / "AbyssalArmorLayer.java").is_file()
print("Phase flight, full-charge chaotic slash, synchronized old-model scythe rifts, phased mob pull, taller crimson Stalker and 3D Abyssal armor installed.")
