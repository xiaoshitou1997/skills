package app.error;

import io.github.xiaoshitou1997.starter.error.ErrorCode;
import org.springframework.http.HttpStatus;

public enum SampleErrorCodeEnum implements ErrorCode {

    SAMPLE_NOT_FOUND(HttpStatus.NOT_FOUND, 190001),
    SAMPLE_DUPLICATE(HttpStatus.CONFLICT, 190002);

    private final HttpStatus status;
    private final int code;

    SampleErrorCodeEnum(HttpStatus status, int code) {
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
