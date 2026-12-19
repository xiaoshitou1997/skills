package io.github.xiaoshitou1997.starter.audit;

import java.time.Instant;
import java.util.List;

import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;

public interface AuditLogRepository extends JpaRepository<AuditLogEntity, Long> {

    List<AuditLogEntity> findByOccurredAtAfter(Instant since, Pageable pageable);

    List<AuditLogEntity> findByActorDomainAndActorIdOrderByOccurredAtDesc(String actorDomain, Long actorId,
        Pageable pageable);
}
