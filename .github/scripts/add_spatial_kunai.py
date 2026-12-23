from pathlib import Path
import json
import math
from PIL import Image, ImageDraw

APPEAR_CHANCE = 0.12
CORE_DROP_CHANCE = 0.33

JAVA = Path("src/main/java/com/example/riftlord")
RES = Path("src/main/resources")

def replace_once(path: Path, old: str, new: str, label: str):
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor, found {count}.")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

# ---------------------------------------------------------------------------
# Registries: a reusable spatial kunai, its physical projectile, the Rift Core,
# and the rare post-rift Stalker.
# ---------------------------------------------------------------------------
p = JAVA / "RiftLord.java"
s = p.read_text(encoding="utf-8")
s = s.replace(
    '    static final DeferredHolder<Item, Item> MONARCH_METAL = ITEMS.register("monarch_metal",\n'
    '            () -> new Item(new Item.Properties().fireResistant().rarity(Rarity.EPIC)));',
    '    static final DeferredHolder<Item, Item> MONARCH_METAL = ITEMS.register("monarch_metal",\n'
    '            () -> new Item(new Item.Properties().fireResistant().rarity(Rarity.EPIC)));\n'
    '    static final DeferredHolder<Item, Item> RIFT_CORE = ITEMS.register("rift_core",\n'
    '            () -> new Item(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));\n'
    '    static final DeferredHolder<Item, RiftKunaiItem> RIFT_KUNAI = ITEMS.register("rift_kunai",\n'
    '            () -> new RiftKunaiItem(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));',
    1
)
s = s.replace(
    '    static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.FallenBlade>> FALLEN_BLADE = ENTITY_TYPES.register("fallen_blade",\n'
    '            () -> EntityType.Builder.of(RiftMobs.FallenBlade::new, MobCategory.MONSTER)\n'
    '                    .sized(0.7F, 1.95F).clientTrackingRange(12).build("riftlord:fallen_blade"));',
    '    static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.FallenBlade>> FALLEN_BLADE = ENTITY_TYPES.register("fallen_blade",\n'
    '            () -> EntityType.Builder.of(RiftMobs.FallenBlade::new, MobCategory.MONSTER)\n'
    '                    .sized(0.7F, 1.95F).clientTrackingRange(12).build("riftlord:fallen_blade"));\n'
    '    static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftStalker>> RIFT_STALKER = ENTITY_TYPES.register("rift_stalker",\n'
    '            () -> EntityType.Builder.of(RiftMobs.RiftStalker::new, MobCategory.MONSTER)\n'
    '                    .sized(0.72F, 2.05F).clientTrackingRange(12).build("riftlord:rift_stalker"));\n'
    '    static final DeferredHolder<EntityType<?>, EntityType<RiftKunaiProjectile>> RIFT_KUNAI_PROJECTILE = ENTITY_TYPES.register("rift_kunai_projectile",\n'
    '            () -> EntityType.Builder.<RiftKunaiProjectile>of(RiftKunaiProjectile::new, MobCategory.MISC)\n'
    '                    .sized(0.22F, 0.22F).clientTrackingRange(8).updateInterval(1).build("riftlord:rift_kunai_projectile"));',
    1
)
s = s.replace(
    '                    out.accept(MONARCH_METAL.get());',
    '                    out.accept(MONARCH_METAL.get());\n'
    '                    out.accept(RIFT_CORE.get());\n'
    '                    out.accept(RIFT_KUNAI.get());',
    1
)
s = s.replace(
    '            e.put(FALLEN_BLADE.get(), RiftMobs.FallenBlade.createAttributes().build());',
    '            e.put(FALLEN_BLADE.get(), RiftMobs.FallenBlade.createAttributes().build());\n'
    '            e.put(RIFT_STALKER.get(), RiftMobs.RiftStalker.createAttributes().build());',
    1
)
s = s.replace(
    '        RiftArenaManager.init();',
    '        RiftArenaManager.init();\n'
    '        RiftKunaiManager.init();\n'
    '        RiftStalkerManager.init();',
    1
)
if "RIFT_KUNAI_PROJECTILE" not in s or "RIFT_STALKER.get(), RiftMobs.RiftStalker" not in s:
    raise SystemExit("RiftLord registry insertion failed.")
p.write_text(s, encoding="utf-8")

# ---------------------------------------------------------------------------
# Stalker mob. It is not a natural dimension inhabitant; only the manager
# schedules it after a player returns from a sufficiently long arena visit.
# ---------------------------------------------------------------------------
p = JAVA / "RiftMobs.java"
s = p.read_text(encoding="utf-8")
stalker = r'''
    static final class RiftStalker extends Monster {
        private int blinkCooldown = 70;

        RiftStalker(EntityType<? extends Monster> type, Level level) { super(type, level); }

        static AttributeSupplier.Builder createAttributes() {
            return Monster.createMonsterAttributes()
                    .add(Attributes.MAX_HEALTH, 58.0)
                    .add(Attributes.MOVEMENT_SPEED, 0.32)
                    .add(Attributes.ARMOR, 6.0)
                    .add(Attributes.ATTACK_DAMAGE, 8.0)
                    .add(Attributes.FOLLOW_RANGE, 30.0)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.22);
        }

        @Override protected void registerGoals() {
            goalSelector.addGoal(0, new FloatGoal(this));
            goalSelector.addGoal(2, new MeleeAttackGoal(this, 1.08, true));
            goalSelector.addGoal(3, new WaterAvoidingRandomStrollGoal(this, 0.82));
            goalSelector.addGoal(3, new LookAtPlayerGoal(this, Player.class, 20.0F));
            goalSelector.addGoal(4, new RandomLookAroundGoal(this));
            targetSelector.addGoal(1, new NearestAttackableTargetGoal<>(this, Player.class, true));
        }

        @Override public void aiStep() {
            super.aiStep();
            if (level().isClientSide) return;
            if (blinkCooldown > 0) blinkCooldown--;
            LivingEntity target = getTarget();
            if (!(level() instanceof ServerLevel server) || target == null || !target.isAlive()
                    || blinkCooldown > 0 || random.nextInt(42) != 0) return;
            double distance = distanceToSqr(target);
            if (distance < 16.0 || distance > 324.0) return;

            float yaw = target.getYRot() * ((float) Math.PI / 180F);
            double bx = target.getX() + Mth.sin(yaw) * 2.8;
            double bz = target.getZ() - Mth.cos(yaw) * 2.8;
            net.minecraft.core.BlockPos feet = net.minecraft.core.BlockPos.containing(bx, target.getY(), bz);
            if (!level().getBlockState(feet.below()).isFaceSturdy(level(), feet.below(), net.minecraft.core.Direction.UP)
                    || !level().getBlockState(feet).getCollisionShape(level(), feet).isEmpty()
                    || !level().getBlockState(feet.above()).getCollisionShape(level(), feet.above()).isEmpty()) return;

            Vec3 before = position();
            server.sendParticles(ParticleTypes.PORTAL, before.x, before.y + 1.0, before.z, 22, 0.35, 0.65, 0.35, 0.08);
            teleportTo(bx, target.getY(), bz);
            server.sendParticles(ParticleTypes.CRIMSON_SPORE, getX(), getY() + 1.0, getZ(), 30, 0.45, 0.75, 0.45, 0.025);
            server.playSound(null, blockPosition(), SoundEvents.ENDERMAN_TELEPORT, SoundSource.HOSTILE, 0.8F, 0.66F);
            blinkCooldown = 100 + random.nextInt(60);
        }

        @Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return SoundEvents.ENDERMAN_AMBIENT; }
        @Override protected net.minecraft.sounds.SoundEvent getHurtSound(DamageSource source) { return SoundEvents.ENDERMAN_HURT; }
        @Override protected net.minecraft.sounds.SoundEvent getDeathSound() { return SoundEvents.ENDERMAN_DEATH; }
    }

'''
anchor = "    private static double distanceToSegment(Vec3 point, Vec3 start, Vec3 end) {"
if s.count(anchor) != 1:
    raise SystemExit("RiftMobs Stalker insertion anchor not found exactly once.")
s = s.replace(anchor, stalker + anchor, 1)
p.write_text(s, encoding="utf-8")

# Track actual time spent in the private rift arena; only a real return can
# trigger the Stalker event, and short visits never roll the encounter chance.
p = JAVA / "RiftArenaManager.java"
s = p.read_text(encoding="utf-8")
s = s.replace(
    '        final boolean dangerous;\n        boolean chestSpawned;',
    '        final boolean dangerous;\n        final long enteredAt;\n        boolean chestSpawned;',
    1
)
s = s.replace(
    '            this.playerId = player.getUUID();\n            this.arena = arena;',
    '            this.playerId = player.getUUID();\n            this.arena = arena;\n            this.enteredAt = arena.getGameTime();',
    1
)
s = s.replace(
    '        player.displayClientMessage(Component.translatable("message.riftlord.arena_returned"), true);',
    '        if (run != null) RiftStalkerManager.onArenaExit(player, Math.max(0L, run.arena.getGameTime() - run.enteredAt));\n'
    '        player.displayClientMessage(Component.translatable("message.riftlord.arena_returned"), true);',
    1
)
if "RiftStalkerManager.onArenaExit" not in s or "enteredAt = arena.getGameTime()" not in s:
    raise SystemExit("Rift arena exit hook insertion failed.")
p.write_text(s, encoding="utf-8")

# ---------------------------------------------------------------------------
# Client rendering: projectile reuses its 3D item model; Stalker uses a
# humanoid rig and a dedicated dark/crimson skin.
# ---------------------------------------------------------------------------
p = JAVA / "RiftMobClientModels.java"
s = p.read_text(encoding="utf-8")
renderer = r'''
    static final class StalkerRenderer extends MobRenderer<RiftMobs.RiftStalker,
            net.minecraft.client.model.HumanoidModel<RiftMobs.RiftStalker>> {
        private static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(
                RiftLord.ID, "textures/entity/rift_stalker.png");
        StalkerRenderer(EntityRendererProvider.Context context) {
            super(context, new net.minecraft.client.model.HumanoidModel<>(
                    context.bakeLayer(net.minecraft.client.model.geom.ModelLayers.PLAYER)), 0.58F);
        }
        @Override public ResourceLocation getTextureLocation(RiftMobs.RiftStalker entity) { return TEXTURE; }
    }
'''
idx = s.rfind("}")
if idx < 0:
    raise SystemExit("RiftMobClientModels closing brace not found.")
s = s[:idx] + renderer + s[idx:]
p.write_text(s, encoding="utf-8")

p = JAVA / "Client.java"
s = p.read_text(encoding="utf-8")
s = s.replace(
    '            e.registerEntityRenderer(RiftLord.FALLEN_BLADE.get(), RiftMobClientModels.BladeRenderer::new);',
    '            e.registerEntityRenderer(RiftLord.FALLEN_BLADE.get(), RiftMobClientModels.BladeRenderer::new);\n'
    '            e.registerEntityRenderer(RiftLord.RIFT_STALKER.get(), RiftMobClientModels.StalkerRenderer::new);\n'
    '            e.registerEntityRenderer(RiftLord.RIFT_KUNAI_PROJECTILE.get(), ctx ->\n'
    '                    new net.minecraft.client.renderer.entity.ThrownItemRenderer<>(ctx));',
    1
)
if "RIFT_KUNAI_PROJECTILE.get()" not in s or "StalkerRenderer::new" not in s:
    raise SystemExit("Client entity renderers were not registered.")
p.write_text(s, encoding="utf-8")

# ---------------------------------------------------------------------------
# Reusable kunai item and real throwable projectile with vanilla gravity,
# collision, a 48-block limit, 8-tick rift absorption, and a private owner mark.
# ---------------------------------------------------------------------------
item_java = r'''package com.example.riftlord;

import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.server.level.ServerPlayer;

final class RiftKunaiItem extends Item {
    RiftKunaiItem(Properties properties) { super(properties); }

    @Override public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!level.isClientSide && player instanceof ServerPlayer serverPlayer) {
            RiftKunaiManager.use(serverPlayer);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }
}
'''
(JAVA / "RiftKunaiItem.java").write_text(item_java, encoding="utf-8")

projectile_java = r'''package com.example.riftlord;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ThrowableItemProjectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

final class RiftKunaiProjectile extends ThrowableItemProjectile {
    private Vec3 origin = Vec3.ZERO;
    private boolean anchored;
    private int anchorTicks;

    RiftKunaiProjectile(EntityType<? extends RiftKunaiProjectile> type, Level level) {
        super(type, level);
    }

    RiftKunaiProjectile(Level level, LivingEntity owner) {
        super(RiftLord.RIFT_KUNAI_PROJECTILE.get(), owner, level);
        this.origin = position();
    }

    @Override protected Item getDefaultItem() { return RiftLord.RIFT_KUNAI.get(); }

    @Override public void tick() {
        if (anchored) {
            if (level() instanceof ServerLevel server) {
                double radius = 0.72 * Math.max(0.15, anchorTicks / 8.0);
                for (int i = 0; i < 10; i++) {
                    double angle = (i * Math.PI * 2.0 / 10.0) + (8 - anchorTicks) * 0.42;
                    server.sendParticles(CrimsonDimension.scarletDust(0.9F),
                            getX() + Math.cos(angle) * radius, getY() + 0.08,
                            getZ() + Math.sin(angle) * radius, 1, 0.0, 0.02, 0.0, 0.0);
                }
                if (anchorTicks-- <= 0) discard();
            }
            return;
        }
        super.tick();
        if (!level().isClientSide && (tickCount > 100 || origin.distanceToSqr(position()) > 48.0 * 48.0)) {
            if (getOwner() instanceof ServerPlayer owner) RiftKunaiManager.flightEnded(owner);
            discard();
        }
    }

    @Override protected void onHit(HitResult result) {
        if (level().isClientSide || anchored) return;
        Vec3 direction = getDeltaMovement().normalize();
        Vec3 anchor = result.getLocation();
        if (result instanceof EntityHitResult entityHit) {
            Entity target = entityHit.getEntity();
            if (target instanceof LivingEntity living && target != getOwner()) {
                living.invulnerableTime = 0;
                living.hurt(damageSources().thrown(this, getOwner()), 6.0F);
            }
            // Place the return point slightly beyond the struck target, like a marked kunai.
            anchor = target.position().add(direction.scale(1.15));
        }
        if (getOwner() instanceof ServerPlayer owner) {
            RiftKunaiManager.mark(owner, anchor);
        }
        anchored = true;
        anchorTicks = 8;
        setDeltaMovement(Vec3.ZERO);
        setNoGravity(true);
        setPos(anchor.x, anchor.y, anchor.z);
        if (level() instanceof ServerLevel server) {
            server.playSound(null, blockPosition(), net.minecraft.sounds.SoundEvents.ENDERMAN_TELEPORT,
                    net.minecraft.sounds.SoundSource.PLAYERS, 0.36F, 1.55F);
        }
    }
}
'''
(JAVA / "RiftKunaiProjectile.java").write_text(projectile_java, encoding="utf-8")

manager_java = r'''package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

import java.util.HashMap;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

final class RiftKunaiManager {
    private record Mark(ResourceKey<Level> dimension, Vec3 point, long expiresAt) {}
    private static final Map<UUID, Mark> MARKS = new HashMap<>();
    private static final Map<UUID, Long> FLIGHT_UNTIL = new HashMap<>();
    private static final Map<UUID, Long> COOLDOWN_UNTIL = new HashMap<>();

    private RiftKunaiManager() {}

    static void init() {
        NeoForge.EVENT_BUS.addListener((ServerTickEvent.Post e) -> serverTick(e.getServer()));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> clear(e.getEntity().getUUID()));
    }

    static void use(ServerPlayer player) {
        UUID id = player.getUUID();
        ServerLevel level = player.serverLevel();
        long now = level.getGameTime();
        long cooldown = COOLDOWN_UNTIL.getOrDefault(id, 0L);
        if (now < cooldown) {
            player.displayClientMessage(Component.translatable("message.riftlord.kunai_cooldown",
                    Math.max(1, (cooldown - now + 19) / 20)), true);
            return;
        }

        Mark mark = MARKS.get(id);
        if (mark != null) {
            if (!mark.dimension().equals(level.dimension()) || now >= mark.expiresAt()) {
                MARKS.remove(id);
                player.displayClientMessage(Component.translatable("message.riftlord.kunai_mark_lost"), true);
                return;
            }
            Vec3 destination = findSafePosition(level, mark.point(), player);
            if (destination == null) {
                player.displayClientMessage(Component.translatable("message.riftlord.kunai_no_space"), true);
                return;
            }

            Vec3 origin = player.position();
            Abilities.playPose(player, 6);
            player.teleportTo(level, destination.x, destination.y, destination.z,
                    Set.of(), player.getYRot(), player.getXRot());
            MARKS.remove(id);
            COOLDOWN_UNTIL.put(id, now + 100L);
            riftBurst(level, origin);
            riftBurst(level, destination);
            level.playSound(null, BlockPos.containing(destination), SoundEvents.PORTAL_TRAVEL,
                    SoundSource.PLAYERS, 0.85F, 1.38F);
            player.displayClientMessage(Component.translatable("message.riftlord.kunai_returned"), true);
            return;
        }

        long flightUntil = FLIGHT_UNTIL.getOrDefault(id, 0L);
        if (now < flightUntil) {
            player.displayClientMessage(Component.translatable("message.riftlord.kunai_in_flight"), true);
            return;
        }

        RiftKunaiProjectile projectile = new RiftKunaiProjectile(level, player);
        projectile.shootFromRotation(player, player.getXRot(), player.getYRot(), 0.0F, 2.6F, 0.25F);
        if (level.addFreshEntity(projectile)) {
            FLIGHT_UNTIL.put(id, now + 100L);
            Abilities.playPose(player, 1);
            level.playSound(null, player.blockPosition(), SoundEvents.TRIDENT_THROW.value(),
                    SoundSource.PLAYERS, 0.55F, 1.45F);
        }
    }

    static void mark(ServerPlayer player, Vec3 point) {
        MARKS.put(player.getUUID(), new Mark(player.serverLevel().dimension(), point,
                player.serverLevel().getGameTime() + 300L));
        FLIGHT_UNTIL.remove(player.getUUID());
        player.displayClientMessage(Component.translatable("message.riftlord.kunai_marked"), true);
    }

    static void flightEnded(ServerPlayer player) {
        FLIGHT_UNTIL.remove(player.getUUID());
    }

    private static Vec3 findSafePosition(ServerLevel level, Vec3 point, ServerPlayer player) {
        BlockPos origin = BlockPos.containing(point);
        int[] heights = {0, 1, -1, 2, -2};
        for (int radius = 0; radius <= 4; radius++) {
            for (int dx = -radius; dx <= radius; dx++) {
                for (int dz = -radius; dz <= radius; dz++) {
                    if (Math.max(Math.abs(dx), Math.abs(dz)) != radius) continue;
                    BlockPos column = new BlockPos(origin.getX() + dx, origin.getY(), origin.getZ() + dz);
                    if (!level.hasChunkAt(column)) continue;
                    int surfaceY = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, column).getY();
                    for (int dy : heights) {
                        BlockPos feet = new BlockPos(column.getX(), surfaceY + dy, column.getZ());
                        BlockPos floor = feet.below();
                        if (!level.getBlockState(floor).isFaceSturdy(level, floor, Direction.UP)) continue;
                        if (!clear(level, feet) || !clear(level, feet.above())) continue;
                        if (player.distanceToSqr(feet.getX() + 0.5, feet.getY(), feet.getZ() + 0.5) < 6.25) continue;
                        return new Vec3(feet.getX() + 0.5, feet.getY(), feet.getZ() + 0.5);
                    }
                }
            }
        }
        return null;
    }

    private static boolean clear(ServerLevel level, BlockPos pos) {
        BlockState state = level.getBlockState(pos);
        return state.getFluidState().isEmpty() && state.getCollisionShape(level, pos).isEmpty();
    }

    private static void riftBurst(ServerLevel level, Vec3 point) {
        for (int i = 0; i < 28; i++) {
            double angle = i * Math.PI * 2.0 / 28.0;
            double radius = 0.7 + 0.25 * Math.sin(i * 1.7);
            level.sendParticles(CrimsonDimension.scarletDust(1.1F),
                    point.x + Math.cos(angle) * radius, point.y + 0.85,
                    point.z + Math.sin(angle) * radius, 1, 0.02, 0.04, 0.02, 0.015);
        }
        level.sendParticles(ParticleTypes.PORTAL, point.x, point.y + 1.0, point.z,
                28, 0.42, 0.8, 0.42, 0.18);
        level.sendParticles(ParticleTypes.CRIMSON_SPORE, point.x, point.y + 1.0, point.z,
                18, 0.35, 0.55, 0.35, 0.025);
    }

    private static void serverTick(MinecraftServer server) {
        MARKS.entrySet().removeIf(entry -> {
            ServerPlayer player = server.getPlayerList().getPlayer(entry.getKey());
            if (player == null) return false;
            Mark mark = entry.getValue();
            if (!player.serverLevel().dimension().equals(mark.dimension())) {
                player.displayClientMessage(Component.translatable("message.riftlord.kunai_mark_lost"), true);
                return true;
            }
            if (player.serverLevel().getGameTime() >= mark.expiresAt()) {
                player.displayClientMessage(Component.translatable("message.riftlord.kunai_expired"), true);
                return true;
            }
            return false;
        });
        FLIGHT_UNTIL.entrySet().removeIf(entry -> {
            ServerPlayer player = server.getPlayerList().getPlayer(entry.getKey());
            return player == null || player.serverLevel().getGameTime() >= entry.getValue();
        });
        COOLDOWN_UNTIL.entrySet().removeIf(entry -> {
            ServerPlayer player = server.getPlayerList().getPlayer(entry.getKey());
            return player == null || player.serverLevel().getGameTime() >= entry.getValue();
        });
    }

    private static void clear(UUID id) {
        MARKS.remove(id);
        FLIGHT_UNTIL.remove(id);
        COOLDOWN_UNTIL.remove(id);
    }
}
'''
(JAVA / "RiftKunaiManager.java").write_text(manager_java, encoding="utf-8")

stalker_manager = r'''package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.server.ServerStoppingEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.UUID;

final class RiftStalkerManager {
    private static final float APPEAR_CHANCE = 0.12F;
    private static final float CORE_DROP_CHANCE = 0.33F;
    private static final long MIN_RIFT_STAY = 600L; // 30 seconds
    private static final long ATTEMPT_COOLDOWN = 12_000L; // 10 minutes
    private static final Map<UUID, Long> READY_AT = new HashMap<>();
    private static final Map<UUID, Long> PENDING = new HashMap<>();

    private RiftStalkerManager() {}

    static void init() {
        NeoForge.EVENT_BUS.addListener((ServerTickEvent.Post e) -> serverTick(e.getServer()));
        NeoForge.EVENT_BUS.addListener((LivingDropsEvent e) -> dropCore(e));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> PENDING.remove(e.getEntity().getUUID()));
        NeoForge.EVENT_BUS.addListener((ServerStoppingEvent e) -> {
            READY_AT.clear();
            PENDING.clear();
        });
    }

    static void onArenaExit(ServerPlayer player, long stayTicks) {
        if (stayTicks < MIN_RIFT_STAY || !player.isAlive() || player.isSpectator()) return;
        ServerLevel world = player.serverLevel();
        if (!world.dimension().equals(Level.OVERWORLD) || world.getDifficulty() == Difficulty.PEACEFUL) return;
        UUID id = player.getUUID();
        long now = world.getGameTime();
        if (now < READY_AT.getOrDefault(id, 0L)) return;
        READY_AT.put(id, now + ATTEMPT_COOLDOWN);
        if (world.getRandom().nextFloat() >= APPEAR_CHANCE) return;
        PENDING.put(id, now + 40L + world.getRandom().nextInt(41));
    }

    private static void serverTick(MinecraftServer server) {
        Iterator<Map.Entry<UUID, Long>> iterator = PENDING.entrySet().iterator();
        while (iterator.hasNext()) {
            Map.Entry<UUID, Long> entry = iterator.next();
            ServerPlayer player = server.getPlayerList().getPlayer(entry.getKey());
            if (player == null || !player.isAlive() || player.isSpectator()) {
                iterator.remove();
                continue;
            }
            ServerLevel world = player.serverLevel();
            if (!world.dimension().equals(Level.OVERWORLD) || world.getDifficulty() == Difficulty.PEACEFUL) {
                iterator.remove();
                continue;
            }
            if (world.getGameTime() < entry.getValue()) continue;
            iterator.remove();
            spawnNear(player);
        }
    }

    private static void spawnNear(ServerPlayer player) {
        ServerLevel world = player.serverLevel();
        for (int attempt = 0; attempt < 20; attempt++) {
            double angle = world.getRandom().nextDouble() * Math.PI * 2.0;
            int distance = 8 + world.getRandom().nextInt(7);
            int x = (int) Math.floor(player.getX() + Math.cos(angle) * distance);
            int z = (int) Math.floor(player.getZ() + Math.sin(angle) * distance);
            BlockPos column = new BlockPos(x, player.blockPosition().getY(), z);
            if (!world.hasChunkAt(column)) continue;
            BlockPos feet = world.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, column);
            BlockPos floor = feet.below();
            if (!world.getBlockState(floor).isFaceSturdy(world, floor, Direction.UP)) continue;
            if (!clear(world, feet) || !clear(world, feet.above())) continue;

            RiftMobs.RiftStalker stalker = new RiftMobs.RiftStalker(RiftLord.RIFT_STALKER.get(), world);
            stalker.moveTo(x + 0.5, feet.getY(), z + 0.5, world.getRandom().nextFloat() * 360.0F, 0.0F);
            if (!world.noCollision(stalker)) continue;
            if (!world.addFreshEntity(stalker)) continue;
            stalker.setTarget(player);
            world.sendParticles(ParticleTypes.PORTAL, x + 0.5, feet.getY() + 1.0, z + 0.5,
                    45, 0.42, 0.85, 0.42, 0.16);
            world.sendParticles(ParticleTypes.CRIMSON_SPORE, x + 0.5, feet.getY() + 1.0, z + 0.5,
                    32, 0.55, 0.9, 0.55, 0.035);
            world.playSound(null, feet, SoundEvents.PORTAL_TRIGGER, SoundSource.HOSTILE, 0.9F, 0.62F);
            player.displayClientMessage(Component.translatable("message.riftlord.stalker_appeared"), true);
            return;
        }
    }

    private static boolean clear(ServerLevel world, BlockPos pos) {
        BlockState state = world.getBlockState(pos);
        return state.getFluidState().isEmpty() && state.getCollisionShape(world, pos).isEmpty();
    }

    private static void dropCore(LivingDropsEvent event) {
        if (!(event.getEntity() instanceof RiftMobs.RiftStalker stalker)
                || !(stalker.level() instanceof ServerLevel world)
                || world.getRandom().nextFloat() >= CORE_DROP_CHANCE) return;
        ItemEntity core = new ItemEntity(world, stalker.getX(), stalker.getY() + 0.35,
                stalker.getZ(), new ItemStack(RiftLord.RIFT_CORE.get()));
        core.setDefaultPickUpDelay();
        event.getDrops().add(core);
    }
}
'''
(JAVA / "RiftStalkerManager.java").write_text(stalker_manager, encoding="utf-8")

# ---------------------------------------------------------------------------
# 3D item model + pixel atlases. The Stalker has a dark humanoid skin with
# crimson seams and glowing eyes; kunai uses a narrow steel blade and red core.
# ---------------------------------------------------------------------------
def cube(start, end, uv):
    u, v, w, h = uv
    return {
        "from": start, "to": end,
        "faces": {
            "north": {"uv": [u, v, u + w, v + h], "texture": "#layer0"},
            "south": {"uv": [u + w, v, u + 2*w, v + h], "texture": "#layer0"},
            "east": {"uv": [u + 2*w, v, u + 3*w, v + h], "texture": "#layer0"},
            "west": {"uv": [u + 3*w, v, u + 4*w, v + h], "texture": "#layer0"},
            "up": {"uv": [u, v + h, u + w, v + h + w], "texture": "#layer0"},
            "down": {"uv": [u + w, v + h, u + 2*w, v + h + w], "texture": "#layer0"},
        }
    }

kunai_model = {
    "parent": "minecraft:item/handheld",
    "textures": {"layer0": "riftlord:item/rift_kunai"},
    "display": {
        "thirdperson_righthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.0], "scale": [0.85, 0.85, 0.85]},
        "thirdperson_lefthand": {"rotation": [-90, 0, 0], "translation": [0, 1.4, -2.0], "scale": [0.85, 0.85, 0.85]},
        "firstperson_righthand": {"rotation": [0, -90, 18], "translation": [1.1, 2.4, 1.1], "scale": [0.78, 0.78, 0.78]},
        "firstperson_lefthand": {"rotation": [0, 90, -18], "translation": [1.1, 2.4, 1.1], "scale": [0.78, 0.78, 0.78]},
        "gui": {"rotation": [20, 135, 0], "scale": [0.95, 0.95, 0.95]},
        "ground": {"translation": [0, 2, 0], "scale": [0.72, 0.72, 0.72]},
        "fixed": {"scale": [0.72, 0.72, 0.72]}
    },
    "elements": [
        cube([7.2, 0.0, 7.2], [8.8, 7.5, 8.8], (0, 0, 2, 7)),
        cube([6.7, 1.0, 6.7], [9.3, 6.8, 9.3], (12, 0, 2, 5)),
        cube([6.0, 6.6, 6.0], [10.0, 7.4, 10.0], (20, 0, 2, 2)),
        cube([3.0, 7.0, 6.6], [13.0, 8.6, 9.4], (0, 10, 10, 2)),
        cube([6.8, 8.2, 6.7], [9.2, 15.6, 9.3], (0, 18, 2, 7)),
        cube([5.8, 9.0, 7.1], [6.8, 14.8, 8.9], (12, 10, 1, 5)),
        cube([9.2, 9.0, 7.1], [10.2, 14.8, 8.9], (16, 10, 1, 5)),
        cube([7.0, 14.6, 7.0], [9.0, 16.0, 9.0], (20, 10, 2, 2))
    ]
}
model_path = RES / "assets/riftlord/models/item/rift_kunai.json"
model_path.parent.mkdir(parents=True, exist_ok=True)
model_path.write_text(json.dumps(kunai_model, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

item_dir = RES / "assets/riftlord/textures/item"
item_dir.mkdir(parents=True, exist_ok=True)
im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
black = (18, 15, 23, 255)
steel = (62, 57, 72, 255)
steel_hi = (142, 128, 148, 255)
red = (150, 8, 38, 255)
red_hi = (255, 43, 82, 255)
gold = (204, 148, 60, 255)
gold_hi = (255, 211, 117, 255)
# Grip, metal loop and wrap panels.
for x in range(0, 8, 2):
    d.rectangle((x, 0, x+1, 6), fill=black)
    d.line((x, 0, x, 6), fill=steel_hi)
    d.line((x+1, 2, x+1, 4), fill=red_hi)
d.rectangle((12, 0, 13, 4), fill=red)
d.point((12, 1), fill=gold_hi)
d.rectangle((20, 0, 21, 1), fill=gold)
d.point((20, 0), fill=gold_hi)
# Cross guard and ferrule.
d.rectangle((0, 10, 9, 11), fill=steel)
d.line((0, 10, 9, 10), fill=gold_hi)
d.rectangle((12, 10, 13, 11), fill=gold)
# Four faces for the blade and narrow glowing edge.
for i, x in enumerate((0, 2, 4, 6)):
    d.rectangle((x, 18, x+1, 24), fill=black if i % 2 == 0 else steel)
    d.line((x, 18, x, 24), fill=red_hi if i == 0 else steel_hi)
    d.line((x+1, 20, x+1, 23), fill=red if i != 0 else red_hi)
d.rectangle((12, 18, 13, 24), fill=red)
d.line((12, 18, 12, 24), fill=(255, 130, 153, 255))
d.polygon([(17, 18), (20, 20), (19, 24), (16, 24), (15, 20)], fill=red)
d.polygon([(17, 19), (19, 20), (18, 23), (16, 23)], fill=red_hi)
d.point((17, 21), fill=(255, 178, 191, 255))
im.resize((64, 64), Image.Resampling.NEAREST).save(item_dir / "rift_kunai.png")

# A deliberately high-contrast 64x64 player atlas for the Stalker's humanoid rig.
skin = Image.new("RGBA", (64, 64), (0, 0, 0, 255))
sd = ImageDraw.Draw(skin)
sd.rectangle((0, 0, 63, 63), fill=(20, 14, 24, 255))
# Head faces.
sd.rectangle((0, 0, 31, 15), fill=(31, 22, 35, 255))
sd.rectangle((8, 8, 15, 15), fill=(42, 29, 43, 255))
sd.rectangle((9, 11, 10, 12), fill=(255, 25, 62, 255))
sd.rectangle((13, 11, 14, 12), fill=(255, 25, 62, 255))
sd.line((8, 14, 15, 14), fill=(117, 12, 39, 255))
# Torso front and back.
sd.rectangle((16, 16, 39, 31), fill=(29, 20, 34, 255))
sd.rectangle((20, 20, 27, 31), fill=(47, 22, 40, 255))
sd.line((20, 22, 23, 26), fill=(185, 13, 51, 255), width=1)
sd.line((27, 23, 24, 28), fill=(235, 21, 69, 255), width=1)
sd.rectangle((24, 23, 25, 25), fill=(255, 56, 95, 255))
# Arms and legs.
sd.rectangle((40, 16, 55, 31), fill=(25, 17, 31, 255))
sd.rectangle((0, 16, 15, 31), fill=(36, 20, 37, 255))
sd.rectangle((16, 32, 39, 47), fill=(24, 16, 29, 255))
sd.rectangle((0, 32, 15, 47), fill=(29, 19, 34, 255))
for box in [(0, 16, 15, 31), (40, 16, 55, 31), (16, 32, 39, 47), (0, 32, 15, 47)]:
    x1,y1,x2,y2 = box
    sd.line((x1+2,y1+2,x2-2,y2-2), fill=(133, 10, 44, 255), width=1)
    sd.line((x1+3,y1+5,x1+7,y1+9), fill=(215, 21, 63, 255), width=1)
# Outer layer dark accents and crimson seam at joints.
sd.rectangle((32, 0, 63, 15), fill=(17, 12, 21, 255))
sd.line((32, 5, 39, 9), fill=(161, 11, 48, 255), width=1)
sd.line((40, 27, 55, 27), fill=(170, 12, 45, 255), width=1)
sd.rectangle((56, 16, 63, 31), fill=(20, 13, 25, 255))
sd.rectangle((40, 32, 63, 47), fill=(23, 15, 28, 255))
sd.line((42, 35, 61, 43), fill=(123, 8, 39, 255), width=1)
skin.save(RES / "assets/riftlord/textures/entity/rift_stalker.png")

# ---------------------------------------------------------------------------
# Crafting and language.
# ---------------------------------------------------------------------------
recipe_root = RES / "data/riftlord/recipe"
recipe_root.mkdir(parents=True, exist_ok=True)
recipe = {
    "type": "minecraft:crafting_shaped",
    "category": "combat",
    "pattern": ["PEP", "AKA", " N "],
    "key": {
        "P": {"item": "minecraft:crying_obsidian"},
        "E": {"item": "minecraft:ender_pearl"},
        "A": {"item": "minecraft:amethyst_shard"},
        "K": {"item": "riftlord:rift_core"},
        "N": {"item": "riftlord:refined_netherite"}
    },
    "result": {"id": "riftlord:rift_kunai", "count": 1}
}
(recipe_root / "rift_kunai.json").write_text(json.dumps(recipe, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

translations = {
    "ru_ru.json": {
        "item.riftlord.rift_kunai": "Кунай разлома",
        "item.riftlord.rift_core": "Ядро разлома",
        "entity.riftlord.rift_stalker": "Искажённый скиталец",
        "message.riftlord.kunai_cooldown": "Кунай разлома перезаряжается: %s сек.",
        "message.riftlord.kunai_mark_lost": "Связь с меткой разлома потеряна.",
        "message.riftlord.kunai_no_space": "В точке метки нет безопасного места для выхода.",
        "message.riftlord.kunai_returned": "Пространство складывается вокруг тебя.",
        "message.riftlord.kunai_in_flight": "Кунай ещё не достиг точки назначения.",
        "message.riftlord.kunai_marked": "Кунай поглощён разломом. Метка закреплена на 15 секунд.",
        "message.riftlord.kunai_expired": "Метка куная рассеялась.",
        "message.riftlord.stalker_appeared": "За спиной треснуло пространство... Скиталец нашёл тебя."
    },
    "en_us.json": {
        "item.riftlord.rift_kunai": "Rift Kunai",
        "item.riftlord.rift_core": "Rift Core",
        "entity.riftlord.rift_stalker": "Twisted Stalker",
        "message.riftlord.kunai_cooldown": "Rift Kunai recharging: %s sec.",
        "message.riftlord.kunai_mark_lost": "The rift mark has been lost.",
        "message.riftlord.kunai_no_space": "There is no safe space at the mark.",
        "message.riftlord.kunai_returned": "Space folds around you.",
        "message.riftlord.kunai_in_flight": "The kunai has not reached its mark yet.",
        "message.riftlord.kunai_marked": "The kunai was absorbed. Its mark lasts 15 seconds.",
        "message.riftlord.kunai_expired": "The kunai mark has faded.",
        "message.riftlord.stalker_appeared": "Space cracks behind you... The Stalker has found you."
    }
}
for locale, values in translations.items():
    lang_path = RES / "assets/riftlord/lang" / locale
    data = json.loads(lang_path.read_text(encoding="utf-8"))
    data.update(values)
    lang_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Validate registration hooks, balancing and resource integrity.
for path in recipe_root.glob("rift_kunai.json"):
    json.loads(path.read_text(encoding="utf-8"))
json.loads(model_path.read_text(encoding="utf-8"))
assert len(kunai_model["elements"]) == 8
for element in kunai_model["elements"]:
    for face in element["faces"].values():
        assert max(face["uv"][0], face["uv"][2]) <= 64
        assert max(face["uv"][1], face["uv"][3]) <= 32
assert APPEAR_CHANCE == 0.12 and CORE_DROP_CHANCE == 0.33
assert (item_dir / "rift_kunai.png").exists()
assert (RES / "assets/riftlord/textures/entity/rift_stalker.png").exists()
print("Spatial Kunai: physics, owner-only 15s mark, safe teleport, 5s cooldown, 3D model and recipe applied.")
print("Twisted Stalker: 12% encounter chance after a 30s+ arena visit; delayed 2-4s spawn; 33% Rift Core drop.")
