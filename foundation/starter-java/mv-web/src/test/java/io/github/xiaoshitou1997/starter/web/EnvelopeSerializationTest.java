package io.github.xiaoshitou1997.starter.web;

import java.util.List;

import io.github.xiaoshitou1997.starter.error.CommonErrorCodeEnum;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.ObjectMapper;

import static org.junit.jupiter.api.Assertions.assertEquals;

/**
 * 包络域行为等价测试（golden master）：三段线格式 JSON 线形态逐字钉死——
 * code 数值业务码、message 文案、data 强类型载体，失败态 data=null。
 */
class EnvelopeSerializationTest {

    private final ObjectMapper mapper = new ObjectMapper();

    @Test
    void successVoidEnvelopeExactWireShape() {
        assertEquals("{\"code\":100000,\"message\":\"success\",\"data\":null}",
            mapper.writeValueAsString(Result.<Void>success()));
    }

    @Test
    void successDataEnvelopeCarriesPayload() {
        assertEquals("{\"code\":100000,\"message\":\"success\",\"data\":\"payload\"}",
            mapper.writeValueAsString(Result.success("payload")));
    }

    @Test
    void failureEnvelopePinsErrorCodeWithNullData() {
        assertEquals("{\"code\":100002,\"message\":\"invalid param\",\"data\":null}",
            mapper.writeValueAsString(Result.fail(CommonErrorCodeEnum.COMMON_PARAM_INVALID, "invalid param")));
    }

    @Test
    void paginationEnvelopeWireShapeInsideData() {
        PageResp<String> page = PageResp.of(2, 20, 41, List.of("a", "b"));
        // PageResp 是类不是 record——Jackson 字段序为字母序（items/pageNumber/pageSize/total），形态钉死
        assertEquals("{\"code\":100000,\"message\":\"success\",\"data\":"
            + "{\"items\":[\"a\",\"b\"],\"pageNumber\":2,\"pageSize\":20,\"total\":41}}",
            mapper.writeValueAsString(Result.success(page)));
    }
}
