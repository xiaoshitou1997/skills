package io.github.xiaoshitou1997.starter.otp;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;

import io.github.xiaoshitou1997.starter.error.CommonErrorCodeEnum;
import io.github.xiaoshitou1997.starter.error.ServiceException;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.SpringBootConfiguration;
import org.springframework.boot.autoconfigure.EnableAutoConfiguration;
import org.springframework.data.jpa.repository.config.EnableJpaRepositories;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.boot.jdbc.test.autoconfigure.AutoConfigureTestDatabase;
import org.springframework.boot.jdbc.test.autoconfigure.AutoConfigureTestDatabase.Replace;
import org.springframework.boot.testcontainers.service.connection.ServiceConnection;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.postgresql.PostgreSQLContainer;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * OTP 域行为等价测试（golden master）：发码哈希存储与生命周期列、消费即焚、
 * 错码计数顶住回滚、耗尽焚毁、TTL 过期焚毁、重发限流、目标归一化。
 */
@Testcontainers(disabledWithoutDocker = true)
@DataJpaTest(properties = "spring.jpa.hibernate.ddl-auto=create-drop")
@AutoConfigureTestDatabase(replace = Replace.NONE)
class OtpServiceLifecycleTest {

    @Container
    @ServiceConnection
    static PostgreSQLContainer postgres = new PostgreSQLContainer("postgres:16-alpine");

    @SpringBootConfiguration
    @EnableAutoConfiguration
    @EnableJpaRepositories(basePackageClasses = OtpCodeRepository.class)
    // @EntityScan 缺席：实体与嵌套配置同包，AutoConfigurationPackages 默认扫描即覆盖（Boot4 @EntityScan 迁 spring-boot-persistence 不在测试类路径）
    //    @EntityScan(basePackageClasses = OtpEntity.class)
    static class TestJpaConfig {
    }

    private static final Instant NOW = Instant.parse("2026-01-01T00:00:00Z");
    private final Clock clock = Clock.fixed(NOW, ZoneOffset.UTC);
    private final PasswordEncoder encoder = new BCryptPasswordEncoder();

    @Autowired
    private OtpCodeRepository repository;

    private OtpService service() {
        return new OtpService(repository, encoder, clock);
    }

    private ServiceException verifyError(String target, OtpService service, String code) {
        return assertThrows(ServiceException.class, () -> service.verify(target, "register", code));
    }

    @Test
    void issueStoresHashedCodeWithLifecycleColumnsNormalizedTarget() {
        String code = service().issue(" User@Example.COM ", "register");
        assertTrue(code.matches("\\d{6}"), "code must be six digits");
        assertEquals(1, repository.count());
        OtpEntity row = repository.findAll().get(0);
        assertEquals("user@example.com", row.getTarget());
        assertEquals("register", row.getPurpose());
        assertTrue(encoder.matches(code, row.getCodeHash()), "stored hash must verify the issued code");
        assertEquals(0, row.getAttemptCount());
        assertEquals(NOW.plus(Duration.ofMinutes(5)), row.getExpiresAt());
        assertEquals(NOW, row.getCreatedAt());
        assertEquals(NOW, row.getUpdatedAt());
    }

    @Test
    void verifyConsumesRowSingleUseThenRowIsGone() {
        OtpService service = service();
        String code = service.issue("a@example.com", "register");
        assertDoesNotThrow(() -> service.verify("a@example.com", "register", code));
        assertTrue(repository.findAll().isEmpty(), "success must consume the row");
        assertEquals(CommonErrorCodeEnum.COMMON_OTP_INVALID, verifyError("a@example.com", service, code).getErrorCode());
    }

    @Test
    void wrongCodeAttemptsSurviveRollbackThenExhaustDestroysRow() {
        OtpService service = service();
        service.issue("a@example.com", "register");
        for (int attempt = 1; attempt <= 5; attempt++) {
            ServiceException error = verifyError("a@example.com", service, "000000");
            assertEquals(CommonErrorCodeEnum.COMMON_OTP_INVALID, error.getErrorCode(), "attempt " + attempt);
            assertEquals(attempt, repository.findAll().get(0).getAttemptCount(),
                "attempt count must persist despite ServiceException rollback");
        }
        assertEquals(CommonErrorCodeEnum.COMMON_OTP_EXHAUSTED, verifyError("a@example.com", service, "000000").getErrorCode());
        assertTrue(repository.findAll().isEmpty(), "exhaustion must destroy the row");
    }

    @Test
    void expiredVerificationDestroysRowAndReportsExpired() {
        service().issue("a@example.com", "register");
        Clock afterTtl = Clock.fixed(NOW.plus(Duration.ofMinutes(6)), ZoneOffset.UTC);
        OtpService lateService = new OtpService(repository, encoder, afterTtl);
        assertEquals(CommonErrorCodeEnum.COMMON_OTP_EXPIRED, verifyError("a@example.com", lateService, "123456").getErrorCode());
        assertTrue(repository.findAll().isEmpty(), "expired row must be destroyed");
    }

    @Test
    void resendInsideIntervalRejectedOutsideAllowed() {
        OtpService service = service();
        service.issue("a@example.com", "register");
        assertEquals(CommonErrorCodeEnum.COMMON_OTP_RESEND_TOO_FREQUENT,
            assertThrows(ServiceException.class, () -> service.issue("a@example.com", "register")).getErrorCode());
        OtpService later = new OtpService(repository, encoder,
            Clock.fixed(NOW.plus(Duration.ofSeconds(61)), ZoneOffset.UTC));
        assertDoesNotThrow(() -> later.issue("a@example.com", "register"));
        assertEquals(2, repository.count());
    }

    @Test
    void purposeAndTargetAreIndependentKeys() {
        OtpService service = service();
        service.issue("a@example.com", "register");
        assertDoesNotThrow(() -> service.issue("a@example.com", "password-reset"),
            "different purpose must have its own window");
        assertEquals(CommonErrorCodeEnum.COMMON_OTP_RESEND_TOO_FREQUENT,
            assertThrows(ServiceException.class, () -> service.issue("A@Example.com", "register")).getErrorCode(),
            "target normalization must fold case");
    }
}
