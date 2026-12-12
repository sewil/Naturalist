package com.starfish_studios.naturalist.core.compat;

import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.util.RandomPos;
import net.minecraft.world.phys.Vec3;

import javax.annotation.Nullable;

/** The 1.17+ random position helpers (LandRandomPos, HoverRandomPos, ...), mapped onto 1.16's RandomPos. */
public final class RandomPositions {
    private RandomPositions() {
    }

    @Nullable
    public static Vec3 land(PathfinderMob mob, int horizontal, int vertical) {
        return RandomPos.getLandPos(mob, horizontal, vertical);
    }

    @Nullable
    public static Vec3 landAway(PathfinderMob mob, int horizontal, int vertical, Vec3 avoid) {
        return RandomPos.getLandPosAvoid(mob, horizontal, vertical, avoid);
    }

    @Nullable
    public static Vec3 any(PathfinderMob mob, int horizontal, int vertical) {
        return RandomPos.getPos(mob, horizontal, vertical);
    }

    @Nullable
    public static Vec3 hover(PathfinderMob mob, int horizontal, int vertical, double x, double z, float angle, int maxAbove, int minAbove) {
        return RandomPos.getAboveLandPos(mob, horizontal, vertical, new Vec3(x, 0.0D, z), angle, maxAbove, minAbove);
    }

    @Nullable
    public static Vec3 airAndWater(PathfinderMob mob, int horizontal, int vertical, int yOffset, double x, double z, double angle) {
        return RandomPos.getAirPos(mob, horizontal, vertical, yOffset, new Vec3(x, 0.0D, z), angle);
    }
}
