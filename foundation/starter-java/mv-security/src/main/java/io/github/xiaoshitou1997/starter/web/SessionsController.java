package io.github.xiaoshitou1997.starter.web;

import java.util.List;

import io.github.xiaoshitou1997.starter.audit.AuditActionEnum;
import io.github.xiaoshitou1997.starter.audit.AuditEvent;
import io.github.xiaoshitou1997.starter.audit.AuditService;
import io.github.xiaoshitou1997.starter.error.CommonErrorCodeEnum;
import io.github.xiaoshitou1997.starter.error.ServiceException;
import io.github.xiaoshitou1997.starter.ratelimit.RateLimitFilter;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.http.ResponseEntity;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.context.SecurityContext;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.web.csrf.CsrfToken;
import org.springframework.security.web.context.HttpSessionSecurityContextRepository;
import org.springframework.security.web.context.SecurityContextRepository;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.security.web.authentication.logout.SecurityContextLogoutHandler;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Valid;

@RestController
@RequestMapping("/api/v1/sessions")
public class SessionsController {

    private static final Logger log = LoggerFactory.getLogger(SessionsController.class);

    private final AuthenticationManager authenticationManager;
    private final RateLimitFilter rateLimitFilter;
    private final AuditService auditService;
    private final SecurityContextRepository securityContextRepository = new HttpSessionSecurityContextRepository();

    public SessionsController(
        @Qualifier("userAuthenticationManager") AuthenticationManager authenticationManager,
        RateLimitFilter rateLimitFilter, AuditService auditService) {
        this.authenticationManager = authenticationManager;
        this.rateLimitFilter = rateLimitFilter;
        this.auditService = auditService;
    }

    @GetMapping("/csrf")
    public ResponseEntity<Void> csrf(CsrfToken csrfToken) {
        csrfToken.getToken();
        return ResponseEntity.noContent().build();
    }

    @PostMapping
    public Result<Void> login(@Valid @RequestBody LoginReq loginReq,
        HttpServletRequest httpRequest, HttpServletResponse httpResponse) {
        if (rateLimitFilter.isLocked(loginReq.getUsername())) {
            log.info("login locked: {}", loginReq.getUsername());
            auditService.record(new AuditEvent("USER", loginReq.getUsername(), null,
                AuditActionEnum.LOGIN, null, null, "LOCKED", httpRequest.getRemoteAddr(),
                List.of(loginReq.getUsername())));
            throw new ServiceException(CommonErrorCodeEnum.COMMON_LOGIN_FAILED);
        }
        try {
            Authentication authentication = authenticationManager.authenticate(
                UsernamePasswordAuthenticationToken.unauthenticated(loginReq.getUsername(),
                    loginReq.getPassword()));
            if (httpRequest.getSession(false) != null) {
                httpRequest.changeSessionId();
            }
            SecurityContext context = SecurityContextHolder.createEmptyContext();
            context.setAuthentication(authentication);
            SecurityContextHolder.setContext(context);
            securityContextRepository.saveContext(context, httpRequest, httpResponse);
            log.info("login success: {}", loginReq.getUsername());
            rateLimitFilter.recordSuccess(loginReq.getUsername());
            auditService.record(new AuditEvent("USER", loginReq.getUsername(), null,
                AuditActionEnum.LOGIN, null, null, "SUCCESS", httpRequest.getRemoteAddr(),
                List.of(loginReq.getUsername())));
            return Result.success();
        } catch (AuthenticationException e) {
            log.info("login failed: {}", loginReq.getUsername());
            rateLimitFilter.recordFailure(loginReq.getUsername());
            auditService.record(new AuditEvent("USER", loginReq.getUsername(), null,
                AuditActionEnum.LOGIN, null, null, "FAILED", httpRequest.getRemoteAddr(),
                List.of(loginReq.getUsername())));
            throw new ServiceException(CommonErrorCodeEnum.COMMON_LOGIN_FAILED);
        }
    }

    @GetMapping("/current")
    public Result<GetSessionResp> current(Authentication authentication) {
        java.util.List<String> permissions = authentication.getAuthorities().stream()
            .map(GrantedAuthority::getAuthority).sorted().toList();
        return Result.success(new GetSessionResp(authentication.getName(), permissions));
    }

    @DeleteMapping("/current")
    public Result<Void> delete(HttpServletRequest request, HttpServletResponse response,
        Authentication authentication) {
        new SecurityContextLogoutHandler().logout(request, response, authentication);
        if (authentication != null) {
            auditService.record(new AuditEvent("USER", authentication.getName(), null,
                AuditActionEnum.LOGOUT, null, null, "SUCCESS", request.getRemoteAddr(), List.of()));
        }
        return Result.success();
    }
}
