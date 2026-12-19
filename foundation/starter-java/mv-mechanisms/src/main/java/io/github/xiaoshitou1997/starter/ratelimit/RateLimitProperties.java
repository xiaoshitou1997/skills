package io.github.xiaoshitou1997.starter.ratelimit;

import java.time.Duration;
import java.util.List;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties("app.rate-limit")
public class RateLimitProperties {

    private List<RateLimitRule> rules = List.of(
        new RateLimitRule("/api/v1/sessions", 10, Duration.ofMinutes(1)),
        new RateLimitRule("/api/v1/otp/", 10, Duration.ofMinutes(1)),
        new RateLimitRule("/api/v1/external/", 100, Duration.ofMinutes(1)));

    public List<RateLimitRule> getRules() {
        return rules;
    }

    public void setRules(List<RateLimitRule> rules) {
        this.rules = rules;
    }

    public RateLimitRule match(String requestUri) {
        return rules.stream()
            .filter(rule -> requestUri.startsWith(rule.pathPrefix()))
            .findFirst()
            .orElse(null);
    }
}
