package io.github.xiaoshitou1997.starter.audit;

import org.hibernate.type.descriptor.WrapperOptions;
import org.hibernate.type.descriptor.java.JavaType;
import org.hibernate.type.format.FormatMapper;
import tools.jackson.databind.ObjectMapper;
import tools.jackson.databind.type.TypeFactory;

/**
 * JSONB 列 Jackson3（tools.jackson）FormatMapper：Hibernate 7.1 核心只带 Jackson2
 * 集成（com.fasterxml 探测），SB4 栈是 Jackson3——不供给此映射器，JSONB 列写审计
 * detail 即 "Could not find a FormatMapper for the JSON format"。经
 * {@code spring.jpa.properties.hibernate.type.json_format_mapper} 指到本类接线。
 */
public class Jackson3JsonFormatMapper implements FormatMapper {

    private static final ObjectMapper MAPPER = new ObjectMapper();

    @Override
    public <T> T fromString(CharSequence charSequence, JavaType<T> javaType, WrapperOptions wrapperOptions) {
        return MAPPER.readValue(charSequence.toString(),
            MAPPER.getTypeFactory().constructType(javaType.getJavaType()));
    }

    @Override
    public <T> String toString(T value, JavaType<T> javaType, WrapperOptions wrapperOptions) {
        return MAPPER.writeValueAsString(value);
    }
}
