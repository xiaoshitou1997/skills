package io.github.xiaoshitou1997.starter.web;

import tools.jackson.databind.ObjectMapper;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

class SensitiveSerializerTest {

    public static class Row {
        @Sensitive(SensitiveTypeEnum.PHONE)
        public String phone = "13812345678";

        @Sensitive(SensitiveTypeEnum.ID_CARD)
        public String idCard = "110101199001011234";

        @Sensitive(SensitiveTypeEnum.NAME)
        public String name = "张三丰";

        @Sensitive(SensitiveTypeEnum.EMAIL)
        public String email = "zhangsan@example.com";

        @Sensitive(SensitiveTypeEnum.BANK_CARD)
        public String bankCard = "6222021234567890123";

        public String plain = "untouched";
    }

    @Test
    void masksPerTypeAndLeavesPlainFieldsUntouched() throws Exception {
        String json = new ObjectMapper().writeValueAsString(new Row());
        assertEquals("138****5678", extract(json, "phone"));
        assertEquals("110101****1234", extract(json, "idCard"));
        assertEquals("张****", extract(json, "name"));
        assertEquals("z***@example.com", extract(json, "email"));
        assertEquals("****0123", extract(json, "bankCard"));
        assertEquals("untouched", extract(json, "plain"));
    }

    private String extract(String json, String field) throws Exception {
        var node = new ObjectMapper().readTree(json);
        return node.get(field).asString();
    }
}
