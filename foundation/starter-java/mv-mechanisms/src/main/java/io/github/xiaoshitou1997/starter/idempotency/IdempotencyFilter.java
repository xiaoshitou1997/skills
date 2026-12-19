package io.github.xiaoshitou1997.starter.idempotency;

import java.io.BufferedReader;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.Charset;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Duration;
import java.time.Instant;
import java.util.HexFormat;
import java.util.Optional;

import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.web.util.ContentCachingResponseWrapper;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ReadListener;
import jakarta.servlet.ServletException;
import jakarta.servlet.ServletInputStream;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletRequestWrapper;
import jakarta.servlet.http.HttpServletResponse;

@Component
public class IdempotencyFilter extends OncePerRequestFilter {

    private static final Duration TTL = Duration.ofHours(24);
    private static final int BODY_CACHE_LIMIT = 1048576;
    private static final int MAX_KEY_LENGTH = 128;
    private final IdempotencyKeyRepository repository;

    public IdempotencyFilter(IdempotencyKeyRepository repository) {
        this.repository = repository;
    }

    @Override
    protected boolean shouldNotFilter(HttpServletRequest request) {
        if (!HttpMethod.POST.matches(request.getMethod())) {
            return true;
        }
        String contentType = request.getContentType();
        if (contentType != null
            && (contentType.startsWith("multipart/") || contentType.startsWith("application/x-www-form-urlencoded"))) {
            return true;
        }
        // 登录/登出不走业务幂等缓存：登录响应依赖 Set-Cookie 会话建立，且凭据体不应落请求哈希。
        String path = requestPath(request);
        return "/api/v1/sessions".equals(path) || "/api/v1/admin/sessions".equals(path);
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
        FilterChain chain) throws ServletException, IOException {
        String key = request.getHeader("Idempotency-Key");
        if (key == null || key.isBlank()) {
            response.sendError(HttpServletResponse.SC_BAD_REQUEST, "Idempotency-Key required");
            return;
        }
        if (key.length() > MAX_KEY_LENGTH) {
            response.sendError(HttpServletResponse.SC_BAD_REQUEST, "Idempotency-Key too long");
            return;
        }
        if (request.getContentLengthLong() > BODY_CACHE_LIMIT) {
            response.sendError(HttpServletResponse.SC_REQUEST_ENTITY_TOO_LARGE, "request body too large");
            return;
        }
        byte[] body = readBounded(request.getInputStream());
        if (body == null) {
            response.sendError(HttpServletResponse.SC_REQUEST_ENTITY_TOO_LARGE, "request body too large");
            return;
        }
        HttpServletRequest replayableRequest = new CachedBodyRequest(request, body);
        String principal = currentPrincipal();
        String fingerprint = fingerprint(request.getMethod(), request.getRequestURI(),
            request.getQueryString(), body);
        Optional<IdempotencyKeyEntity> existing =
            repository.findByIdemKeyAndPrincipal(key, principal);
        if (existing.isPresent() && Instant.now().isAfter(existing.get().getExpiresAt())) {
            repository.delete(existing.get());
            existing = Optional.empty();
        }
        if (existing.isPresent()) {
            replayOrConflict(existing.get(), fingerprint, response);
            return;
        }
        IdempotencyKeyEntity record = new IdempotencyKeyEntity();
        record.setIdemKey(key);
        record.setPrincipal(principal);
        record.setRequestHash(fingerprint);
        record.setStatus("IN_PROGRESS");
        record.setExpiresAt(Instant.now().plus(TTL));
        try {
            repository.saveAndFlush(record);
        } catch (DataIntegrityViolationException e) {
            Optional<IdempotencyKeyEntity> concurrent =
                repository.findByIdemKeyAndPrincipal(key, principal);
            if (concurrent.isPresent()) {
                replayOrConflict(concurrent.get(), fingerprint, response);
                return;
            }
            // 并发首请求尚未提交：返回可重试冲突，不暴露 500
            response.sendError(HttpServletResponse.SC_CONFLICT, "previous request in progress");
            return;
        }
        ContentCachingResponseWrapper cachedResponse = new ContentCachingResponseWrapper(response);
        try {
            chain.doFilter(replayableRequest, cachedResponse);
        } catch (Exception e) {
            repository.delete(record);
            throw e;
        }
        if (cachedResponse.getStatus() < HttpServletResponse.SC_BAD_REQUEST) {
            record.setStatus("COMPLETED");
            record.setResponseStatus(cachedResponse.getStatus());
            record.setResponseContentType(cachedResponse.getContentType());
            record.setResponseBody(cachedResponse.getContentAsByteArray());
            repository.save(record);
        } else {
            repository.delete(record);
        }
        cachedResponse.copyBodyToResponse();
    }

    private void replayOrConflict(IdempotencyKeyEntity record, String fingerprint,
        HttpServletResponse response) throws IOException {
        if (!record.getRequestHash().equals(fingerprint)) {
            response.sendError(HttpServletResponse.SC_CONFLICT, "same key, different request");
            return;
        }
        if ("COMPLETED".equals(record.getStatus())) {
            int status = record.getResponseStatus() != null ? record.getResponseStatus()
                : HttpServletResponse.SC_OK;
            String contentType = record.getResponseContentType() != null ? record.getResponseContentType()
                : MediaType.APPLICATION_JSON_VALUE;
            response.setStatus(status);
            response.setContentType(contentType);
            byte[] stored = record.getResponseBody();
            if (stored != null) {
                response.getOutputStream().write(stored);
            }
            return;
        }
        response.sendError(HttpServletResponse.SC_CONFLICT, "previous request in progress");
    }

    private static String requestPath(HttpServletRequest request) {
        String uri = request.getRequestURI();
        String contextPath = request.getContextPath();
        if (contextPath != null && !contextPath.isEmpty() && uri.startsWith(contextPath)) {
            return uri.substring(contextPath.length());
        }
        return uri;
    }

    private static byte[] readBounded(ServletInputStream input) throws IOException {
        ByteArrayOutputStream out = new ByteArrayOutputStream(Math.min(BODY_CACHE_LIMIT, 8192));
        byte[] buffer = new byte[8192];
        int read;
        while ((read = input.read(buffer)) != -1) {
            if (out.size() + read > BODY_CACHE_LIMIT) {
                return null;
            }
            out.write(buffer, 0, read);
        }
        return out.toByteArray();
    }

    static String fingerprint(String method, String uri, String query, byte[] body) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            String prefix = (method == null ? "" : method) + "\n"
                + (uri == null ? "" : uri) + "\n"
                + (query == null ? "" : query) + "\n";
            digest.update(prefix.getBytes(StandardCharsets.UTF_8));
            digest.update(body == null ? new byte[0] : body);
            return HexFormat.of().formatHex(digest.digest());
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    private String currentPrincipal() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        return authentication == null || !authentication.isAuthenticated()
            || authentication instanceof org.springframework.security.authentication.AnonymousAuthenticationToken
            ? "anonymous" : authentication.getName();
    }

    /** 请求体缓存包装：幂等指纹读取后仍可被下游 @RequestBody / 表单解析重新读取。 */
    private static final class CachedBodyRequest extends HttpServletRequestWrapper {

        private final byte[] body;

        private CachedBodyRequest(HttpServletRequest request, byte[] body) {
            super(request);
            this.body = body;
        }

        @Override
        public ServletInputStream getInputStream() {
            ByteArrayInputStream input = new ByteArrayInputStream(body);
            return new ServletInputStream() {
                @Override
                public int read() {
                    return input.read();
                }

                @Override
                public int read(byte[] b, int off, int len) {
                    return input.read(b, off, len);
                }

                @Override
                public boolean isFinished() {
                    return input.available() == 0;
                }

                @Override
                public boolean isReady() {
                    return true;
                }

                @Override
                public void setReadListener(ReadListener readListener) {
                    throw new UnsupportedOperationException("async read not supported");
                }
            };
        }

        @Override
        public BufferedReader getReader() {
            return new BufferedReader(new InputStreamReader(getInputStream(), resolveCharset()));
        }

        @Override
        public int getContentLength() {
            return body.length;
        }

        @Override
        public long getContentLengthLong() {
            return body.length;
        }

        private Charset resolveCharset() {
            String encoding = getCharacterEncoding();
            if (encoding == null || encoding.isBlank()) {
                return StandardCharsets.UTF_8;
            }
            try {
                return Charset.forName(encoding);
            } catch (IllegalArgumentException e) {
                return StandardCharsets.UTF_8;
            }
        }
    }
}
