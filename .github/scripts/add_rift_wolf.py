from pathlib import Path
import json
from PIL import Image, ImageDraw
import random, math

ROOT = Path("src/main")
JAVA = ROOT / "java/com/example/riftlord"
ASSETS = ROOT / "resources/assets/riftlord"

def write_java(name, source):
    path = JAVA / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source.strip() + "\n", encoding="utf-8")

write_java("RiftWolf.java", r'''
package com.example.riftlord;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.AgeableMob;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

final class RiftWolf extends TamableAnimal {
    RiftWolf(EntityType<? extends TamableAnimal> type, Level level) {
        super(type, level);
    }

    static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 90.0)
                .add(Attributes.MOVEMENT_SPEED, 0.34)
                .add(Attributes.ARMOR, 12.0)
                .add(Attributes.ATTACK_DAMAGE, 9.0)
                .add(Attributes.FOLLOW_RANGE, 32.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.55);
    }

    @Override protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(2, new WaterAvoidingRandomStrollGoal(this, 0.85));
        goalSelector.addGoal(3, new LookAtPlayerGoal(this, Player.class, 14.0F));
        goalSelector.addGoal(4, new RandomLookAroundGoal(this));
    }

    @Override public InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (isOwnedBy(player) && !player.isShiftKeyDown() && !isVehicle()) {
            if (!level().isClientSide) {
                setOrderedToSit(false);
                player.startRiding(this);
            }
            return InteractionResult.sidedSuccess(level().isClientSide);
        }
        return super.mobInteract(player, hand);
    }

    @Override public LivingEntity getControllingPassenger() {
        return getFirstPassenger() instanceof Player player ? player : null;
    }

    @Override protected Vec3 getPassengerAttachmentPoint(
            net.minecraft.world.entity.Entity passenger,
            net.minecraft.world.entity.EntityDimensions dimensions,
            float scaleFactor) {
        return new Vec3(0.0, 1.52 * scaleFactor, 0.02);
    }

    @Override public void travel(Vec3 travelVector) {
        if (isAlive() && isVehicle() && getControllingPassenger() instanceof Player rider) {
            setYRot(rider.getYRot());
            yRotO = getYRot();
            setXRot(rider.getXRot() * 0.22F);
            setRot(getYRot(), getXRot());
            yBodyRot = getYRot();
            yHeadRot = yBodyRot;
            float forward = rider.zza;
            float strafe = rider.xxa * 0.72F;
            if (forward < 0.0F) forward *= 0.30F;
            setSpeed((float) getAttributeValue(Attributes.MOVEMENT_SPEED));
            super.travel(new Vec3(strafe, travelVector.y, forward));
        } else {
            super.travel(travelVector);
        }
    }

    @Override public boolean isFood(ItemStack stack) { return false; }

    @Override public AgeableMob getBreedOffspring(ServerLevel level, AgeableMob partner) {
        return null;
    }

    @Override protected net.minecraft.sounds.SoundEvent getAmbientSound() {
        return SoundEvents.WOLF_GROWL;
    }
    @Override protected net.minecraft.sounds.SoundEvent getHurtSound(net.minecraft.world.damagesource.DamageSource source) {
        return SoundEvents.WOLF_HURT;
    }
    @Override protected net.minecraft.sounds.SoundEvent getDeathSound() {
        return SoundEvents.WOLF_DEATH;
    }
}
''')

write_java("RiftWolfSummonItem.java", r'''
package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.Vec3;

public final class RiftWolfSummonItem extends Item {
    public RiftWolfSummonItem(Properties properties) { super(properties); }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!level.isClientSide && level instanceof ServerLevel server) {
            Vec3 look = player.getLookAngle();
            Vec3 flat = new Vec3(look.x, 0.0, look.z);
            if (flat.lengthSqr() < 1.0E-4) flat = new Vec3(0, 0, 1);
            flat = flat.normalize();
            Vec3 target = player.position().add(flat.scale(3.8));
            int x = net.minecraft.util.Mth.floor(target.x);
            int z = net.minecraft.util.Mth.floor(target.z);
            int y = player.blockPosition().getY();
            for (int i = 0; i < 10 && y > level.getMinBuildHeight() + 2
                    && level.getBlockState(new BlockPos(x, y - 1, z)).isAir(); i++) y--;
            BlockPos spawn = new BlockPos(x, y, z);
            if (!level.getBlockState(spawn).isAir() || !level.getBlockState(spawn.above()).isAir()) {
                spawn = player.blockPosition().above();
            }
            RiftWolfSummoning.begin(server, Vec3.atBottomCenterOf(spawn), player.getUUID());
            player.getCooldowns().addCooldown(this, 45);
            if (!player.getAbilities().instabuild) stack.shrink(1);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }
}
''')

write_java("RiftWolfSummoning.java", r'''
package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.UUID;

final class RiftWolfSummoning {
    private record Pending(ServerLevel level, Vec3 pos, UUID owner, long started) {}
    private static final List<Pending> PENDING = new ArrayList<>();
    private static final DustParticleOptions DEEP_RED =
            new DustParticleOptions(new Vector3f(0.30F, 0.002F, 0.012F), 1.35F);
    private static final DustParticleOptions SCARLET =
            new DustParticleOptions(new Vector3f(1.0F, 0.012F, 0.045F), 1.05F);
    private static final DustParticleOptions HOT_CORE =
            new DustParticleOptions(new Vector3f(1.0F, 0.16F, 0.20F), 0.62F);

    private RiftWolfSummoning() {}

    static void begin(ServerLevel level, Vec3 pos, UUID owner) {
        PENDING.add(new Pending(level, pos, owner, level.getGameTime()));
        level.playSound(null, BlockPos.containing(pos), SoundEvents.WITHER_SPAWN,
                SoundSource.PLAYERS, 0.95F, 0.58F);
        level.sendParticles(ParticleTypes.FLASH, pos.x, pos.y + 0.2, pos.z, 1, 0, 0, 0, 0);
    }

    static void serverTick(MinecraftServer server) {
        Iterator<Pending> iterator = PENDING.iterator();
        while (iterator.hasNext()) {
            Pending p = iterator.next();
            if (server.getLevel(p.level().dimension()) != p.level()) {
                iterator.remove();
                continue;
            }
            long age = p.level().getGameTime() - p.started();
            if (age < 0 || age > 62) {
                iterator.remove();
                continue;
            }
            if ((age & 1L) == 0L) drawRift(p, (int) age);
            if (age == 52) {
                Entity ownerEntity = p.level().getPlayerByUUID(p.owner());
                RiftWolf wolf = RiftLord.RIFT_WOLF.get().create(p.level());
                if (wolf != null) {
                    wolf.moveTo(p.pos().x, p.pos().y + 0.04, p.pos().z,
                            ownerEntity instanceof net.minecraft.world.entity.player.Player player
                                    ? player.getYRot() : 0.0F, 0.0F);
                    if (ownerEntity instanceof net.minecraft.world.entity.player.Player player) wolf.tame(player);
                    wolf.setOrderedToSit(false);
                    wolf.setPersistenceRequired();
                    p.level().addFreshEntity(wolf);
                    p.level().playSound(null, BlockPos.containing(p.pos()), SoundEvents.WITHER_AMBIENT,
                            SoundSource.HOSTILE, 0.9F, 1.32F);
                    p.level().sendParticles(ParticleTypes.FLASH,
                            p.pos().x, p.pos().y + 1.15, p.pos().z, 1, 0, 0, 0, 0);
                    p.level().sendParticles(HOT_CORE,
                            p.pos().x, p.pos().y + 1.0, p.pos().z, 90, 1.2, 1.0, 1.2, 0.16);
                    p.level().sendParticles(ParticleTypes.ASH,
                            p.pos().x, p.pos().y + 1.0, p.pos().z, 45, 0.9, 0.8, 0.9, 0.035);
                }
            }
        }
    }

    private static void drawRift(Pending p, int age) {
        ServerLevel level = p.level();
        Vec3 c = p.pos();
        double progress = Mth.clamp(age / 52.0, 0.0, 1.0);
        double height = 2.5 + 15.5 * Math.sin(progress * Math.PI * 0.5);
        double spin = age * 0.095;

        // Triple rotating fracture rings at ground level.
        for (int ring = 0; ring < 3; ring++) {
            double radius = 1.55 + ring * 0.72;
            int points = 36;
            for (int i = 0; i < points; i++) {
                double a = i * Math.PI * 2.0 / points + spin * (ring % 2 == 0 ? 1.0 : -0.75);
                double x = c.x + Math.cos(a) * radius;
                double z = c.z + Math.sin(a) * radius;
                if (i % 3 == 0) {
                    level.sendParticles(i % 2 == 0 ? SCARLET : DEEP_RED,
                            x, c.y + 0.06 + 0.05 * Math.sin(a * 5 + age * 0.15), z,
                            1, 0.015, 0.025, 0.015, 0.0);
                }
                if (i % 9 == 0) level.sendParticles(ParticleTypes.ELECTRIC_SPARK,
                        x, c.y + 0.12, z, 1, 0.03, 0.02, 0.03, 0.006);
            }
        }

        // A tall, fractured scarlet pillar rises from the circle.
        int verticalSteps = Math.max(5, (int) (height * 2.1));
        for (int i = 0; i < verticalSteps; i++) {
            double y = c.y + 0.25 + height * i / (double) verticalSteps;
            double wobble = 0.17 * Math.sin(i * 0.87 + age * 0.11);
            double width = 0.10 + 0.16 * Math.sin(i * 0.42 + age * 0.08);
            for (int side = -1; side <= 1; side++) {
                double x = c.x + wobble + side * width;
                double z = c.z + 0.12 * Math.cos(i * 0.62 + age * 0.09);
                level.sendParticles(side == 0 ? HOT_CORE : SCARLET,
                        x, y, z, 1, 0.035, 0.075, 0.035, 0.008);
            }
            if (i % 3 == 0) {
                level.sendParticles(ParticleTypes.ASH, c.x + wobble, y, c.z,
                        1, 0.18, 0.10, 0.18, 0.012);
            }
        }

        // Spiral shards peel away from the beam and drift upward.
        for (int shard = 0; shard < 7; shard++) {
            double a = spin * 1.65 + shard * (Math.PI * 2.0 / 7.0);
            double h = (age * 0.34 + shard * 2.2) % Math.max(3.0, height);
            double radius = 0.65 + 0.9 * (h / Math.max(1.0, height));
            double x = c.x + Math.cos(a) * radius;
            double z = c.z + Math.sin(a) * radius;
            level.sendParticles(shard % 2 == 0 ? SCARLET : DEEP_RED,
                    x, c.y + h, z, 1, 0.025, 0.07, 0.025, 0.005);
            if (shard % 2 == 0) level.sendParticles(ParticleTypes.ELECTRIC_SPARK,
                    x, c.y + h, z, 1, 0.04, 0.06, 0.04, 0.01);
        }

        // Smoke and red embers gather at the mouth.
        if (age % 4 == 0) {
            level.sendParticles(ParticleTypes.SMOKE, c.x, c.y + 0.4, c.z,
                    5, 1.0, 0.15, 1.0, 0.018);
            level.sendParticles(ParticleTypes.ASH, c.x, c.y + 0.6, c.z,
                    8, 1.15, 0.2, 1.15, 0.025);
        }
    }
}
''')

write_java("RiftWolfModel.java", r'''
package com.example.riftlord;

import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.jetbrains.annotations.NotNull;

final class RiftWolfModel extends HierarchicalModel<RiftWolf> {
    static final ModelLayerLocation LAYER = new ModelLayerLocation(
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "rift_wolf"), "main");
    private final ModelPart root, head, body, leftFront, rightFront, leftBack, rightBack, tail, mane;

    RiftWolfModel(ModelPart root) {
        this.root = root;
        this.head = root.getChild("head");
        this.body = root.getChild("body");
        this.leftFront = root.getChild("left_front");
        this.rightFront = root.getChild("right_front");
        this.leftBack = root.getChild("left_back");
        this.rightBack = root.getChild("right_back");
        this.tail = root.getChild("tail");
        this.mane = root.getChild("mane");
    }

    static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(0, 24).addBox(-9.0F, -6.5F, -14.0F, 18.0F, 13.0F, 28.0F)
                .texOffs(0, 64).addBox(-8.0F, -5.0F, -13.0F, 16.0F, 10.0F, 26.0F)
                .texOffs(88, 88).addBox(-7.5F, -7.0F, -8.0F, 15.0F, 3.0F, 12.0F),
                PartPose.offset(0.0F, 13.0F, 0.0F));
        root.addOrReplaceChild("mane", CubeListBuilder.create()
                .texOffs(72, 0).addBox(-8.0F, -8.0F, -6.0F, 16.0F, 16.0F, 14.0F)
                .texOffs(72, 28).addBox(-7.0F, -6.0F, 4.0F, 14.0F, 12.0F, 11.0F)
                .texOffs(96, 50).addBox(-6.0F, -9.0F, -4.0F, 12.0F, 4.0F, 14.0F)
                .texOffs(88, 104).addBox(-9.0F, -5.0F, -3.0F, 2.0F, 8.0F, 8.0F)
                .texOffs(108, 104).addBox(7.0F, -5.0F, -3.0F, 2.0F, 8.0F, 8.0F)
                .texOffs(88, 118).addBox(-5.0F, 6.0F, 5.0F, 10.0F, 2.0F, 7.0F),
                PartPose.offset(0.0F, 11.0F, -8.0F));
        root.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-6.0F, -5.5F, -6.0F, 12.0F, 10.0F, 11.0F)
                .texOffs(42, 0).addBox(-4.0F, -2.0F, -14.0F, 8.0F, 5.5F, 10.0F)
                .texOffs(84, 64).addBox(-6.5F, -1.0F, -5.0F, 2.0F, 4.0F, 5.0F)
                .texOffs(98, 64).addBox(4.5F, -1.0F, -5.0F, 2.0F, 4.0F, 5.0F)
                .texOffs(42, 15).addBox(-3.0F, 1.0F, -12.0F, 6.0F, 2.0F, 8.0F)
                .texOffs(0, 20).addBox(-5.0F, -11.0F, -4.0F, 3.0F, 7.0F, 4.0F)
                .texOffs(14, 20).addBox(2.0F, -11.0F, -4.0F, 3.0F, 7.0F, 4.0F)
                .texOffs(72, 50).addBox(-5.8F, -2.5F, -9.0F, 1.2F, 2.2F, 1.0F)
                .texOffs(72, 54).addBox(4.6F, -2.5F, -9.0F, 1.2F, 2.2F, 1.0F),
                PartPose.offset(0.0F, 8.5F, -16.0F));
        root.addOrReplaceChild("left_front", CubeListBuilder.create()
                .texOffs(0, 86).addBox(-3.2F, 0.0F, -3.2F, 6.4F, 12.0F, 6.4F)
                .texOffs(22, 86).addBox(-3.5F, 8.0F, -3.5F, 7.0F, 4.0F, 7.0F)
                .texOffs(88, 70).addBox(-3.8F, 2.0F, -3.4F, 7.6F, 3.0F, 6.8F),
                PartPose.offset(-5.0F, 13.0F, -8.0F));
        root.addOrReplaceChild("right_front", CubeListBuilder.create()
                .texOffs(44, 86).addBox(-3.2F, 0.0F, -3.2F, 6.4F, 12.0F, 6.4F)
                .texOffs(66, 86).addBox(-3.5F, 8.0F, -3.5F, 7.0F, 4.0F, 7.0F)
                .texOffs(88, 70).addBox(-3.8F, 2.0F, -3.4F, 7.6F, 3.0F, 6.8F),
                PartPose.offset(5.0F, 13.0F, -8.0F));
        root.addOrReplaceChild("left_back", CubeListBuilder.create()
                .texOffs(88, 78).addBox(-3.0F, 0.0F, -3.0F, 6.0F, 11.0F, 6.0F),
                PartPose.offset(-5.0F, 13.0F, 8.0F));
        root.addOrReplaceChild("right_back", CubeListBuilder.create()
                .texOffs(0, 104).addBox(-3.0F, 0.0F, -3.0F, 6.0F, 11.0F, 6.0F),
                PartPose.offset(5.0F, 13.0F, 8.0F));
        root.addOrReplaceChild("tail", CubeListBuilder.create()
                .texOffs(24, 104).addBox(-2.0F, -1.0F, -1.0F, 4.0F, 10.0F, 4.0F)
                .texOffs(40, 104).addBox(-1.5F, 6.0F, 0.0F, 3.0F, 7.0F, 3.0F),
                PartPose.offset(0.0F, 11.0F, 12.0F));
        return LayerDefinition.create(mesh, 128, 128);
    }

    @Override public ModelPart root() { return root; }

    @Override public void setupAnim(RiftWolf entity, float limbSwing, float limbSwingAmount,
                                    float ageInTicks, float netHeadYaw, float headPitch) {
        head.yRot = netHeadYaw * Mth.DEG_TO_RAD * 0.72F;
        head.xRot = headPitch * Mth.DEG_TO_RAD * 0.58F;
        float stride = Mth.cos(limbSwing * 0.62F) * limbSwingAmount * 1.05F;
        leftFront.xRot = stride;
        rightBack.xRot = stride;
        rightFront.xRot = -stride;
        leftBack.xRot = -stride;
        body.xRot = 0.025F * Mth.sin(ageInTicks * 0.08F) + limbSwingAmount * 0.04F;
        tail.xRot = -0.28F + 0.12F * Mth.sin(ageInTicks * 0.16F);
        tail.yRot = 0.16F * Mth.sin(ageInTicks * 0.10F);
        mane.xRot = 0.025F * Mth.cos(ageInTicks * 0.09F);
    }

    static final class Renderer extends MobRenderer<RiftWolf, RiftWolfModel> {
        private static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(
                RiftLord.ID, "textures/entity/rift_wolf.png");
        Renderer(EntityRendererProvider.Context context) {
            super(context, new RiftWolfModel(context.bakeLayer(LAYER)), 0.72F);
        }
        @Override public ResourceLocation getTextureLocation(RiftWolf entity) { return TEXTURE; }
    }
}
''')

# Wire the new mount/entity/item into the existing deferred registers and lifecycle.
p = JAVA / "RiftLord.java"
s = p.read_text(encoding="utf-8")
def once(old, new, label):
    global s
    if s.count(old) != 1:
        raise SystemExit(f"Rift wolf patch expected exactly one anchor for {label}, found {s.count(old)}")
    s = s.replace(old, new, 1)

once('    static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftMage>> RIFT_MAGE = ENTITY_TYPES.register("rift_mage",',
'''    static final DeferredHolder<EntityType<?>, EntityType<RiftWolf>> RIFT_WOLF = ENTITY_TYPES.register("rift_wolf",
            () -> EntityType.Builder.of(RiftWolf::new, MobCategory.CREATURE)
                    .sized(1.62F, 2.55F).clientTrackingRange(12).build("riftlord:rift_wolf"));

    static final DeferredHolder<Item, Item> RIFT_WOLF_CALL = ITEMS.register("rift_wolf_call",
            () -> new RiftWolfSummonItem(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));
    static final DeferredHolder<Item, SpawnEggItem> RIFT_WOLF_SPAWN_EGG = ITEMS.register("rift_wolf_spawn_egg",
            () -> new SpawnEggItem(RIFT_WOLF.get(), 0x170D18, 0xD51B3B, new Item.Properties()));

    static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftMage>> RIFT_MAGE = ENTITY_TYPES.register("rift_mage",''', "wolf entity registration")
once('                    out.accept(FALLEN_BLADE_SPAWN_EGG.get());',
'''                    out.accept(FALLEN_BLADE_SPAWN_EGG.get());
                    out.accept(RIFT_WOLF_CALL.get());
                    out.accept(RIFT_WOLF_SPAWN_EGG.get());''', "creative tab summon item")
once('            e.put(RIFT_MAGE.get(), RiftMobs.RiftMage.createAttributes().build());',
'''            e.put(RIFT_WOLF.get(), RiftWolf.createAttributes().build());
            e.put(RIFT_MAGE.get(), RiftMobs.RiftMage.createAttributes().build());''', "wolf attributes")
once('            Abilities.serverTick(e.getServer());',
'''            Abilities.serverTick(e.getServer());
            RiftWolfSummoning.serverTick(e.getServer());''', "server tick summon effects")
p.write_text(s, encoding="utf-8")

# Client renderer registration and model layer.
p = JAVA / "Client.java"
s = p.read_text(encoding="utf-8")
if s.count('e.registerEntityRenderer(RiftLord.RIFT_MAGE.get(),') != 1:
    raise SystemExit("Cannot locate unique renderer registration anchor")
s = s.replace('e.registerEntityRenderer(RiftLord.RIFT_MAGE.get(), RiftMobClientModels.MageRenderer::new);',
'''e.registerEntityRenderer(RiftLord.RIFT_WOLF.get(), RiftWolfModel.Renderer::new);
            e.registerEntityRenderer(RiftLord.RIFT_MAGE.get(), RiftMobClientModels.MageRenderer::new);''', 1)
if s.count('e.registerLayerDefinition(RiftMobClientModels.MageModel.LAYER,') != 1:
    raise SystemExit("Cannot locate unique model-layer registration anchor")
s = s.replace('e.registerLayerDefinition(RiftMobClientModels.MageModel.LAYER, RiftMobClientModels.MageModel::createBodyLayer);',
'''e.registerLayerDefinition(RiftWolfModel.LAYER, RiftWolfModel::createBodyLayer);
            e.registerLayerDefinition(RiftMobClientModels.MageModel.LAYER, RiftMobClientModels.MageModel::createBodyLayer);''', 1)
p.write_text(s, encoding="utf-8")

# Item model + names.
models = ASSETS / "models/item"
models.mkdir(parents=True, exist_ok=True)
(models / "rift_wolf_call.json").write_text(json.dumps({
    "parent": "minecraft:item/generated",
    "textures": {"layer0": "riftlord:item/rift_wolf_call"}
}, indent=2), encoding="utf-8")
(models / "rift_wolf_spawn_egg.json").write_text(json.dumps({
    "parent": "minecraft:item/template_spawn_egg"
}, indent=2), encoding="utf-8")

for locale, entries in {
    "ru_ru": {
        "item.riftlord.rift_wolf_call": "Зов Разлома",
        "item.riftlord.rift_wolf_spawn_egg": "Яйцо призыва разломного волка",
        "entity.riftlord.rift_wolf": "Разломный волк"
    },
    "en_us": {
        "item.riftlord.rift_wolf_call": "Rift Wolf Call",
        "item.riftlord.rift_wolf_spawn_egg": "Rift Wolf Spawn Egg",
        "entity.riftlord.rift_wolf": "Rift Wolf"
    }
}.items():
    path = ASSETS / "lang" / f"{locale}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data.update(entries)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Pixel-art entity atlas: charcoal hide, broken scarlet seams, obsidian plates and glowing eyes.
rng = random.Random(73121)
size = 128
img = Image.new("RGBA", (size, size), (26, 13, 18, 255))
px = img.load()
palette = [(18, 13, 18, 255), (27, 18, 24, 255), (38, 20, 28, 255),
           (52, 18, 28, 255), (66, 17, 29, 255), (85, 16, 29, 255),
           (112, 19, 34, 255), (145, 22, 40, 255)]
for y in range(size):
    for x in range(size):
        base = rng.choices(palette, [24, 28, 24, 12, 6, 3, 2, 1])[0]
        if ((x // 8) + (y // 8)) % 7 == 0 and rng.random() < 0.18:
            base = (70, 18, 31, 255)
        px[x, y] = base
d = ImageDraw.Draw(img)
# Dark armored panels distributed over the UV island.
for box in [(0, 0, 40, 22), (42, 0, 70, 22), (72, 0, 127, 24),
            (0, 24, 62, 62), (64, 24, 127, 48), (0, 64, 70, 101),
            (72, 52, 127, 82), (0, 104, 127, 127)]:
    x1, y1, x2, y2 = box
    d.rectangle(box, fill=(22, 14, 20, 255))
    for yy in range(y1 + 2, y2 - 1, 4):
        for xx in range(x1 + 2, x2 - 1, 5):
            if rng.random() < 0.56:
                col = rng.choice([(33, 18, 26, 255), (43, 18, 27, 255), (58, 18, 29, 255)])
                d.rectangle((xx, yy, xx + rng.randint(1, 3), yy + 1), fill=col)
# jagged crimson fissures and hairline hot cores
for j in range(32):
    x = rng.randint(2, 123); y = rng.randint(2, 123)
    length = rng.randint(5, 18)
    pts = [(x, y)]
    for k in range(length // 3):
        x += rng.choice([-2, -1, 1, 2]); y += rng.choice([1, 2, 3])
        x = max(1, min(126, x)); y = max(1, min(126, y))
        pts.append((x, y))
    d.line(pts, fill=(110, 8, 27, 255), width=3)
    d.line(pts, fill=(207, 16, 48, 255), width=1)
    if len(pts) > 2:
        hx, hy = pts[len(pts)//2]
        d.rectangle((hx, hy, hx + 1, hy + 1), fill=(255, 77, 89, 255))
# Small crimson runes and plate rivets
for x in range(4, 124, 12):
    for y in range(5, 124, 14):
        if rng.random() < 0.58:
            d.rectangle((x, y, x + 1, y + 2), fill=(115, 10, 30, 255))
            d.point((x + 1, y + 1), fill=(255, 55, 75, 255))
for x, y in [(73, 52), (88, 53), (103, 53), (118, 53)]:
    d.rectangle((x, y, x + 3, y + 3), fill=(130, 10, 34, 255))
    d.point((x + 1, y + 1), fill=(255, 100, 110, 255))
entity_dir = ASSETS / "textures/entity"
entity_dir.mkdir(parents=True, exist_ok=True)
img.save(entity_dir / "rift_wolf.png")

# Item icon: a black-red calling shard with a glowing rift slit.
icon = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
q = ImageDraw.Draw(icon)
q.polygon([(7, 0), (12, 4), (13, 9), (8, 15), (3, 11), (4, 5)], fill=(25, 13, 22, 255))
q.polygon([(7, 1), (10, 4), (10, 10), (7, 13), (5, 10), (6, 4)], fill=(81, 11, 31, 255))
q.line([(8, 2), (7, 5), (9, 7), (7, 10), (8, 12)], fill=(255, 48, 73, 255), width=1)
q.point((8, 6), fill=(255, 170, 170, 255))
q.line([(2, 4), (4, 3), (3, 6)], fill=(155, 20, 45, 255), width=1)
q.line([(12, 10), (14, 9), (13, 12)], fill=(155, 20, 45, 255), width=1)
q.point((7, 0), fill=(210, 28, 57, 255))
item_dir = ASSETS / "textures/item"
item_dir.mkdir(parents=True, exist_ok=True)
icon.save(item_dir / "rift_wolf_call.png")

print("Rift Wolf implemented: custom mount entity, summon item, rising scarlet rift, model and generated pixel textures.")
