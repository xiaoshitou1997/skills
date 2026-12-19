package com.example.assetmanagement;

import java.io.IOException;

import io.zonky.test.db.postgres.embedded.EmbeddedPostgres;
import org.springframework.boot.SpringApplication;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;

/**
 * 本地联调/浏览器验证入口：嵌入式 PostgreSQL + 应用（8080）。
 * 仅用于无 Docker/外部库的本机验证；不进入发布产物，不替代正式外部数据库与环境变量部署。
 * 管理员口令必须通过环境变量 MV_LOCAL_ADMIN_PASSWORD 注入，不使用固定凭据。
 */
public final class LocalDevServer {

    public static void main(String[] args) throws Exception {
        EmbeddedPostgres postgres = EmbeddedPostgres.builder().setPort(0).start();
        Runtime.getRuntime().addShutdownHook(new Thread(() -> {
            try {
                postgres.close();
            } catch (IOException ignored) {
                // best effort
            }
        }));
        String adminPassword = System.getenv("MV_LOCAL_ADMIN_PASSWORD");
        if (adminPassword == null || adminPassword.isBlank()) {
            throw new IllegalStateException("MV_LOCAL_ADMIN_PASSWORD is required to start LocalDevServer");
        }
        String passwordHash = new BCryptPasswordEncoder().encode(adminPassword);
        SpringApplication.run(Application.class,
            "--server.port=" + System.getProperty("mv.dev.port", "8080"),
            "--spring.datasource.url=" + postgres.getJdbcUrl("postgres", "postgres"),
            "--spring.datasource.username=postgres",
            "--spring.datasource.password=",
            "--admin.username=admin",
            "--admin.password-hash=" + passwordHash);
    }
}
