package io.github.xiaoshitou1997.starter.web;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.Locale;

import io.github.xiaoshitou1997.starter.error.CommonErrorCodeEnum;
import io.github.xiaoshitou1997.starter.error.ErrorCode;
import org.springframework.context.support.MessageSourceAccessor;
import org.springframework.context.i18n.LocaleContextHolder;
import org.springframework.http.MediaType;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.web.AuthenticationEntryPoint;
import org.springframework.stereotype.Component;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import tools.jackson.databind.ObjectMapper;

@Component
public class RestAuthenticationEntryPoint implements AuthenticationEntryPoint {

    private final MessageSourceAccessor messageSourceAccessor;
    private final ObjectMapper objectMapper;

    public RestAuthenticationEntryPoint(MessageSourceAccessor messageSourceAccessor, ObjectMapper objectMapper) {
        this.messageSourceAccessor = messageSourceAccessor;
        this.objectMapper = objectMapper;
    }

    @Override
    public void commence(HttpServletRequest request, HttpServletResponse response,
        AuthenticationException authException) throws IOException {
        render(response, CommonErrorCodeEnum.COMMON_UNAUTHORIZED, messageSourceAccessor, objectMapper);
    }

    static void render(HttpServletResponse response, ErrorCode errorCode,
        MessageSourceAccessor messageSourceAccessor, ObjectMapper objectMapper) throws IOException {
        response.setStatus(errorCode.getStatus().value());
        response.setContentType(MediaType.APPLICATION_JSON_VALUE);
        response.setCharacterEncoding(StandardCharsets.UTF_8.name());
        objectMapper.writeValue(response.getWriter(), Result.fail(errorCode,
            messageSourceAccessor.getMessage(errorCode.getMessage(), (Object[]) null, LocaleContextHolder.getLocale())));
    }
}
