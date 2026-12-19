package io.github.xiaoshitou1997.starter.web;

import java.util.List;
import java.util.Locale;

import io.github.xiaoshitou1997.starter.error.CommonErrorCodeEnum;
import io.github.xiaoshitou1997.starter.error.ErrorCode;
import io.github.xiaoshitou1997.starter.error.ServiceException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.support.MessageSourceAccessor;
import org.springframework.context.i18n.LocaleContextHolder;
import org.springframework.dao.OptimisticLockingFailureException;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.HttpMediaTypeNotSupportedException;
import org.springframework.web.HttpRequestMethodNotSupportedException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.servlet.resource.NoResourceFoundException;

import jakarta.servlet.http.HttpServletResponse;

@RestControllerAdvice
public class GlobalExceptionHandler {

    private static final Logger log = LoggerFactory.getLogger(GlobalExceptionHandler.class);

    private final MessageSourceAccessor messageSourceAccessor;

    public GlobalExceptionHandler(MessageSourceAccessor messageSourceAccessor) {
        this.messageSourceAccessor = messageSourceAccessor;
    }

    @ExceptionHandler(ServiceException.class)
    public Result<Void> handleServiceException(HttpServletResponse response, ServiceException e) {
        return render(response, e.getErrorCode(), e.getArgs());
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public Result<List<ValidationError>> handleValidation(HttpServletResponse response,
        MethodArgumentNotValidException e) {
        response.setStatus(CommonErrorCodeEnum.COMMON_PARAM_INVALID.getStatus().value());
        Locale locale = LocaleContextHolder.getLocale();
        List<ValidationError> errors = e.getBindingResult().getFieldErrors().stream()
            .map(fe -> new ValidationError(fe.getField(), messageSourceAccessor.getMessage(fe, locale)))
            .toList();
        return new Result<>(CommonErrorCodeEnum.COMMON_PARAM_INVALID.getCode(),
            messageSourceAccessor.getMessage(CommonErrorCodeEnum.COMMON_PARAM_INVALID.getMessage(),
                (Object[]) null, locale), errors);
    }

    @ExceptionHandler(NoResourceFoundException.class)
    public Result<Void> handleNotFound(HttpServletResponse response, NoResourceFoundException e) {
        return render(response, CommonErrorCodeEnum.COMMON_NOT_FOUND);
    }

    @ExceptionHandler(HttpRequestMethodNotSupportedException.class)
    public Result<Void> handleMethodNotAllowed(HttpServletResponse response, HttpRequestMethodNotSupportedException e) {
        return render(response, CommonErrorCodeEnum.COMMON_METHOD_NOT_ALLOWED);
    }

    @ExceptionHandler(HttpMediaTypeNotSupportedException.class)
    public Result<Void> handleUnsupportedMediaType(HttpServletResponse response, HttpMediaTypeNotSupportedException e) {
        return render(response, CommonErrorCodeEnum.COMMON_UNSUPPORTED_MEDIA_TYPE);
    }

    @ExceptionHandler(OptimisticLockingFailureException.class)
    public Result<Void> handleOptimisticLocking(HttpServletResponse response, OptimisticLockingFailureException e) {
        return render(response, CommonErrorCodeEnum.COMMON_CONFLICT);
    }

    @ExceptionHandler({MethodArgumentTypeMismatchException.class, HttpMessageNotReadableException.class})
    public Result<Void> handleBadRequest(HttpServletResponse response, Exception e) {
        return render(response, CommonErrorCodeEnum.COMMON_PARAM_INVALID);
    }

    @ExceptionHandler(Exception.class)
    public Result<Void> handleUnexpected(HttpServletResponse response, Exception e) {
        log.error("unhandled exception", e);
        return render(response, CommonErrorCodeEnum.COMMON_INTERNAL_ERROR);
    }

    private Result<Void> render(HttpServletResponse response, ErrorCode errorCode, Object... args) {
        response.setStatus(errorCode.getStatus().value());
        Locale locale = LocaleContextHolder.getLocale();
        return Result.fail(errorCode, messageSourceAccessor.getMessage(errorCode.getMessage(), args, locale));
    }
}
