package io.github.xiaoshitou1997.starter.security;

import java.util.List;
import java.util.Optional;

import jakarta.persistence.EntityManager;
import jakarta.persistence.FlushModeType;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.data.domain.AuditorAware;
import org.springframework.data.jpa.repository.config.EnableJpaAuditing;
import org.springframework.security.authentication.AnonymousAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;

@Configuration
@EnableJpaAuditing(auditorAwareRef = "auditorProvider")
public class JpaAuditingConfig {

    /**
     * 审计操作人查询使用 FlushModeType.COMMIT：auditorProvider 在 Hibernate preUpdate 回调中执行，
     * 若走默认 AUTO 查询会触发持久化上下文自动 flush 并再次进入 preUpdate，造成 StackOverflowError。
     */
    @Bean
    public AuditorAware<Long> auditorProvider(EntityManager entityManager) {
        return () -> {
            Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
            if (authentication == null || !authentication.isAuthenticated()
                || authentication instanceof AnonymousAuthenticationToken) {
                return Optional.empty();
            }
            boolean admin = authentication.getAuthorities().stream()
                .anyMatch(a -> "ROLE_ADMIN".equals(a.getAuthority()));
            String entity = admin ? "AdminUserEntity" : "UserEntity";
            List<Long> ids = entityManager.createQuery(
                    "select e.id from " + entity + " e where e.username = :username", Long.class)
                .setParameter("username", authentication.getName())
                .setFlushMode(FlushModeType.COMMIT)
                .setMaxResults(1)
                .getResultList();
            return ids.stream().findFirst();
        };
    }
}
