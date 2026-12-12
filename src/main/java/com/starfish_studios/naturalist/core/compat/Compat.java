package com.starfish_studios.naturalist.core.compat;

import net.minecraft.tags.Tag;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** Small helpers for 1.17+ methods that 1.16 lacks. */
public final class Compat {
    public static final float DEG_TO_RAD = (float) Math.PI / 180.0F;
    public static final float RAD_TO_DEG = 180.0F / (float) Math.PI;

    private Compat() {
    }

    public static boolean is(ItemStack stack, Item item) {
        return stack.getItem() == item;
    }

    public static boolean is(ItemStack stack, Tag<Item> tag) {
        return stack.getItem().is(tag);
    }
}
