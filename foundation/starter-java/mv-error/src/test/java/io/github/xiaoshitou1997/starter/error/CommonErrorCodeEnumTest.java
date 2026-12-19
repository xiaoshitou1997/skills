package io.github.xiaoshitou1997.starter.error;

import java.io.InputStream;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.Properties;

import io.github.xiaoshitou1997.starter.i18n.LocaleKeys;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class CommonErrorCodeEnumTest {

    private static final List<String> BUNDLES = List.of(
        "/io/github/xiaoshitou1997/starter/error/Messages_zh_CN.properties",
        "/io/github/xiaoshitou1997/starter/error/Messages_en_US.properties",
        "/io/github/xiaoshitou1997/starter/error/Messages.properties");

    @Test
    void successCodeIsDomain100Sequence000() {
        assertEquals(HttpStatus.OK, CommonErrorCodeEnum.COMMON_SUCCESS.getStatus());
        assertEquals(100000, CommonErrorCodeEnum.COMMON_SUCCESS.getCode());
    }

    @Test
    void httpStatusMappingPinnedForEveryErrorCode() {
        assertEquals(HttpStatus.OK, CommonErrorCodeEnum.COMMON_SUCCESS.getStatus());
        assertEquals(HttpStatus.INTERNAL_SERVER_ERROR, CommonErrorCodeEnum.COMMON_INTERNAL_ERROR.getStatus());
        assertEquals(HttpStatus.BAD_REQUEST, CommonErrorCodeEnum.COMMON_PARAM_INVALID.getStatus());
        assertEquals(HttpStatus.UNAUTHORIZED, CommonErrorCodeEnum.COMMON_UNAUTHORIZED.getStatus());
        assertEquals(HttpStatus.UNAUTHORIZED, CommonErrorCodeEnum.COMMON_SESSION_EXPIRED.getStatus());
        assertEquals(HttpStatus.UNAUTHORIZED, CommonErrorCodeEnum.COMMON_LOGIN_FAILED.getStatus());
        assertEquals(HttpStatus.FORBIDDEN, CommonErrorCodeEnum.COMMON_FORBIDDEN.getStatus());
        assertEquals(HttpStatus.NOT_FOUND, CommonErrorCodeEnum.COMMON_NOT_FOUND.getStatus());
        assertEquals(HttpStatus.METHOD_NOT_ALLOWED, CommonErrorCodeEnum.COMMON_METHOD_NOT_ALLOWED.getStatus());
        assertEquals(HttpStatus.UNSUPPORTED_MEDIA_TYPE, CommonErrorCodeEnum.COMMON_UNSUPPORTED_MEDIA_TYPE.getStatus());
        assertEquals(HttpStatus.TOO_MANY_REQUESTS, CommonErrorCodeEnum.COMMON_TOO_MANY_REQUESTS.getStatus());
        assertEquals(HttpStatus.SERVICE_UNAVAILABLE, CommonErrorCodeEnum.COMMON_SERVICE_UNAVAILABLE.getStatus());
        assertEquals(HttpStatus.CONFLICT, CommonErrorCodeEnum.COMMON_CONFLICT.getStatus());
        assertEquals(HttpStatus.BAD_GATEWAY, CommonErrorCodeEnum.COMMON_UPSTREAM_INVALID.getStatus());
        assertEquals(HttpStatus.BAD_REQUEST, CommonErrorCodeEnum.COMMON_OTP_INVALID.getStatus());
        assertEquals(HttpStatus.BAD_REQUEST, CommonErrorCodeEnum.COMMON_OTP_EXPIRED.getStatus());
        assertEquals(HttpStatus.BAD_REQUEST, CommonErrorCodeEnum.COMMON_OTP_EXHAUSTED.getStatus());
        assertEquals(HttpStatus.TOO_MANY_REQUESTS, CommonErrorCodeEnum.COMMON_OTP_RESEND_TOO_FREQUENT.getStatus());
    }

    @Test
    void localeKeysFollowCategorySemanticTailFormula() {
        assertEquals("error.common.otp-invalid", LocaleKeys.baseKey("error", CommonErrorCodeEnum.COMMON_OTP_INVALID));
        assertEquals("error.common.internal-error", LocaleKeys.baseKey("error", CommonErrorCodeEnum.COMMON_INTERNAL_ERROR));
        assertEquals("error.common.otp-resend-too-frequent",
            LocaleKeys.baseKey("error", CommonErrorCodeEnum.COMMON_OTP_RESEND_TOO_FREQUENT));
        assertEquals(LocaleKeys.baseKey("error", CommonErrorCodeEnum.COMMON_OTP_INVALID) + ".message",
            CommonErrorCodeEnum.COMMON_OTP_INVALID.getMessage());
    }

    @Test
    void bundleKeySetCoversEveryEnumConstantInBothLanguages() throws Exception {
        for (String bundle : BUNDLES) {
            Properties props = new Properties();
            try (InputStream in = getClass().getResourceAsStream(bundle)) {
                assertTrue(in != null, "bundle missing: " + bundle);
                props.load(in);
            }
            for (CommonErrorCodeEnum value : CommonErrorCodeEnum.values()) {
                String key = value.getLocaleKey() + ".message";
                assertTrue(props.containsKey(key), bundle + " missing key: " + key);
                assertTrue(!props.getProperty(key).isBlank(), bundle + " blank message: " + key);
            }
            assertEquals(CommonErrorCodeEnum.values().length, props.size(),
                bundle + " has keys beyond the enum constant set");
        }
    }

    @Test
    void messageResolutionMatchesSkeletonSampleCopy() {
        assertEquals("验证码错误或已失效",
            loadMessage("_zh_CN", CommonErrorCodeEnum.COMMON_OTP_INVALID));
        assertEquals("Invalid or expired verification code",
            loadMessage("_en_US", CommonErrorCodeEnum.COMMON_OTP_INVALID));
    }

    private String loadMessage(String suffix, CommonErrorCodeEnum value) {
        try (InputStream in = getClass()
            .getResourceAsStream("/io/github/xiaoshitou1997/starter/error/Messages" + suffix + ".properties")) {
            Properties props = new Properties();
            props.load(new java.io.InputStreamReader(in, java.nio.charset.StandardCharsets.UTF_8));
            return props.getProperty(value.getLocaleKey() + ".message");
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }

    @Test
    void assertGuardsThrowServiceExceptionWithArgs() {
        try {
            Asserts.isTrue(false, CommonErrorCodeEnum.COMMON_PARAM_INVALID, "field");
        } catch (ServiceException e) {
            assertEquals(CommonErrorCodeEnum.COMMON_PARAM_INVALID, e.getErrorCode());
            assertTrue(Arrays.equals(new Object[]{"field"}, e.getArgs()));
        }
    }
}
