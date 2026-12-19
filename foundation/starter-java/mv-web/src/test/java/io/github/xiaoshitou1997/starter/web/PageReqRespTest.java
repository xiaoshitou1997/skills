package io.github.xiaoshitou1997.starter.web;

import java.util.List;

import io.github.xiaoshitou1997.starter.error.CommonErrorCodeEnum;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

class PageReqRespTest {

    @Test
    void pageReqNormalizesNullLowAndOversize() {
        PageReq req = new PageReq();
        assertEquals(1, req.safePageNumber());
        assertEquals(20, req.safePageSize());

        req.setPageNumber(0);
        req.setPageSize(-5);
        assertEquals(1, req.safePageNumber());
        assertEquals(20, req.safePageSize());

        req.setPageNumber(3);
        req.setPageSize(500);
        assertEquals(3, req.safePageNumber());
        assertEquals(PageReq.MAX_PAGE_SIZE, req.safePageSize());
        assertEquals(100, req.getPageSize());
    }

    @Test
    void pageRespOfMapsSpringPageToOneBased() {
        List<String> content = List.of("a", "b");
        PageResp<String> resp = PageResp.of(2, 20, 41, content);
        assertEquals(2, resp.getPageNumber());
        assertEquals(20, resp.getPageSize());
        assertEquals(41L, resp.getTotal());
        assertEquals(List.of("a", "b"), resp.getItems());

        PageResp<String> nullSafe = PageResp.of(1, 10, 0, null);
        assertEquals(List.of(), nullSafe.getItems());
    }

    @Test
    void resultEnvelopeShapes() {
        Result<Void> empty = Result.success();
        assertTrue(empty.isSuccess());
        assertEquals(CommonErrorCodeEnum.COMMON_SUCCESS.getCode(), empty.code());
        assertEquals("success", empty.message());
        assertNull(empty.data());

        Result<String> withData = Result.success("payload");
        assertEquals("payload", withData.data());

        Result<Void> failed = Result.fail(CommonErrorCodeEnum.COMMON_PARAM_INVALID, "参数不正确");
        assertFalse(failed.isSuccess());
        assertEquals(100002, failed.code());
    }
}
