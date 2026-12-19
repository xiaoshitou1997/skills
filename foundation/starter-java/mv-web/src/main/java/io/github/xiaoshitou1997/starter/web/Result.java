package io.github.xiaoshitou1997.starter.web;

import com.fasterxml.jackson.annotation.JsonIgnore;

import io.github.xiaoshitou1997.starter.error.CommonErrorCodeEnum;
import io.github.xiaoshitou1997.starter.error.ErrorCode;

public record Result<T>(int code, String message, T data) {

    private static final String SUCCESS_MESSAGE = "success";

    public static Result<Void> success() {
        return new Result<>(CommonErrorCodeEnum.COMMON_SUCCESS.getCode(), SUCCESS_MESSAGE, null);
    }

    public static <T> Result<T> success(T data) {
        return new Result<>(CommonErrorCodeEnum.COMMON_SUCCESS.getCode(), SUCCESS_MESSAGE, data);
    }

    public static <T> Result<T> fail(ErrorCode errorCode, String message) {
        return new Result<>(errorCode.getCode(), message, null);
    }

    /** 包络三段契约：派生便捷判定不进线格式（Jackson 会把派生 getter 序列化为第四段）。 */
    @JsonIgnore
    public boolean isSuccess() {
        return code == CommonErrorCodeEnum.COMMON_SUCCESS.getCode();
    }
}
