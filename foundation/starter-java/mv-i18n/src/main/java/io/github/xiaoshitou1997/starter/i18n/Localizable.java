package io.github.xiaoshitou1997.starter.i18n;

public interface Localizable {

    default String getLocaleKey() {
        return LocaleKeys.baseKey("dict", (Enum<?>) this);
    }
}
