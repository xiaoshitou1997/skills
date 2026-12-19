package com.example.assetmanagement.asset.dto;

import com.example.assetmanagement.asset.AssetStatus;
import jakarta.validation.constraints.NotNull;

public record AssetStatusChangeReq(
    @NotNull(message = "{validation.asset.status.notNull}")
    AssetStatus status,
    @NotNull(message = "{validation.asset.version.notNull}")
    Integer version) {
}
