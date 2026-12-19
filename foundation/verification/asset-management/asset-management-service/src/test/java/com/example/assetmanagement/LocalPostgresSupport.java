package com.example.assetmanagement;

import java.io.IOException;
import java.util.UUID;

import io.zonky.test.db.postgres.embedded.EmbeddedPostgres;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.test.context.DynamicPropertyRegistry;

/**
 * 本地验证夹具：无 Docker/外部 PostgreSQL 时在测试 JVM 内启动嵌入式 PostgreSQL 14，
 * 供集成测试验证真实 Flyway 迁移、安全过滤链、权限与业务 API。
 * 正式环境不加载本类，仍由外部 PostgreSQL 与环境管理员变量提供。
 */
final class LocalPostgresSupport {

    static final String ADMIN_USERNAME = "admin";
    // 运行期凭据：优先环境变量，否则每次 JVM 随机生成，不落源码硬编码。
    static final String ADMIN_PASSWORD = resolveAdminPassword();
    static final String ADMIN_PASSWORD_HASH = new BCryptPasswordEncoder().encode(ADMIN_PASSWORD);
    private static final EmbeddedPostgres POSTGRES;

    private static String resolveAdminPassword() {
        String env = System.getenv("MV_TEST_ADMIN_PASSWORD");
        if (env != null && !env.isBlank()) {
            return env;
        }
        return "test-" + UUID.randomUUID();
    }

    static {
        try {
            POSTGRES = EmbeddedPostgres.builder().setPort(0).start();
            Runtime.getRuntime().addShutdownHook(new Thread(() -> {
                try {
                    POSTGRES.close();
                } catch (IOException ignored) {
                    // JVM shutdown best effort
                }
            }));
        } catch (IOException e) {
            throw new ExceptionInInitializerError(e);
        }
    }

    private LocalPostgresSupport() {
    }

    static void register(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", () -> POSTGRES.getJdbcUrl("postgres", "postgres"));
        registry.add("spring.datasource.username", () -> "postgres");
        registry.add("spring.datasource.password", () -> "");
        registry.add("admin.username", () -> ADMIN_USERNAME);
        registry.add("admin.password-hash", () -> ADMIN_PASSWORD_HASH);
    }
}
