package io.github.xiaoshitou1997.starter.audit;

import java.util.List;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.SpringBootConfiguration;
import org.springframework.boot.autoconfigure.EnableAutoConfiguration;
import org.springframework.data.jpa.repository.config.EnableJpaRepositories;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.boot.jdbc.test.autoconfigure.AutoConfigureTestDatabase;
import org.springframework.boot.jdbc.test.autoconfigure.AutoConfigureTestDatabase.Replace;
import org.springframework.boot.testcontainers.service.connection.ServiceConnection;
import org.springframework.context.annotation.Import;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;
import org.mockito.Mockito;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.postgresql.PostgreSQLContainer;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * 审计域行为等价测试（golden master）：append-only 落行、REQUIRES_NEW 独立于外层事务
 * 提交、写失败吞并不断业务流。
 */
@Testcontainers(disabledWithoutDocker = true)
@DataJpaTest(properties = {
    "spring.jpa.hibernate.ddl-auto=create-drop",
    "spring.jpa.properties.hibernate.type.json_format_mapper="
        + "io.github.xiaoshitou1997.starter.audit.Jackson3JsonFormatMapper"})
@AutoConfigureTestDatabase(replace = Replace.NONE)
@Import(AuditService.class)
class AuditServiceIntegrationTest {

    @Container
    @ServiceConnection
    static PostgreSQLContainer postgres = new PostgreSQLContainer("postgres:16-alpine");

    @SpringBootConfiguration
    @EnableAutoConfiguration
    @EnableJpaRepositories(basePackageClasses = AuditLogRepository.class)
    // @EntityScan 缺席：实体与嵌套配置同包，AutoConfigurationPackages 默认扫描即覆盖（Boot4 @EntityScan 迁 spring-boot-persistence 不在测试类路径）
    //    @EntityScan(basePackageClasses = AuditLogEntity.class)
    static class TestJpaConfig {
    }

    private static final AuditEvent EVENT = new AuditEvent(
        "admin", "ops", 1L, AuditActionEnum.LOGIN, "session", "42", "success", "10.0.0.1", List.of("web", 200));

    @Autowired
    private AuditService auditService;

    @Autowired
    private AuditLogRepository repository;

    @Autowired
    private PlatformTransactionManager transactionManager;

    @MockitoSpyBean
    private AuditLogRepository spyRepository;

    @BeforeEach
    void cleanAuditTable() {
        // 审计独立事务是真提交（by design），不随 @DataJpaTest 测试事务回滚——逐例清表保隔离
        repository.deleteAllInBatch();
    }

    @Test
    void recordPersistsAppendOnlyRowWithActionDetailAndResult() {
        auditService.record(EVENT);
        assertEquals(1, repository.count());
        AuditLogEntity row = repository.findAll().get(0);
        assertEquals("LOGIN", row.getAction());
        assertEquals("audit.login.success.message", row.getDetailKey());
        assertEquals("success", row.getResult());
        assertEquals("admin", row.getActorDomain());
        assertEquals("ops", row.getActorName());
        assertEquals("10.0.0.1", row.getIpAddress());
        assertNotNull(row.getOccurredAt());
        assertEquals(List.of("web", 200), row.getDetailArgs());
    }

    @Test
    void auditWriteCommitsIndependentlyOfOuterRollback() {
        TransactionTemplate outer = new TransactionTemplate(transactionManager);
        assertThrows(IllegalStateException.class, () -> outer.execute(status -> {
            auditService.record(EVENT);
            throw new IllegalStateException("business failure after audit");
        }));
        assertEquals(1, repository.count(),
            "REQUIRES_NEW audit row must survive outer transaction rollback");
    }

    @Test
    void auditWriteFailureSwallowedAndDoesNotBlockCaller() {
        Mockito.doThrow(new RuntimeException("db down")).when(spyRepository).save(Mockito.any());
        assertDoesNotThrow(() -> auditService.record(EVENT),
            "audit write failure must never propagate to business flow");
        assertEquals(0, repository.count());
    }
}
