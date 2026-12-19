package io.github.xiaoshitou1997.starter.ratelimit;

import java.time.Duration;

public record RateLimitRule(String pathPrefix, int limit, Duration window) {
}
