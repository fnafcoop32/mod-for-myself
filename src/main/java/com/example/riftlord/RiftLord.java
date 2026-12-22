package com.example.riftlord;

import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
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
    static final DeferredHolder<Item, Item> RUBY = ITEMS.register("ruby",
            () -> new Item(new Item.Properties().fireResistant().rarity(Rarity.UNCOMMON)));
    static final DeferredHolder<Item, Item> REFINED_NETHERITE = ITEMS.register("refined_netherite",
            () -> new Item(new Item.Properties().fireResistant().rarity(Rarity.RARE)));
    static final DeferredHolder<Item, Item> MONARCH_METAL = ITEMS.register("monarch_metal",
            () -> new Item(new Item.Properties().fireResistant().rarity(Rarity.EPIC)));

    static final DeferredHolder<Block, Block> RIFT_PORTAL = BLOCKS.register("rift_portal",
            () -> new RiftPortalBlock(BlockBehaviour.Properties.of()
                    .noCollission().noOcclusion().strength(-1.0F, 3_600_000.0F)
                    .lightLevel(state -> 12).sound(SoundType.GLASS)));
    static final DeferredHolder<Item, Item> RIFT_PORTAL_ITEM = ITEMS.register("rift_portal",
            () -> new BlockItem(RIFT_PORTAL.get(), new Item.Properties()));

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
                    out.accept(REFINED_NETHERITE.get());
                    out.accept(MONARCH_METAL.get());
                    out.accept(RIFT_PORTAL_ITEM.get());
                })
                .build());
    }

    public RiftLord(IEventBus bus) {
        MATERIALS.register(bus);
        BLOCKS.register(bus);
        ITEMS.register(bus);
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
