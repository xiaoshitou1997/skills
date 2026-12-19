package io.github.xiaoshitou1997.starter.web;

import java.io.IOException;
import java.util.List;

import io.github.xiaoshitou1997.starter.audit.AuditActionEnum;
import io.github.xiaoshitou1997.starter.audit.AuditEvent;
import io.github.xiaoshitou1997.starter.audit.AuditService;
import io.github.xiaoshitou1997.starter.error.CommonErrorCodeEnum;
import org.springframework.context.support.MessageSourceAccessor;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.web.access.AccessDeniedHandler;
import org.springframework.stereotype.Component;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import tools.jackson.databind.ObjectMapper;

@Component
public class RestAccessDeniedHandler implements AccessDeniedHandler {

    private final MessageSourceAccessor messageSourceAccessor;
    private final ObjectMapper objectMapper;
    private final AuditService auditService;

    public RestAccessDeniedHandler(MessageSourceAccessor messageSourceAccessor, ObjectMapper objectMapper,
        AuditService auditService) {
        this.messageSourceAccessor = messageSourceAccessor;
        this.objectMapper = objectMapper;
        this.auditService = auditService;
    }

    @Override
    public void handle(HttpServletRequest request, HttpServletResponse response,
        AccessDeniedException accessDeniedException) throws IOException {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        String actorName = authentication == null ? "anonymous" : authentication.getName();
        String actorDomain = authentication != null && authentication.getAuthorities().stream()
            .anyMatch(a -> "ROLE_ADMIN".equals(a.getAuthority())) ? "ADMIN" : "USER";
        auditService.record(new AuditEvent(actorDomain, actorName, null, AuditActionEnum.ACCESS_DENIED,
            "endpoint", request.getRequestURI(), "DENIED", request.getRemoteAddr(),
            List.of(request.getRequestURI())));
        RestAuthenticationEntryPoint.render(response, CommonErrorCodeEnum.COMMON_FORBIDDEN,
            messageSourceAccessor, objectMapper);
    }
}
