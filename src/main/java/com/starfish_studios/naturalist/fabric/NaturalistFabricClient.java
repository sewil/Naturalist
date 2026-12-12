package com.starfish_studios.naturalist.fabric;

import net.fabricmc.fabric.api.object.builder.v1.client.model.FabricModelPredicateProviderRegistry;

import com.starfish_studios.naturalist.NaturalistClient;
import com.starfish_studios.naturalist.client.model.ZebraModel;
import com.starfish_studios.naturalist.client.renderer.ZebraRenderer;
import com.starfish_studios.naturalist.core.registry.*;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendereregistry.v1.EntityRendererRegistry;
import net.minecraft.client.renderer.entity.ThrownItemRenderer;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;

public class NaturalistFabricClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        NaturalistClient.init();
        registerEntityRenders();

        FabricModelPredicateProviderRegistry.register(NaturalistItems.BUTTERFLY.get(), new ResourceLocation("variant"), (stack, world, entity) -> {
            CompoundTag compoundTag = stack.getTag();
            if (compoundTag != null && compoundTag.contains("Variant")) {
                return (float)compoundTag.getInt("Variant") / 5;
            }
            return 0.2F;
        });

        FabricModelPredicateProviderRegistry.register(NaturalistItems.MOTH.get(), new ResourceLocation("variant"), (stack, world, entity) -> {
            CompoundTag compoundTag = stack.getTag();
            if (compoundTag != null && compoundTag.contains("Variant")) {
                return (float)compoundTag.getInt("Variant") / 2;
            }
            return 0;
        });

    }

    private void registerEntityRenders() {
        EntityRendererRegistry.INSTANCE.register(NaturalistEntityTypes.DUCK_EGG.get(), (dispatcher, context) -> new ThrownItemRenderer<>(dispatcher, context.getItemRenderer(), 1.0F, false));
    }
}
