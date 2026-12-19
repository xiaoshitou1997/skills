package io.github.xiaoshitou1997.starter.audit;

import java.util.List;

public record AuditEvent(String actorDomain, String actorName, Long actorId, AuditActionEnum action,
    String targetType, String targetId, String result, String ipAddress, List<Object> detailArgs) {
}
