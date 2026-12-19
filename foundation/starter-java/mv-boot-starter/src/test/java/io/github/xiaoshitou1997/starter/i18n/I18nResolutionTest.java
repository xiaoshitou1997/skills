package io.github.xiaoshitou1997.starter.i18n;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Locale;
import java.util.Properties;

import org.junit.jupiter.api.Test;
import org.springframework.context.MessageSource;
import org.springframework.mock.web.MockHttpServletRequest;
import org.springframework.web.servlet.i18n.AcceptHeaderLocaleResolver;

import static org.junit.jupiter.api.Assertions.assertEquals;

/**
 * i18n 数据契约行为等价测试（golden master，落位装配模块：三 basename 链跨
 * error/audit 两模块 bundle，只有组合点才有完整 classpath——error→i18n 编译
 * 依赖单向，i18n 模块自身测试无法拿到反向资源）。覆盖：Accept-Header 解析
 * 默认 zh、双语支持集、starter bundle 三层键解析、无支持 locale 回退默认 bundle。
 */
class I18nResolutionTest {

    private final I18nConfig config = new I18nConfig();

    @Test
    void localeResolverDefaultsToChineseWithBilingualSupportSet() {
        AcceptHeaderLocaleResolver resolver = (AcceptHeaderLocaleResolver) config.localeResolver();
        assertEquals(Locale.SIMPLIFIED_CHINESE,
            resolver.resolveLocale(new MockHttpServletRequest()), "no Accept-Language header must resolve default zh");
        assertEquals(List.of(Locale.SIMPLIFIED_CHINESE, Locale.forLanguageTag("en-US")),
            resolver.getSupportedLocales());
    }

    @Test
    void errorKeysResolveInBothLanguagesFromStarterBundles() {
        MessageSource source = config.messageSource();
        assertEquals("验证码错误或已失效",
            source.getMessage("error.common.otp-invalid.message", null, Locale.SIMPLIFIED_CHINESE));
        assertEquals("Invalid or expired verification code",
            source.getMessage("error.common.otp-invalid.message", null, Locale.forLanguageTag("en-US")));
    }

    @Test
    void auditKeysResolveFromMechanismBundle() {
        MessageSource source = config.messageSource();
        assertEquals("登录成功",
            source.getMessage("audit.login.success.message", null, Locale.SIMPLIFIED_CHINESE));
        assertEquals("访问被拒绝",
            source.getMessage("audit.access.denied.message", null, Locale.SIMPLIFIED_CHINESE));
    }

    @Test
    void unsupportedLocaleFallsBackToDefaultBundle() throws Exception {
        Properties defaults = new Properties();
        try (InputStream in = getClass()
            .getResourceAsStream("/io/github/xiaoshitou1997/starter/error/Messages.properties")) {
            defaults.load(new InputStreamReader(in, StandardCharsets.UTF_8));
        }
        String expected = defaults.getProperty("error.common.otp-invalid.message");
        MessageSource source = config.messageSource();
        assertEquals(expected,
            source.getMessage("error.common.otp-invalid.message", null, Locale.JAPAN));
        assertEquals(expected,
            source.getMessage("error.common.otp-invalid.message", null, Locale.ROOT));
    }
}
