package com.starfish_studios.naturalist.client.model;

import com.starfish_studios.naturalist.common.entity.Zebra;
import net.fabricmc.api.EnvType;
import net.fabricmc.api.Environment;
import net.minecraft.client.model.ChestedHorseModel;

/** 1.16 has no baked model layers: the zebra uses the vanilla chested-horse model, which already shows chests. */
@Environment(value= EnvType.CLIENT)
public class ZebraModel extends ChestedHorseModel<Zebra> {
    public ZebraModel() {
        super(0.0F);
    }
}
