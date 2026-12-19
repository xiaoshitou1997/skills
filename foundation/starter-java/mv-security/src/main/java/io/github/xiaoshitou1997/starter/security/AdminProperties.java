package io.github.xiaoshitou1997.starter.security;

import lombok.Data;
import org.springframework.boot.context.properties.ConfigurationProperties;

@Data
@ConfigurationProperties(prefix = "admin")
public class AdminProperties {

    private String username;
    private String passwordHash;
}
