package io.github.xiaoshitou1997.starter.audit;

import java.time.Instant;
import java.util.List;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.TransactionDefinition;
import org.springframework.transaction.support.TransactionTemplate;

@Service
public class AuditService {

    private static final Logger log = LoggerFactory.getLogger(AuditService.class);

    private final AuditLogRepository repository;
    private final TransactionTemplate auditTransaction;

    public AuditService(AuditLogRepository repository, PlatformTransactionManager transactionManager) {
        this.repository = repository;
        this.auditTransaction = new TransactionTemplate(transactionManager);
        this.auditTransaction.setPropagationBehavior(TransactionDefinition.PROPAGATION_REQUIRES_NEW);
    }

    /** 审计唯一写入口：append-only 独立事务（编程式 REQUIRES_NEW——业务回滚不吞审计事实）；
     *  写失败吞并不断业务流。catch 必须站在事务模板外侧：save 异常穿过 @Transactional
     *  代理会把内层事务标记 rollback-only，注解式 @Transactional+方法内 catch 的提交点
     *  会爆 UnexpectedRollbackException 反向打断业务（骨架缺陷第七例 b 面）。 */
    public void record(AuditEvent event) {
        try {
            auditTransaction.executeWithoutResult(status -> {
                AuditLogEntity row = new AuditLogEntity();
                row.setOccurredAt(Instant.now());
                row.setActorDomain(event.actorDomain());
                row.setActorName(event.actorName());
                row.setActorId(event.actorId());
                row.setAction(event.action().name());
                row.setTargetType(event.targetType());
                row.setTargetId(event.targetId());
                row.setDetailKey(event.action().detailKey(event.result()));
                row.setDetailArgs(event.detailArgs());
                row.setResult(event.result());
                row.setIpAddress(event.ipAddress());
                repository.save(row);
            });
        } catch (Exception e) {
            log.error("audit write failed: action={} actor={}", event.action(), event.actorName(), e);
        }
    }
}
