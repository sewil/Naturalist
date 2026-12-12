# Naturalist, ported to Minecraft 1.16.5 (Fabric)

An unofficial port of the **code** of [Naturalist](https://github.com/crispytwig/Naturalist) 3.0.3 (1.19.2 branch) by
Starfish Studios to Minecraft 1.16.5 on Fabric, for a private server.

## What is and isn't included

Naturalist's code is MIT-licensed, and so is this port of it. Upstream's resources (textures, models, animations,
sounds, loot tables, recipes, tags and other data in `*/src/main/resources/`) are **All Rights Reserved**, so this
branch removes them and ships none of them. Everything under `src/main/resources/assets` and `src/main/resources/data`
here is new: placeholders written by `tools/generate_placeholders.py` (box models, flat-coloured textures, simple
animations, vanilla sounds, and our own loot, recipes and tags). A resource pack with real art can replace them at
the same paths.

## Changes for 1.16.5

- One Fabric project instead of Architectury common/fabric/forge; built with Mojang's names (`build.gradle`).
- GeckoLib 3.0.107 for 1.16.5. Loom can't remap one of its methods under Mojang's names, so the build patches a
  local copy of the jar (renames `GeoProjectilesRenderer.getTextureLocation(Entity)`, unused here).
- Java 8 syntax; 1.17+ APIs replaced (`core/compat`: buckets for mobs, random positions, item checks).
- Spawns by biome category (1.16 has no biome tags; `NaturalistTags.Biomes`), spawn weights in `config/naturalist.json`.
- Cattails and duckweed generate in swamps from code (`NaturalistFeatures`); 1.19's mud and savanna lakes are left out.
- Left out because 1.16 lacks them: frogs and froglass, the allay check, game events (sculk vibrations),
  the glow goop marker particle, and the unfinished elephant inventory. The zebra uses the vanilla donkey/mule model.
