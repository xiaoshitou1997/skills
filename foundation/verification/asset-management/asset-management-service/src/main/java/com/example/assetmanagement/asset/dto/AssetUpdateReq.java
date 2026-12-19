package com.example.assetmanagement.asset.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

public record AssetUpdateReq(
    @NotBlank(message = "{validation.asset.code.notBlank}")
    @Size(max = 64, message = "{validation.asset.code.size}")
    String code,
    @NotBlank(message = "{validation.asset.name.notBlank}")
    @Size(max = 128, message = "{validation.asset.name.size}")
    String name,
    @NotBlank(message = "{validation.asset.category.notBlank}")
    @Size(max = 64, message = "{validation.asset.category.size}")
    String category,
    @Size(max = 128, message = "{validation.asset.location.size}")
    String location,
    @Size(max = 64, message = "{validation.asset.owner.size}")
    String owner,
    @NotNull(message = "{validation.asset.version.notNull}")
    Integer version) {
}
