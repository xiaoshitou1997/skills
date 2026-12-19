package io.github.xiaoshitou1997.starter.security;

import java.util.Optional;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;

@Component
public class AdminInitializer implements ApplicationRunner {

    private static final Logger log = LoggerFactory.getLogger(AdminInitializer.class);

    private final AdminUserRepository adminUserRepository;
    private final PasswordEncoder passwordEncoder;
    private final AdminProperties adminProperties;

    public AdminInitializer(AdminUserRepository adminUserRepository, PasswordEncoder passwordEncoder,
        AdminProperties adminProperties) {
        this.adminUserRepository = adminUserRepository;
        this.passwordEncoder = passwordEncoder;
        this.adminProperties = adminProperties;
    }

    @Override
    public void run(ApplicationArguments args) {
        String username = adminProperties.getUsername();
        String passwordHash = adminProperties.getPasswordHash();
        Optional<AdminUserEntity> existing = adminUserRepository.findByUsername(username);
        if (existing.isEmpty() && passwordHash == null) {
            throw new IllegalStateException("admin credentials not configured: set *_ADMIN_USERNAME and *_ADMIN_PASSWORD_HASH");
        }
        if (passwordHash != null && !passwordHash.startsWith("$2")) {
            throw new IllegalStateException("admin password must be a BCrypt hash, plaintext rejected");
        }
        AdminUserEntity admin = existing.orElseGet(AdminUserEntity::new);
        admin.setUsername(username);
        if (passwordHash != null) {
            admin.setPasswordHash(passwordHash);
        }
        adminUserRepository.save(admin);
        log.info("admin account ready: {}", username);
    }
}
