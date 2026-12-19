package io.github.xiaoshitou1997.starter.error;

import java.util.Collection;

public final class Asserts {

    private Asserts() {
    }

    public static void isTrue(boolean condition, ErrorCode errorCode, Object... args) {
        if (!condition) {
            throw new ServiceException(errorCode, args);
        }
    }

    public static <T> T notNull(T value, ErrorCode errorCode, Object... args) {
        if (value == null) {
            throw new ServiceException(errorCode, args);
        }
        return value;
    }

    public static <T> Collection<T> notEmpty(Collection<T> collection, ErrorCode errorCode, Object... args) {
        if (collection == null || collection.isEmpty()) {
            throw new ServiceException(errorCode, args);
        }
        return collection;
    }
}
