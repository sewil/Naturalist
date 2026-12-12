package com.starfish_studios.naturalist.core.registry;

import com.starfish_studios.naturalist.Naturalist;
import net.fabricmc.fabric.api.biome.v1.BiomeSelectionContext;
import net.fabricmc.fabric.api.tag.TagRegistry;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.Tag;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Biome.BiomeCategory;
import net.minecraft.world.level.block.Block;

import java.util.Arrays;
import java.util.EnumSet;
import java.util.Set;
import java.util.function.Predicate;

public class NaturalistTags {
    public static class BlockTags {

        public static final Tag<Block> MOTHS_ATTRACTED_TO = tag("moths_attracted_to");

        public static final Tag<Block> FIREFLIES_SPAWNABLE_ON = tag("fireflies_spawnable_on");
        public static final Tag<Block> DRAGONFLIES_SPAWNABLE_ON = tag("dragonflies_spawnable_on");
        public static final Tag<Block> VULTURES_SPAWNABLE_ON = tag("vultures_spawnable_on");
        public static final Tag<Block> DUCKS_SPAWNABLE_ON = tag("ducks_spawnable_on");


        public static final Tag<Block> RHINO_CHARGE_BREAKABLE = tag("rhino_charge_breakable");
        public static final Tag<Block> VULTURE_PERCH_BLOCKS = tag("vulture_perch_blocks");


        public static final Tag<Block> CATTAIL_PLACEABLE = tag("cattail_placeable");
        public static final Tag<Block> ALLIGATOR_EGG_LAYABLE_ON = tag("alligator_egg_layable_on");
        public static final Tag<Block> TORTOISE_EGG_LAYABLE_ON = tag("tortoise_egg_layable_on");


        private static Tag<Block> tag(String name) {
            return TagRegistry.block(new ResourceLocation(Naturalist.MOD_ID, name));
        }
    }

    public static class ItemTags {

        public static final Tag<Item> HYENA_FOOD_ITEMS = tag("hyena_food_items");
        public static final Tag<Item> OSTRICH_FOOD_ITEMS = tag("ostrich_food_items");

        public static final Tag<Item> BEAR_TEMPT_ITEMS = tag("bear_tempt_items");
        public static final Tag<Item> SNAKE_TEMPT_ITEMS = tag("snake_tempt_items");
        public static final Tag<Item> SNAKE_TAME_ITEMS = tag("snake_tame_items");
        public static final Tag<Item> BIRD_FOOD_ITEMS = tag("bird_food_items");
        public static final Tag<Item> GIRAFFE_FOOD_ITEMS = tag("giraffe_food_items");
        public static final Tag<Item> BOAR_FOOD_ITEMS = tag("boar_food_items");
        public static final Tag<Item> ALLIGATOR_FOOD_ITEMS = tag("alligator_food_items");
        public static final Tag<Item> LIZARD_TEMPT_ITEMS = tag("lizard_tempt_items");
        public static final Tag<Item> TORTOISE_TEMPT_ITEMS = tag("tortoise_tempt_items");
        public static final Tag<Item> DUCK_FOOD_ITEMS = tag("duck_food_items");

        private static Tag<Item> tag(String name) {
            return TagRegistry.item(new ResourceLocation(Naturalist.MOD_ID, name));
        }
    }

    public static class EntityTypes {
        public static final Tag<EntityType<?>> OSTRICH_PREDATORS = tag("ostrich_predators");
        public static final Tag<EntityType<?>> BEAR_HOSTILES = tag("bear_hostiles");
        public static final Tag<EntityType<?>> SNAKE_HOSTILES = tag("snake_hostiles");
        public static final Tag<EntityType<?>> DEER_PREDATORS = tag("deer_predators");
        public static final Tag<EntityType<?>> LION_HOSTILES = tag("lion_hostiles");
        public static final Tag<EntityType<?>> VULTURE_HOSTILES = tag("vulture_hostiles");
        public static final Tag<EntityType<?>> CATFISH_HOSTILES = tag("catfish_hostiles");
        public static final Tag<EntityType<?>> ALLIGATOR_HOSTILES = tag("alligator_hostiles");
        public static final Tag<EntityType<?>> BOAR_HOSTILES = tag("boar_hostiles");
        public static final Tag<EntityType<?>> ANIMAL_CRATE_BLACKLISTED = tag("animal_crate_blacklist");

        private static Tag<EntityType<?>> tag(String name) {
            return TagRegistry.entityType(new ResourceLocation(Naturalist.MOD_ID, name));
        }
    }

    /**
     * Where each animal spawns. 1.16 has no biome tags, so these select biomes by category
     * (our own choice of biomes, not the upstream tag files). Cold biomes are left out for warm-climate animals.
     */
    public static class Biomes {
        public static final Predicate<BiomeSelectionContext> HAS_BEAR = categories(BiomeCategory.FOREST, BiomeCategory.TAIGA);
        public static final Predicate<BiomeSelectionContext> HAS_DEER = categories(BiomeCategory.FOREST, BiomeCategory.TAIGA, BiomeCategory.PLAINS);
        public static final Predicate<BiomeSelectionContext> HAS_SNAIL = warm(BiomeCategory.FOREST, BiomeCategory.SWAMP, BiomeCategory.JUNGLE);
        public static final Predicate<BiomeSelectionContext> HAS_FIREFLY = warm(BiomeCategory.SWAMP, BiomeCategory.FOREST);
        public static final Predicate<BiomeSelectionContext> HAS_BUTTERFLY = warm(BiomeCategory.PLAINS, BiomeCategory.FOREST, BiomeCategory.JUNGLE);
        public static final Predicate<BiomeSelectionContext> HAS_SNAKE = warm(BiomeCategory.PLAINS, BiomeCategory.FOREST, BiomeCategory.SWAMP);
        public static final Predicate<BiomeSelectionContext> HAS_RATTLESNAKE = categories(BiomeCategory.DESERT, BiomeCategory.MESA);
        public static final Predicate<BiomeSelectionContext> HAS_CORAL_SNAKE = categories(BiomeCategory.JUNGLE, BiomeCategory.SAVANNA);
        public static final Predicate<BiomeSelectionContext> HAS_BLUEJAY = categories(BiomeCategory.TAIGA);
        public static final Predicate<BiomeSelectionContext> HAS_CANARY = categories(BiomeCategory.SAVANNA, BiomeCategory.JUNGLE);
        public static final Predicate<BiomeSelectionContext> HAS_CARDINAL = warm(BiomeCategory.FOREST);
        public static final Predicate<BiomeSelectionContext> HAS_ROBIN = warm(BiomeCategory.PLAINS, BiomeCategory.FOREST);
        public static final Predicate<BiomeSelectionContext> HAS_RHINO = categories(BiomeCategory.SAVANNA);
        public static final Predicate<BiomeSelectionContext> HAS_LION = categories(BiomeCategory.SAVANNA);
        public static final Predicate<BiomeSelectionContext> HAS_ELEPHANT = categories(BiomeCategory.SAVANNA);
        public static final Predicate<BiomeSelectionContext> HAS_ZEBRA = categories(BiomeCategory.SAVANNA);
        public static final Predicate<BiomeSelectionContext> HAS_GIRAFFE = categories(BiomeCategory.SAVANNA);
        public static final Predicate<BiomeSelectionContext> HAS_HIPPO = categories(BiomeCategory.SAVANNA);
        public static final Predicate<BiomeSelectionContext> HAS_VULTURE = categories(BiomeCategory.SAVANNA, BiomeCategory.DESERT, BiomeCategory.MESA);
        public static final Predicate<BiomeSelectionContext> HAS_BOAR = categories(BiomeCategory.FOREST, BiomeCategory.TAIGA);
        public static final Predicate<BiomeSelectionContext> HAS_DRAGONFLY = warm(BiomeCategory.SWAMP, BiomeCategory.RIVER);
        public static final Predicate<BiomeSelectionContext> HAS_CATFISH = warm(BiomeCategory.SWAMP, BiomeCategory.RIVER);
        public static final Predicate<BiomeSelectionContext> HAS_ALLIGATOR = categories(BiomeCategory.SWAMP);
        public static final Predicate<BiomeSelectionContext> HAS_BASS = warm(BiomeCategory.RIVER, BiomeCategory.SWAMP);
        public static final Predicate<BiomeSelectionContext> HAS_LIZARD = categories(BiomeCategory.DESERT, BiomeCategory.MESA, BiomeCategory.SAVANNA, BiomeCategory.JUNGLE);
        public static final Predicate<BiomeSelectionContext> HAS_TORTOISE = categories(BiomeCategory.DESERT, BiomeCategory.SAVANNA, BiomeCategory.JUNGLE);
        public static final Predicate<BiomeSelectionContext> HAS_DUCK = warm(BiomeCategory.SWAMP, BiomeCategory.RIVER);

        public static final Predicate<BiomeSelectionContext> IS_FOREST = categories(BiomeCategory.FOREST);
        public static final Predicate<BiomeSelectionContext> IS_SAVANNA = categories(BiomeCategory.SAVANNA);
        public static final Predicate<BiomeSelectionContext> IS_SWAMP = categories(BiomeCategory.SWAMP);

        private static Predicate<BiomeSelectionContext> categories(BiomeCategory... categories) {
            Set<BiomeCategory> set = EnumSet.copyOf(Arrays.asList(categories));
            return context -> set.contains(context.getBiome().getBiomeCategory());
        }

        /** Like {@link #categories}, but only where it doesn't snow. */
        private static Predicate<BiomeSelectionContext> warm(BiomeCategory... categories) {
            return categories(categories).and(context -> context.getBiome().getPrecipitation() != Biome.Precipitation.SNOW);
        }
    }
}
