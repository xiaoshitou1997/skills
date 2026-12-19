package io.github.xiaoshitou1997.starter.ratelimit;

import java.io.IOException;
import java.time.Duration;
import java.util.concurrent.ConcurrentHashMap;

import org.springframework.core.Ordered;
import org.springframework.core.annotation.Order;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

@Component
@Order(Ordered.HIGHEST_PRECEDENCE)
public class RateLimitFilter extends OncePerRequestFilter {

    static final int FAILURE_LOCK_THRESHOLD = 5;
    private static final Duration FAILURE_LOCK_WINDOW = Duration.ofMinutes(15);

    private final RateLimitProperties properties;
    private final ConcurrentHashMap<String, long[]> windows = new ConcurrentHashMap<>();

    public RateLimitFilter(RateLimitProperties properties) {
        this.properties = properties;
    }

    public boolean isLocked(String principal) {
        long[] slot = windows.get("f:" + principal);
        if (slot == null) {
            return false;
        }
        if (System.currentTimeMillis() - slot[0] >= FAILURE_LOCK_WINDOW.toMillis()) {
            windows.remove("f:" + principal);
            return false;
        }
        return slot[1] > FAILURE_LOCK_THRESHOLD;
    }

    public void recordFailure(String principal) {
        long now = System.currentTimeMillis();
        long[] slot = windows.computeIfAbsent("f:" + principal, k -> new long[]{now, 0});
        if (now - slot[0] >= FAILURE_LOCK_WINDOW.toMillis()) {
            slot[0] = now;
            slot[1] = 0;
        }
        slot[1]++;
    }

    public void recordSuccess(String principal) {
        windows.remove("f:" + principal);
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
        FilterChain chain) throws ServletException, IOException {
        RateLimitRule rule = properties.match(request.getRequestURI());
        if (rule == null) {
            chain.doFilter(request, response);
            return;
        }
        String key = "r:" + rule.pathPrefix() + ":" + currentKey(request);
        long now = System.currentTimeMillis();
        long[] slot = windows.computeIfAbsent(key, k -> new long[]{now, 0});
        if (now - slot[0] >= rule.window().toMillis()) {
            slot[0] = now;
            slot[1] = 0;
        }
        slot[1]++;
        if (slot[1] > rule.limit()) {
            long retryAfterSeconds = Math.max(1, (slot[0] + rule.window().toMillis() - now) / 1000);
            response.setHeader("Retry-After", String.valueOf(retryAfterSeconds));
            response.sendError(429, "rate limit exceeded");
            return;
        }
        chain.doFilter(request, response);
    }

    private String currentKey(HttpServletRequest request) {
        Authentication auth = SecurityContextHolder.getContext().getAuthentication();
        if (auth != null && auth.isAuthenticated() && !(auth instanceof org.springframework.security.authentication.AnonymousAuthenticationToken)) {
            return "p:" + auth.getName();
        }
        return "ip:" + request.getRemoteAddr();
    }
}
