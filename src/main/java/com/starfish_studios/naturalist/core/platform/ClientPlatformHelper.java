package com.starfish_studios.naturalist.core.platform;

import com.starfish_studios.naturalist.core.registry.*;
import net.fabricmc.fabric.api.blockrenderlayer.v1.BlockRenderLayerMap;
import net.fabricmc.fabric.api.client.rendereregistry.v1.EntityRendererRegistry;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderDispatcher;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.block.Block;

import java.util.function.Supplier;

public class ClientPlatformHelper {
    public static void setRenderLayer(Supplier<Block> block, RenderType type) {
        BlockRenderLayerMap.INSTANCE.putBlock(block.get(), type);
        BlockRenderLayerMap.INSTANCE.putBlock(NaturalistBlocks.CATTAIL.get(), RenderType.cutout());
    }

    public static <T extends Entity> void registerEntityRenderers(Supplier<EntityType<T>> type, RendererFactory<T> renderProvider) {
        EntityRendererRegistry.INSTANCE.register(type.get(), (dispatcher, context) -> renderProvider.create(dispatcher));
    }

    /** 1.16 renderers are made from the render dispatcher (1.17+ passes a context instead). */
    @FunctionalInterface
    public interface RendererFactory<T extends Entity> {
        EntityRenderer<T> create(EntityRenderDispatcher dispatcher);
    }
}
