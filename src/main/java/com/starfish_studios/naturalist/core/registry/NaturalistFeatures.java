package com.starfish_studios.naturalist.core.registry;

import com.starfish_studios.naturalist.Naturalist;
import net.fabricmc.fabric.api.biome.v1.BiomeModifications;
import net.minecraft.core.Registry;
import net.minecraft.data.BuiltinRegistries;
import net.minecraft.data.worldgen.Features;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.levelgen.GenerationStep;
import net.minecraft.world.level.levelgen.feature.ConfiguredFeature;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.blockplacers.DoublePlantPlacer;
import net.minecraft.world.level.levelgen.feature.blockplacers.SimpleBlockPlacer;
import net.minecraft.world.level.levelgen.feature.configurations.RandomPatchConfiguration;
import net.minecraft.world.level.levelgen.feature.stateproviders.SimpleStateProvider;

/**
 * Cattails along swamp shores and duckweed on swamp water. The 1.19 original used data-driven placed features
 * (and 1.19's mud and a savanna lake), which 1.16 doesn't have, so these are written in code instead.
 */
public class NaturalistFeatures {
    public static void register() {
        ConfiguredFeature<?, ?> cattails = Feature.RANDOM_PATCH.configured(
                new RandomPatchConfiguration.GrassConfigurationBuilder(
                        new SimpleStateProvider(NaturalistBlocks.CATTAIL.get().defaultBlockState()), new DoublePlantPlacer())
                        .tries(48).xspread(5).yspread(1).zspread(5).noProjection().needWater().build())
                .decorated(Features.Decorators.HEIGHTMAP_DOUBLE_SQUARE).count(6);
        ConfiguredFeature<?, ?> duckweed = Feature.RANDOM_PATCH.configured(
                new RandomPatchConfiguration.GrassConfigurationBuilder(
                        new SimpleStateProvider(NaturalistBlocks.DUCKWEED.get().defaultBlockState()), SimpleBlockPlacer.INSTANCE)
                        .tries(24).build())
                .decorated(Features.Decorators.HEIGHTMAP_DOUBLE_SQUARE).count(3);
        add("patch_cattail", cattails);
        add("patch_duckweed", duckweed);
    }

    private static void add(String name, ConfiguredFeature<?, ?> feature) {
        ResourceLocation id = new ResourceLocation(Naturalist.MOD_ID, name);
        Registry.register(BuiltinRegistries.CONFIGURED_FEATURE, id, feature);
        BiomeModifications.addFeature(NaturalistTags.Biomes.IS_SWAMP, GenerationStep.Decoration.VEGETAL_DECORATION,
                ResourceKey.create(Registry.CONFIGURED_FEATURE_REGISTRY, id));
    }
}
