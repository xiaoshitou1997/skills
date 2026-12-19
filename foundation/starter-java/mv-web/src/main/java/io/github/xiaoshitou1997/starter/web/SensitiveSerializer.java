package io.github.xiaoshitou1997.starter.web;

import tools.jackson.core.JsonGenerator;
import tools.jackson.databind.BeanProperty;
import tools.jackson.databind.SerializationContext;
import tools.jackson.databind.ValueSerializer;

public class SensitiveSerializer extends ValueSerializer<String> {

    private SensitiveTypeEnum type;

    public SensitiveSerializer() {
    }

    private SensitiveSerializer(SensitiveTypeEnum type) {
        this.type = type;
    }

    @Override
    public ValueSerializer<?> createContextual(SerializationContext provider, BeanProperty property) {
        if (property == null) {
            return this;
        }
        Sensitive sensitive = property.getAnnotation(Sensitive.class);
        return sensitive == null ? this : new SensitiveSerializer(sensitive.value());
    }

    @Override
    public void serialize(String value, JsonGenerator generator, SerializationContext context) {
        generator.writeString(mask(value, type));
    }

    private static String mask(String value, SensitiveTypeEnum type) {
        if (value == null) {
            return value;
        }
        if (type == SensitiveTypeEnum.NAME) {
            return value.length() < 2 ? value : value.charAt(0) + "****";
        }
        if (value.length() <= 4) {
            return value;
        }
        return switch (type) {
            case PHONE -> value.substring(0, 3) + "****" + value.substring(value.length() - 4);
            case ID_CARD -> value.substring(0, 6) + "****" + value.substring(value.length() - 4);
            case NAME -> value.charAt(0) + "****";
            case EMAIL -> value.charAt(0) + "***" + value.substring(value.indexOf('@'));
            case BANK_CARD -> "****" + value.substring(value.length() - 4);
        };
    }
}
