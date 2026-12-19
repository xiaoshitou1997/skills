package io.github.xiaoshitou1997.starter.audit;

import java.time.Instant;
import java.util.List;

import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import lombok.Getter;
import lombok.Setter;
import org.hibernate.annotations.JdbcTypeCode;
import org.hibernate.type.SqlTypes;

@Getter
@Setter
@Entity
@Table(name = "audit_log")
public class AuditLogEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private Instant occurredAt;
    private String actorDomain;
    private String actorName;
    private Long actorId;
    private String action;
    private String targetType;
    private String targetId;
    private String detailKey;

    @JdbcTypeCode(SqlTypes.JSON)
    private List<Object> detailArgs;

    private String result;
    private String ipAddress;
}
