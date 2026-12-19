package io.github.xiaoshitou1997.starter.ratelimit;

import java.io.IOException;
import java.time.Duration;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.mock.web.MockHttpServletRequest;
import org.springframework.mock.web.MockHttpServletResponse;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.authority.AuthorityUtils;
import org.springframework.security.core.context.SecurityContextHolder;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

class RateLimitFilterTest {

    private final RateLimitProperties properties = new RateLimitProperties();
    private final RateLimitFilter filter = new RateLimitFilter(properties);
    private final AtomicInteger chainInvocations = new AtomicInteger();

    @AfterEach
    void clearSecurityContext() {
        SecurityContextHolder.clearContext();
    }

    private MockHttpServletRequest request(String uri) {
        MockHttpServletRequest request = new MockHttpServletRequest("POST", uri);
        request.setRemoteAddr("203.0.113.7");
        return request;
    }

    private MockHttpServletResponse run(MockHttpServletRequest request) throws IOException, jakarta.servlet.ServletException {
        return run(request, false);
    }

    private MockHttpServletResponse run(MockHttpServletRequest request, boolean authenticated) throws IOException, jakarta.servlet.ServletException {
        if (authenticated) {
            Authentication auth = new UsernamePasswordAuthenticationToken(
                "alice", "n/a", AuthorityUtils.NO_AUTHORITIES);
            SecurityContextHolder.getContext().setAuthentication(auth);
        }
        MockHttpServletResponse response = new MockHttpServletResponse();
        filter.doFilter(request, response, (req, res) -> {
            chainInvocations.incrementAndGet();
            ((jakarta.servlet.http.HttpServletResponse) res).setStatus(200);
        });
        return response;
    }

    @Test
    void burstBeyondLimitGets429WithRetryAfterAndChainStops() throws Exception {
        properties.setRules(List.of(new RateLimitRule("/api/test/", 3, Duration.ofMinutes(1))));
        for (int i = 0; i < 3; i++) {
            assertEquals(200, run(request("/api/test/create")).getStatus(), "call " + i + " must pass");
        }
        MockHttpServletResponse rejected = run(request("/api/test/create"));
        assertEquals(429, rejected.getStatus());
        int retryAfter = Integer.parseInt(rejected.getHeader("Retry-After"));
        assertTrue(retryAfter >= 1 && retryAfter <= 60, "Retry-After must fall inside the window, got " + retryAfter);
        assertEquals(3, chainInvocations.get(), "chain must not run on rejected calls");
    }

    @Test
    void unmatchedPathPassesThroughWithoutBudget() throws Exception {
        properties.setRules(List.of(new RateLimitRule("/api/test/", 1, Duration.ofMinutes(1))));
        for (int i = 0; i < 5; i++) {
            assertEquals(200, run(request("/api/other/list")).getStatus());
        }
        assertEquals(5, chainInvocations.get());
    }

    @Test
    void authenticatedPrincipalOwnsSeparateBudgetPerName() throws Exception {
        properties.setRules(List.of(new RateLimitRule("/api/test/", 1, Duration.ofMinutes(1))));
        assertEquals(200, run(request("/api/test/create"), true).getStatus());
        SecurityContextHolder.clearContext();
        MockHttpServletResponse second = run(request("/api/test/create"), true);
        assertEquals(429, second.getStatus());
        SecurityContextHolder.clearContext();
    }

    @Test
    void defaultRulesCoverSessionOtpAndExternalEndpoints() {
        assertNotNull(properties.match("/api/v1/sessions"));
        assertNotNull(properties.match("/api/v1/otp/register"));
        assertNotNull(properties.match("/api/v1/external/callback"));
        assertNull(properties.match("/api/v1/orders"));
    }

    @Test
    void failureLockoutThresholdSixLocksAndSuccessResets() {
        for (int i = 0; i < RateLimitFilter.FAILURE_LOCK_THRESHOLD; i++) {
            filter.recordFailure("bob");
            assertFalse(filter.isLocked("bob"), "threshold failures must not lock yet");
        }
        filter.recordFailure("bob");
        assertTrue(filter.isLocked("bob"), "failure beyond threshold must lock");
        filter.recordSuccess("bob");
        assertFalse(filter.isLocked("bob"), "recordSuccess must clear the lock");
    }
}
