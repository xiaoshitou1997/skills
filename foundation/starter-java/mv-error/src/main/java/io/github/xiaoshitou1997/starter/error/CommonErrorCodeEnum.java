package io.github.xiaoshitou1997.starter.error;

import lombok.Getter;
import org.springframework.http.HttpStatus;

@Getter
public enum CommonErrorCodeEnum implements ErrorCode {
    COMMON_SUCCESS(HttpStatus.OK, 100000),
    COMMON_INTERNAL_ERROR(HttpStatus.INTERNAL_SERVER_ERROR, 100001),
    COMMON_PARAM_INVALID(HttpStatus.BAD_REQUEST, 100002),
    COMMON_UNAUTHORIZED(HttpStatus.UNAUTHORIZED, 100003),
    COMMON_SESSION_EXPIRED(HttpStatus.UNAUTHORIZED, 100004),
    COMMON_LOGIN_FAILED(HttpStatus.UNAUTHORIZED, 100005),
    COMMON_FORBIDDEN(HttpStatus.FORBIDDEN, 100006),
    COMMON_NOT_FOUND(HttpStatus.NOT_FOUND, 100007),
    COMMON_METHOD_NOT_ALLOWED(HttpStatus.METHOD_NOT_ALLOWED, 100008),
    COMMON_UNSUPPORTED_MEDIA_TYPE(HttpStatus.UNSUPPORTED_MEDIA_TYPE, 100009),
    COMMON_TOO_MANY_REQUESTS(HttpStatus.TOO_MANY_REQUESTS, 100010),
    COMMON_SERVICE_UNAVAILABLE(HttpStatus.SERVICE_UNAVAILABLE, 100011),
    COMMON_CONFLICT(HttpStatus.CONFLICT, 100012),
    COMMON_UPSTREAM_INVALID(HttpStatus.BAD_GATEWAY, 100013),
    COMMON_OTP_INVALID(HttpStatus.BAD_REQUEST, 100014),
    COMMON_OTP_EXPIRED(HttpStatus.BAD_REQUEST, 100015),
    COMMON_OTP_EXHAUSTED(HttpStatus.BAD_REQUEST, 100016),
    COMMON_OTP_RESEND_TOO_FREQUENT(HttpStatus.TOO_MANY_REQUESTS, 100017);

    private final HttpStatus status;
    private final int code;

    CommonErrorCodeEnum(HttpStatus status, int code) {
        this.status = status;
        this.code = code;
    }
}
