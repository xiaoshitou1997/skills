package com.example.assetmanagement.asset;

import java.util.EnumSet;
import java.util.Map;
import java.util.Set;

public enum AssetStatus {
    IDLE,
    IN_USE,
    MAINTENANCE,
    RETIRED;

    private static final Map<AssetStatus, Set<AssetStatus>> TRANSITIONS = Map.of(
        IDLE, EnumSet.of(IN_USE, MAINTENANCE, RETIRED),
        IN_USE, EnumSet.of(IDLE, MAINTENANCE, RETIRED),
        MAINTENANCE, EnumSet.of(IDLE, RETIRED),
        RETIRED, EnumSet.noneOf(AssetStatus.class));

    public boolean canTransitionTo(AssetStatus target) {
        return target != null && TRANSITIONS.getOrDefault(this, Set.of()).contains(target);
    }
}
