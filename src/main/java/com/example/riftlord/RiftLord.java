package com.example.riftlord;

import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.*;
import net.minecraft.world.item.crafting.Ingredient;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import java.util.*;

@Mod(RiftLord.ID)
public class RiftLord {
    public static final String ID = "riftlord";
    static final DeferredRegister<Item> ITEMS = DeferredRegister.create(Registries.ITEM, ID);
    static final DeferredRegister<ArmorMaterial> MATERIALS = DeferredRegister.create(Registries.ARMOR_MATERIAL, ID);

    static final Holder<ArmorMaterial> RIFT = MATERIALS.register("rift", () -> new ArmorMaterial(
            Map.of(ArmorItem.Type.HELMET, 3, ArmorItem.Type.CHESTPLATE, 8,
                   ArmorItem.Type.LEGGINGS, 6, ArmorItem.Type.BOOTS, 3),
            15, SoundEvents.ARMOR_EQUIP_NETHERITE, () -> Ingredient.of(Items.NETHERITE_INGOT),
            List.of(new ArmorMaterial.Layer(ResourceLocation.fromNamespaceAndPath(ID, "rift"))),
            3f, 0.1f));

    static final List<DeferredHolder<Item, ArmorItem>> ARMOR = List.of(
            armor("rift_helmet", ArmorItem.Type.HELMET),
            armor("rift_chestplate", ArmorItem.Type.CHESTPLATE),
            armor("rift_leggings", ArmorItem.Type.LEGGINGS),
            armor("rift_boots", ArmorItem.Type.BOOTS));

    static DeferredHolder<Item, ArmorItem> armor(String name, ArmorItem.Type type) {
        return ITEMS.register(name, () -> new ArmorItem(RIFT, type,
                new Item.Properties().durability(type.getDurability(37))));
    }

    public RiftLord(IEventBus bus) {
        MATERIALS.register(bus);
        ITEMS.register(bus);
        bus.addListener((BuildCreativeModeTabContentsEvent e) -> {
            if (e.getTabKey() == CreativeModeTabs.COMBAT) ARMOR.forEach(a -> e.accept(a.get()));
        });
        bus.addListener((RegisterPayloadHandlersEvent e) -> e.registrar("1").playToServer(
                UsePayload.TYPE, UsePayload.CODEC,
                (payload, ctx) -> Abilities.use(ctx.player(), payload.ability())));
        NeoForge.EVENT_BUS.addListener((PlayerTickEvent.Post e) -> Abilities.tick(e.getEntity()));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> Abilities.forget(e.getEntity()));
        if (FMLEnvironment.dist.isClient()) Client.init(bus);
    }
}
