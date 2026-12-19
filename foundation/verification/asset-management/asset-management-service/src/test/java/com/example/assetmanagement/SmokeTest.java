package com.example.assetmanagement;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;

import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * 冒烟：完整上下文启动 = Flyway 迁移（V1 机制表 + V2 重放元数据 + V3 业务表）+ 安全双链接线 + 探针 UP。
 * 本机无 Docker/PostgreSQL 时由 LocalPostgresSupport 在测试 JVM 内提供嵌入式 PostgreSQL。
 */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class SmokeTest {

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        LocalPostgresSupport.register(registry);
    }

    @LocalServerPort
    private int port;

    @Test
    void contextBootsWithMigrationsAndProbesUp() throws Exception {
        assertUp("/actuator/health/readiness");
        assertUp("/actuator/health/liveness");
    }

    private void assertUp(String path) throws Exception {
        HttpClient client = HttpClient.newHttpClient();
        HttpResponse<String> response = client.send(
            HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + port + path)).GET().build(),
            HttpResponse.BodyHandlers.ofString());
        assertEquals(200, response.statusCode(), path + " must return 200 after migrations");
        assertTrue(response.body().contains("UP"), path + " body must report UP");
    }
}
