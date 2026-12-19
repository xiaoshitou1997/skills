package com.example.assetmanagement;

import java.net.CookieManager;
import java.net.CookiePolicy;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.UUID;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class AssetApiIntegrationTest {

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        LocalPostgresSupport.register(registry);
    }

    @LocalServerPort
    private int port;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    private final ObjectMapper mapper = new ObjectMapper();

    @org.junit.jupiter.api.BeforeEach
    void cleanAssets() {
        jdbcTemplate.update("DELETE FROM assets");
    }

    @Test
    void unauthenticatedAdminApiReturns401Envelope() throws Exception {
        HttpClient raw = HttpClient.newBuilder()
            .version(HttpClient.Version.HTTP_1_1)
            .build();
        HttpResponse<String> response = raw.send(
            HttpRequest.newBuilder(uri("/api/v1/admin/assets")).GET().build(),
            HttpResponse.BodyHandlers.ofString());
        assertEquals(401, response.statusCode());
        JsonNode json = mapper.readTree(response.body());
        assertEquals(100003, json.get("code").asInt());
        assertTrue(json.get("data").isNull());
    }

    @Test
    void missingIdempotencyKeyOnPostIsRejectedBeforeBusinessHandler() throws Exception {
        ApiClient client = new ApiClient();
        assertEquals(204, client.csrf().status());
        ApiResponse login = client.login("admin", LocalPostgresSupport.ADMIN_PASSWORD);
        assertEquals(200, login.status());

        ApiResponse withoutKey = client.request("POST", "/api/v1/admin/assets",
            "{\"code\":\"NO-KEY-1\",\"name\":\"No Key\",\"category\":\"Laptop\"}", true, false);
        assertEquals(400, withoutKey.status());

        ApiResponse list = client.get("/api/v1/admin/assets");
        assertEquals(0, json(list).get("data").get("total").asInt());
    }

    @Test
    void csrfEndpointIssuesCookieRequiredForUnsafeAdminRequests() throws Exception {
        ApiClient client = new ApiClient();
        assertEquals(204, client.csrf().status());
        ApiResponse login = client.login("admin", LocalPostgresSupport.ADMIN_PASSWORD);
        assertEquals(200, login.status());
        assertEquals(100000, code(login));

        // 已登录但缺 X-XSRF-TOKEN：写请求被 CSRF 拒绝
        ApiResponse withoutCsrf = client.request("POST", "/api/v1/admin/assets",
            "{\"code\":\"CSRF-1\",\"name\":\"No Token\",\"category\":\"Laptop\"}", false, true);
        assertEquals(403, withoutCsrf.status());
        assertEquals(100006, code(withoutCsrf));
    }

    @Test
    void nonAdminUserIsForbiddenFromAdminApi() throws Exception {
        jdbcTemplate.update("DELETE FROM users WHERE username = ?", "normal-user");
        String userPassword = "test-" + UUID.randomUUID();
        String hash = new BCryptPasswordEncoder().encode(userPassword);
        jdbcTemplate.update(
            "INSERT INTO users (username, password_hash, status, version) VALUES (?, ?, 'ACTIVE', 0)",
            "normal-user", hash);
        ApiClient client = new ApiClient();
        assertEquals(204, client.csrf().status());
        ApiResponse login = client.loginUser("normal-user", userPassword);
        assertEquals(200, login.status());
        assertEquals(100000, code(login));

        ApiResponse forbidden = client.get("/api/v1/admin/assets");
        assertEquals(403, forbidden.status());
        assertEquals(100006, code(forbidden));
    }

    @Test
    void adminSessionAndAssetWorkflowCoversCrudSearchAndStatusTransitions() throws Exception {
        ApiClient client = new ApiClient();
        assertEquals(204, client.csrf().status());
        ApiResponse login = client.login("admin", LocalPostgresSupport.ADMIN_PASSWORD);
        assertEquals(200, login.status());
        assertEquals(100000, code(login));

        ApiResponse current = client.get("/api/v1/admin/sessions/current");
        assertEquals(200, current.status());
        assertEquals("admin", json(current).get("data").get("username").asString());
        assertTrue(json(current).get("data").get("permissions").toString().contains("ROLE_ADMIN"));

        ApiResponse emptyList = client.get("/api/v1/admin/assets?pageNumber=1&pageSize=20");
        assertEquals(200, emptyList.status());
        JsonNode emptyPage = json(emptyList).get("data");
        assertEquals(0, emptyPage.get("total").asInt());
        assertEquals(0, emptyPage.get("items").size());

        // 创建
        ApiResponse created = client.post("/api/v1/admin/assets",
            "{\"code\":\"AST-001\",\"name\":\"ThinkPad X1\",\"category\":\"Laptop\",\"location\":\"HQ-3F\",\"owner\":\"alice\"}");
        assertEquals(201, created.status());
        JsonNode asset = json(created).get("data");
        long id = asset.get("id").asLong();
        assertEquals("AST-001", asset.get("code").asString());
        assertEquals("IDLE", asset.get("status").asString());
        assertEquals(0, asset.get("version").asInt());
        assertNotNull(asset.get("createdAt").asString());

        // 编号重复
        ApiResponse duplicate = client.post("/api/v1/admin/assets",
            "{\"code\":\"AST-001\",\"name\":\"Duplicate\",\"category\":\"Laptop\"}");
        assertEquals(409, duplicate.status());
        assertEquals(300002, code(duplicate));

        // 参数校验
        ApiResponse invalid = client.post("/api/v1/admin/assets",
            "{\"code\":\"AST-002\",\"name\":\" \",\"category\":\"Laptop\"}");
        assertEquals(400, invalid.status());
        assertEquals(100002, code(invalid));

        // 查询与筛选
        ApiResponse search = client.get("/api/v1/admin/assets?pageNumber=1&pageSize=10&keyword=think&status=IDLE");
        assertEquals(200, search.status());
        assertEquals(1, json(search).get("data").get("total").asInt());
        assertEquals("AST-001", json(search).get("data").get("items").get(0).get("code").asString());
        ApiResponse filteredOut = client.get("/api/v1/admin/assets?keyword=think&status=RETIRED");
        assertEquals(0, json(filteredOut).get("data").get("total").asInt());

        // 详情
        ApiResponse detail = client.get("/api/v1/admin/assets/" + id);
        assertEquals(200, detail.status());
        assertEquals("ThinkPad X1", json(detail).get("data").get("name").asString());
        ApiResponse missing = client.get("/api/v1/admin/assets/999999");
        assertEquals(404, missing.status());
        assertEquals(300001, code(missing));

        // 编辑 + 乐观锁
        ApiResponse updated = client.put("/api/v1/admin/assets/" + id,
            "{\"code\":\"AST-001\",\"name\":\"ThinkPad X1 Carbon\",\"category\":\"Laptop\",\"location\":\"HQ-4F\",\"owner\":\"bob\",\"version\":0}");
        assertEquals(200, updated.status());
        assertEquals("ThinkPad X1 Carbon", json(updated).get("data").get("name").asString());
        assertEquals(1, json(updated).get("data").get("version").asInt());
        ApiResponse stale = client.put("/api/v1/admin/assets/" + id,
            "{\"code\":\"AST-001\",\"name\":\"Stale\",\"category\":\"Laptop\",\"version\":0}");
        assertEquals(409, stale.status());
        assertEquals(100012, code(stale));

        // 状态流转 IDLE -> IN_USE
        ApiResponse inUse = client.post("/api/v1/admin/assets/" + id + "/status",
            "{\"status\":\"IN_USE\",\"version\":1}");
        assertEquals(200, inUse.status());
        assertEquals("IN_USE", json(inUse).get("data").get("status").asString());
        assertEquals(2, json(inUse).get("data").get("version").asInt());

        // 正常流转到 RETIRED 后不可再流转
        ApiResponse retired = client.post("/api/v1/admin/assets/" + id + "/status",
            "{\"status\":\"RETIRED\",\"version\":2}");
        assertEquals(200, retired.status());
        ApiResponse terminal = client.post("/api/v1/admin/assets/" + id + "/status",
            "{\"status\":\"IDLE\",\"version\":3}");
        assertEquals(409, terminal.status());
        assertEquals(300003, code(terminal));

        // 退出登录后会话失效
        ApiResponse logout = client.delete("/api/v1/admin/sessions/current");
        assertEquals(200, logout.status());
        ApiResponse afterLogout = client.get("/api/v1/admin/sessions/current");
        assertEquals(401, afterLogout.status());
    }

    @Test
    void invalidRequestShapesReturnBadRequestEnvelope() throws Exception {
        ApiClient client = new ApiClient();
        assertEquals(204, client.csrf().status());
        ApiResponse login = client.login("admin", LocalPostgresSupport.ADMIN_PASSWORD);
        assertEquals(200, login.status());

        ApiResponse badEnum = client.get("/api/v1/admin/assets?status=NOT_A_STATUS");
        assertEquals(400, badEnum.status());
        assertEquals(100002, code(badEnum));

        ApiResponse badId = client.get("/api/v1/admin/assets/not-a-number");
        assertEquals(400, badId.status());
        assertEquals(100002, code(badId));

        ApiResponse malformed = client.post("/api/v1/admin/assets", "{not-json");
        assertEquals(400, malformed.status());
        assertEquals(100002, code(malformed));
    }

    @Test
    void createdReplayKeeps201AndContentTypeWithoutReexecuting() throws Exception {
        ApiClient client = new ApiClient();
        assertEquals(204, client.csrf().status());
        ApiResponse login = client.login("admin", LocalPostgresSupport.ADMIN_PASSWORD);
        assertEquals(200, login.status());
        String body = "{\"code\":\"REPLAY-001\",\"name\":\"Replay Asset\",\"category\":\"Laptop\"}";
        String key = "it-replay-001";
        ApiResponse first = client.postWithKey("/api/v1/admin/assets", body, key);
        assertEquals(201, first.status());
        JsonNode firstAsset = json(first).get("data");
        ApiResponse replay = client.postWithKey("/api/v1/admin/assets", body, key);
        assertEquals(201, replay.status(), "replay must preserve original 201 status");
        assertTrue(replay.contentType() != null && replay.contentType().startsWith("application/json"),
            "replay must preserve Content-Type");
        assertEquals(firstAsset.get("id").asLong(), json(replay).get("data").get("id").asLong());
        ApiResponse conflict = client.postWithKey("/api/v1/admin/assets",
            "{\"code\":\"REPLAY-002\",\"name\":\"Other\",\"category\":\"Laptop\"}", key);
        assertEquals(409, conflict.status());
        ApiResponse list = client.get("/api/v1/admin/assets?pageNumber=1&pageSize=10");
        assertEquals(1, json(list).get("data").get("total").asInt(), "replay must not create a second asset");
    }

    private JsonNode json(ApiResponse response) {
        return mapper.readTree(response.body());
    }

    private int code(ApiResponse response) {
        return json(response).get("code").asInt();
    }

    private URI uri(String path) {
        return URI.create("http://127.0.0.1:" + port + path);
    }

    private record ApiResponse(int status, String body, String contentType) {
    }

    private final class ApiClient {
        private final CookieManager cookies = new CookieManager(null, CookiePolicy.ACCEPT_ALL);
        private final HttpClient http = HttpClient.newBuilder()
            .version(HttpClient.Version.HTTP_1_1)
            .cookieHandler(cookies)
            .followRedirects(HttpClient.Redirect.NEVER)
            .build();

        ApiResponse csrf() throws Exception {
            return request("GET", "/api/v1/sessions/csrf", null, true, false);
        }

        ApiResponse login(String username, String password) throws Exception {
            String body = mapper.writeValueAsString(Map.of("username", username, "password", password));
            return request("POST", "/api/v1/admin/sessions", body, true, true);
        }

        ApiResponse loginUser(String username, String password) throws Exception {
            String body = mapper.writeValueAsString(Map.of("username", username, "password", password));
            return request("POST", "/api/v1/sessions", body, true, true);
        }

        ApiResponse get(String path) throws Exception {
            return request("GET", path, null, true, false);
        }

        ApiResponse post(String path, String body) throws Exception {
            return request("POST", path, body, true, true);
        }

        ApiResponse postWithKey(String path, String body, String key) throws Exception {
            return requestWithKey("POST", path, body, true, key);
        }

        ApiResponse put(String path, String body) throws Exception {
            return request("PUT", path, body, true, false);
        }

        ApiResponse delete(String path) throws Exception {
            return request("DELETE", path, null, true, false);
        }

        ApiResponse request(String method, String path, String body, boolean includeCsrf,
            boolean includeIdempotencyKey) throws Exception {
            return requestWithKey(method, path, body, includeCsrf,
                includeIdempotencyKey ? UUID.randomUUID().toString() : null);
        }

        ApiResponse requestWithKey(String method, String path, String body, boolean includeCsrf,
            String idempotencyKey) throws Exception {
            HttpRequest.Builder builder = HttpRequest.newBuilder(uri(path))
                .header("Accept", "application/json")
                .header("Accept-Language", "en-US");
            if (body != null) {
                builder.header("Content-Type", "application/json");
            }
            if (includeCsrf && !"GET".equals(method) && !"HEAD".equals(method)) {
                String token = xsrfCookie();
                if (token != null) {
                    builder.header("X-XSRF-TOKEN", token);
                }
            }
            if (idempotencyKey != null && "POST".equals(method)) {
                builder.header("Idempotency-Key", idempotencyKey);
            }
            if (body == null) {
                builder.method(method, HttpRequest.BodyPublishers.noBody());
            } else {
                builder.method(method, HttpRequest.BodyPublishers.ofString(body, StandardCharsets.UTF_8));
            }
            HttpResponse<String> response = http.send(builder.build(), HttpResponse.BodyHandlers.ofString());
            return new ApiResponse(response.statusCode(), response.body(), response.headers().firstValue("Content-Type").orElse(null));
        }

        private String xsrfCookie() {
            return cookies.getCookieStore().getCookies().stream()
                .filter(c -> "XSRF-TOKEN".equals(c.getName()))
                .map(java.net.HttpCookie::getValue)
                .findFirst()
                .orElse(null);
        }
    }
}
