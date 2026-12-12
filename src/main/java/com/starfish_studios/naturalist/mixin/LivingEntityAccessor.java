package com.starfish_studios.naturalist.mixin;

import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

/** isDamageSourceBlocked is private in 1.16 (public from 1.17); Elephant and Rhino check shields with it. */
@Mixin(LivingEntity.class)
public interface LivingEntityAccessor {
    @Invoker("isDamageSourceBlocked")
    boolean callIsDamageSourceBlocked(DamageSource source);
}
