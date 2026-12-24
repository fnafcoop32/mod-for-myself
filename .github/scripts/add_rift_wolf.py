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


# --- Rift Wolf v2: deep creature detailing, recall-through-rift, and rune double-jump. ---
write_java("RiftWolf.java", r'''
package com.example.riftlord;

import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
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
    private static final EntityDataAccessor<Integer> RUNE_JUMP_TICKS =
            SynchedEntityData.defineId(RiftWolf.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> RECALL_TICKS =
            SynchedEntityData.defineId(RiftWolf.class, EntityDataSerializers.INT);

    private int jumpsUsed;
    private boolean jumpWasDown;

    RiftWolf(EntityType<? extends TamableAnimal> type, Level level) {
        super(type, level);
    }

    static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 110.0)
                .add(Attributes.MOVEMENT_SPEED, 0.37)
                .add(Attributes.ARMOR, 16.0)
                .add(Attributes.ATTACK_DAMAGE, 12.0)
                .add(Attributes.FOLLOW_RANGE, 44.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.70);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(RUNE_JUMP_TICKS, 0);
        builder.define(RECALL_TICKS, 0);
    }

    int getRuneJumpTicks() {
        return entityData.get(RUNE_JUMP_TICKS);
    }

    int getRecallTicks() {
        return entityData.get(RECALL_TICKS);
    }

    boolean isRecalling() {
        return getRecallTicks() > 0;
    }

    void beginRecall() {
        if (!level().isClientSide && !isRecalling()) {
            entityData.set(RECALL_TICKS, 1);
            setOrderedToSit(false);
            ejectPassengers();
            setTarget(null);
            level().playSound(null, blockPosition(), SoundEvents.WITHER_AMBIENT,
                    SoundSource.HOSTILE, 0.62F, 1.42F);
        }
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(2, new WaterAvoidingRandomStrollGoal(this, 0.92));
        goalSelector.addGoal(3, new LookAtPlayerGoal(this, Player.class, 16.0F));
        goalSelector.addGoal(4, new RandomLookAroundGoal(this));
    }

    @Override
    public InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (isOwnedBy(player)) {
            if (player.isShiftKeyDown()) {
                if (!level().isClientSide) RiftWolfSummoning.beginRecall(this);
                return InteractionResult.sidedSuccess(level().isClientSide);
            }
            if (!isVehicle() && !isRecalling()) {
                if (!level().isClientSide) {
                    setOrderedToSit(false);
                    player.startRiding(this);
                }
                return InteractionResult.sidedSuccess(level().isClientSide);
            }
        }
        return super.mobInteract(player, hand);
    }

    @Override
    public LivingEntity getControllingPassenger() {
        return getFirstPassenger() instanceof Player player ? player : null;
    }

    @Override
    protected Vec3 getPassengerAttachmentPoint(
            net.minecraft.world.entity.Entity passenger,
            net.minecraft.world.entity.EntityDimensions dimensions,
            float scaleFactor) {
        return new Vec3(0.0, 1.53 * scaleFactor, 0.08);
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide) return;

        int runeTicks = entityData.get(RUNE_JUMP_TICKS);
        if (runeTicks > 0) entityData.set(RUNE_JUMP_TICKS, runeTicks - 1);

        int recallTicks = entityData.get(RECALL_TICKS);
        if (recallTicks > 0) {
            recallTicks++;
            entityData.set(RECALL_TICKS, recallTicks);

            // Gather, coil, then launch directly into the vertical tear.
            if (recallTicks == 7) {
                Vec3 forward = horizontalForward();
                setDeltaMovement(forward.scale(0.46).add(0.0, 0.66, 0.0));
                hasImpulse = true;
            }
            if (recallTicks >= 22) {
                RiftWolfSummoning.finishRecall(this);
                discard();
            }
            return;
        }

        if (onGround() && getDeltaMovement().y <= 0.08) jumpsUsed = 0;
    }

    private Vec3 horizontalForward() {
        float radians = getYRot() * ((float) Math.PI / 180.0F);
        Vec3 forward = new Vec3(-Math.sin(radians), 0.0, Math.cos(radians));
        return forward.lengthSqr() < 1.0E-5 ? new Vec3(0.0, 0.0, 1.0) : forward.normalize();
    }

    private void performRuneJump() {
        jumpsUsed = 2;
        Vec3 current = getDeltaMovement();
        Vec3 forward = horizontalForward();
        setDeltaMovement(
                current.x * 0.72 + forward.x * 0.12,
                0.82,
                current.z * 0.72 + forward.z * 0.12);
        hasImpulse = true;
        entityData.set(RUNE_JUMP_TICKS, 15);
        if (level() instanceof ServerLevel server) {
            RiftWolfSummoning.spawnJumpRune(server, position(), getYRot());
            server.playSound(null, blockPosition(), SoundEvents.RESPAWN_ANCHOR_CHARGE,
                    SoundSource.NEUTRAL, 0.82F, 1.55F);
        }
    }

    @Override
    public void travel(Vec3 travelVector) {
        if (isRecalling()) {
            if (getRecallTicks() < 7) setDeltaMovement(Vec3.ZERO);
            super.travel(Vec3.ZERO);
            return;
        }

        if (isAlive() && isVehicle() && getControllingPassenger() instanceof Player rider) {
            setYRot(rider.getYRot());
            yRotO = getYRot();
            setXRot(rider.getXRot() * 0.18F);
            setRot(getYRot(), getXRot());
            yBodyRot = getYRot();
            yHeadRot = yBodyRot;

            // NeoForge access transformer exposes the server-synchronised jump input.
            boolean jumpDown = rider.jumping;
            if (!level().isClientSide) {
                if (onGround() && getDeltaMovement().y <= 0.08) jumpsUsed = 0;
                if (jumpDown && !jumpWasDown) {
                    if (onGround()) {
                        jumpsUsed = 1;
                        Vec3 v = getDeltaMovement();
                        Vec3 f = horizontalForward();
                        setDeltaMovement(v.x * 0.78 + f.x * 0.08, 0.64,
                                v.z * 0.78 + f.z * 0.08);
                        hasImpulse = true;
                        level().playSound(null, blockPosition(), SoundEvents.WOLF_STEP,
                                SoundSource.NEUTRAL, 0.8F, 0.72F);
                    } else if (jumpsUsed == 1) {
                        performRuneJump();
                    }
                }
                jumpWasDown = jumpDown;
            }

            float forward = rider.zza;
            float strafe = rider.xxa * 0.68F;
            if (forward < 0.0F) forward *= 0.28F;
            setSpeed((float) getAttributeValue(Attributes.MOVEMENT_SPEED));
            super.travel(new Vec3(strafe, travelVector.y, forward));
        } else {
            jumpWasDown = false;
            super.travel(travelVector);
        }
    }

    @Override
    public boolean isFood(ItemStack stack) { return false; }

    @Override
    public AgeableMob getBreedOffspring(ServerLevel level, AgeableMob partner) { return null; }

    @Override
    public void die(DamageSource source) {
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
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

public final class RiftWolfSummonItem extends Item {
    public RiftWolfSummonItem(Properties properties) { super(properties); }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!level.isClientSide && level instanceof ServerLevel server) {
            if (player.isShiftKeyDown()) {
                if (RiftWolfSummoning.beginRecall(server, player)) {
                    player.getCooldowns().addCooldown(this, 20);
                } else {
                    player.displayClientMessage(Component.translatable("message.riftlord.wolf_not_found"), true);
                }
                return InteractionResultHolder.sidedSuccess(stack, false);
            }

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

            if (RiftWolfSummoning.begin(server, Vec3.atBottomCenterOf(spawn), player)) {
                player.getCooldowns().addCooldown(this, 45);
                // The call sigil is reusable: use Shift+RMB to recall the same wolf.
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
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.UUID;

final class RiftWolfSummoning {
    static final String OWNER_LOCK_KEY = "riftlord_has_rift_wolf";
    static final String OWNER_WOLF_UUID_KEY = "riftlord_rift_wolf_uuid";
    private record Pending(ServerLevel level, Vec3 pos, UUID owner, long started) {}
    private static final List<Pending> PENDING = new ArrayList<>();

    private RiftWolfSummoning() {}

    static boolean begin(ServerLevel level, Vec3 pos, Player owner) {
        var tag = owner.getPersistentData();
        if (tag.getBoolean(OWNER_LOCK_KEY)) {
            if (hasPending(owner.getUUID())) return false;
            if (tag.hasUUID(OWNER_WOLF_UUID_KEY)) return false;
            tag.remove(OWNER_LOCK_KEY);
        }
        tag.putBoolean(OWNER_LOCK_KEY, true);

        RiftWolfRift portal = RiftLord.RIFT_WOLF_RIFT.get().create(level);
        if (portal == null) {
            tag.remove(OWNER_LOCK_KEY);
            return false;
        }
        portal.moveTo(pos.x, pos.y, pos.z, owner.getYRot(), 0.0F);
        portal.setVisualType(RiftWolfRift.TYPE_RIFT);
        portal.setLifetime(66);
        portal.setNoGravity(true);
        portal.setInvulnerable(true);
        level.addFreshEntity(portal);

        PENDING.add(new Pending(level, pos, owner.getUUID(), level.getGameTime()));
        level.playSound(null, BlockPos.containing(pos), SoundEvents.END_PORTAL_SPAWN,
                SoundSource.PLAYERS, 0.76F, 0.64F);
        level.playSound(null, BlockPos.containing(pos), SoundEvents.WITHER_AMBIENT,
                SoundSource.PLAYERS, 0.34F, 1.48F);
        return true;
    }

    private static boolean hasPending(UUID owner) {
        for (Pending p : PENDING) if (p.owner().equals(owner)) return true;
        return false;
    }

    static boolean beginRecall(ServerLevel currentLevel, Player owner) {
        var tag = owner.getPersistentData();
        if (!tag.hasUUID(OWNER_WOLF_UUID_KEY)) return false;

        UUID wolfId = tag.getUUID(OWNER_WOLF_UUID_KEY);
        MinecraftServer server = currentLevel.getServer();
        for (ServerLevel level : server.getAllLevels()) {
            Entity found = level.getEntity(wolfId);
            if (found instanceof RiftWolf wolf && wolf.isAlive() && wolf.isOwnedBy(owner)) {
                return beginRecall(wolf);
            }
        }
        // Keep the lock if the wolf is merely in an unloaded chunk.
        return false;
    }

    static boolean beginRecall(RiftWolf wolf) {
        if (!(wolf.level() instanceof ServerLevel level) || wolf.isRecalling()) return false;

        Vec3 forward = wolf.getLookAngle().multiply(1.0, 0.0, 1.0);
        if (forward.lengthSqr() < 1.0E-4) forward = new Vec3(0.0, 0.0, 1.0);
        forward = forward.normalize();
        Vec3 riftPos = wolf.position().add(forward.scale(1.55));

        RiftWolfRift portal = RiftLord.RIFT_WOLF_RIFT.get().create(level);
        if (portal == null) return false;
        portal.moveTo(riftPos.x, riftPos.y, riftPos.z, wolf.getYRot(), 0.0F);
        portal.setVisualType(RiftWolfRift.TYPE_RIFT);
        portal.setLifetime(54);
        portal.setNoGravity(true);
        portal.setInvulnerable(true);
        level.addFreshEntity(portal);

        wolf.beginRecall();
        level.playSound(null, BlockPos.containing(riftPos), SoundEvents.END_PORTAL_SPAWN,
                SoundSource.PLAYERS, 0.72F, 0.92F);
        level.playSound(null, BlockPos.containing(wolf.position()), SoundEvents.RAVAGER_ROAR,
                SoundSource.HOSTILE, 0.52F, 1.62F);
        return true;
    }

    static void spawnJumpRune(ServerLevel level, Vec3 position, float yaw) {
        RiftWolfRift rune = RiftLord.RIFT_WOLF_RIFT.get().create(level);
        if (rune == null) return;
        rune.moveTo(position.x, position.y - 0.38, position.z, yaw, 0.0F);
        rune.setVisualType(RiftWolfRift.TYPE_JUMP_RUNE);
        rune.setLifetime(20);
        rune.setNoGravity(true);
        rune.setInvulnerable(true);
        level.addFreshEntity(rune);
    }

    static void finishRecall(RiftWolf wolf) {
        releaseOwner(wolf.level(), wolf.getOwnerUUID());
    }

    static void releaseOwner(Level level, UUID ownerId) {
        if (ownerId == null || level.getServer() == null) return;
        ServerPlayer owner = level.getServer().getPlayerList().getPlayer(ownerId);
        if (owner != null) {
            owner.getPersistentData().remove(OWNER_LOCK_KEY);
            owner.getPersistentData().remove(OWNER_WOLF_UUID_KEY);
        }
    }

    private static void releaseOwner(MinecraftServer server, UUID ownerId) {
        if (ownerId == null) return;
        ServerPlayer owner = server.getPlayerList().getPlayer(ownerId);
        if (owner != null) {
            owner.getPersistentData().remove(OWNER_LOCK_KEY);
            owner.getPersistentData().remove(OWNER_WOLF_UUID_KEY);
        }
    }

    static void serverTick(MinecraftServer server) {
        Iterator<Pending> iterator = PENDING.iterator();
        while (iterator.hasNext()) {
            Pending p = iterator.next();
            if (server.getLevel(p.level().dimension()) != p.level()) {
                releaseOwner(server, p.owner());
                iterator.remove();
                continue;
            }

            long age = p.level().getGameTime() - p.started();
            if (age < 0 || age > 70) {
                releaseOwner(server, p.owner());
                iterator.remove();
                continue;
            }

            if (age == 17) {
                ServerPlayer owner = server.getPlayerList().getPlayer(p.owner());
                if (owner == null || !owner.isAlive()) {
                    releaseOwner(server, p.owner());
                    iterator.remove();
                    continue;
                }

                RiftWolf wolf = RiftLord.RIFT_WOLF.get().create(p.level());
                if (wolf == null) {
                    releaseOwner(server, p.owner());
                    iterator.remove();
                    continue;
                }

                Vec3 towardOwner = owner.position().subtract(p.pos()).multiply(1.0, 0.0, 1.0);
                if (towardOwner.lengthSqr() < 1.0E-4) {
                    Vec3 look = owner.getLookAngle();
                    towardOwner = new Vec3(-look.x, 0.0, -look.z);
                }
                if (towardOwner.lengthSqr() < 1.0E-4) towardOwner = new Vec3(0.0, 0.0, -1.0);
                towardOwner = towardOwner.normalize();
                float yaw = (float) net.minecraft.util.Mth.wrapDegrees(
                        net.minecraft.util.Mth.atan2(-towardOwner.x, towardOwner.z)
                                * net.minecraft.util.Mth.RAD_TO_DEG);

                wolf.moveTo(p.pos().x, p.pos().y + 0.04, p.pos().z, yaw, 0.0F);
                wolf.tame(owner);
                wolf.setOrderedToSit(false);
                wolf.setPersistenceRequired();
                wolf.setDeltaMovement(towardOwner.scale(0.23).add(0.0, 0.76, 0.0));
                wolf.hasImpulse = true;

                if (!p.level().addFreshEntity(wolf)) {
                    releaseOwner(server, p.owner());
                    iterator.remove();
                    continue;
                }
                owner.getPersistentData().putUUID(OWNER_WOLF_UUID_KEY, wolf.getUUID());

                p.level().playSound(null, BlockPos.containing(p.pos()), SoundEvents.RAVAGER_ROAR,
                        SoundSource.HOSTILE, 0.82F, 1.36F);
                p.level().playSound(null, BlockPos.containing(p.pos()), SoundEvents.ANVIL_LAND,
                        SoundSource.HOSTILE, 0.34F, 1.72F);
            }
            if (age >= 66) iterator.remove();
        }
    }
}
''')

write_java("RiftWolfRift.java", r'''
package com.example.riftlord;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

final class RiftWolfRift extends Entity {
    static final int TYPE_RIFT = 0;
    static final int TYPE_JUMP_RUNE = 1;
    private static final EntityDataAccessor<Integer> VISUAL_TYPE =
            SynchedEntityData.defineId(RiftWolfRift.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> LIFETIME =
            SynchedEntityData.defineId(RiftWolfRift.class, EntityDataSerializers.INT);

    RiftWolfRift(EntityType<? extends RiftWolfRift> type, Level level) {
        super(type, level);
        noPhysics = true;
        setNoGravity(true);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(VISUAL_TYPE, TYPE_RIFT);
        builder.define(LIFETIME, 64);
    }

    void setVisualType(int type) { entityData.set(VISUAL_TYPE, type); }
    int getVisualType() { return entityData.get(VISUAL_TYPE); }
    void setLifetime(int ticks) { entityData.set(LIFETIME, Math.max(1, ticks)); }
    int getLifetime() { return entityData.get(LIFETIME); }

    @Override
    public void tick() {
        super.tick();
        setDeltaMovement(Vec3.ZERO);
        if (!level().isClientSide && tickCount >= getLifetime()) discard();
    }

    @Override protected void readAdditionalSaveData(CompoundTag tag) {}
    @Override protected void addAdditionalSaveData(CompoundTag tag) {}
    @Override public boolean shouldBeSaved() { return false; }
}
''')

write_java("RiftWolfRiftRenderer.java", r'''
package com.example.riftlord;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import org.joml.Matrix4f;

final class RiftWolfRiftRenderer extends EntityRenderer<RiftWolfRift> {
    private static final ResourceLocation RIFT_TEXTURE = ResourceLocation.fromNamespaceAndPath(
            RiftLord.ID, "textures/entity/rift_wolf_rift.png");
    private static final ResourceLocation RUNE_TEXTURE = ResourceLocation.fromNamespaceAndPath(
            RiftLord.ID, "textures/entity/rift_wolf_jump_rune.png");

    RiftWolfRiftRenderer(EntityRendererProvider.Context context) { super(context); }

    private static void quad(VertexConsumer out, PoseStack.Pose pose, float halfWidth,
                             float halfHeight, int alpha, int light) {
        Matrix4f matrix = pose.pose();
        out.addVertex(matrix, -halfWidth, -halfHeight, 0.0F).setColor(255,255,255,alpha)
                .setUv(0.0F,1.0F).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light)
                .setNormal(pose,0.0F,0.0F,1.0F);
        out.addVertex(matrix, halfWidth, -halfHeight, 0.0F).setColor(255,255,255,alpha)
                .setUv(1.0F,1.0F).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light)
                .setNormal(pose,0.0F,0.0F,1.0F);
        out.addVertex(matrix, halfWidth, halfHeight, 0.0F).setColor(255,255,255,alpha)
                .setUv(1.0F,0.0F).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light)
                .setNormal(pose,0.0F,0.0F,1.0F);
        out.addVertex(matrix, -halfWidth, halfHeight, 0.0F).setColor(255,255,255,alpha)
                .setUv(0.0F,0.0F).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light)
                .setNormal(pose,0.0F,0.0F,1.0F);
    }

    @Override
    public void render(RiftWolfRift entity, float entityYaw, float partialTick,
                       PoseStack poseStack, MultiBufferSource buffer, int packedLight) {
        float age = entity.tickCount + partialTick;
        float life = Math.max(1.0F, entity.getLifetime());
        float openTicks = entity.getVisualType() == RiftWolfRift.TYPE_JUMP_RUNE ? 3.0F : 8.0F;
        float closeAt = entity.getVisualType() == RiftWolfRift.TYPE_JUMP_RUNE ? life - 8.0F : life - 17.0F;
        float open = Math.min(1.0F, age / openTicks);
        float close = age < closeAt ? 1.0F : Math.max(0.0F, (life - age) / Math.max(1.0F, life - closeAt));
        float pulse = 1.0F + 0.035F * (float)Math.sin(age * 0.34F);
        int alpha = Math.max(0, Math.min(255, (int)(244.0F * open * close)));
        if (alpha <= 0) return;

        boolean rune = entity.getVisualType() == RiftWolfRift.TYPE_JUMP_RUNE;
        poseStack.pushPose();
        if (rune) {
            // The rune lies under the paws and turns as the wolf kicks off it.
            poseStack.translate(0.0D, 0.045D, 0.0D);
            poseStack.mulPose(Axis.XP.rotationDegrees(90.0F));
            poseStack.mulPose(Axis.ZP.rotationDegrees(age * 4.0F));
            float scale = (1.55F + 0.30F * (1.0F - close)) * open * pulse;
            poseStack.scale(scale, scale, 1.0F);
            VertexConsumer out = buffer.getBuffer(RenderType.entityTranslucent(RUNE_TEXTURE));
            quad(out, poseStack.last(), 0.5F, 0.5F, alpha, LightTexture.FULL_BRIGHT);
        } else {
            poseStack.translate(0.0D, 1.48D, 0.0D);
            poseStack.mulPose(this.entityRenderDispatcher.cameraOrientation());
            poseStack.scale(2.42F * open * close * pulse, 3.42F * open * close, 1.0F);

            // Three offset sheets create a layered tear instead of a flat vanilla particle column.
            VertexConsumer out = buffer.getBuffer(RenderType.entityTranslucent(RIFT_TEXTURE));
            PoseStack.Pose pose = poseStack.last();
            poseStack.pushPose();
            poseStack.mulPose(Axis.ZP.rotationDegrees(-4.5F));
            quad(out, poseStack.last(), 0.53F, 0.51F, alpha / 3, LightTexture.FULL_BRIGHT);
            poseStack.popPose();
            poseStack.pushPose();
            poseStack.mulPose(Axis.ZP.rotationDegrees(4.0F));
            quad(out, poseStack.last(), 0.49F, 0.49F, alpha / 2, LightTexture.FULL_BRIGHT);
            poseStack.popPose();
            quad(out, pose, 0.46F, 0.48F, alpha, LightTexture.FULL_BRIGHT);
        }
        poseStack.popPose();
        super.render(entity, entityYaw, partialTick, poseStack, buffer, packedLight);
    }

    @Override public ResourceLocation getTextureLocation(RiftWolfRift entity) {
        return entity.getVisualType() == RiftWolfRift.TYPE_JUMP_RUNE ? RUNE_TEXTURE : RIFT_TEXTURE;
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

final class RiftWolfModel extends HierarchicalModel<RiftWolf> {
    static final ModelLayerLocation LAYER = new ModelLayerLocation(
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "rift_wolf"), "main");

    private final ModelPart root, head, body, neck, leftFront, rightFront, leftBack, rightBack;
    private final ModelPart tail, tailTip, mane, crest, leftShoulder, rightShoulder;

    RiftWolfModel(ModelPart root) {
        this.root = root;
        head = root.getChild("head");
        body = root.getChild("body");
        neck = root.getChild("neck");
        leftFront = root.getChild("left_front");
        rightFront = root.getChild("right_front");
        leftBack = root.getChild("left_back");
        rightBack = root.getChild("right_back");
        tail = root.getChild("tail");
        tailTip = tail.getChild("tail_tip");
        mane = root.getChild("mane");
        crest = root.getChild("crest");
        leftShoulder = root.getChild("left_shoulder");
        rightShoulder = root.getChild("right_shoulder");
    }

    static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();

        // Long, narrow predator torso: high shoulder line, tucked waist, deep chest.
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(0, 28).addBox(-6.0F, -4.7F, -17.0F, 12.0F, 9.4F, 34.0F)
                .texOffs(0, 72).addBox(-5.0F, 3.5F, -12.0F, 10.0F, 2.0F, 24.0F)
                .texOffs(70, 88).addBox(-4.4F, -5.2F, -10.0F, 8.8F, 2.0F, 19.0F),
                PartPose.offset(0.0F, 12.0F, 0.0F));

        // Raised neck and angular throat make the head feel attached to a powerful chest.
        root.addOrReplaceChild("neck", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-5.3F, -5.4F, -11.0F, 10.6F, 10.8F, 17.0F)
                .texOffs(38, 0).addBox(-4.0F, -7.2F, -8.0F, 8.0F, 2.4F, 13.0F)
                .texOffs(80, 0).addBox(-5.7F, 1.0F, -8.0F, 11.4F, 3.0F, 10.0F),
                PartPose.offset(0.0F, 11.0F, -10.0F));

        // Heavy but narrow mane with layered side plates and a serrated silhouette.
        root.addOrReplaceChild("mane", CubeListBuilder.create()
                .texOffs(70, 20).addBox(-7.3F, -7.8F, -7.0F, 14.6F, 14.0F, 17.0F)
                .texOffs(70, 52).addBox(-6.3F, -9.6F, -2.0F, 12.6F, 3.0F, 13.0F)
                .texOffs(90, 72).addBox(-8.1F, -4.5F, -4.0F, 1.8F, 8.0F, 9.0F)
                .texOffs(110, 72).addBox(6.3F, -4.5F, -4.0F, 1.8F, 8.0F, 9.0F)
                .texOffs(90, 92).addBox(-5.4F, 5.5F, 5.5F, 10.8F, 2.2F, 7.0F),
                PartPose.offset(0.0F, 10.5F, -9.0F));

        // The tall broken dorsal crown reads as a silhouette, not a round collar.
        root.addOrReplaceChild("crest", CubeListBuilder.create()
                .texOffs(0, 92).addBox(-5.6F, -8.0F, -7.0F, 3.0F, 8.0F, 4.0F)
                .texOffs(16, 92).addBox(-2.2F, -11.0F, -4.0F, 4.4F, 11.0F, 5.0F)
                .texOffs(34, 92).addBox(2.6F, -8.0F, -1.0F, 3.0F, 8.0F, 4.0F)
                .texOffs(48, 92).addBox(-4.4F, -7.0F, 4.0F, 2.4F, 7.0F, 4.0F)
                .texOffs(62, 92).addBox(2.0F, -7.0F, 5.0F, 2.4F, 7.0F, 4.0F),
                PartPose.offset(0.0F, 9.6F, -7.0F));

        // Wedge-shaped skull, narrow cheek armor, long muzzle and upright ears.
        root.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-5.0F, -4.6F, -6.0F, 10.0F, 9.2F, 11.0F)
                .texOffs(42, 0).addBox(-3.2F, -2.7F, -14.5F, 6.4F, 5.2F, 10.0F)
                .texOffs(70, 100).addBox(-5.6F, -1.3F, -5.0F, 1.4F, 4.3F, 6.2F)
                .texOffs(86, 100).addBox(4.2F, -1.3F, -5.0F, 1.4F, 4.3F, 6.2F)
                .texOffs(44, 18).addBox(-2.1F, 1.0F, -13.2F, 4.2F, 1.8F, 7.5F)
                .texOffs(0, 20).addBox(-4.2F, -10.0F, -2.5F, 2.4F, 7.0F, 3.0F)
                .texOffs(14, 20).addBox(1.8F, -10.0F, -2.5F, 2.4F, 7.0F, 3.0F)
                .texOffs(104, 0).addBox(-4.6F, -2.1F, -10.0F, 1.1F, 1.5F, 1.0F)
                .texOffs(108, 0).addBox(3.5F, -2.1F, -10.0F, 1.1F, 1.5F, 1.0F),
                PartPose.offset(0.0F, 7.8F, -18.0F));

        // Long front legs, separate elbow guards and compact claws.
        root.addOrReplaceChild("left_front", CubeListBuilder.create()
                .texOffs(0, 104).addBox(-2.25F, 0.0F, -2.35F, 4.5F, 14.5F, 4.7F)
                .texOffs(20, 104).addBox(-2.65F, 10.8F, -2.8F, 5.3F, 3.5F, 5.7F)
                .texOffs(42, 104).addBox(-2.1F, 13.0F, -3.2F, 4.2F, 1.6F, 6.0F),
                PartPose.offset(-4.15F, 12.0F, -9.0F));
        root.addOrReplaceChild("right_front", CubeListBuilder.create()
                .texOffs(0, 104).addBox(-2.25F, 0.0F, -2.35F, 4.5F, 14.5F, 4.7F)
                .texOffs(20, 104).addBox(-2.65F, 10.8F, -2.8F, 5.3F, 3.5F, 5.7F)
                .texOffs(42, 104).addBox(-2.1F, 13.0F, -3.2F, 4.2F, 1.6F, 6.0F),
                PartPose.offset(4.15F, 12.0F, -9.0F));

        // Lean, muscular hind legs and stretched hocks.
        root.addOrReplaceChild("left_back", CubeListBuilder.create()
                .texOffs(62, 104).addBox(-2.45F, 0.0F, -2.45F, 4.9F, 8.5F, 4.9F)
                .texOffs(84, 104).addBox(-1.9F, 7.0F, -2.0F, 3.8F, 8.0F, 4.0F),
                PartPose.offset(-3.85F, 12.0F, 10.0F));
        root.addOrReplaceChild("right_back", CubeListBuilder.create()
                .texOffs(62, 104).addBox(-2.45F, 0.0F, -2.45F, 4.9F, 8.5F, 4.9F)
                .texOffs(84, 104).addBox(-1.9F, 7.0F, -2.0F, 3.8F, 8.0F, 4.0F),
                PartPose.offset(3.85F, 12.0F, 10.0F));

        // Shoulder ridges form a continuous armored silhouette with the mane.
        root.addOrReplaceChild("left_shoulder", CubeListBuilder.create()
                .texOffs(100, 20).addBox(-1.8F, -5.5F, -6.0F, 3.6F, 8.0F, 11.0F)
                .texOffs(100, 40).addBox(-1.2F, -7.0F, -4.0F, 2.4F, 2.5F, 7.0F),
                PartPose.offset(-6.0F, 11.0F, -7.0F));
        root.addOrReplaceChild("right_shoulder", CubeListBuilder.create()
                .texOffs(100, 20).addBox(-1.8F, -5.5F, -6.0F, 3.6F, 8.0F, 11.0F)
                .texOffs(100, 40).addBox(-1.2F, -7.0F, -4.0F, 2.4F, 2.5F, 7.0F),
                PartPose.offset(6.0F, 11.0F, -7.0F));

        root.addOrReplaceChild("tail", CubeListBuilder.create()
                .texOffs(108, 54).addBox(-1.65F, -1.0F, -1.0F, 3.3F, 8.0F, 3.3F)
                .texOffs(108, 68).addBox(-1.25F, 5.0F, 0.0F, 2.5F, 7.0F, 2.5F),
                PartPose.offset(0.0F, 11.0F, 15.0F))
                .addOrReplaceChild("tail_tip", CubeListBuilder.create()
                        .texOffs(108, 82).addBox(-1.1F, 0.0F, 0.0F, 2.2F, 7.0F, 2.2F)
                        .texOffs(118, 82).addBox(-0.5F, 5.0F, 0.5F, 1.0F, 4.0F, 1.0F),
                        PartPose.offset(0.0F, 10.0F, 0.0F));

        return LayerDefinition.create(mesh, 128, 128);
    }

    @Override public ModelPart root() { return root; }

    @Override
    public void setupAnim(RiftWolf entity, float limbSwing, float limbSwingAmount,
                          float ageInTicks, float netHeadYaw, float headPitch) {
        float gait = Mth.cos(limbSwing * 0.62F) * limbSwingAmount * 1.10F;
        float velocityY = (float) entity.getDeltaMovement().y;
        float leap = Mth.clamp(velocityY * 1.28F, 0.0F, 1.0F);

        head.yRot = netHeadYaw * Mth.DEG_TO_RAD * 0.72F;
        head.xRot = headPitch * Mth.DEG_TO_RAD * 0.56F;
        leftFront.xRot = gait - leap * 0.82F;
        rightFront.xRot = -gait - leap * 0.82F;
        rightBack.xRot = gait + leap * 0.58F;
        leftBack.xRot = -gait + leap * 0.58F;

        float runeTicks = entity.getRuneJumpTicks();
        float runePhase = runeTicks > 0 ? (15.0F - runeTicks) / 15.0F : 0.0F;
        float runeKick = runeTicks > 0 ? Mth.sin(runePhase * (float)Math.PI) : 0.0F;

        float recallTicks = entity.getRecallTicks();
        float recallCrouch = recallTicks > 0 && recallTicks < 8
                ? Mth.sin((recallTicks / 8.0F) * (float)Math.PI) : 0.0F;
        float recallLeap = recallTicks >= 7 && recallTicks < 17
                ? Mth.sin(((recallTicks - 7.0F) / 10.0F) * (float)Math.PI * 0.5F) : 0.0F;

        body.xRot = -leap * 0.16F - runeKick * 0.32F
                + recallCrouch * 0.24F - recallLeap * 0.24F
                + 0.018F * Mth.sin(ageInTicks * 0.08F);
        neck.xRot = -body.xRot * 0.52F;
        mane.xRot = -leap * 0.08F - runeKick * 0.13F;
        crest.xRot = 0.035F * Mth.sin(ageInTicks * 0.11F) - runeKick * 0.18F;
        leftShoulder.xRot = runeKick * 0.16F - recallCrouch * 0.12F;
        rightShoulder.xRot = runeKick * 0.16F - recallCrouch * 0.12F;

        if (runeTicks > 0) {
            leftFront.xRot = -0.72F - runeKick * 0.30F;
            rightFront.xRot = -0.72F - runeKick * 0.30F;
            leftBack.xRot = 0.92F + runeKick * 0.20F;
            rightBack.xRot = 0.92F + runeKick * 0.20F;
        }
        if (recallTicks > 0) {
            leftFront.xRot = -0.60F - recallLeap * 0.55F + recallCrouch * 0.35F;
            rightFront.xRot = -0.60F - recallLeap * 0.55F + recallCrouch * 0.35F;
            leftBack.xRot = 0.55F + recallLeap * 0.45F - recallCrouch * 0.30F;
            rightBack.xRot = 0.55F + recallLeap * 0.45F - recallCrouch * 0.30F;
        }

        tail.xRot = -0.30F + 0.15F * Mth.sin(ageInTicks * 0.16F) - runeKick * 0.16F;
        tail.yRot = 0.18F * Mth.sin(ageInTicks * 0.10F);
        tailTip.xRot = 0.10F * Mth.sin(ageInTicks * 0.20F) + runeKick * 0.24F;
    }

    static final class Renderer extends MobRenderer<RiftWolf, RiftWolfModel> {
        private static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(
                RiftLord.ID, "textures/entity/rift_wolf.png");

        Renderer(EntityRendererProvider.Context context) {
            super(context, new RiftWolfModel(context.bakeLayer(LAYER)), 0.90F);
        }

        @Override public ResourceLocation getTextureLocation(RiftWolf entity) { return TEXTURE; }
    }
}
''')

# NeoForge 1.21.1 sends the rider's jump state to the server, but the LivingEntity
# field is protected. Expose only that field through the standard access transformer.
at_dir = ROOT / "resources/META-INF"
at_dir.mkdir(parents=True, exist_ok=True)
at_file = at_dir / "accesstransformer.cfg"
at_lines = at_file.read_text(encoding="utf-8").splitlines() if at_file.exists() else []
at_entry = "public net.minecraft.world.entity.LivingEntity jumping"
if at_entry not in at_lines:
    at_lines.append(at_entry)
at_file.write_text("\n".join(at_lines) + "\n", encoding="utf-8")

# A second visual skin for the rune bounce: an engraved seal seen from above.
rng = random.Random(24122026)
rune_img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
rr = ImageDraw.Draw(rune_img)
center = (64, 64)
# Broken outer ring, inset hot ring and the six radial rune gates.
for radius, color, width in [(59, (36, 5, 14, 210), 7), (53, (125, 5, 27, 245), 3),
                             (46, (235, 20, 49, 225), 2), (36, (62, 5, 17, 220), 4),
                             (32, (255, 43, 69, 220), 1)]:
    rr.ellipse((64-radius, 64-radius, 64+radius, 64+radius), outline=color, width=width)
for arc in range(8):
    a0 = arc * 45 + 5
    a1 = a0 + 29
    rr.arc((5, 5, 123, 123), a0, a1, fill=(255, 37, 64, 255), width=3)
    angle = math.radians(arc * 45)
    x = int(64 + math.cos(angle) * 55)
    y = int(64 + math.sin(angle) * 55)
    rr.polygon([(x, y), (x + 4, y - 7), (x + 9, y), (x + 4, y + 7)],
               fill=(18, 9, 15, 245), outline=(178, 8, 35, 255))
# Central wolf-eye sigil and four cross-glyphs.
rr.polygon([(64, 38), (78, 64), (64, 90), (50, 64)], fill=(12, 6, 12, 230),
           outline=(174, 8, 37, 255))
rr.line([(64, 42), (64, 86)], fill=(255, 35, 66, 255), width=3)
rr.line([(43, 64), (85, 64)], fill=(255, 35, 66, 255), width=2)
rr.polygon([(64, 52), (72, 64), (64, 76), (56, 64)], fill=(92, 4, 24, 245),
           outline=(255, 85, 101, 255))
for angle in (0, 90, 180, 270):
    rr.arc((24, 24, 104, 104), angle + 8, angle + 62, fill=(235, 16, 49, 235), width=3)
for i in range(28):
    angle = rng.random() * math.tau
    radius = rng.randint(55, 62)
    x, y = int(64 + math.cos(angle)*radius), int(64 + math.sin(angle)*radius)
    rr.line([(x, y), (x + rng.randint(-3,3), y + rng.randint(-5,5))],
            fill=(255, rng.randint(18,55), rng.randint(48,80), 230), width=1)
rune_dir = ASSETS / "textures/entity"
rune_dir.mkdir(parents=True, exist_ok=True)
rune_img.save(rune_dir / "rift_wolf_jump_rune.png")

# Improve the wolf atlas: layered obsidian plates, visible scarlet rune chains,
# cool charcoal highlights, and no purple/blue pixels.
wolf = Image.new("RGBA", (128, 128), (7, 7, 10, 255))
p = wolf.load()
for y in range(128):
    for x in range(128):
        shade = rng.choices(
            [(6,6,9,255),(10,10,14,255),(15,14,18,255),(21,19,23,255),
             (29,25,29,255),(39,29,32,255)],
            [25,28,21,14,8,4])[0]
        if rng.random() < 0.025:
            shade = (49, 23, 29, 255)
        p[x,y] = shade
wd = ImageDraw.Draw(wolf)

# Distinct plates with bevel-like highlights and dark seams.
for box in [(0,0,58,24),(60,0,127,24),(0,26,66,70),(68,26,127,52),
            (68,54,127,82),(0,72,64,127),(66,84,127,127)]:
    x1,y1,x2,y2 = box
    wd.rectangle(box, fill=(9,8,12,255))
    wd.line((x1+2,y1+2,x2-2,y1+2), fill=(52,42,45,255), width=1)
    wd.line((x1+2,y1+3,x1+2,y2-2), fill=(30,26,31,255), width=1)
    wd.line((x1+3,y2-2,x2-2,y2-2), fill=(4,4,7,255), width=2)
    for yy in range(y1+5,y2-3,4):
        for xx in range(x1+4,x2-3,5):
            if rng.random() < 0.47:
                wd.rectangle((xx,yy,xx+rng.randint(1,3),yy+1),
                             fill=rng.choice([(18,17,21,255),(25,22,26,255),(34,27,30,255)]))

# Runic script: sharp angular glyphs, nested red shadow, bright core.
glyphs = [
    [(0,12),(4,2),(8,9),(13,0),(17,12)],
    [(0,0),(8,6),(15,0),(13,14),(6,9),(1,15)],
    [(1,0),(1,14),(8,7),(15,14),(15,0)],
    [(0,6),(5,0),(10,7),(15,0),(19,7),(13,15),(6,11)],
    [(0,0),(4,7),(0,14),(10,14),(15,7),(10,0)]
]
def rune_glyph(draw,x,y,scale=1,flip=False):
    points = glyphs[rng.randrange(len(glyphs))]
    if flip:
        points = [(max(a for a,b in points)-a,b) for a,b in points]
    points = [(x+a*scale,y+b*scale) for a,b in points]
    draw.line(points, fill=(72,3,18,255), width=4*scale, joint="curve")
    draw.line(points, fill=(185,7,35,255), width=2*scale, joint="curve")
    draw.line(points, fill=(255,44,68,255), width=max(1,scale))
    for px,py in points[1:-1]:
        draw.rectangle((px,py,px+scale,py+scale), fill=(255,106,112,255))

# Long rune chains along spine, shoulder guards, forelegs, and face plates.
for x,y,sc,flip in [
    (5,34,1,False),(24,38,1,True),(43,44,1,False),(8,48,1,True),
    (70,31,1,False),(90,33,1,True),(109,36,1,False),
    (7,86,1,True),(26,91,1,False),(45,98,1,True),
    (71,94,1,False),(91,102,1,True),(108,111,1,False),
    (5,7,1,False),(24,9,1,True),(44,8,1,False),(73,8,1,True),(96,9,1,False)
]:
    rune_glyph(wd,x,y,sc,flip)

# Bright eye cuts and claw highlights.
wd.line([(24,12),(30,12),(34,15),(29,17),(24,15),(24,12)], fill=(255,30,61,255), width=2)
wd.line([(89,12),(95,12),(99,15),(94,17),(89,15),(89,12)], fill=(255,30,61,255), width=2)
for x in (4,8,12,116,120,124):
    wd.line((x,116,x+2,123), fill=(130,7,28,255), width=1)
    wd.point((x+1,119), fill=(255,67,81,255))

# Thin cracked lines tie the separate plates together.
for _ in range(22):
    x,y=rng.randint(2,125),rng.randint(2,125)
    points=[(x,y)]
    for _ in range(rng.randint(2,4)):
        x=max(1,min(126,x+rng.choice([-3,-2,2,3])))
        y=max(1,min(126,y+rng.choice([-2,-1,1,2])))
        points.append((x,y))
    wd.line(points, fill=(112,4,25,255), width=2)
    wd.line(points, fill=(220,12,43,255), width=1)

wolf.save(rune_dir / "rift_wolf.png")

# Update localized interaction feedback.
for locale, entries in {
    "ru_ru": {
        "message.riftlord.wolf_not_found": "Разломный волк не найден поблизости или сейчас не загружен.",
        "message.riftlord.wolf_already_summoned": "У тебя уже есть разломный волк."
    },
    "en_us": {
        "message.riftlord.wolf_not_found": "Your Rift Wolf could not be found or is not currently loaded.",
        "message.riftlord.wolf_already_summoned": "You already have a Rift Wolf."
    }
}.items():
    lang_path = ASSETS / "lang" / f"{locale}.json"
    lang_data = json.loads(lang_path.read_text(encoding="utf-8"))
    lang_data.update(entries)
    lang_path.write_text(json.dumps(lang_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print("Rift Wolf v2 installed: owner recall animation, reusable call item, rune-assisted double jump, new model and hand-painted rune atlases.")


# Keep the jump seal exactly at ground contact beneath the wolf's paws.
summoning_java = JAVA / "RiftWolfSummoning.java"
summoning_source = summoning_java.read_text(encoding="utf-8")
old_rune_position = 'rune.moveTo(position.x, position.y - 0.38, position.z, yaw, 0.0F);'
new_rune_position = 'rune.moveTo(position.x, position.y + 0.02, position.z, yaw, 0.0F);'
if summoning_source.count(old_rune_position) != 1:
    raise SystemExit("Could not locate unique jump-rune placement; refusing to move its height blindly.")
summoning_java.write_text(summoning_source.replace(old_rune_position, new_rune_position, 1), encoding="utf-8")

# A two-beat rune jump: the body compresses over the seal, then the hind legs kick away.
model_java = JAVA / "RiftWolfModel.java"
model_source = model_java.read_text(encoding="utf-8")
old_phase = '''        float runeTicks = entity.getRuneJumpTicks();
        float runePhase = runeTicks > 0 ? (15.0F - runeTicks) / 15.0F : 0.0F;
        float runeKick = runeTicks > 0 ? Mth.sin(runePhase * (float)Math.PI) : 0.0F;'''
new_phase = '''        float runeTicks = entity.getRuneJumpTicks();
        float runeAge = runeTicks > 0 ? 15.0F - runeTicks : 0.0F;
        float runeCrouch = runeTicks > 11
                ? Mth.sin(Mth.clamp(runeAge / 4.0F, 0.0F, 1.0F) * Mth.HALF_PI) : 0.0F;
        float runeKick = runeTicks > 0
                ? Mth.sin(Mth.clamp((runeAge - 4.0F) / 11.0F, 0.0F, 1.0F) * (float)Math.PI) : 0.0F;'''
if model_source.count(old_phase) != 1:
    raise SystemExit("Could not locate unique rune jump animation phase block.")
model_source = model_source.replace(old_phase, new_phase, 1)
old_body = '''        body.xRot = -leap * 0.16F - runeKick * 0.32F
                + recallCrouch * 0.24F - recallLeap * 0.24F
                + 0.018F * Mth.sin(ageInTicks * 0.08F);'''
new_body = '''        body.xRot = -leap * 0.16F + runeCrouch * 0.22F - runeKick * 0.40F
                + recallCrouch * 0.24F - recallLeap * 0.24F
                + 0.018F * Mth.sin(ageInTicks * 0.08F);'''
if model_source.count(old_body) != 1:
    raise SystemExit("Could not locate unique body animation assignment.")
model_source = model_source.replace(old_body, new_body, 1)
old_limbs = '''        if (runeTicks > 0) {
            leftFront.xRot = -0.72F - runeKick * 0.30F;
            rightFront.xRot = -0.72F - runeKick * 0.30F;
            leftBack.xRot = 0.92F + runeKick * 0.20F;
            rightBack.xRot = 0.92F + runeKick * 0.20F;
        }'''
new_limbs = '''        if (runeTicks > 0) {
            // First fold and load the hind legs on the seal, then extend into the air.
            leftFront.xRot = -0.18F + runeCrouch * 0.56F - runeKick * 0.72F;
            rightFront.xRot = -0.18F + runeCrouch * 0.56F - runeKick * 0.72F;
            leftBack.xRot = 0.16F - runeCrouch * 0.62F + runeKick * 1.08F;
            rightBack.xRot = 0.16F - runeCrouch * 0.62F + runeKick * 1.08F;
            tail.xRot -= runeCrouch * 0.12F;
            tailTip.xRot += runeKick * 0.28F;
        }'''
if model_source.count(old_limbs) != 1:
    raise SystemExit("Could not locate unique rune limb animation block.")
model_source = model_source.replace(old_limbs, new_limbs, 1)
model_java.write_text(model_source, encoding="utf-8")

# Redraw the portal as a deep, irregular tear with several layers of black stone,
# a narrow incandescent core, broken rune chains, and detached splinters.
portal = Image.new("RGBA", (128, 192), (0, 0, 0, 0))
pd = ImageDraw.Draw(portal)

# Soft wine-red halo kept close to the wound rather than filling the whole sprite.
for width, color in [(26, (30, 2, 12, 45)), (18, (76, 3, 21, 64)), (10, (132, 5, 28, 72))]:
    pd.line([(64, 4), (54, 25), (72, 43), (51, 64), (69, 87),
             (48, 108), (66, 131), (50, 154), (62, 187)],
            fill=color, width=width, joint="curve")

# Broken, asymmetrical obsidian silhouette.
outer = [
    (57,3),(75,10),(84,23),(79,37),(98,47),(88,61),(109,74),(94,90),
    (106,107),(89,121),(99,139),(81,151),(73,184),(58,169),(45,187),
    (38,163),(21,151),(33,132),(15,116),(29,98),(12,81),(31,65),
    (17,49),(37,37),(29,20),(46,13)
]
inner = [
    (61,17),(72,28),(66,41),(80,56),(67,72),(81,87),(66,103),(76,119),
    (62,134),(60,161),(49,143),(55,126),(42,110),(56,93),(42,77),
    (56,61),(45,45),(56,33)
]
pd.polygon(outer, fill=(8,7,11,245))
pd.line(outer+[outer[0]], fill=(44,29,33,255), width=9, joint="curve")
pd.line(outer+[outer[0]], fill=(103,5,26,255), width=3, joint="curve")
pd.polygon(inner, fill=(1,1,4,252))
pd.line(inner+[inner[0]], fill=(121,5,29,255), width=4, joint="curve")
pd.line(inner+[inner[0]], fill=(235,14,47,255), width=1, joint="curve")

# Plates have bevel highlights on one side and deep seams on the other.
for pts in [
    [(18,35),(7,28),(12,57),(26,65),(30,52)],
    [(101,28),(121,20),(112,51),(96,58),(91,43)],
    [(14,91),(3,81),(10,116),(26,124),(31,107)],
    [(107,104),(125,98),(114,131),(97,139),(93,120)],
    [(34,151),(22,165),(41,180),(52,164)],
    [(84,151),(104,165),(84,185),(72,164)]
]:
    pd.polygon(pts, fill=(14,12,17,255))
    pd.line(pts+[pts[0]], fill=(61,39,42,255), width=2)
    pd.line(pts[1:3], fill=(149,6,33,255), width=2)
    pd.line(pts[2:4], fill=(3,3,6,255), width=2)

# A split, uneven red core; no flat straight line.
crack = [(64,8),(55,27),(68,43),(53,59),(67,76),(49,94),
         (62,110),(47,129),(59,146),(50,176)]
pd.line(crack, fill=(77,2,19,255), width=11, joint="curve")
pd.line(crack, fill=(166,4,31,255), width=6, joint="curve")
pd.line(crack, fill=(255,25,58,255), width=2, joint="curve")
pd.line([(63,12),(60,29),(68,43),(62,59)], fill=(255,116,117,220), width=1)
for cx, cy in [(58,28),(67,76),(50,94),(62,110),(55,146)]:
    pd.polygon([(cx-7,cy-2),(cx,cy-9),(cx+6,cy),(cx,cy+8)],
               fill=(106,4,24,235), outline=(222,9,40,255))
    pd.line([(cx-4,cy+2),(cx,cy-5),(cx+4,cy+1)], fill=(255,66,82,255), width=2)

# Rune links on the frame; each one is partly broken as if the portal is tearing apart.
def portal_glyph(draw, x, y, flip=False, scale=1):
    points = [(0,0),(6,6),(1,13),(10,13),(16,7),(11,0)]
    if flip: points = [(16-a,b) for a,b in points]
    points = [(x+a*scale,y+b*scale) for a,b in points]
    draw.line(points, fill=(72,2,17,255), width=5*scale, joint="curve")
    draw.line(points, fill=(199,8,39,255), width=2*scale, joint="curve")
    draw.line(points, fill=(255,58,76,255), width=max(1,scale))
    draw.point((x+8*scale,y+7*scale), fill=(255,167,158,255))

for x,y,flip in [(9,11,False),(99,9,True),(4,137,True),(104,146,False),
                 (30,5,False),(83,176,True),(7,72,False),(111,75,True)]:
    portal_glyph(pd,x,y,flip)

# Individual chips and splinters float just outside the jagged edge.
for i in range(46):
    left_side = rng.random() < 0.5
    x = rng.randint(2, 25) if left_side else rng.randint(102, 126)
    y = rng.randint(3, 188)
    pts = [(x,y),(x+rng.randint(-5,5),y+rng.randint(3,9)),
           (x+rng.randint(2,8),y+rng.randint(-2,5))]
    pd.polygon(pts, fill=rng.choice([(12,10,15,250),(38,9,20,255),
                                     (91,4,23,255),(145,5,31,240)]))
    if i % 4 == 0:
        pd.line(pts[:2], fill=(255,37,62,240), width=1)

portal_dir = ASSETS / "textures/entity"
portal_dir.mkdir(parents=True, exist_ok=True)
portal.save(portal_dir / "rift_wolf_rift.png")

print("Rift Wolf v2.1 polish applied: jump rune aligned to ground, two-beat rune kick, and a deeper hand-painted wolf rift.")


# Entity is abstract at this hook; RiftWolfRift must define its own synced fields without super().
rift_entity_java = JAVA / "RiftWolfRift.java"
rift_entity_source = rift_entity_java.read_text(encoding="utf-8")
bad_super = "        super.defineSynchedData(builder);\n"
if rift_entity_source.count(bad_super) != 1:
    raise SystemExit("Expected one abstract Entity defineSynchedData super call in RiftWolfRift.")
rift_entity_java.write_text(rift_entity_source.replace(bad_super, "", 1), encoding="utf-8")
print("RiftWolfRift synced-data definition corrected for direct Entity subclass.")
