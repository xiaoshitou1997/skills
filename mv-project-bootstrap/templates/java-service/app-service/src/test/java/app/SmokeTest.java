package app;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;

import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * 冒烟：完整上下文启动 = Flyway 首迁应用 + Hibernate schema 校验（ddl-auto=none，
 * 实体↔DDL 一致性由 Flyway migrate 后的启动校验承载）+ 安全双链接线 + 探针 UP。
 * 数据源取环境（CI 用 service container，本地直连 dev 库——宿主不装 Docker）。
 */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class SmokeTest {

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
