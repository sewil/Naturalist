package com.starfish_studios.naturalist.client.renderer;

import com.starfish_studios.naturalist.Naturalist;
import com.starfish_studios.naturalist.client.model.ZebraModel;
import com.starfish_studios.naturalist.common.entity.Zebra;
import net.fabricmc.api.EnvType;
import net.fabricmc.api.Environment;
import net.minecraft.client.renderer.entity.AbstractHorseRenderer;
import net.minecraft.client.renderer.entity.EntityRenderDispatcher;
import net.minecraft.resources.ResourceLocation;

@Environment(EnvType.CLIENT)
public class ZebraRenderer extends AbstractHorseRenderer<Zebra, ZebraModel> {
    public ZebraRenderer(EntityRenderDispatcher context) {
        super(context, new ZebraModel(), 1.1F);
    }

    @Override
    public ResourceLocation getTextureLocation(Zebra entity) {
        return new ResourceLocation(Naturalist.MOD_ID, "textures/entity/zebra.png");
    }
}
