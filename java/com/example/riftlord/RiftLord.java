package com.example.riftlord;

import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.*;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.event.level.LevelEvent;
import net.neoforged.neoforge.event.server.ServerStoppingEvent;
import net.minecraft.server.level.ServerLevel;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import java.util.*;

@Mod(RiftLord.ID)
public class RiftLord {
    public static final String ID = "riftlord";
    static final DeferredRegister<Item> ITEMS = DeferredRegister.create(Registries.ITEM, ID);
    static final DeferredRegister<Block> BLOCKS = DeferredRegister.create(Registries.BLOCK, ID);
    static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITY_TYPES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, ID);
    static final DeferredRegister<EntityType<?>> ENTITY_TYPES = DeferredRegister.create(Registries.ENTITY_TYPE, ID);
    static final DeferredRegister<ArmorMaterial> MATERIALS = DeferredRegister.create(Registries.ARMOR_MATERIAL, ID);

    static final Holder<ArmorMaterial> RIFT = MATERIALS.register("rift", () -> new ArmorMaterial(
            Map.of(ArmorItem.Type.HELMET, 3, ArmorItem.Type.CHESTPLATE, 8,
                   ArmorItem.Type.LEGGINGS, 6, ArmorItem.Type.BOOTS, 3),
            15, SoundEvents.ARMOR_EQUIP_NETHERITE, () -> Ingredient.of(Items.NETHERITE_INGOT),
            List.of(new ArmorMaterial.Layer(ResourceLocation.fromNamespaceAndPath(ID, "rift"))),
            3f, 0.1f));

    // Keep this order stable: Abilities.fullSet uses chestplate, leggings, boots.
    static final List<DeferredHolder<Item, ArmorItem>> ARMOR = List.of(
            armor("rift_chestplate", ArmorItem.Type.CHESTPLATE),
            armor("rift_leggings", ArmorItem.Type.LEGGINGS),
            armor("rift_boots", ArmorItem.Type.BOOTS));
    static final DeferredHolder<Item, ArmorItem> HELMET =
            armor("rift_helmet", ArmorItem.Type.HELMET);

    static DeferredHolder<Item, ArmorItem> armor(String name, ArmorItem.Type type) {
        return ITEMS.register(name, () -> new ArmorItem(RIFT, type,
                new Item.Properties().durability(type.getDurability(37))));
    }

    // Blood Monarch progression items.
    static final DeferredHolder<Item, Item> BLOOD_HEART = ITEMS.register("blood_heart",
            () -> new Item(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));
    static final DeferredHolder<Item, Item> CRIMSON_SHARD = ITEMS.register("crimson_shard",
            () -> new Item(new Item.Properties().fireResistant().rarity(Rarity.RARE)));
    static final DeferredHolder<Item, Item> RIFT_THREAD = ITEMS.register("rift_thread",
            () -> new Item(new Item.Properties()));
    static final DeferredHolder<Item, Item> EXECUTIONER_BRAND = ITEMS.register("executioner_brand",
            () -> new Item(new Item.Properties()));
    static final DeferredHolder<Item, Item> SENTINEL_CORE = ITEMS.register("sentinel_core",
            () -> new Item(new Item.Properties()));
    static final DeferredHolder<Item, Item> BLADE_SHARD = ITEMS.register("blade_shard",
            () -> new Item(new Item.Properties()));
    static final DeferredHolder<Item, Item> RUBY = ITEMS.register("ruby",
            () -> new Item(new Item.Properties().fireResistant().rarity(Rarity.UNCOMMON)));
    static final DeferredHolder<Item, Item> REFINED_NETHERITE = ITEMS.register("refined_netherite",
            () -> new Item(new Item.Properties().fireResistant().rarity(Rarity.RARE)));
    static final DeferredHolder<Item, Item> MONARCH_METAL = ITEMS.register("monarch_metal",
            () -> new Item(new Item.Properties().fireResistant().rarity(Rarity.EPIC)));

    // Custom black/crimson decorative blocks shared by rift arenas and Crimson Bounds.
    static final DeferredHolder<Block, Block> RIFT_BRICK = BLOCKS.register("rift_brick",
            () -> new Block(BlockBehaviour.Properties.of().strength(4.5F, 12.0F).sound(SoundType.DEEPSLATE)));
    static final DeferredHolder<Block, Block> RIFT_RUNE = BLOCKS.register("rift_rune",
            () -> new Block(BlockBehaviour.Properties.of().strength(5.0F, 18.0F)
                    .lightLevel(state -> 6).sound(SoundType.DEEPSLATE)));
    static final DeferredHolder<Block, Block> RIFT_CRYSTAL = BLOCKS.register("rift_crystal",
            () -> new Block(BlockBehaviour.Properties.of().strength(3.0F, 10.0F)
                    .lightLevel(state -> 11).sound(SoundType.AMETHYST)));

    static final DeferredHolder<Item, Item> RIFT_BRICK_ITEM = ITEMS.register("rift_brick",
            () -> new BlockItem(RIFT_BRICK.get(), new Item.Properties()));
    static final DeferredHolder<Item, Item> RIFT_RUNE_ITEM = ITEMS.register("rift_rune",
            () -> new BlockItem(RIFT_RUNE.get(), new Item.Properties()));
    static final DeferredHolder<Item, Item> RIFT_CRYSTAL_ITEM = ITEMS.register("rift_crystal",
            () -> new BlockItem(RIFT_CRYSTAL.get(), new Item.Properties()));

    static final DeferredHolder<Block, Block> RIFT_PORTAL = BLOCKS.register("rift_portal",
            () -> new RiftPortalBlock(BlockBehaviour.Properties.of()
                    .noCollission().noOcclusion().strength(-1.0F, 3_600_000.0F)
                    .lightLevel(state -> state.getValue(RiftPortalBlock.CORE) ? 12 : 0).sound(SoundType.GLASS)));
    static final DeferredHolder<Item, Item> RIFT_PORTAL_ITEM = ITEMS.register("rift_portal",
            () -> new BlockItem(RIFT_PORTAL.get(), new Item.Properties()));
    static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RiftPortalBlockEntity>> RIFT_PORTAL_ENTITY =
            BLOCK_ENTITY_TYPES.register("rift_portal", () -> BlockEntityType.Builder
                    .of(RiftPortalBlockEntity::new, RIFT_PORTAL.get()).build(null));

    static final DeferredHolder<Block, Block> RIFT_CACHE = BLOCKS.register("rift_cache",
            () -> new RiftCacheBlock(BlockBehaviour.Properties.of().strength(7.0F, 1_200.0F)
                    .requiresCorrectToolForDrops().sound(SoundType.NETHERITE_BLOCK).lightLevel(state -> 5)));
    static final DeferredHolder<Item, Item> RIFT_CACHE_ITEM = ITEMS.register("rift_cache",
            () -> new BlockItem(RIFT_CACHE.get(), new Item.Properties().stacksTo(1)));
    static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RiftCacheBlockEntity>> RIFT_CACHE_ENTITY =
            BLOCK_ENTITY_TYPES.register("rift_cache", () -> BlockEntityType.Builder
                    .of(RiftCacheBlockEntity::new, RIFT_CACHE.get()).build(null));

    static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftMage>> RIFT_MAGE = ENTITY_TYPES.register("rift_mage",
            () -> EntityType.Builder.of(RiftMobs.RiftMage::new, MobCategory.MONSTER)
                    .sized(0.82F, 2.10F).clientTrackingRange(10).build("riftlord:rift_mage"));
    static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftExecutioner>> RIFT_EXECUTIONER = ENTITY_TYPES.register("rift_executioner",
            () -> EntityType.Builder.of(RiftMobs.RiftExecutioner::new, MobCategory.MONSTER)
                    .sized(1.18F, 2.90F).clientTrackingRange(12).build("riftlord:rift_executioner"));
    static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftSentinel>> RIFT_SENTINEL = ENTITY_TYPES.register("rift_sentinel",
            () -> EntityType.Builder.of(RiftMobs.RiftSentinel::new, MobCategory.MONSTER)
                    .sized(0.95F, 2.85F).clientTrackingRange(12).build("riftlord:rift_sentinel"));
    static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.FallenBlade>> FALLEN_BLADE = ENTITY_TYPES.register("fallen_blade",
            () -> EntityType.Builder.of(RiftMobs.FallenBlade::new, MobCategory.MONSTER)
                    .sized(0.7F, 1.95F).clientTrackingRange(12).build("riftlord:fallen_blade"));

    static final DeferredHolder<Item, Item> RIFT_MAGE_SPAWN_EGG = ITEMS.register("rift_mage_spawn_egg",
            () -> new SpawnEggItem(RIFT_MAGE.get(), 0x4A0A12, 0xE02040, new Item.Properties()));
    static final DeferredHolder<Item, Item> RIFT_EXECUTIONER_SPAWN_EGG = ITEMS.register("rift_executioner_spawn_egg",
            () -> new SpawnEggItem(RIFT_EXECUTIONER.get(), 0x1A0508, 0xC01830, new Item.Properties()));
    static final DeferredHolder<Item, Item> RIFT_SENTINEL_SPAWN_EGG = ITEMS.register("rift_sentinel_spawn_egg",
            () -> new SpawnEggItem(RIFT_SENTINEL.get(), 0x2A1018, 0xFF3040, new Item.Properties()));
    static final DeferredHolder<Item, Item> FALLEN_BLADE_SPAWN_EGG = ITEMS.register("fallen_blade_spawn_egg",
            () -> new SpawnEggItem(FALLEN_BLADE.get(), 0x180810, 0xFF5060, new Item.Properties()));

    static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, ID);

    static {
        TABS.register("main", () -> CreativeModeTab.builder()
                .title(Component.translatable("itemGroup.riftlord"))
                .icon(() -> new ItemStack(HELMET.get()))
                .displayItems((params, out) -> {
                    out.accept(HELMET.get());
                    ARMOR.forEach(a -> out.accept(a.get()));
                    out.accept(BLOOD_HEART.get());
                    out.accept(CRIMSON_SHARD.get());
                    out.accept(RUBY.get());
                    out.accept(RIFT_THREAD.get());
                    out.accept(EXECUTIONER_BRAND.get());
                    out.accept(SENTINEL_CORE.get());
                    out.accept(BLADE_SHARD.get());
                    out.accept(REFINED_NETHERITE.get());
                    out.accept(MONARCH_METAL.get());
                    out.accept(RIFT_BRICK_ITEM.get());
                    out.accept(RIFT_RUNE_ITEM.get());
                    out.accept(RIFT_CRYSTAL_ITEM.get());
                    out.accept(RIFT_CACHE_ITEM.get());
                    out.accept(RIFT_MAGE_SPAWN_EGG.get());
                    out.accept(RIFT_EXECUTIONER_SPAWN_EGG.get());
                    out.accept(RIFT_SENTINEL_SPAWN_EGG.get());
                    out.accept(FALLEN_BLADE_SPAWN_EGG.get());
                })
                .build());
    }

    public RiftLord(IEventBus bus) {
        MATERIALS.register(bus);
        BLOCKS.register(bus);
        BLOCK_ENTITY_TYPES.register(bus);
        ENTITY_TYPES.register(bus);
        ITEMS.register(bus);
        bus.addListener((net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent e) -> {
            e.put(RIFT_MAGE.get(), RiftMobs.RiftMage.createAttributes().build());
            e.put(RIFT_EXECUTIONER.get(), RiftMobs.RiftExecutioner.createAttributes().build());
            e.put(RIFT_SENTINEL.get(), RiftMobs.RiftSentinel.createAttributes().build());
            e.put(FALLEN_BLADE.get(), RiftMobs.FallenBlade.createAttributes().build());
        });
        TABS.register(bus);
        bus.addListener((RegisterPayloadHandlersEvent e) -> {
            var net = e.registrar("1");
            net.playToServer(UsePayload.TYPE, UsePayload.CODEC,
                    (payload, ctx) -> Abilities.use(ctx.player(), payload.ability()));
            net.playToClient(FxPayload.TYPE, FxPayload.CODEC, (payload, ctx) -> SlashFx.add(payload));
            net.playToClient(PhasePayload.TYPE, PhasePayload.CODEC, (payload, ctx) -> PhaseClient.accept(payload));
            net.playToClient(PosePayload.TYPE, PosePayload.CODEC, (payload, ctx) -> Client.abilityPose(payload));
            net.playToClient(MeleeSlashPayload.TYPE, MeleeSlashPayload.CODEC, (payload, ctx) -> MeleeSlashFx.add(payload));
            net.playToClient(DomainFxPayload.TYPE, DomainFxPayload.CODEC,
                    (payload, ctx) -> Client.domainFx(payload));
        });
        NeoForge.EVENT_BUS.addListener((PlayerTickEvent.Post e) -> Abilities.tick(e.getEntity()));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> Abilities.forget(e.getEntity()));
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.tick.ServerTickEvent.Post e) -> {
            Abilities.serverTick(e.getServer());
            RiftArenaManager.serverTick(e.getServer());
        });
        NeoForge.EVENT_BUS.addListener((LevelEvent.Unload e) -> {
            if (e.getLevel() instanceof ServerLevel level) Abilities.clearLevel(level);
        });
        NeoForge.EVENT_BUS.addListener((ServerStoppingEvent e) -> Abilities.clearAllDomains());
        // восстановить блоки, если прошлый запуск закончился вылетом
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.server.ServerStartedEvent e) ->
                e.getServer().getAllLevels().forEach(level -> Journal.of(level).restoreAll(level)));
        Phase.init();
        Abilities.init();
        RiftArenaManager.init();
        if (FMLEnvironment.dist.isClient()) Client.init(bus);
    }
}
