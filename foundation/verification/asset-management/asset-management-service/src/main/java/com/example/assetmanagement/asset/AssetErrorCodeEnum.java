package com.example.assetmanagement.asset;

import io.github.xiaoshitou1997.starter.error.ErrorCode;
import org.springframework.http.HttpStatus;

public enum AssetErrorCodeEnum implements ErrorCode {
    ASSET_NOT_FOUND(HttpStatus.NOT_FOUND, 300001),
    ASSET_CODE_DUPLICATE(HttpStatus.CONFLICT, 300002),
    ASSET_INVALID_TRANSITION(HttpStatus.CONFLICT, 300003);

    private final HttpStatus status;
    private final int code;

    AssetErrorCodeEnum(HttpStatus status, int code) {
        this.status = status;
        this.code = code;
    }

    @Override
    public HttpStatus getStatus() {
        return status;
    }

    @Override
    public int getCode() {
        return code;
    }
}
