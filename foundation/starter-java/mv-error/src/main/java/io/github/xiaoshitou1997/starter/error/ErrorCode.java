package io.github.xiaoshitou1997.starter.error;

import io.github.xiaoshitou1997.starter.i18n.Localizable;
import io.github.xiaoshitou1997.starter.i18n.LocaleKeys;
import org.springframework.http.HttpStatus;

public interface ErrorCode extends Localizable {
    HttpStatus getStatus();
    int getCode();

    @Override
    default String getLocaleKey() {
        return LocaleKeys.baseKey("error", (Enum<?>) this);
    }

    default String getMessage() {
        return getLocaleKey() + ".message";
    }
}
