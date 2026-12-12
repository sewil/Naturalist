package com.starfish_studios.naturalist.core.registry.fabric;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonParseException;
import com.starfish_studios.naturalist.Naturalist;
import net.fabricmc.loader.api.FabricLoader;

import java.io.IOException;
import java.io.Reader;
import java.io.Writer;
import java.nio.file.Files;
import java.nio.file.Path;

/** Spawn settings, read from config/naturalist.json (written with the defaults on first start). */
public class NaturalistConfigFabric {
    private static NaturalistConfigFabric instance;

    public static NaturalistConfigFabric get() {
        if (instance == null) {
            Path path = FabricLoader.getInstance().getConfigDir().resolve(Naturalist.MOD_ID + ".json");
            Gson gson = new GsonBuilder().setPrettyPrinting().create();
            try {
                if (Files.exists(path)) {
                    try (Reader reader = Files.newBufferedReader(path)) {
                        instance = gson.fromJson(reader, NaturalistConfigFabric.class);
                    }
                }
                if (instance == null) instance = new NaturalistConfigFabric();
                try (Writer writer = Files.newBufferedWriter(path)) {
                    gson.toJson(instance, writer);
                }
            } catch (IOException | JsonParseException e) {
                Naturalist.LOGGER.error("Couldn't read " + path + ", using the defaults", e);
                if (instance == null) instance = new NaturalistConfigFabric();
            }
        }
        return instance;
    }


    // MISC ANIMALS

    public int fireflySpawnWeight = 500;
    public int bluejaySpawnWeight = 8;
    public int canarySpawnWeight = 8;
    public int cardinalSpawnWeight = 8;
    public int robinSpawnWeight = 8;
    public int butterflySpawnWeight = 6;
    public int snailSpawnWeight = 5;
    public int snakeSpawnWeight = 4;


    // FOREST ANIMALS

    public int coralSnakeSpawnWeight = 4;
    public int rattlesnakeSpawnWeight = 4;
    public int bearSpawnWeight = 8;
    public int deerSpawnWeight = 8;


    // DRYLAND ANIMALS

    public int rhinoSpawnWeight = 15;
    public int lionSpawnWeight = 8;
    public int elephantSpawnWeight = 10;
    public int zebraSpawnWeight = 10;
    public int giraffeSpawnWeight = 10;
    public int hippoSpawnWeight = 15;
    public int vultureSpawnWeight = 15;
    public int boarSpawnWeight = 15;


    // SWAMPLAND ANIMALS

    public int dragonflySpawnWeight = 8;
    public int catfishSpawnWeight = 5;
    public int alligatorSpawnWeight = 15;
    public int bassSpawnWeight = 8;
    public int lizardSpawnWeight = 15;
    public int tortoiseSpawnWeight = 6;
    public int duckSpawnWeight = 15;


    // ADD VANILLA ANIMALS

    public int forestRabbitSpawnWeight = 6;
    public int forestFoxSpawnWeight = 6;


    // REMOVE VANILLA ANIMALS

    public boolean removeSavannaFarmAnimals = true;
    public boolean removeSwampFarmAnimals = true;
}
