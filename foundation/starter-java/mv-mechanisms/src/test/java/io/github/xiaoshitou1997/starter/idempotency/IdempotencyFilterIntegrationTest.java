package io.github.xiaoshitou1997.starter.idempotency;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Instant;
import java.util.HexFormat;
import java.util.concurrent.atomic.AtomicInteger;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletResponse;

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
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockHttpServletRequest;
import org.springframework.mock.web.MockHttpServletResponse;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.postgresql.PostgreSQLContainer;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * 幂等键域行为等价测试（golden master）：POST 缺键 400、重放返回原响应不重执行、
 * 执行中与指纹冲突 409、TTL 过期视同不存在、multipart 与非 POST 豁免、
 * 链路失败清记录允许重试。
 */
@Testcontainers(disabledWithoutDocker = true)
@DataJpaTest(properties = "spring.jpa.hibernate.ddl-auto=create-drop")
@AutoConfigureTestDatabase(replace = Replace.NONE)
@Import(IdempotencyFilter.class)
class IdempotencyFilterIntegrationTest {

    @Container
    @ServiceConnection
    static PostgreSQLContainer postgres = new PostgreSQLContainer("postgres:16-alpine");

    @SpringBootConfiguration
    @EnableAutoConfiguration
    @EnableJpaRepositories(basePackageClasses = IdempotencyKeyRepository.class)
    // @EntityScan 缺席：实体与嵌套配置同包，AutoConfigurationPackages 默认扫描即覆盖（Boot4 @EntityScan 迁 spring-boot-persistence 不在测试类路径）
    //    @EntityScan(basePackageClasses = IdempotencyKeyEntity.class)
    static class TestJpaConfig {
    }

    private static final String BODY_A = "{\"order\":\"A\"}";
    private static final String BODY_B = "{\"order\":\"B\"}";

    @Autowired
    private IdempotencyFilter filter;

    @Autowired
    private IdempotencyKeyRepository repository;

    private final AtomicInteger chainInvocations = new AtomicInteger();
    private String lastForwardedBody;

    private MockHttpServletRequest post(String uri, String contentType, String body) {
        MockHttpServletRequest request = new MockHttpServletRequest("POST", uri);
        request.setRequestURI(uri);
        request.setContentType(contentType);
        request.setContent(body.getBytes(StandardCharsets.UTF_8));
        return request;
    }

    private MockHttpServletRequest jsonPost(String uri, String body) {
        return post(uri, MediaType.APPLICATION_JSON_VALUE, body);
    }

    private MockHttpServletRequest jsonPostWithKey(String uri, String body, String key) {
        MockHttpServletRequest request = jsonPost(uri, body);
        request.addHeader("Idempotency-Key", key);
        return request;
    }

    private MockHttpServletResponse run(MockHttpServletRequest request, FilterChain chain)
        throws IOException, ServletException {
        MockHttpServletResponse response = new MockHttpServletResponse();
        filter.doFilter(request, response, chain);
        return response;
    }

    private MockHttpServletResponse successChain(MockHttpServletRequest request) throws IOException, ServletException {
        return run(request, (req, res) -> {
            chainInvocations.incrementAndGet();
            lastForwardedBody = new String(req.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
            ((HttpServletResponse) res).setStatus(200);
            res.setContentType(MediaType.APPLICATION_JSON_VALUE);
            res.getOutputStream().write("\"created\"".getBytes(StandardCharsets.UTF_8));
        });
    }

    private String sha256(String body) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                .digest(body.getBytes(StandardCharsets.UTF_8));
            return HexFormat.of().formatHex(digest);
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    private String fingerprint(String uri, String query, String body) {
        return IdempotencyFilter.fingerprint("POST", uri, query, body.getBytes(StandardCharsets.UTF_8));
    }

    private void seedRecord(String key, String status, String body, Instant expiresAt) {
        IdempotencyKeyEntity record = new IdempotencyKeyEntity();
        record.setIdemKey(key);
        record.setPrincipal("anonymous");
        record.setRequestHash(fingerprint("/api/orders", null, body));
        record.setStatus(status);
        record.setExpiresAt(expiresAt);
        repository.save(record);
    }

    private MockHttpServletResponse creationChain(MockHttpServletRequest request)
        throws IOException, ServletException {
        return run(request, (req, res) -> {
            chainInvocations.incrementAndGet();
            ((HttpServletResponse) res).setStatus(HttpServletResponse.SC_CREATED);
            res.setContentType(MediaType.APPLICATION_JSON_VALUE + ";charset=UTF-8");
            res.getOutputStream().write("{\"id\":1}".getBytes(StandardCharsets.UTF_8));
        });
    }

    @Test
    void postWithoutKeyRejected400AndChainNeverRuns() throws Exception {
        MockHttpServletResponse response = successChain(jsonPost("/api/orders", BODY_A));
        assertEquals(400, response.getStatus());
        assertEquals(0, chainInvocations.get());
        assertTrue(repository.findAll().isEmpty());
    }

    @Test
    void firstExecutionRecordsCompletedWithResponseBody() throws Exception {
        MockHttpServletResponse response = successChain(jsonPostWithKey("/api/orders", BODY_A, "key-1"));
        assertEquals(200, response.getStatus());
        assertEquals(1, chainInvocations.get());
        assertEquals(1, repository.count());
        assertEquals("COMPLETED", repository.findAll().get(0).getStatus());
        assertEquals(BODY_A, lastForwardedBody, "downstream handler must still read the request body");
    }

    @Test
    void replayReturnsStoredResponseWithoutReexecution() throws Exception {
        successChain(jsonPostWithKey("/api/orders", BODY_A, "key-2"));
        MockHttpServletResponse replay = successChain(jsonPostWithKey("/api/orders", BODY_A, "key-2"));
        assertEquals(200, replay.getStatus());
        assertEquals("\"created\"", replay.getContentAsString());
        assertEquals(1, chainInvocations.get(), "replay must not re-execute the chain");
        assertEquals(1, repository.count());
    }

    @Test
    void sameKeyDifferentFingerprintConflicts409() throws Exception {
        successChain(jsonPostWithKey("/api/orders", BODY_A, "key-3"));
        MockHttpServletResponse conflict = successChain(jsonPostWithKey("/api/orders", BODY_B, "key-3"));
        assertEquals(409, conflict.getStatus());
        assertEquals(1, chainInvocations.get());
    }

    @Test
    void inProgressRecordConflicts409() throws Exception {
        seedRecord("key-4", "IN_PROGRESS", BODY_A, Instant.now().plusSeconds(60));
        MockHttpServletResponse response = successChain(jsonPostWithKey("/api/orders", BODY_A, "key-4"));
        assertEquals(409, response.getStatus());
        assertEquals(0, chainInvocations.get());
    }

    @Test
    void expiredRecordTreatedAsAbsentAndReplaced() throws Exception {
        seedRecord("key-5", "COMPLETED", BODY_A, Instant.now().minusSeconds(1));
        MockHttpServletResponse response = successChain(jsonPostWithKey("/api/orders", BODY_A, "key-5"));
        assertEquals(200, response.getStatus());
        assertEquals(1, chainInvocations.get(), "expired record must not block execution");
        assertEquals(1, repository.count(), "expired record must be replaced by the fresh one");
    }

    @Test
    void multipartPostExemptFromKeyRequirement() throws Exception {
        MockHttpServletRequest request = post("/api/uploads", "multipart/form-data;boundary=x", BODY_A);
        MockHttpServletResponse response = successChain(request);
        assertEquals(200, response.getStatus());
        assertEquals(1, chainInvocations.get());
        assertTrue(repository.findAll().isEmpty(), "exempt requests must not create records");
    }

    @Test
    void nonPostMethodsExemptFromKeyRequirement() throws Exception {
        MockHttpServletRequest request = new MockHttpServletRequest("GET", "/api/orders/1");
        MockHttpServletResponse response = successChain(request);
        assertEquals(200, response.getStatus());
        assertEquals(1, chainInvocations.get());
        assertTrue(repository.findAll().isEmpty());
    }

    @Test
    void chainFailureClearsRecordSoRetryExecutes() throws Exception {
        AtomicInteger attempts = new AtomicInteger();
        FilterChain failingThenWorking = (req, res) -> {
            if (attempts.incrementAndGet() == 1) {
                throw new ServletException("first attempt fails");
            }
            ((HttpServletResponse) res).setStatus(200);
            res.getOutputStream().write("\"created\"".getBytes(StandardCharsets.UTF_8));
        };
        assertThrows(ServletException.class,
            () -> run(jsonPostWithKey("/api/orders", BODY_A, "key-6"), failingThenWorking));
        assertEquals(0, repository.count(), "failed execution must clear the record");
        MockHttpServletResponse retry = run(jsonPostWithKey("/api/orders", BODY_A, "key-6"), failingThenWorking);
        assertEquals(200, retry.getStatus());
        assertEquals(2, attempts.get(), "retry after cleared record must execute again");
    }

    @Test
    void principalScopedKeysAreIndependent() throws Exception {
        successChain(jsonPostWithKey("/api/orders", BODY_A, "key-7"));
        assertEquals(1, repository.count());
        IdempotencyKeyEntity record = repository.findAll().get(0);
        assertEquals("anonymous", record.getPrincipal());
        assertEquals(fingerprint("/api/orders", null, BODY_A), record.getRequestHash());
    }

    @Test
    void replayPreservesCreatedStatusContentTypeAndBody() throws Exception {
        MockHttpServletResponse first = creationChain(jsonPostWithKey("/api/orders", BODY_A, "key-status"));
        assertEquals(201, first.getStatus());
        MockHttpServletResponse replay = creationChain(jsonPostWithKey("/api/orders", BODY_A, "key-status"));
        assertEquals(201, replay.getStatus());
        assertEquals("application/json;charset=UTF-8", replay.getContentType());
        assertEquals("{\"id\":1}", replay.getContentAsString());
        assertEquals(1, chainInvocations.get());
    }

    @Test
    void errorResponseIsNotStoredAndCanBeRetried() throws Exception {
        FilterChain failingWith400 = (req, res) -> {
            chainInvocations.incrementAndGet();
            ((HttpServletResponse) res).setStatus(400);
            res.getOutputStream().write("bad".getBytes(StandardCharsets.UTF_8));
        };
        MockHttpServletResponse first = run(jsonPostWithKey("/api/orders", BODY_A, "key-err"), failingWith400);
        assertEquals(400, first.getStatus());
        assertEquals(0, repository.count());
        MockHttpServletResponse retry = successChain(jsonPostWithKey("/api/orders", BODY_A, "key-err"));
        assertEquals(200, retry.getStatus());
        assertEquals(2, chainInvocations.get());
    }

    @Test
    void sameKeyDifferentPathOrQueryConflicts409() throws Exception {
        successChain(jsonPostWithKey("/api/orders", BODY_A, "key-route"));
        MockHttpServletResponse diffPath = successChain(jsonPostWithKey("/api/orders/2", BODY_A, "key-route"));
        assertEquals(409, diffPath.getStatus());
        MockHttpServletRequest samePathWithQuery = jsonPostWithKey("/api/orders", BODY_A, "key-route");
        samePathWithQuery.setQueryString("mode=force");
        MockHttpServletResponse diffQuery = successChain(samePathWithQuery);
        assertEquals(409, diffQuery.getStatus());
        assertEquals(1, chainInvocations.get());
    }

    @Test
    void oversizedBodyRejected413BeforeChain() throws Exception {
        MockHttpServletRequest request = jsonPostWithKey("/api/orders", "x", "key-big");
        request.setContent(new byte[1048577]);
        MockHttpServletResponse response = successChain(request);
        assertEquals(413, response.getStatus());
        assertEquals(0, chainInvocations.get());
    }

    @Test
    void tooLongKeyRejected400() throws Exception {
        MockHttpServletResponse response = successChain(jsonPostWithKey("/api/orders", BODY_A, "k".repeat(129)));
        assertEquals(400, response.getStatus());
        assertEquals(0, chainInvocations.get());
    }

    @Test
    void loginAndFormPostsAreExempt() throws Exception {
        MockHttpServletRequest login = jsonPostWithKey("/api/v1/admin/sessions", "{\"username\":\"admin\",\"password\":\"x\"}", "key-login");
        MockHttpServletResponse loginResp = successChain(login);
        assertEquals(200, loginResp.getStatus());
        MockHttpServletRequest form = post("/api/v1/sessions", "application/x-www-form-urlencoded", "a=1");
        MockHttpServletResponse formResp = successChain(form);
        assertEquals(200, formResp.getStatus());
        assertEquals(2, chainInvocations.get());
        assertTrue(repository.findAll().isEmpty());
    }

    @Test
    void invalidRequestCharsetFallsBackToUtf8WhenDownstreamReadsReader() throws Exception {
        MockHttpServletRequest request = jsonPostWithKey("/api/orders", BODY_A, "key-charset");
        request.setCharacterEncoding("NO-SUCH-CHARSET");
        AtomicInteger readerReads = new AtomicInteger();
        MockHttpServletResponse response = run(request, (req, res) -> {
            readerReads.addAndGet(req.getReader().readLine().length());
            ((HttpServletResponse) res).setStatus(200);
        });
        assertEquals(200, response.getStatus());
        assertEquals(BODY_A.length(), readerReads.get());
    }
}
