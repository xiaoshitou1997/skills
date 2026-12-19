package com.example.assetmanagement.asset.dto;

import java.time.Instant;

import com.example.assetmanagement.asset.Asset;
import com.example.assetmanagement.asset.AssetStatus;

public record AssetResp(
    Long id,
    String code,
    String name,
    String category,
    String location,
    String owner,
    AssetStatus status,
    Integer version,
    Instant createdAt,
    Instant updatedAt,
    Long createdBy,
    Long updatedBy) {

    public static AssetResp from(Asset asset) {
        return new AssetResp(
            asset.getId(),
            asset.getCode(),
            asset.getName(),
            asset.getCategory(),
            asset.getLocation(),
            asset.getOwner(),
            asset.getStatus(),
            asset.getVersion(),
            asset.getCreatedAt(),
            asset.getUpdatedAt(),
            asset.getCreatedBy(),
            asset.getUpdatedBy());
    }
}
