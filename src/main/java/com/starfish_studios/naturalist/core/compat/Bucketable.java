package com.starfish_studios.naturalist.core.compat;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;

/** A mob that can be picked up in a bucket. 1.16 only has this for fish (AbstractFish), so the port adds its own. */
public interface Bucketable {
    boolean fromBucket();

    void setFromBucket(boolean fromBucket);

    void saveToBucketTag(ItemStack stack);

    void loadFromBucketTag(CompoundTag tag);

    ItemStack getBucketItemStack();

    SoundEvent getPickupSound();

    /** Keeps the name, health and a few flags of the mob in the bucket. */
    static void saveDefaultDataToBucketTag(Mob mob, ItemStack stack) {
        if (mob.hasCustomName()) {
            stack.setHoverName(mob.getCustomName());
        }
        CompoundTag tag = stack.getOrCreateTag();
        if (mob.isNoAi()) tag.putBoolean("NoAI", true);
        if (mob.isSilent()) tag.putBoolean("Silent", true);
        if (mob.isNoGravity()) tag.putBoolean("NoGravity", true);
        if (mob.isInvulnerable()) tag.putBoolean("Invulnerable", true);
        tag.putFloat("Health", mob.getHealth());
    }

    static void loadDefaultDataFromBucketTag(Mob mob, CompoundTag tag) {
        if (tag.contains("NoAI")) mob.setNoAi(tag.getBoolean("NoAI"));
        if (tag.contains("Silent")) mob.setSilent(tag.getBoolean("Silent"));
        if (tag.contains("NoGravity")) mob.setNoGravity(tag.getBoolean("NoGravity"));
        if (tag.contains("Invulnerable")) mob.setInvulnerable(tag.getBoolean("Invulnerable"));
        if (tag.contains("Health", 99)) mob.setHealth(tag.getFloat("Health"));
    }
}
