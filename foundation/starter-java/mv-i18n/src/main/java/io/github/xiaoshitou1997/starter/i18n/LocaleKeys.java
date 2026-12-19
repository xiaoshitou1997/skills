package io.github.xiaoshitou1997.starter.i18n;

public final class LocaleKeys {

    private LocaleKeys() {
    }

    public static String baseKey(String category, Enum<?> value) {
        String className = value.getDeclaringClass().getSimpleName();
        String semantic = className.endsWith("ErrorCodeEnum")
            ? className.substring(0, className.length() - "ErrorCodeEnum".length())
            : className.substring(0, className.length() - "Enum".length());
        String semanticKey = toKebab(semantic);
        String itemKey = toKebab(value.name());
        String tail = itemKey.startsWith(semanticKey + "-")
            ? itemKey.substring(semanticKey.length() + 1)
            : itemKey;
        return category + "." + semanticKey + "." + tail;
    }

    public static String dictName(Class<? extends Enum<?>> type) {
        return toKebab(type.getSimpleName().replaceFirst("Enum$", ""));
    }

    private static String toKebab(String value) {
        StringBuilder kebab = new StringBuilder();
        for (int i = 0; i < value.length(); i++) {
            char c = value.charAt(i);
            if (c == '_') {
                kebab.append('-');
            } else if (Character.isUpperCase(c)) {
                char prev = i > 0 ? value.charAt(i - 1) : 'x';
                if (i > 0 && prev != '_' && !Character.isUpperCase(prev)) {
                    kebab.append('-');
                }
                kebab.append(Character.toLowerCase(c));
            } else {
                kebab.append(c);
            }
        }
        return kebab.toString();
    }
}
