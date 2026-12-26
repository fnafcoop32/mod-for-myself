package com.example.riftlord;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.PacketDistributor;

/** Compact four-choice interface; all offered item IDs are chosen and validated by the server. */
final class MasterArmorerScreen extends Screen {
    private static final int PANEL_W = 328;
    private static final int PANEL_H = 142;
    private static final int SLOT_W = 72;
    private final MasterArmorerChoicesPayload choices;
    private final ItemStack[] stacks = new ItemStack[4];

    MasterArmorerScreen(MasterArmorerChoicesPayload choices) {
        super(Component.translatable("screen.riftlord.master_armorer"));
        this.choices = choices;
        String[] ids = {choices.first(), choices.second(), choices.third(), choices.fourth()};
        for (int i = 0; i < ids.length; i++) {
            ResourceLocation key = ResourceLocation.tryParse(ids[i]);
            Item item = key == null ? null : BuiltInRegistries.ITEM.get(key);
            stacks[i] = item == null || item == net.minecraft.world.item.Items.AIR
                    ? ItemStack.EMPTY : new ItemStack(item);
        }
    }

    static void open(MasterArmorerChoicesPayload payload) {
        Minecraft.getInstance().setScreen(new MasterArmorerScreen(payload));
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        renderBackground(g, mouseX, mouseY, partialTick);
        int x = (width - PANEL_W) / 2;
        int y = (height - PANEL_H) / 2;
        g.fill(x - 3, y - 3, x + PANEL_W + 3, y + PANEL_H + 3, 0xFF15070D);
        g.fill(x, y, x + PANEL_W, y + PANEL_H, 0xEE250B16);
        g.fill(x, y, x + PANEL_W, y + 2, 0xFFFF315B);
        g.fill(x, y + PANEL_H - 2, x + PANEL_W, y + PANEL_H, 0xFFFF315B);
        g.drawCenteredString(font, title, width / 2, y + 10, 0xFFFF526F);
        g.drawCenteredString(font, Component.translatable("screen.riftlord.master_armorer.subtitle"),
                width / 2, y + 26, 0xFFE6CBD3);

        for (int i = 0; i < 4; i++) {
            int sx = x + 10 + i * (SLOT_W + 8);
            int sy = y + 46;
            boolean hovered = mouseX >= sx && mouseX < sx + SLOT_W
                    && mouseY >= sy && mouseY < sy + 78;
            g.fill(sx, sy, sx + SLOT_W, sy + 78, hovered ? 0xFF642138 : 0xFF35101F);
            g.fill(sx, sy, sx + SLOT_W, sy + 1, hovered ? 0xFFFF9AAA : 0xFFB32A4B);
            ItemStack stack = stacks[i];
            if (!stack.isEmpty()) {
                g.renderItem(stack, sx + 27, sy + 7);
                g.drawCenteredString(font, font.plainSubstrByWidth(stack.getHoverName().getString(), SLOT_W - 8),
                        sx + SLOT_W / 2, sy + 39, 0xFFF4E7EA);
            } else {
                g.drawCenteredString(font, Component.literal("—"), sx + SLOT_W / 2, sy + 20, 0xFFB99BA4);
            }
            g.fill(sx + 5, sy + 58, sx + SLOT_W - 5, sy + 73,
                    hovered ? 0xFFC52D52 : 0xFF81203C);
            g.drawCenteredString(font, Component.translatable("screen.riftlord.master_armorer.choose"),
                    sx + SLOT_W / 2, sy + 61, 0xFFFFFFFF);
        }
        g.drawCenteredString(font, Component.translatable("screen.riftlord.master_armorer.hint"),
                width / 2, y + 130, 0xFFBDA3AD);
        super.render(g, mouseX, mouseY, partialTick);
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button == 0) {
            int x = (width - PANEL_W) / 2;
            int y = (height - PANEL_H) / 2 + 46;
            for (int i = 0; i < 4; i++) {
                int sx = x + 10 + i * (SLOT_W + 8);
                if (mouseX >= sx && mouseX < sx + SLOT_W
                        && mouseY >= y + 58 && mouseY <= y + 78
                        && !stacks[i].isEmpty()) {
                    PacketDistributor.sendToServer(new MasterArmorerAbilityPayload(1, i, choices.session()));
                    Minecraft.getInstance().setScreen(null);
                    return true;
                }
            }
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean isPauseScreen() { return false; }
}
