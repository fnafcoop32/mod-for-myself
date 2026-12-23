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


# --- Rift Wolf redesign: lean black rune-beast, bespoke rift mesh, and one-wolf ownership lock. ---
write_java("RiftWolf.java", r'''
package com.example.riftlord;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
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
    RiftWolf(EntityType<? extends TamableAnimal> type, Level level) { super(type, level); }
    static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 90.0)
                .add(Attributes.MOVEMENT_SPEED, 0.36).add(Attributes.ARMOR, 14.0)
                .add(Attributes.ATTACK_DAMAGE, 10.0).add(Attributes.FOLLOW_RANGE, 40.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.62);
    }
    @Override protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(2, new WaterAvoidingRandomStrollGoal(this, 0.90));
        goalSelector.addGoal(3, new LookAtPlayerGoal(this, Player.class, 16.0F));
        goalSelector.addGoal(4, new RandomLookAroundGoal(this));
    }
    @Override public InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (isOwnedBy(player) && !player.isShiftKeyDown() && !isVehicle()) {
            if (!level().isClientSide) { setOrderedToSit(false); player.startRiding(this); }
            return InteractionResult.sidedSuccess(level().isClientSide);
        }
        return super.mobInteract(player, hand);
    }
    @Override public LivingEntity getControllingPassenger() {
        return getFirstPassenger() instanceof Player player ? player : null;
    }
    @Override protected Vec3 getPassengerAttachmentPoint(net.minecraft.world.entity.Entity passenger,
            net.minecraft.world.entity.EntityDimensions dimensions, float scaleFactor) {
        return new Vec3(0.0, 1.48 * scaleFactor, 0.10);
    }
    @Override public void travel(Vec3 travelVector) {
        if (isAlive() && isVehicle() && getControllingPassenger() instanceof Player rider) {
            setYRot(rider.getYRot()); yRotO = getYRot(); setXRot(rider.getXRot() * 0.20F);
            setRot(getYRot(), getXRot()); yBodyRot = getYRot(); yHeadRot = yBodyRot;
            float forward = rider.zza, strafe = rider.xxa * 0.68F;
            if (forward < 0.0F) forward *= 0.28F;
            setSpeed((float) getAttributeValue(Attributes.MOVEMENT_SPEED));
            super.travel(new Vec3(strafe, travelVector.y, forward));
        } else super.travel(travelVector);
    }
    @Override public boolean isFood(ItemStack stack) { return false; }
    @Override public AgeableMob getBreedOffspring(ServerLevel level, AgeableMob partner) { return null; }
    @Override public void die(DamageSource source) {
        RiftWolfSummoning.releaseOwner(level(), getOwnerUUID());
        super.die(source);
    }
    @Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return SoundEvents.WOLF_GROWL; }
    @Override protected net.minecraft.sounds.SoundEvent getHurtSound(DamageSource source) { return SoundEvents.WOLF_HURT; }
    @Override protected net.minecraft.sounds.SoundEvent getDeathSound() { return SoundEvents.WOLF_DEATH; }
}
''')

write_java("RiftWolfSummonItem.java", r'''
package com.example.riftlord;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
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
    @Override public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!level.isClientSide && level instanceof ServerLevel server) {
            Vec3 look = player.getLookAngle();
            Vec3 flat = new Vec3(look.x, 0.0, look.z);
            if (flat.lengthSqr() < 1.0E-4) flat = new Vec3(0, 0, 1);
            flat = flat.normalize();
            Vec3 target = player.position().add(flat.scale(3.8));
            int x = net.minecraft.util.Mth.floor(target.x), z = net.minecraft.util.Mth.floor(target.z);
            int y = player.blockPosition().getY();
            for (int i = 0; i < 10 && y > level.getMinBuildHeight() + 2
                    && level.getBlockState(new BlockPos(x, y - 1, z)).isAir(); i++) y--;
            BlockPos spawn = new BlockPos(x, y, z);
            if (!level.getBlockState(spawn).isAir() || !level.getBlockState(spawn.above()).isAir())
                spawn = player.blockPosition().above();
            if (RiftWolfSummoning.begin(server, Vec3.atBottomCenterOf(spawn), player)) {
                player.getCooldowns().addCooldown(this, 45);
                if (!player.getAbilities().instabuild) stack.shrink(1);
            } else {
                player.displayClientMessage(Component.translatable("message.riftlord.wolf_already_summoned"), true);
            }
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }
}
''')

write_java("RiftWolfSummoning.java", r'''
package com.example.riftlord;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.UUID;

final class RiftWolfSummoning {
    static final String OWNER_LOCK_KEY = "riftlord_has_rift_wolf";
    private record Pending(ServerLevel level, Vec3 pos, UUID owner, long started) {}
    private static final List<Pending> PENDING = new ArrayList<>();
    private RiftWolfSummoning() {}

    static boolean begin(ServerLevel level, Vec3 pos, Player owner) {
        if (owner.getPersistentData().getBoolean(OWNER_LOCK_KEY)) return false;
        owner.getPersistentData().putBoolean(OWNER_LOCK_KEY, true);
        RiftWolfRift portal = RiftLord.RIFT_WOLF_RIFT.get().create(level);
        if (portal != null) {
            portal.moveTo(pos.x, pos.y, pos.z, owner.getYRot(), 0.0F);
            portal.setNoGravity(true);
            portal.setInvulnerable(true);
            level.addFreshEntity(portal);
        }
        PENDING.add(new Pending(level, pos, owner.getUUID(), level.getGameTime()));
        level.playSound(null, BlockPos.containing(pos), SoundEvents.END_PORTAL_SPAWN,
                SoundSource.PLAYERS, 0.72F, 0.68F);
        level.playSound(null, BlockPos.containing(pos), SoundEvents.WITHER_AMBIENT,
                SoundSource.PLAYERS, 0.34F, 1.48F);
        return true;
    }

    static void releaseOwner(Level level, UUID ownerId) {
        if (ownerId == null || level.getServer() == null) return;
        ServerPlayer owner = level.getServer().getPlayerList().getPlayer(ownerId);
        if (owner != null) owner.getPersistentData().remove(OWNER_LOCK_KEY);
    }
    private static void releaseOwner(MinecraftServer server, UUID ownerId) {
        if (ownerId == null) return;
        ServerPlayer owner = server.getPlayerList().getPlayer(ownerId);
        if (owner != null) owner.getPersistentData().remove(OWNER_LOCK_KEY);
    }

    static void serverTick(MinecraftServer server) {
        Iterator<Pending> iterator = PENDING.iterator();
        while (iterator.hasNext()) {
            Pending p = iterator.next();
            if (server.getLevel(p.level().dimension()) != p.level()) {
                releaseOwner(server, p.owner()); iterator.remove(); continue;
            }
            long age = p.level().getGameTime() - p.started();
            if (age < 0 || age > 64) {
                releaseOwner(server, p.owner()); iterator.remove(); continue;
            }
            // The beast launches through the custom tear instead of fading into existence.
            if (age == 17) {
                ServerPlayer owner = server.getPlayerList().getPlayer(p.owner());
                if (owner == null || !owner.isAlive()) {
                    releaseOwner(server, p.owner()); iterator.remove(); continue;
                }
                RiftWolf wolf = RiftLord.RIFT_WOLF.get().create(p.level());
                if (wolf == null) {
                    releaseOwner(server, p.owner()); iterator.remove(); continue;
                }
                Vec3 towardOwner = owner.position().subtract(p.pos()).multiply(1.0, 0.0, 1.0);
                if (towardOwner.lengthSqr() < 1.0E-4) {
                    Vec3 look = owner.getLookAngle(); towardOwner = new Vec3(-look.x, 0.0, -look.z);
                }
                if (towardOwner.lengthSqr() < 1.0E-4) towardOwner = new Vec3(0.0, 0.0, -1.0);
                towardOwner = towardOwner.normalize();
                float yaw = (float) Mth.wrapDegrees(Mth.atan2(-towardOwner.x, towardOwner.z) * Mth.RAD_TO_DEG);
                wolf.moveTo(p.pos().x, p.pos().y + 0.04, p.pos().z, yaw, 0.0F);
                wolf.tame(owner);
                wolf.setOrderedToSit(false);
                wolf.setPersistenceRequired();
                wolf.setDeltaMovement(towardOwner.scale(0.24).add(0.0, 0.72, 0.0));
                wolf.hasImpulse = true;
                if (!p.level().addFreshEntity(wolf)) {
                    releaseOwner(server, p.owner()); iterator.remove(); continue;
                }
                p.level().playSound(null, BlockPos.containing(p.pos()), SoundEvents.RAVAGER_ROAR,
                        SoundSource.HOSTILE, 0.8F, 1.42F);
            }
            if (age >= 64) iterator.remove();
        }
    }
}
''')

write_java("RiftWolfRift.java", r'''
package com.example.riftlord;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

final class RiftWolfRift extends Entity {
    RiftWolfRift(EntityType<? extends RiftWolfRift> type, Level level) {
        super(type, level); noPhysics = true; setNoGravity(true);
    }
    @Override public void tick() {
        super.tick(); setDeltaMovement(Vec3.ZERO);
        if (!level().isClientSide && tickCount >= 64) discard();
    }
    @Override protected void defineSynchedData(net.minecraft.network.syncher.SynchedEntityData.Builder builder) {}
    @Override protected void readAdditionalSaveData(CompoundTag tag) {}
    @Override protected void addAdditionalSaveData(CompoundTag tag) {}
    @Override public boolean shouldBeSaved() { return false; }
}
''')

write_java("RiftWolfRiftRenderer.java", r'''
package com.example.riftlord;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import org.joml.Matrix4f;

final class RiftWolfRiftRenderer extends EntityRenderer<RiftWolfRift> {
    private static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(
            RiftLord.ID, "textures/entity/rift_wolf_rift.png");
    RiftWolfRiftRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override public void render(RiftWolfRift entity, float entityYaw, float partialTick,
            PoseStack poseStack, MultiBufferSource buffer, int packedLight) {
        float age = entity.tickCount + partialTick;
        float open = Math.min(1.0F, age / 7.0F);
        float close = age < 47.0F ? 1.0F : Math.max(0.0F, (64.0F - age) / 17.0F);
        float pulse = 1.0F + 0.025F * (float) Math.sin(age * 0.42F);
        float width = 2.35F * open * close * pulse, height = 3.15F * open * close;
        int alpha = Math.max(0, Math.min(255, (int) (238.0F * open * close)));
        if (alpha > 0) {
            poseStack.pushPose();
            poseStack.translate(0.0D, 1.48D, 0.0D);
            poseStack.mulPose(this.entityRenderDispatcher.cameraOrientation());
            poseStack.scale(width, height, 1.0F);
            VertexConsumer out = buffer.getBuffer(RenderType.entityTranslucent(TEXTURE));
            PoseStack.Pose pose = poseStack.last();
            Matrix4f matrix = pose.pose();
            int light = LightTexture.FULL_BRIGHT;
            out.addVertex(matrix, -0.5F, -0.5F, 0.0F).setColor(255,255,255,alpha)
                    .setUv(0.0F,1.0F).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(pose,0.0F,0.0F,1.0F);
            out.addVertex(matrix, 0.5F, -0.5F, 0.0F).setColor(255,255,255,alpha)
                    .setUv(1.0F,1.0F).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(pose,0.0F,0.0F,1.0F);
            out.addVertex(matrix, 0.5F, 0.5F, 0.0F).setColor(255,255,255,alpha)
                    .setUv(1.0F,0.0F).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(pose,0.0F,0.0F,1.0F);
            out.addVertex(matrix, -0.5F, 0.5F, 0.0F).setColor(255,255,255,alpha)
                    .setUv(0.0F,0.0F).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(pose,0.0F,0.0F,1.0F);
            poseStack.popPose();
        }
        super.render(entity, entityYaw, partialTick, poseStack, buffer, packedLight);
    }
    @Override public ResourceLocation getTextureLocation(RiftWolfRift entity) { return TEXTURE; }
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

final class RiftWolfModel extends HierarchicalModel<RiftWolf> {
    static final ModelLayerLocation LAYER = new ModelLayerLocation(
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "rift_wolf"), "main");
    private final ModelPart root, head, body, leftFront, rightFront, leftBack, rightBack, tail, mane;
    RiftWolfModel(ModelPart root) {
        this.root = root; head = root.getChild("head"); body = root.getChild("body");
        leftFront = root.getChild("left_front"); rightFront = root.getChild("right_front");
        leftBack = root.getChild("left_back"); rightBack = root.getChild("right_back");
        tail = root.getChild("tail"); mane = root.getChild("mane");
    }
    static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition(); PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(0,28).addBox(-6.5F,-5.0F,-16.0F,13.0F,10.0F,32.0F)
                .texOffs(0,74).addBox(-5.4F,3.8F,-12.0F,10.8F,2.0F,24.0F),
                PartPose.offset(0.0F,12.0F,0.0F));
        root.addOrReplaceChild("mane", CubeListBuilder.create()
                .texOffs(68,0).addBox(-7.0F,-7.0F,-8.0F,14.0F,13.0F,17.0F)
                .texOffs(68,32).addBox(-6.0F,-9.0F,-3.0F,12.0F,3.0F,13.0F)
                .texOffs(92,54).addBox(-8.0F,-4.0F,-4.0F,2.0F,8.0F,9.0F)
                .texOffs(92,72).addBox(6.0F,-4.0F,-4.0F,2.0F,8.0F,9.0F)
                .texOffs(104,88).addBox(-4.5F,5.0F,5.0F,9.0F,3.0F,7.0F),
                PartPose.offset(0.0F,11.5F,-8.0F));
        root.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(0,0).addBox(-5.2F,-4.5F,-6.0F,10.4F,9.0F,12.0F)
                .texOffs(40,0).addBox(-3.3F,-2.4F,-14.5F,6.6F,5.0F,9.5F)
                .texOffs(72,92).addBox(-5.8F,-1.5F,-5.0F,1.5F,4.5F,6.5F)
                .texOffs(88,92).addBox(4.3F,-1.5F,-5.0F,1.5F,4.5F,6.5F)
                .texOffs(42,16).addBox(-2.2F,1.0F,-13.2F,4.4F,1.8F,7.5F)
                .texOffs(0,20).addBox(-4.4F,-10.0F,-2.5F,2.5F,7.0F,3.0F)
                .texOffs(14,20).addBox(1.9F,-10.0F,-2.5F,2.5F,7.0F,3.0F)
                .texOffs(72,110).addBox(-4.7F,-2.0F,-10.0F,1.0F,1.4F,1.0F)
                .texOffs(76,110).addBox(3.7F,-2.0F,-10.0F,1.0F,1.4F,1.0F),
                PartPose.offset(0.0F,7.8F,-17.5F));
        root.addOrReplaceChild("left_front", CubeListBuilder.create()
                .texOffs(0,88).addBox(-2.35F,0,-2.55F,4.7F,14.0F,5.1F)
                .texOffs(22,88).addBox(-2.75F,10.5F,-3.0F,5.5F,3.5F,6.0F)
                .texOffs(44,88).addBox(-2.45F,2.0F,-2.75F,4.9F,2.5F,5.5F),
                PartPose.offset(-4.2F,12.0F,-9.0F));
        root.addOrReplaceChild("right_front", CubeListBuilder.create()
                .texOffs(0,110).addBox(-2.35F,0,-2.55F,4.7F,14.0F,5.1F)
                .texOffs(22,110).addBox(-2.75F,10.5F,-3.0F,5.5F,3.5F,6.0F)
                .texOffs(44,110).addBox(-2.45F,2.0F,-2.75F,4.9F,2.5F,5.5F),
                PartPose.offset(4.2F,12.0F,-9.0F));
        root.addOrReplaceChild("left_back", CubeListBuilder.create()
                .texOffs(64,88).addBox(-2.55F,0,-2.6F,5.1F,8.0F,5.2F)
                .texOffs(84,112).addBox(-2.1F,7.0F,-2.2F,4.2F,8.0F,4.4F),
                PartPose.offset(-4.0F,12.5F,10.0F));
        root.addOrReplaceChild("right_back", CubeListBuilder.create()
                .texOffs(64,104).addBox(-2.55F,0,-2.6F,5.1F,8.0F,5.2F)
                .texOffs(100,112).addBox(-2.1F,7.0F,-2.2F,4.2F,8.0F,4.4F),
                PartPose.offset(4.0F,12.5F,10.0F));
        root.addOrReplaceChild("tail", CubeListBuilder.create()
                .texOffs(108,0).addBox(-1.6F,-1.0F,-1.0F,3.2F,8.0F,3.2F)
                .texOffs(108,14).addBox(-1.2F,5.0F,0.0F,2.4F,7.0F,2.4F)
                .texOffs(108,27).addBox(-0.8F,10.0F,0.4F,1.6F,5.0F,1.6F),
                PartPose.offset(0.0F,11.5F,15.0F));
        return LayerDefinition.create(mesh,128,128);
    }
    @Override public ModelPart root() { return root; }
    @Override public void setupAnim(RiftWolf entity,float limbSwing,float limbSwingAmount,
            float ageInTicks,float netHeadYaw,float headPitch) {
        head.yRot=netHeadYaw*Mth.DEG_TO_RAD*0.74F; head.xRot=headPitch*Mth.DEG_TO_RAD*0.60F;
        float stride=Mth.cos(limbSwing*0.62F)*limbSwingAmount*1.12F;
        float leap=Mth.clamp((float)entity.getDeltaMovement().y*1.35F,0.0F,0.92F);
        leftFront.xRot=stride-leap*0.72F; rightBack.xRot=stride+leap*0.48F;
        rightFront.xRot=-stride-leap*0.72F; leftBack.xRot=-stride+leap*0.48F;
        body.xRot=-leap*0.12F+0.025F*Mth.sin(ageInTicks*0.08F)+limbSwingAmount*0.035F;
        tail.xRot=-0.30F+0.14F*Mth.sin(ageInTicks*0.16F);
        tail.yRot=0.18F*Mth.sin(ageInTicks*0.10F);
        mane.xRot=-leap*0.08F+0.025F*Mth.cos(ageInTicks*0.09F);
    }
    static final class Renderer extends MobRenderer<RiftWolf,RiftWolfModel> {
        private static final ResourceLocation TEXTURE=ResourceLocation.fromNamespaceAndPath(RiftLord.ID,"textures/entity/rift_wolf.png");
        Renderer(EntityRendererProvider.Context context) { super(context,new RiftWolfModel(context.bakeLayer(LAYER)),0.82F); }
        @Override public ResourceLocation getTextureLocation(RiftWolf entity) { return TEXTURE; }
    }
}
''')

# Register a dedicated visual entity for the portal and its client renderer.
riftlord_file = JAVA / "RiftLord.java"
riftlord_source = riftlord_file.read_text(encoding="utf-8")
wolf_anchor = '''    static final DeferredHolder<EntityType<?>, EntityType<RiftWolf>> RIFT_WOLF = ENTITY_TYPES.register("rift_wolf",'''
if riftlord_source.count(wolf_anchor) != 1:
    raise SystemExit("Cannot find unique Rift Wolf entity registration for custom rift.")
riftlord_source = riftlord_source.replace(wolf_anchor, '''    static final DeferredHolder<EntityType<?>, EntityType<RiftWolfRift>> RIFT_WOLF_RIFT = ENTITY_TYPES.register("rift_wolf_rift",
            () -> EntityType.Builder.of(RiftWolfRift::new, MobCategory.MISC)
                    .sized(2.5F, 3.3F).clientTrackingRange(12).updateInterval(1).build("riftlord:rift_wolf_rift"));

''' + wolf_anchor, 1)
riftlord_file.write_text(riftlord_source, encoding="utf-8")

client_file = JAVA / "Client.java"
client_source = client_file.read_text(encoding="utf-8")
wolf_renderer_anchor = 'e.registerEntityRenderer(RiftLord.RIFT_WOLF.get(), RiftWolfModel.Renderer::new);'
if client_source.count(wolf_renderer_anchor) != 1:
    raise SystemExit("Cannot find unique Rift Wolf renderer registration for custom rift.")
client_source = client_source.replace(wolf_renderer_anchor,
    'e.registerEntityRenderer(RiftLord.RIFT_WOLF_RIFT.get(), RiftWolfRiftRenderer::new);\n            ' + wolf_renderer_anchor, 1)
client_file.write_text(client_source, encoding="utf-8")

# A black obsidian hide with red hand-drawn rune marks; no purple palette.
rng = random.Random(231219)
wolf_img = Image.new("RGBA",(128,128),(8,8,11,255)); wp=wolf_img.load()
wolf_palette=[(7,7,10,255),(11,10,14,255),(16,15,19,255),(22,20,25,255),
              (29,25,29,255),(38,29,32,255),(51,26,31,255),(65,20,28,255)]
for yy in range(128):
    for xx in range(128):
        base=rng.choices(wolf_palette,[28,25,20,12,8,4,2,1])[0]
        if rng.random()<0.035: base=(43,13,20,255)
        wp[xx,yy]=base
wd=ImageDraw.Draw(wolf_img)
for x1,y1,x2,y2 in [(0,0,60,24),(62,0,127,24),(0,26,64,73),(66,26,127,54),
                    (66,56,127,84),(0,76,62,127),(64,86,127,127)]:
    wd.rectangle((x1,y1,x2,y2),fill=(9,8,12,255))
    wd.line((x1+1,y1+1,x2-1,y1+1),fill=(37,29,32,255),width=1)
    for yy in range(y1+3,y2-1,4):
        for xx in range(x1+3,x2-1,5):
            if rng.random()<0.68:
                wd.rectangle((xx,yy,xx+rng.randint(1,3),yy+1),
                    fill=rng.choice([(17,15,19,255),(24,20,24,255),(31,23,27,255)]))
def draw_rune(draw,x,y):
    glyphs=[[(0,9),(4,1),(7,7),(11,0),(14,9)],
            [(0,0),(5,5),(10,0),(10,10),(4,6),(0,10)],
            [(1,1),(1,10),(7,6),(13,10),(13,1)],
            [(0,5),(4,0),(8,5),(12,0),(15,6),(10,11),(5,8)]]
    pts=[(x+a,y+b) for a,b in glyphs[rng.randrange(len(glyphs))]]
    draw.line(pts,fill=(91,4,20,255),width=3,joint="curve")
    draw.line(pts,fill=(202,12,39,255),width=1)
    for px,py in pts[1:-1]: draw.point((px,py),fill=(255,54,72,255))
for x,y in [(5,4),(28,6),(47,8),(77,5),(103,8),(7,34),(25,45),(47,35),
            (70,32),(92,39),(109,60),(8,83),(30,95),(48,113),(70,98),(92,111),(111,91)]:
    draw_rune(wd,x,y)
for _ in range(28):
    x,y=rng.randint(2,124),rng.randint(2,124); pts=[(x,y)]
    for _ in range(rng.randint(2,5)):
        x=max(1,min(126,x+rng.choice([-3,-2,2,3])))
        y=max(1,min(126,y+rng.choice([1,2,3]))); pts.append((x,y))
    wd.line(pts,fill=(111,5,25,255),width=2)
    wd.line(pts,fill=(210,15,43,255),width=1)
wolf_texture_dir=ASSETS/"textures/entity"; wolf_texture_dir.mkdir(parents=True,exist_ok=True)
wolf_img.save(wolf_texture_dir/"rift_wolf.png")

# A hand-painted, vertically torn red-black portal texture rendered on its own entity.
rift_img=Image.new("RGBA",(128,192),(0,0,0,0)); rd=ImageDraw.Draw(rift_img)
outer=[(61,4),(77,12),(88,25),(82,39),(101,48),(91,62),(109,79),(93,92),(104,111),
       (86,124),(94,143),(77,158),(68,184),(53,169),(41,183),(37,158),(20,147),
       (34,129),(17,111),(31,94),(15,77),(33,62),(19,47),(39,35),(32,19),(49,13)]
inner=[(62,18),(73,28),(68,42),(80,57),(69,72),(80,87),(68,102),(75,119),(63,135),
       (59,163),(48,143),(54,127),(43,111),(55,94),(43,77),(56,61),(47,45),(56,34)]
rd.polygon(outer,fill=(10,6,11,238))
rd.line(outer+[outer[0]],fill=(72,8,22,255),width=7,joint="curve")
rd.polygon(inner,fill=(2,2,5,244))
rd.line(inner+[inner[0]],fill=(157,8,33,255),width=3,joint="curve")
rd.line(inner+[inner[0]],fill=(255,37,67,220),width=1,joint="curve")
crack=[(65,12),(57,31),(69,46),(54,62),(65,78),(50,95),(61,111),(48,130),(57,147),(51,172)]
rd.line(crack,fill=(100,4,23,255),width=9,joint="curve")
rd.line(crack,fill=(216,10,40,255),width=4,joint="curve")
rd.line(crack,fill=(255,59,78,255),width=1,joint="curve")
for cx,cy in [(58,31),(65,78),(50,95),(61,111),(57,147)]:
    rd.polygon([(cx-6,cy-2),(cx,cy-8),(cx+5,cy),(cx,cy+7)],fill=(110,5,25,220))
    rd.line([(cx-4,cy),(cx,cy-5),(cx+3,cy+1)],fill=(255,36,64,255),width=1)
for pts in [[(17,39),(7,31),(13,55),(24,62)],[(100,31),(119,22),(111,49),(97,56)],
            [(15,93),(4,85),(11,111),(25,116)],[(105,117),(124,109),(111,137),(96,142)],
            [(35,155),(23,166),(43,174),(48,160)],[(83,157),(101,170),(83,181),(72,164)]]:
    rd.polygon(pts,fill=(15,11,16,245))
    rd.line(pts+[pts[0]],fill=(120,7,29,255),width=2)
    rd.line(pts[1:3],fill=(231,21,48,255),width=1)
def portal_rune(draw,x,y,flip=False):
    points=[(0,0),(6,7),(0,14),(9,14),(15,7),(9,0)]
    if flip: points=[(15-a,b) for a,b in points]
    points=[(x+a,y+b) for a,b in points]
    draw.line(points,fill=(120,5,28,255),width=4,joint="curve")
    draw.line(points,fill=(255,38,65,255),width=1,joint="curve")
    draw.point((x+7,y+7),fill=(255,150,155,255))
for x,y,f in [(13,12,False),(99,12,True),(7,132,False),(104,145,True),(35,5,True),(82,179,False)]:
    portal_rune(rd,x,y,f)
for i in range(38):
    x=rng.choice([rng.randint(2,25),rng.randint(101,125)]); y=rng.randint(5,185)
    length=rng.randint(3,10)
    rd.polygon([(x,y),(x+rng.randint(-3,3),y+length),(x+rng.randint(2,6),y+length//2)],
               fill=rng.choice([(16,11,17,245),(37,10,19,255),(125,5,28,255)]))
    if i%3==0: rd.point((x+2,y+2),fill=(255,55,77,255))
rift_texture_dir = ASSETS / "textures/entity"
rift_texture_dir.mkdir(parents=True, exist_ok=True)
rift_img.save(rift_texture_dir/"rift_wolf_rift.png")

for locale,entries in {
    "ru_ru":{"entity.riftlord.rift_wolf":"Разломный волк",
             "message.riftlord.wolf_already_summoned":"У тебя уже есть разломный волк."},
    "en_us":{"entity.riftlord.rift_wolf":"Rift Wolf",
             "message.riftlord.wolf_already_summoned":"You already have a Rift Wolf."}
}.items():
    lang_path=ASSETS/"lang"/f"{locale}.json"
    lang_data=json.loads(lang_path.read_text(encoding="utf-8"))
    lang_data.update(entries)
    lang_path.write_text(json.dumps(lang_data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

print("Rift Wolf redesign applied: slim black rune model, custom animated rift renderer, single active wolf per owner, leap emergence.")
