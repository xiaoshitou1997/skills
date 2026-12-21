# 通用骨架目录（字面定义）

本文件是**机制固定件的集合**，不是抄写模板：包络、异常、认证出口、会话与字典端点、断言与守卫一类机制代码以固定实现入件，项目直接依赖，**不复制机制源码**——项目里出现第二份相同机制即设计错误。判定法：新代码先过「机制还是业务」二分，机制进固定件、业务留项目；载体与分层样板（文件尾专区）是 AI 生成业务载体与分层代码的形态标准答案，照样板形态填业务字段、不另创形态；固定件的项目差异只以装配或声明表达（如 AuthenticationManager 装配、`DictRegistry.register` 枚举声明），不以复制源码方式特化。骨架字面以现行条款为唯一形态来源，立法与骨架同批生效，经机检夹具执行验证，不保留与条款分叉的第二形态。

本文件同时是固定件的**字面定义**——不是判据描述，是逐字可拷贝的代码（供 `-common` 模块按件落位）。行为判据（何时用、如何扩展）见 [java-guide.md](java-guide.md) 与 [spring-guide.md](spring-guide.md) 对应条款。骨架统一形态：载体按可变性分治——需 setter 的可变载体（请求、消息、变体、配置属性）用 `@Data` 类，不可变载体（响应、包络）用 `record`，枚举字段访问器经 `@Getter`，需继承的基类与异常用 `class`。代码零注释，语义由命名承担；示例包根为 `shop`，import 按需补齐。本文档内代码出现的注释是文档说明文字，不属于骨架字面——项目落码时剥除全部注释再交付（G20 机检对落码代码零注释全拦）。固定件类清单封闭：项目不增删固定件类、不改固定件公共签名与语义（`util/` 纯工具随项目增）；骨架演进即规范修订，改字面与改条款同批生效，项目随同批升级（判据见 java-guide「包与模块分层」）。

## error/

包 `shop.common.error`：

```java
public interface Localizable {

    default String getLocaleKey() {
        return LocaleKeys.baseKey("dict", (Enum<?>) this);
    }
}
```

```java
public interface ErrorCode extends Localizable {
    HttpStatus getStatus();
    int getCode();

    @Override
    default String getLocaleKey() {
        return LocaleKeys.baseKey("error", (Enum<?>) this);
    }

    default String getMessage() {
        return getLocaleKey() + ".message";
    }
}
```

```java
@Getter
public enum CommonErrorCodeEnum implements ErrorCode {
    COMMON_INTERNAL_ERROR(HttpStatus.INTERNAL_SERVER_ERROR, 100001),
    COMMON_PARAM_INVALID(HttpStatus.BAD_REQUEST, 100002),
    COMMON_UNAUTHORIZED(HttpStatus.UNAUTHORIZED, 100003),
    COMMON_SESSION_EXPIRED(HttpStatus.UNAUTHORIZED, 100004),
    COMMON_LOGIN_FAILED(HttpStatus.UNAUTHORIZED, 100005),
    COMMON_FORBIDDEN(HttpStatus.FORBIDDEN, 100006),
    COMMON_NOT_FOUND(HttpStatus.NOT_FOUND, 100007),
    COMMON_METHOD_NOT_ALLOWED(HttpStatus.METHOD_NOT_ALLOWED, 100008),
    COMMON_UNSUPPORTED_MEDIA_TYPE(HttpStatus.UNSUPPORTED_MEDIA_TYPE, 100009),
    COMMON_TOO_MANY_REQUESTS(HttpStatus.TOO_MANY_REQUESTS, 100010),
    COMMON_SERVICE_UNAVAILABLE(HttpStatus.SERVICE_UNAVAILABLE, 100011),
    COMMON_CONFLICT(HttpStatus.CONFLICT, 100012),
    COMMON_UPSTREAM_INVALID(HttpStatus.BAD_GATEWAY, 100013),
    COMMON_OTP_INVALID(HttpStatus.BAD_REQUEST, 100014),
    COMMON_OTP_EXPIRED(HttpStatus.BAD_REQUEST, 100015),
    COMMON_OTP_EXHAUSTED(HttpStatus.BAD_REQUEST, 100016),
    COMMON_OTP_RESEND_TOO_FREQUENT(HttpStatus.TOO_MANY_REQUESTS, 100017);

    private final HttpStatus status;
    private final int code;

    CommonErrorCodeEnum(HttpStatus status, int code) {
        this.status = status;
        this.code = code;
    }
}
```

```java
public class ServiceException extends RuntimeException {
    private final ErrorCode errorCode;
    private final Object[] args;

    public ServiceException(ErrorCode errorCode, Object... args) {
        super(errorCode.getMessage());
        this.errorCode = errorCode;
        this.args = args.clone();
    }

    public ErrorCode getErrorCode() {
        return errorCode;
    }

    public Object[] getArgs() {
        return args.clone();
    }
}
```

```java
public final class Asserts {

    private Asserts() {
    }

    public static void isTrue(boolean condition, ErrorCode errorCode, Object... args) {
        if (!condition) {
            throw new ServiceException(errorCode, args);
        }
    }

    public static <T> T notNull(T value, ErrorCode errorCode, Object... args) {
        if (value == null) {
            throw new ServiceException(errorCode, args);
        }
        return value;
    }

    public static <T> Collection<T> notEmpty(Collection<T> collection, ErrorCode errorCode, Object... args) {
        if (collection == null || collection.isEmpty()) {
            throw new ServiceException(errorCode, args);
        }
        return collection;
    }
}
```

## i18n/

包 `shop.common.i18n`。`LocaleKeys.baseKey` 是键基座派生的唯一实现点：类别前缀即机制——`dict.` 对应 `Localizable` 家族、`error.` 对应 `ErrorCode`（接口默认方法给出）；语义名去 `ErrorCodeEnum`/`Enum` 家族后缀，取值小写转 kebab 并剥去与语义名重复的前缀段。

```java
public final class LocaleKeys {

    private LocaleKeys() {
    }

    public static String baseKey(String category, Enum<?> value) {
        String className = value.getDeclaringClass().getSimpleName();
        String semantic = className.endsWith("ErrorCodeEnum")
            ? className.substring(0, className.length() - "ErrorCodeEnum".length())
            : className.substring(0, className.length() - "Enum".length());
        String semanticKey = toKebab(semantic);
        String itemKey = toKebab(value.name());
        String tail = itemKey.startsWith(semanticKey + "-")
            ? itemKey.substring(semanticKey.length() + 1)
            : itemKey;
        return category + "." + semanticKey + "." + tail;
    }

    public static String dictName(Class<? extends Enum<?>> type) {
        return toKebab(type.getSimpleName().replaceFirst("Enum$", ""));
    }

    // 语义名与取值统一 kebab：下划线转连字符，驼峰边界断词（UserStatusEnum -> user-status）
    private static String toKebab(String value) {
        StringBuilder kebab = new StringBuilder();
        for (int i = 0; i < value.length(); i++) {
            char c = value.charAt(i);
            if (c == '_') {
                kebab.append('-');
            } else if (Character.isUpperCase(c)) {
                char prev = i > 0 ? value.charAt(i - 1) : 'x';
                if (i > 0 && prev != '_' && !Character.isUpperCase(prev)) {
                    kebab.append('-');
                }
                kebab.append(Character.toLowerCase(c));
            } else {
                kebab.append(c);
            }
        }
        return kebab.toString();
    }
}
```

```java
// 字典选项：跨服务通用 pojo；value 为枚举项 name，label 为按 locale 渲染文案
public record Option(String value, String label) {
}

// 一类字典的分组整体：type 为字典类型标识，label 为类型展示名，items 为选项集
public record Dict(String type, String label, List<Option> items) {
}

// 字典渲染结果载体：GetDict 动作载体，data 闭集成员
public record GetDictResp(List<Option> options) {
}
```

```java
@Component
public class DictService {

    private final Map<String, Localizable[]> enums = new ConcurrentHashMap<>();
    private final MessageSourceAccessor messageSourceAccessor;

    public DictService(MessageSourceAccessor messageSourceAccessor) {
        this.messageSourceAccessor = messageSourceAccessor;
    }

    public <T extends Enum<T> & Localizable> void register(Class<T> enumType) {
        enums.put(LocaleKeys.dictName(enumType), enumType.getEnumConstants());
    }

    // locale 免显式传参：MessageSourceAccessor 无 locale 重载内部按 LocaleContextHolder（即请求 Accept-Language）解析
    public GetDictResp render(String name) {
        Localizable[] values = enums.get(name);
        if (values == null) {
            throw new ServiceException(CommonErrorCodeEnum.COMMON_PARAM_INVALID, name);
        }
        List<Option> options = Arrays.stream(values)
            .map(value -> new Option(((Enum<?>) value).name(),
                messageSourceAccessor.getMessage(value.getLocaleKey() + ".label")))
            .toList();
        return new GetDictResp(options);
    }
}
```

```java
@Configuration
public class I18nConfig {

    @Bean
    public LocaleResolver localeResolver() {
        AcceptHeaderLocaleResolver resolver = new AcceptHeaderLocaleResolver();
        resolver.setDefaultLocale(Locale.SIMPLIFIED_CHINESE);
        resolver.setSupportedLocales(List.of(Locale.SIMPLIFIED_CHINESE, Locale.forLanguageTag("en-US")));
        return resolver;
    }

    @Bean
    public MessageSource messageSource() {
        ResourceBundleMessageSource messageSource = new ResourceBundleMessageSource();
        messageSource.setBasenames("messages");
        messageSource.setDefaultEncoding("UTF-8");
        messageSource.setUseCodeAsDefaultMessage(false);
        return messageSource;
    }

    @Bean
    public LocalValidatorFactoryBean validator(MessageSource messageSource) {
        LocalValidatorFactoryBean validator = new LocalValidatorFactoryBean();
        validator.setValidationMessageSource(messageSource);
        return validator;
    }

    @Bean
    public MessageSourceAccessor messageSourceAccessor(MessageSource messageSource) {
        // 不传显式默认 locale：显式默认优先于 LocaleContextHolder，无 locale 重载会钉死一种语言，Accept-Language 解析失效
        return new MessageSourceAccessor(messageSource);
    }
}
```


双语资源文件骨架（键溯源枚举派生，三族各一条；键全集=枚举常量全集，资源扫描单测校验双语齐备）：

```properties
# messages_zh_CN.properties
error.user.not-found.message=用户不存在
error.common.otp-invalid.message=验证码错误或已失效
audit.login.success.message=登录成功
audit.login.failed.message=登录失败
audit.login.locked.message=登录已临时锁定
audit.logout.success.message=已登出
audit.access.denied.message=访问被拒绝
dict.user-status.active.label=在职
validation.pageUser.username.size=用户名长度不能超过 64 个字符
validation.login.username.notBlank=用户名不能为空
```

```properties
# messages_en_US.properties
error.user.not-found.message=User not found
error.common.otp-invalid.message=Invalid or expired verification code
audit.login.success.message=Login succeeded
audit.login.failed.message=Login failed
audit.login.locked.message=Login temporarily locked
audit.logout.success.message=Logged out
audit.access.denied.message=Access denied
dict.user-status.active.label=Active
validation.pageUser.username.size=Username must be at most 64 characters
validation.login.username.notBlank=Username must not be blank
```

## web/

包 `shop.common.web`：

```java
public record Result<T>(int code, String message, T data) {

    // 成功码单一事实源在错误码家族（域 100 序号 000 COMMON_SUCCESS），envelope 只引用不另立常量；
    // message 是协议字面量（前端可硬匹配），不走 i18n 渲染
    private static final String SUCCESS_MESSAGE = "success";

    // 空包络工厂：无载荷端点专用，钉死 Result<Void>，不以 success(null) 谎报载荷形态
    public static Result<Void> success() {
        return new Result<>(CommonErrorCodeEnum.COMMON_SUCCESS.getCode(), SUCCESS_MESSAGE, null);
    }

    public static <T> Result<T> success(T data) {
        return new Result<>(CommonErrorCodeEnum.COMMON_SUCCESS.getCode(), SUCCESS_MESSAGE, data);
    }

    public static <T> Result<T> fail(ErrorCode errorCode, String message) {
        return new Result<>(errorCode.getCode(), message, null);
    }

    // 包络三段契约：派生便捷判定不进线格式（Jackson 会把派生 getter 序列化为第四段），必须 @JsonIgnore
    @com.fasterxml.jackson.annotation.JsonIgnore
    public boolean isSuccess() {
        return code == CommonErrorCodeEnum.COMMON_SUCCESS.getCode();
    }
}
```

```java
@RestController
@RequestMapping("/api/v1/dicts")
public class DictController {

    private final DictService dictService;

    public DictController(DictService dictService) {
        this.dictService = dictService;
    }

    @GetMapping("/{name}")
    public Result<GetDictResp> dict(@PathVariable String name) {
        return Result.success(dictService.render(name));
    }
}
```

```java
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
        if (rateLimitFilter.isLocked(loginReq.getUsername())) {   // 失败锁定拒与登录失败同态（防账号枚举）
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
        return Result.success(new GetSessionResp(authentication.getName()));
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
```

```java
@Data
public class LoginReq {

    @NotBlank(message = "{validation.login.username.notBlank}")
    private String username;

    @NotBlank(message = "{validation.login.password.notBlank}")
    private String password;
}
```

```java
public record GetSessionResp(String username) {
}
```

```java
@Data
public class PageResp<E> {

    private Integer pageNumber;
    private Integer pageSize;
    private Long total;
    private List<E> items = List.of();

    public static <E> PageResp<E> of(Integer pageNumber, Integer pageSize, long total, List<E> items) {
        PageResp<E> resp = new PageResp<>();
        resp.pageNumber = pageNumber;
        resp.pageSize = pageSize;
        resp.total = total;
        resp.items = items == null ? List.of() : List.copyOf(items);
        return resp;
    }

    public static <T, E> PageResp<E> of(Page<T> page, Function<T, E> mapper) {
        return of(page.getNumber() + 1, page.getSize(), page.getTotalElements(),
            page.getContent().stream().map(mapper).toList());
    }

    public static <E> PageResp<E> singlePage(List<E> items) {
        int size = items == null ? 0 : items.size();
        return of(1, size, size, items);
    }
}
```

```java
@Data
public class PageReq {

    public static final int DEFAULT_PAGE_NUMBER = 1;
    public static final int DEFAULT_PAGE_SIZE = 20;
    public static final int MAX_PAGE_SIZE = 100;

    private Integer pageNumber;
    private Integer pageSize;

    public void setPageNumber(Integer pageNumber) {
        this.pageNumber = normalizePageNumber(pageNumber);
    }

    public void setPageSize(Integer pageSize) {
        this.pageSize = normalizePageSize(pageSize);
    }

    public int safePageNumber() {
        return normalizePageNumber(pageNumber);
    }

    public int safePageSize() {
        return normalizePageSize(pageSize);
    }

    private static int normalizePageNumber(Integer value) {
        return (value == null || value < 1) ? DEFAULT_PAGE_NUMBER : value;
    }

    private static int normalizePageSize(Integer value) {
        return (value == null || value < 1) ? DEFAULT_PAGE_SIZE : Math.min(value, MAX_PAGE_SIZE);
    }
}
```

```java
public record ValidationError(String field, String message) {
}
```

```java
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
            messageSourceAccessor.getMessage(CommonErrorCodeEnum.COMMON_PARAM_INVALID.getMessage(), null, locale), errors);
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
```

认证异常出口——未认证与授权失败按「认证配置」错误码映射渲染包络（机制层渲染调用点）：

```java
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
```

```java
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
            .anyMatch(a -> "ROLE_ADMIN".equals(a.getAuthority())) ? "ADMIN" : "USER";   // 双域消歧与 AuditorAware 同判据
        auditService.record(new AuditEvent(actorDomain, actorName, null, AuditActionEnum.ACCESS_DENIED,
            "endpoint", request.getRequestURI(), "DENIED", request.getRemoteAddr(),
            List.of(request.getRequestURI())));
        RestAuthenticationEntryPoint.render(response, CommonErrorCodeEnum.COMMON_FORBIDDEN,
            messageSourceAccessor, objectMapper);
    }
}
```

脱敏注解、类型枚举与序列化器——掩码格式按 java-guide 脱敏条款，`SensitiveTypeEnum` 是掩码契约的代码承载（值域枚举 `Enum` 尾缀判据同源，随骨架字面全集封闭）：

```java
@JsonSerialize(using = SensitiveSerializer.class)
@JacksonAnnotationsInside
@Retention(RetentionPolicy.RUNTIME)
@Target({ElementType.FIELD, ElementType.METHOD})
public @interface Sensitive {
    SensitiveTypeEnum value();
}
```

```java
public enum SensitiveTypeEnum {
    PHONE, ID_CARD, NAME, EMAIL, BANK_CARD
}
```

```java
public class SensitiveSerializer extends JsonSerializer<String> implements ContextualSerializer {

    private SensitiveTypeEnum type;

    public SensitiveSerializer() {
    }

    private SensitiveSerializer(SensitiveTypeEnum type) {
        this.type = type;
    }

    @Override
    public JsonSerializer<?> createContextual(SerializerProvider provider, BeanProperty property) {
        if (property == null) {
            return this;
        }
        Sensitive sensitive = property.getAnnotation(Sensitive.class);
        return sensitive == null ? this : new SensitiveSerializer(sensitive.value());
    }

    @Override
    public void serialize(String value, JsonGenerator generator, SerializerProvider provider) throws IOException {
        generator.writeString(mask(value, type));
    }

    private static String mask(String value, SensitiveTypeEnum type) {
        if (value == null) {
            return value;
        }
        if (type == SensitiveTypeEnum.NAME) {
            return value.length() < 2 ? value : value.charAt(0) + "****";
        }
        if (value.length() <= 4) {
            return value;
        }
        return switch (type) {
            case PHONE -> value.substring(0, 3) + "****" + value.substring(value.length() - 4);
            case ID_CARD -> value.substring(0, 6) + "****" + value.substring(value.length() - 4);
            case NAME -> value.charAt(0) + "****";
            case EMAIL -> value.charAt(0) + "***" + value.substring(value.indexOf('@'));
            case BANK_CARD -> "****" + value.substring(value.length() - 4);
        };
    }
}
```

## export/

包 `shop.common.export`，CSV 导出唯一机制件：流式写、公式注入防御、下载响应头与文件名编码（RFC 5987 `filename*`）收敛在机制内，业务只声明列模型与分页取数函数；出现第二份 CSV/Excel 拼接实现即设计错误（判据见 java-guide「导出」，G35 机检拦业务模块直写）。

```java
public final class CsvExporter {

    private static final char UTF8_BOM = '\uFEFF';
    private static final Set<Character> FORMULA_PREFIXES = Set.of('=', '+', '-', '@', '\t', '\r');

    private CsvExporter() {
    }

    /** 列模型：header 为文案枚举（dict. 家族，写入时按 locale 渲染表头），extractor 出原始值。 */
    public record ExportColumn<T>(Localizable header, Function<T, Object> extractor) {
    }

    /** 唯一出口：locale 在请求线程取定（异步写线程不受 LocaleContextHolder 影响）；
     * pageFetcher 传页号返回该页数据、空列表即结束——逐页读逐行写，写一行丢一行，禁全量聚合。 */
    public static <T> ResponseEntity<StreamingResponseBody> response(String filename, MessageSourceAccessor messages,
                                                                     List<ExportColumn<T>> columns,
                                                                     Function<Integer, List<T>> pageFetcher) {
        Locale locale = LocaleContextHolder.getLocale();
        StreamingResponseBody body = out -> {
            out.write(UTF8_BOM);
            writeRow(out, columns.stream()
                .map(c -> escape(messages.getMessage(c.header().getLocaleKey(), locale))).toList());
            int page = 0;
            List<T> batch;
            while (!(batch = pageFetcher.apply(page++)).isEmpty()) {
                for (T row : batch) {
                    writeRow(out, columns.stream().map(c -> escape(c.extractor().apply(row))).toList());
                }
            }
        };
        return ResponseEntity.ok()
            .header(HttpHeaders.CONTENT_DISPOSITION,
                "attachment; filename*=UTF-8''" + UriUtils.encode(filename, StandardCharsets.UTF_8))
            .contentType(MediaType.parseMediaType("text/csv;charset=UTF-8"))
            .body(body);
    }

    private static void writeRow(Writer out, List<String> cells) throws IOException {
        for (int i = 0; i < cells.size(); i++) {
            if (i > 0) {
                out.write(',');
            }
            out.write(cells.get(i));
        }
        out.write('\n');
    }

    /** 全单元格引号包裹统一通道 + 危险首字符防御（= + - @ TAB CR 前缀加 '）：零字段分类、零白名单。 */
    private static String escape(Object value) {
        String cell = value == null ? "" : String.valueOf(value);
        StringBuilder sb = new StringBuilder("\"");
        if (!cell.isEmpty() && FORMULA_PREFIXES.contains(cell.charAt(0))) {
            sb.append('\'');
        }
        return sb.append(cell.replace("\"", "\"\"")).append('"').toString();
    }
}
```

## otp/

包 `shop.common.otp`，验证码唯一机制件：发码（生成+哈希存储+重发限流）与校验（慢比对+尝试计数+消费即焚）收敛在机制内，业务只声明用途与目标标识；第二份验证码实现即设计错误（判据见 java-guide「验证码（OTP）」）。Flyway 样例：

```sql
CREATE TABLE otp_codes (
    id            BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    target        VARCHAR(255) NOT NULL,
    purpose       VARCHAR(64)  NOT NULL,
    code_hash     VARCHAR(255) NOT NULL,
    attempt_count INT          NOT NULL DEFAULT 0,
    expires_at    TIMESTAMPTZ  NOT NULL,
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT now(),
    updated_at    TIMESTAMPTZ  NOT NULL DEFAULT now()
);
CREATE INDEX idx_otp_codes_target_purpose ON otp_codes (target, purpose);
```

```java
@Table(name = "otp_codes")
public class OtpEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private String target;        // 目标标识（手机号/邮箱，归一化存储）；不挂 user_id——注册/找回密码发生在无用户时刻

    @Column(nullable = false)
    private String purpose;       // 用途词，按业务声明

    @Column(nullable = false)
    private String codeHash;      // BCrypt 慢哈希——熵定哈希：低熵值可穷举，慢哈希拉高批量暴力成本

    @Column(nullable = false)
    private Integer attemptCount;

    @Column(nullable = false)
    private Instant expiresAt;

    @Column(nullable = false)
    private Instant createdAt;

    @Column(nullable = false)
    private Instant updatedAt;
    // getter/setter 略——机制表不继承审计基类（发码场景无会话主体，操作人列恒空）
}
```

```java
public interface OtpCodeRepository extends JpaRepository<OtpEntity, Long> {

    Optional<OtpEntity> findTopByTargetAndPurposeOrderByCreatedAtDesc(String target, String purpose);
}
```

```java
public class OtpService {

    private static final Duration TTL = Duration.ofMinutes(5);       // 基线：项目可上调不下调
    private static final int MAX_ATTEMPTS = 5;                       // 耗尽即焚毁，再验须重发
    private static final Duration RESEND_INTERVAL = Duration.ofSeconds(60);
    private static final SecureRandom RANDOM = new SecureRandom();

    private final OtpCodeRepository otpCodeRepository;
    private final PasswordEncoder otpEncoder;                        // 复用 SecurityConfig 的 BCrypt encoder——低熵值（6 位码）慢哈希；高熵值凭据（重置 token 等）走 SHA-256 快哈希（熵定哈希判据，机制按值熵参数化）
    private final Clock clock;

    public OtpService(OtpCodeRepository otpCodeRepository, PasswordEncoder otpEncoder, Clock clock) {
        this.otpCodeRepository = otpCodeRepository;
        this.otpEncoder = otpEncoder;
        this.clock = clock;
    }

    /** 发码：重发间隔内拒绝；值存 BCrypt 哈希不存明文；明文只经返回值交业务侧发送渠道（短信/邮件门面），不落日志不落库。 */
    @Transactional
    public String issue(String target, String purpose) {
        String normalized = target.trim().toLowerCase();
        otpCodeRepository.findTopByTargetAndPurposeOrderByCreatedAtDesc(normalized, purpose)
            .filter(otp -> otp.getCreatedAt().isAfter(Instant.now(clock).minus(RESEND_INTERVAL)))
            .ifPresent(otp -> {
                throw new ServiceException(CommonErrorCodeEnum.COMMON_OTP_RESEND_TOO_FREQUENT);
            });
        String code = String.format("%06d", RANDOM.nextInt(1_000_000));
        Instant now = Instant.now(clock);
        OtpEntity otp = new OtpEntity();
        otp.setTarget(normalized);
        otp.setPurpose(purpose);
        otp.setCodeHash(otpEncoder.encode(code));
        otp.setExpiresAt(now.plus(TTL));
        otp.setAttemptCount(0);
        otp.setCreatedAt(now);
        otp.setUpdatedAt(now);
        otpCodeRepository.save(otp);
        return code;
    }

    /** 校验：取同目标同用途最新一行；不匹配计数 +1（无码与不匹配同态防枚举）；达上限焚毁；成功焚毁（单用途）。
     *  错误四态 COMMON_OTP_* 经全局异常处理器按 locale 渲染；验证成功后的业务动作在业务侧执行。
     *  noRollbackFor：错码计数与过期/耗尽焚毁的写操作必须顶住 ServiceException 回滚（RuntimeException 缺省回滚会吃掉计数与焚毁 DELETE）。 */
    @Transactional(noRollbackFor = ServiceException.class)
    public void verify(String target, String purpose, String code) {
        OtpEntity otp = Asserts.notNull(
            otpCodeRepository.findTopByTargetAndPurposeOrderByCreatedAtDesc(target.trim().toLowerCase(), purpose)
                .orElse(null), CommonErrorCodeEnum.COMMON_OTP_INVALID);
        if (Instant.now(clock).isAfter(otp.getExpiresAt())) {
            otpCodeRepository.delete(otp);
            throw new ServiceException(CommonErrorCodeEnum.COMMON_OTP_EXPIRED);
        }
        if (otp.getAttemptCount() >= MAX_ATTEMPTS) {
            otpCodeRepository.delete(otp);
            throw new ServiceException(CommonErrorCodeEnum.COMMON_OTP_EXHAUSTED);
        }
        if (!otpEncoder.matches(code, otp.getCodeHash())) {
            otp.setAttemptCount(otp.getAttemptCount() + 1);
            otp.setUpdatedAt(Instant.now(clock));
            throw new ServiceException(CommonErrorCodeEnum.COMMON_OTP_INVALID);
        }
        otpCodeRepository.delete(otp);
    }
}
```

## idempotency/

包 `shop.common.idempotency`，HTTP 写接口幂等键唯一机制件：客户端生成 `Idempotency-Key` header（意图标识），Filter 按「键+主体+请求指纹」联合校验——POST 缺键 400、重放返回原响应、执行中与指纹冲突 409、TTL 过期清理；multipart 上传豁免（大 body 不进缓存域，判据见 mv-integration-engineering api-contract「写接口幂等键」）。Flyway 样例：

```sql
CREATE TABLE idempotency_keys (
    id            BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    idem_key      VARCHAR(128) NOT NULL,
    principal     VARCHAR(64)  NOT NULL,
    request_hash  VARCHAR(64)  NOT NULL,
    status        VARCHAR(16)  NOT NULL,
    response_body BYTEA,
    expires_at    TIMESTAMPTZ  NOT NULL,
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT now(),
    CONSTRAINT uk_idempotency_keys UNIQUE (idem_key, principal)
);
CREATE INDEX idx_idempotency_keys_expires ON idempotency_keys (expires_at);
```

```java
@Table(name = "idempotency_keys")
public class IdempotencyKeyEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private String idemKey;

    @Column(nullable = false)
    private String principal;

    @Column(nullable = false)
    private String requestHash;

    @Column(nullable = false)
    private String status;

    private byte[] responseBody;

    @Column(nullable = false)
    private Instant expiresAt;

    @Column(nullable = false)
    private Instant createdAt;
    // getter/setter 略——机制表不继承审计基类
}
```

```java
public interface IdempotencyKeyRepository extends JpaRepository<IdempotencyKeyEntity, Long> {

    Optional<IdempotencyKeyEntity> findByIdemKeyAndPrincipal(String idemKey, String principal);
}
```

```java
@Component
public class IdempotencyFilter extends OncePerRequestFilter {

    private static final Duration TTL = Duration.ofHours(24);   // 基线：项目可上调不下调
    private final IdempotencyKeyRepository repository;

    public IdempotencyFilter(IdempotencyKeyRepository repository) {
        this.repository = repository;
    }

    @Override
    protected boolean shouldNotFilter(HttpServletRequest request) {
        if (HttpMethod.POST.matches(request.getMethod())
            && request.getContentType() != null
            && request.getContentType().startsWith("multipart/")) {
            return true;   // multipart 上传豁免：大 body 不进缓存域
        }
        // PUT/DELETE/GET 天然幂等豁免（HTTP 语义），仅创建类 POST 与动作子路径进幂等域
        return !HttpMethod.POST.matches(request.getMethod());
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
        FilterChain chain) throws ServletException, IOException {
        String key = request.getHeader("Idempotency-Key");
        if (key == null || key.isBlank()) {
            response.sendError(HttpServletResponse.SC_BAD_REQUEST, "Idempotency-Key required");
            return;
        }
        ContentCachingRequestWrapper cachedRequest = new ContentCachingRequestWrapper(request);
        ContentCachingResponseWrapper cachedResponse = new ContentCachingResponseWrapper(response);
        StreamUtils.copyToByteArray(cachedRequest.getInputStream());   // 读入缓存供指纹与下游复读
        String principal = currentPrincipal();
        String fingerprint = sha256(cachedRequest.getContentAsByteArray());
        Optional<IdempotencyKeyEntity> existing =
            repository.findByIdemKeyAndPrincipal(key, principal);
        if (existing.isPresent() && Instant.now().isAfter(existing.get().getExpiresAt())) {
            repository.delete(existing.get());   // 过期键安全复用
            existing = Optional.empty();
        }
        if (existing.isPresent()) {
            IdempotencyKeyEntity record = existing.get();
            if (!record.getRequestHash().equals(fingerprint)) {
                cachedResponse.sendError(HttpServletResponse.SC_CONFLICT, "same key, different request");
                cachedResponse.copyBodyToResponse();
                return;
            }
            if ("COMPLETED".equals(record.getStatus())) {
                cachedResponse.setStatus(HttpServletResponse.SC_OK);
                cachedResponse.setContentType(MediaType.APPLICATION_JSON_VALUE);
                cachedResponse.getOutputStream().write(record.getResponseBody());
                cachedResponse.copyBodyToResponse();   // 重放返回原响应，不重执行
                return;
            }
            cachedResponse.sendError(HttpServletResponse.SC_CONFLICT, "previous request in progress");
            cachedResponse.copyBodyToResponse();
            return;
        }
        IdempotencyKeyEntity record = new IdempotencyKeyEntity();
        record.setIdemKey(key);
        record.setPrincipal(principal);
        record.setRequestHash(fingerprint);
        record.setStatus("IN_PROGRESS");
        record.setExpiresAt(Instant.now().plus(TTL));
        record.setCreatedAt(Instant.now());   // 机制表无审计基类，显式赋值——NOT NULL 列经 Hibernate 全列 INSERT，缺省即违例（OTP createdAt 同型缺陷）
        repository.save(record);
        try {
            chain.doFilter(cachedRequest, cachedResponse);
        } catch (Exception e) {
            repository.delete(record);   // 异常清记录，允许重试
            throw e;
        }
        if (cachedResponse.getStatus() < HttpServletResponse.SC_BAD_REQUEST) {
            record.setStatus("COMPLETED");
            record.setResponseBody(cachedResponse.getContentAsByteArray());
            repository.save(record);
        } else {
            repository.delete(record);   // 业务失败不占键，修正后可重提
        }
        cachedResponse.copyBodyToResponse();
    }

    private String currentPrincipal() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        return authentication == null || !authentication.isAuthenticated()
            || authentication instanceof AnonymousAuthenticationToken
            ? "anonymous" : authentication.getName();
    }

    private String sha256(byte[] content) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256").digest(content);
            return HexFormat.of().formatHex(digest);
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }
}
```

注册进用户面链（`.requestMatchers("/actuator/health/**").permitAll()` 之后、`.anyRequest()` 之前加 `addFilterAfter`，或经 `FilterRegistrationBean` 全局注册排除管理面链——管理面写操作同判据共享本机制，两链注册时分别生效）。

## ratelimit/

包 `shop.common.ratelimit`，端点级限流唯一机制件：内存固定窗口计数不落库——限流是滥用防御不是审计，重启清零是形态不是缺陷；认证类端点（登录、OTP 发码、找回密码提交）与开放 API 全端点必配，未配置规则的端点不进限流域；登录失败锁定并入本机制，锁定拒与登录失败同返回 `COMMON_LOGIN_FAILED`（判据见 java-guide「限流与失败锁定」）：

```java
/** 端点级限流规则：阈值按端点独立配置（env 可上调）。 */
public record RateLimitRule(String pathPrefix, int limit, Duration window) {
}
```

```java
@ConfigurationProperties("app.rate-limit")
public class RateLimitProperties {

    /** 认证类端点与开放 API 预置基线；项目按端点追加。 */
    private List<RateLimitRule> rules = List.of(
        new RateLimitRule("/api/v1/sessions", 10, Duration.ofMinutes(1)),
        new RateLimitRule("/api/v1/otp/", 10, Duration.ofMinutes(1)),
        new RateLimitRule("/api/v1/external/", 100, Duration.ofMinutes(1)));

    public List<RateLimitRule> getRules() {
        return rules;
    }

    public void setRules(List<RateLimitRule> rules) {
        this.rules = rules;
    }

    /** 规则按路径前缀匹配取首个命中；无命中返回 null。 */
    public RateLimitRule match(String requestUri) {
        return rules.stream()
            .filter(rule -> requestUri.startsWith(rule.pathPrefix()))
            .findFirst()
            .orElse(null);
    }
}
```

```java
@Component
@Order(Ordered.HIGHEST_PRECEDENCE)   // 早于安全过滤链——防爆破发生在认证时刻之前
public class RateLimitFilter extends OncePerRequestFilter {

    private static final int FAILURE_LOCK_THRESHOLD = 5;   // 连续失败锁定阈值，基线可上调
    private static final Duration FAILURE_LOCK_WINDOW = Duration.ofMinutes(15);

    private final RateLimitProperties properties;
    /** 键 → [窗口起点 millis, 计数]；限流是滥用防御不是审计，重启清零是形态不是缺陷。 */
    private final ConcurrentHashMap<String, long[]> windows = new ConcurrentHashMap<>();

    public RateLimitFilter(RateLimitProperties properties) {
        this.properties = properties;
    }

    /** 登录失败锁定并入本机制：按主体计数的另一阈值形态，认证成功清零——不分立第二套 lockout。 */
    public boolean isLocked(String principal) {
        long[] slot = windows.get("f:" + principal);
        if (slot == null) {
            return false;
        }
        if (System.currentTimeMillis() - slot[0] >= FAILURE_LOCK_WINDOW.toMillis()) {
            windows.remove("f:" + principal);   // 锁定窗口过期自动解除
            return false;
        }
        return slot[1] > FAILURE_LOCK_THRESHOLD;
    }

    public void recordFailure(String principal) {
        long now = System.currentTimeMillis();
        long[] slot = windows.computeIfAbsent("f:" + principal, k -> new long[]{now, 0});
        if (now - slot[0] >= FAILURE_LOCK_WINDOW.toMillis()) {   // 窗口过期重置
            slot[0] = now;
            slot[1] = 0;
        }
        slot[1]++;
    }

    public void recordSuccess(String principal) {
        windows.remove("f:" + principal);
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
        FilterChain chain) throws ServletException, IOException {
        RateLimitRule rule = properties.match(request.getRequestURI());
        if (rule == null) {   // 未配置规则的端点不进限流域
            chain.doFilter(request, response);
            return;
        }
        String key = "r:" + rule.pathPrefix() + ":" + currentKey(request);
        long now = System.currentTimeMillis();
        long[] slot = windows.computeIfAbsent(key, k -> new long[]{now, 0});
        if (now - slot[0] >= rule.window().toMillis()) {   // 窗口过期重置（固定窗口）
            slot[0] = now;
            slot[1] = 0;
        }
        slot[1]++;
        if (slot[1] > rule.limit()) {
            long retryAfterSeconds = Math.max(1, (slot[0] + rule.window().toMillis() - now) / 1000);
            response.setHeader("Retry-After", String.valueOf(retryAfterSeconds));
            response.sendError(HttpServletResponse.SC_TOO_MANY_REQUESTS, "rate limit exceeded");
            return;
        }
        chain.doFilter(request, response);
    }

    /** 可识别主体按主体计，不可识别按 IP 计；反代部署配 server.forward-headers-strategy=FRAMEWORK 使 getRemoteAddr 为真实客户端 IP。 */
    private String currentKey(HttpServletRequest request) {
        Authentication auth = SecurityContextHolder.getContext().getAuthentication();
        if (auth != null && auth.isAuthenticated() && !(auth instanceof AnonymousAuthenticationToken)) {
            return "p:" + auth.getName();
        }
        return "ip:" + request.getRemoteAddr();
    }
}
```

## boundary/

包 `shop.common.boundary`，跨边界监控唯一机制件：出站经集成出口门面记录、入站由 Filter 与 Advice 自动承载——接口层计数（请求次数+通信结果分类）每跨边界接口必配，业务层计数（业务请求次数+业务成功次数）按分档判据登记；第二份打点实现即设计错误（判据见 java-guide「外部调用与外部数据」）：

```java
/** 跨边界方向词轴：出站（本方调外部）与入站（外部调本方）成对。 */
public enum BoundaryDirection {
    IN, OUT
}
```

```java
/** 通信结果闭集：接口层计数的 result 维度（封闭值域，新增值即立法变更同批）。 */
public enum BoundaryResult {
    OK, CLIENT_ERROR, SERVER_ERROR, RATE_LIMITED, TIMEOUT, CONNECT_FAIL
}
```

```java
/** 跨边界监控唯一打点出口：Micrometer 计数器封装，指标名与维度词轴全库唯一。 */
@Component
public class BoundaryMetrics {

    private final MeterRegistry registry;

    public BoundaryMetrics(MeterRegistry registry) {
        this.registry = registry;
    }

    /** 接口层计数：每跨边界请求一次；重试的每次尝试各记一条。 */
    public void recordRequest(BoundaryDirection direction, String system, String endpoint, BoundaryResult result) {
        registry.counter("mv.boundary.requests",
                "direction", direction.name().toLowerCase(),
                "system", system,
                "endpoint", endpoint,
                "result", result.name().toLowerCase())
            .increment();
    }

    /** 业务层计数：业务语义判定点调用（出口转换校验三方包络成功标志后 / 入站包络组装处）；分档接口才记。 */
    public void recordBusiness(BoundaryDirection direction, String system, String action, boolean success) {
        registry.counter("mv.boundary.business",
                "direction", direction.name().toLowerCase(),
                "system", system,
                "action", action,
                "result", success ? "success" : "fail")
            .increment();
    }
}
```

```java
@ConfigurationProperties("app.boundary-metrics")
public class BoundaryMetricsProperties {

    /** 入站接口层计数前缀：默认覆盖开放 API 与三方回调 external 面；项目按端点追加。 */
    private List<String> inboundPrefixes = List.of("/api/v1/external/");

    /** 业务监控分档前缀：按分档判据登记（资金、交付、对外承诺与写类动作），默认空——未登记不产生业务计数。 */
    private List<String> businessPrefixes = List.of();

    public List<String> getInboundPrefixes() {
        return inboundPrefixes;
    }

    public void setInboundPrefixes(List<String> inboundPrefixes) {
        this.inboundPrefixes = inboundPrefixes;
    }

    public List<String> getBusinessPrefixes() {
        return businessPrefixes;
    }

    public void setBusinessPrefixes(List<String> businessPrefixes) {
        this.businessPrefixes = businessPrefixes;
    }

    /** 任一前缀命中即登记。 */
    public boolean matchesInbound(String requestUri) {
        return inboundPrefixes.stream().anyMatch(requestUri::startsWith);
    }

    public boolean matchesBusiness(String requestUri) {
        return businessPrefixes.stream().anyMatch(requestUri::startsWith);
    }
}
```

```java
/** 入站接口层计数 Filter：开放 API 与回调 external 面自动承载（请求次数+通信结果分类）。 */
@Component
public class BoundaryRequestFilter extends OncePerRequestFilter {

    private final BoundaryMetrics metrics;
    private final BoundaryMetricsProperties properties;

    public BoundaryRequestFilter(BoundaryMetrics metrics, BoundaryMetricsProperties properties) {
        this.metrics = metrics;
        this.properties = properties;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain chain)
            throws ServletException, IOException {
        chain.doFilter(request, response);
        if (properties.matchesInbound(request.getRequestURI())) {
            // system 维度取调用方（开放 API 为凭据名、回调面为回调系统），凭据不可得时落 open-api
            metrics.recordRequest(BoundaryDirection.IN, "open-api", request.getRequestURI(),
                    classify(response.getStatus()));
        }
    }

    private static BoundaryResult classify(int status) {
        if (status >= 200 && status < 300) {
            return BoundaryResult.OK;
        }
        if (status == 429) {
            return BoundaryResult.RATE_LIMITED;
        }
        if (status >= 500) {
            return BoundaryResult.SERVER_ERROR;
        }
        return BoundaryResult.CLIENT_ERROR;
    }
}
```

```java
/** 入站业务层计数：分档前缀的包络响应在出口判定业务成败（code=COMMON_SUCCESS 即业务成功）。 */
@RestControllerAdvice
public class BoundaryBusinessAdvice implements ResponseBodyAdvice<Result<?>> {

    private final BoundaryMetrics metrics;
    private final BoundaryMetricsProperties properties;

    public BoundaryBusinessAdvice(BoundaryMetrics metrics, BoundaryMetricsProperties properties) {
        this.metrics = metrics;
        this.properties = properties;
    }

    @Override
    public boolean supports(MethodParameter returnType, Class<? extends HttpMessageConverter<?>> converterType) {
        return true;
    }

    @Override
    public Result<?> beforeBodyWrite(Result<?> body, MethodParameter returnType, MediaType selectedContentType,
            Class<? extends HttpMessageConverter<?>> selectedConverterType, ServerHttpRequest request,
            ServerHttpResponse response) {
        String uri = ((ServletServerHttpRequest) request).getServletRequest().getRequestURI();
        if (body != null && properties.matchesBusiness(uri)) {
            metrics.recordBusiness(BoundaryDirection.IN, "open-api", uri,
                    body.getCode() == CommonErrorCodeEnum.COMMON_SUCCESS);
        }
        return body;
    }
}
```

## audit/

包 `shop.common.audit`，审计唯一机制件：`audit_log` 表 append-only（Repository 无更新删除方法——防篡改单体形态=应用层 append-only，独立存储/WORM 是分化条件件）；审计写独立事务、写失败不阻断业务；detail 键由 `AuditActionEnum` 基座+result 机械派生，出库按请求 locale 渲染（判据见 java-guide「审计」）：

```sql
CREATE TABLE audit_log (
    id            BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    occurred_at   TIMESTAMPTZ  NOT NULL DEFAULT now(),
    actor_domain  VARCHAR(16)  NOT NULL,
    actor_name    VARCHAR(64)  NOT NULL,
    actor_id      BIGINT,
    action        VARCHAR(64)  NOT NULL,
    target_type   VARCHAR(64),
    target_id     VARCHAR(64),
    detail_key    VARCHAR(128),
    detail_args   JSONB,
    result        VARCHAR(16)  NOT NULL,
    ip_address    VARCHAR(64)
);
CREATE INDEX idx_audit_log_occurred ON audit_log (occurred_at);
CREATE INDEX idx_audit_log_actor ON audit_log (actor_domain, actor_id);
```

```java
/** 审计动作词：骨架三常量起步，项目业务动作加常量扩展；detail 键基座随构造承载——零散落键。 */
public enum AuditActionEnum {

    LOGIN("audit.login"), LOGOUT("audit.logout"), ACCESS_DENIED("audit.access");

    private final String detailKeyBase;

    AuditActionEnum(String detailKeyBase) {
        this.detailKeyBase = detailKeyBase;
    }

    /** detail 键派生：基座 + "." + result 小写 + ".message"（messageKey 挂枚举派生判据）。 */
    public String detailKey(String result) {
        return detailKeyBase + "." + result.toLowerCase() + ".message";
    }
}
```

```java
/** 审计事件参数对象：调用方构造一次性事实描述（散装形参封装判据同源）。 */
public record AuditEvent(String actorDomain, String actorName, Long actorId, AuditActionEnum action,
    String targetType, String targetId, String result, String ipAddress, List<Object> detailArgs) {
}
```

```java
@Entity
@Table(name = "audit_log")
@Getter
@Setter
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
```

```java
public interface AuditLogRepository extends JpaRepository<AuditLogEntity, Long> {

    List<AuditLogEntity> findByOccurredAtAfter(Instant since, Pageable pageable);

    List<AuditLogEntity> findByActorDomainAndActorIdOrderByOccurredAtDesc(String actorDomain, Long actorId,
        Pageable pageable);
    // append-only：无更新与删除方法——防篡改的机制承载
}
```

```java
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
     * 写失败不阻断业务动作（ERROR 即告警语义），不静默吞。
     * catch 必须站在事务模板外侧：save 异常穿过 @Transactional 代理会把内层事务标记
     * rollback-only，注解式 @Transactional+方法内 catch 的提交点会爆
     * UnexpectedRollbackException 反向打断业务。 */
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
```

JSONB 列（detail_args）在 SB4/Jackson3 栈的 FormatMapper 供给：Hibernate 7.1 核心只带 Jackson2 集成，项目配置补一行（映射器随 starter mechanisms 提供）：

```yaml
spring:
  jpa:
    properties:
      hibernate.type.json_format_mapper: io.github.xiaoshitou1997.starter.audit.Jackson3JsonFormatMapper
```

## file/

包 `shop.common.file`，文件落盘唯一机制件：`file_record` 表（原名/存储名/content_type/size_bytes/storage_channel）+ 存储门面 `FileStorage`（store/open/stream/delete）——业务只持 file id 引用，不感知物理存储；第二份文件落盘实现即设计错误（判据见 java-guide「文件上传与文件记录」）。Flyway 样例：

```sql
CREATE TABLE file_record (
    id             BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    original_name  VARCHAR(255) NOT NULL,
    storage_name   VARCHAR(128) NOT NULL,
    content_type   VARCHAR(128) NOT NULL,
    size_bytes     BIGINT       NOT NULL,
    storage_channel VARCHAR(32) NOT NULL,
    created_at     TIMESTAMPTZ  NOT NULL DEFAULT now(),
    updated_at     TIMESTAMPTZ  NOT NULL DEFAULT now()
);
```

```java
public interface FileStorage {

    /** 落盘：机制生成 storage_name（UUID，不用原名——路径穿越与覆盖风险隔离），返回存储名。 */
    String store(InputStream content, String contentType, long sizeBytes);

    InputStream open(String storageName);

    /** 受控流式下载：权限判定与审计过应用，presigned 直连是分化条件件。 */
    void stream(String storageName, OutputStream out);

    void delete(String storageName);
}
```

```java
@ConfigurationProperties("app.cloud.aws.s3")
public class S3FileStorageProperties {

    /** S3 通道固定 bucket：官方装配无默认桶属性（3.x/4.x 实查），存储定位语义由本方承载——官方 spring.cloud.aws.s3 空间根替换镜像加叶（判据见 spring-guide「官方配置留白收敛」）。 */
    private String bucket = "";

    public String getBucket() {
        return bucket;
    }

    public void setBucket(String bucket) {
        this.bucket = bucket;
    }
}
```

通道实现按部署栈：对象存储在栈走 spring-cloud-aws starter 的 S3 通道（`S3FileStorage`，固定 bucket 经 `S3FileStorageProperties` 一处声明——官方装配只管连接装配），无对象存储部署走本地盘通道（`LocalFileStorage`）——`storage_channel` 记录落盘通道，通道迁移业务零改（门面同一接口）。

## config/

包 `shop.common.config`，只承载横切机制配置类。业务设施属性载体（`XxxProperties`）不进 `-common`——`-common` 是无业务语义横切骨架，载体落业务模块 `config/`（写法 Lombok `@Data` + `@ConfigurationProperties`：无参构造 + setter 绑定，启用经 `@ConfigurationPropertiesScan`，key kebab-case；生态空白判据见 spring-guide「配置绑定与多环境」）。

`JsonMapper` 容器单例 bean 同在此包——团队 JSON 契约唯一声明点（判据见 java-guide「JSON 序列化」条款）：

```java
@Configuration(proxyBeanMethods = false)
public class JacksonConfig {

    @Bean
    public JsonMapper jsonMapper() {
        return JsonMapper.builder()
            .disable(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES)
            .build();
    }
}
```

## config/（安全与审计装配）

```java
@Configuration
@EnableWebSecurity
@EnableMethodSecurity
public class SecurityConfig {

    /** 管理面链：/api/v1/admin/** 专用——独立会话 cookie（两端会话互不覆盖互不互认），整段 hasRole('ADMIN')。 */
    @Bean
    @Order(1)
    public SecurityFilterChain adminFilterChain(HttpSecurity http,
        RestAuthenticationEntryPoint entryPoint, RestAccessDeniedHandler accessDeniedHandler) throws Exception {
        http.securityMatcher("/api/v1/admin/**")
            .csrf(csrf -> csrf
                .csrfTokenRepository(CookieCsrfTokenRepository.withHttpOnlyFalse())
                .csrfTokenRequestHandler(new CsrfTokenRequestAttributeHandler()))
            .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.IF_REQUIRED))
            .exceptionHandling(ex -> ex.authenticationEntryPoint(entryPoint).accessDeniedHandler(accessDeniedHandler))
            .authorizeHttpRequests(auth -> auth
                .requestMatchers(HttpMethod.POST, "/api/v1/admin/sessions").permitAll()
                .requestMatchers("/api/v1/admin/**").hasRole("ADMIN"));
        return http.build();
    }

    /** 用户面链：其余路径，默认会话 cookie。 */
    @Bean
    public SecurityFilterChain userFilterChain(HttpSecurity http,
        RestAuthenticationEntryPoint entryPoint, RestAccessDeniedHandler accessDeniedHandler) throws Exception {
        CsrfTokenRequestAttributeHandler csrfHandler = new CsrfTokenRequestAttributeHandler();
        http.csrf(csrf -> csrf
                .csrfTokenRepository(CookieCsrfTokenRepository.withHttpOnlyFalse())
                .csrfTokenRequestHandler(csrfHandler))
            .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.IF_REQUIRED))
            .exceptionHandling(ex -> ex.authenticationEntryPoint(entryPoint).accessDeniedHandler(accessDeniedHandler))
            .authorizeHttpRequests(auth -> auth
                .requestMatchers(HttpMethod.POST, "/api/v1/sessions").permitAll()
                .requestMatchers(HttpMethod.GET, "/api/v1/sessions/csrf").permitAll()
                .requestMatchers("/actuator/health/**").permitAll()
                .anyRequest().authenticated());
        return http.build();
    }

    @Bean
    public PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }

    // @Primary：HttpSecurity 自动装配按类型取全局 AuthenticationManager——双管理器（域分离设计）
    // 无 primary 即装配歧义；过滤器链不做链内认证（登录由控制器持各自管理器显式 authenticate），
    // 该默认值无运行期消费，user 域为默认面。
    @Bean
    @Primary
    public AuthenticationManager userAuthenticationManager(
        @Qualifier("userAccountUserDetailsService") UserDetailsService userDetailsService,
        PasswordEncoder passwordEncoder) {
        DaoAuthenticationProvider provider = new DaoAuthenticationProvider(userDetailsService);
        provider.setPasswordEncoder(passwordEncoder);
        return new ProviderManager(provider);
    }

    @Bean
    public AuthenticationManager adminAuthenticationManager(
        @Qualifier("adminUserDetailsService") UserDetailsService userDetailsService,
        PasswordEncoder passwordEncoder) {
        DaoAuthenticationProvider provider = new DaoAuthenticationProvider(userDetailsService);
        provider.setPasswordEncoder(passwordEncoder);
        return new ProviderManager(provider);
    }
}
```

```java
@Configuration
@EnableJpaAuditing(auditorAwareRef = "auditorProvider")
public class JpaAuditingConfig {

    @Bean
    public AuditorAware<Long> auditorProvider(UserRepository userRepository,
        AdminUserRepository adminUserRepository) {
        return () -> {
            Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
            if (authentication == null || !authentication.isAuthenticated()
                || authentication instanceof AnonymousAuthenticationToken) {
                return Optional.empty();
            }
            // 操作人域随会话 authority 消歧：ROLE_ADMIN→admin_users.id，否则 users.id
            boolean admin = authentication.getAuthorities().stream()
                .anyMatch(a -> "ROLE_ADMIN".equals(a.getAuthority()));
            String name = authentication.getName();
            return Optional.ofNullable(admin
                ? adminUserRepository.findByUsername(name).map(AdminUserEntity::getId).orElse(null)
                : userRepository.findByUsername(name).map(UserEntity::getId).orElse(null));
        };
    }
}
```

## util/

包 `shop.common.util`。其余纯工具首个出现时建，无工具类不建空目录。

## entity/

`BaseEntity` 落拥有该数据的服务的 `entity/` 子包：审计四字段，时间戳 `Instant`（UTC 口径），操作人经 `AuditorAware<Long>` 从安全上下文解析（认证形态见 spring-guide「认证配置」，配置类加 `@EnableJpaAuditing`），无认证上下文的公开端点（注册等）操作人回落占位 id 1；删除即物理删除，不设逻辑删除列（判据见 java-guide「数据库与事务」）。访问器经 Lombok `@Getter`/`@Setter` 生成（Lombok 仅实体允许注解态，判据见 java-guide「代码与命名」）。

```java
@Getter
@Setter
@MappedSuperclass
@EntityListeners(AuditingEntityListener.class)
public abstract class BaseEntity {

    @CreatedBy
    @Column(name = "created_by", updatable = false)
    private Long createdBy;

    @CreatedDate
    @Column(name = "created_at", nullable = false, updatable = false)
    private Instant createdAt;

    @LastModifiedBy
    @Column(name = "updated_by")
    private Long updatedBy;

    @LastModifiedDate
    @Column(name = "updated_at")
    private Instant updatedAt;
}
```

## 范式

### 错误码枚举（业务域）

域号从域分配表取（示例 `102` 为订单域），语义名去 `ErrorCodeEnum` 家族后缀：

```java
@Getter
public enum OrderErrorCodeEnum implements ErrorCode {
    ORDER_NOT_FOUND(HttpStatus.NOT_FOUND, 102001),
    INSUFFICIENT_STOCK(HttpStatus.CONFLICT, 102002);

    private final HttpStatus status;
    private final int code;

    OrderErrorCodeEnum(HttpStatus status, int code) {
        this.status = status;
        this.code = code;
    }
}
```

### 值域枚举与文案枚举

```java
public enum OrderStatusEnum implements Localizable {
    PENDING, PAID, SHIPPED, CLOSED;

    @Override
    public String getLocaleKey() {
        return LocaleKeys.baseKey("dict", this);
    }
}
```

文案枚举（审计原因、通知、导出表头一类）同为 `Localizable`，落 `dict.` 家族：

```java
public enum AuditMessageEnum implements Localizable {
    ORDER_CLOSED_BY_SYSTEM;

    @Override
    public String getLocaleKey() {
        return LocaleKeys.baseKey("dict", this);
    }
}
```

### 载体范式

列表入参继承基类 `PageReq`（分页字段、归一 setter 与常量一次声明全继承，业务字段平铺子类），校验键格式 `validation.{载体}.{字段}.{约束}`：

```java
@Data
public class PageUserReq extends PageReq {

    @Size(max = 64, message = "{validation.pageUser.username.size}") private String username;
}
```

```java
public record CreateUserResp(Long id) {
}
```

Controller 显式返回 `Result`（自动包络装配机制禁止，判据见 spring-guide「Web 与校验」）：

```java
@PostMapping("/users")
public Result<CreateUserResp> create(@Valid @RequestBody CreateUserReq createUserReq) {
    return Result.success(userService.create(createUserReq));
}
```

消息体 `@Data` 类 + 公共包络（`eventId` 幂等键、`occurredAt`），业务字段跟随：

```java
@Data
public class OrderCreatedMessage {

    private UUID eventId;
    private Instant occurredAt;
    private Long orderId;
}
```

变体配置（type 切换、字段异构）用 `sealed interface` 变族 + 每变体 `@Data` 类，统一载体装 `(type, 变族接口)`；`Map` 只出现在解析与存储的直通瞬间（判据见 java-guide「API 与错误」变体配置条款）：

```java
public sealed interface ChannelConfig permits SmsConfig, OssConfig {
}

@Data
public class SmsConfig implements ChannelConfig {

    private String provider;
    private String templateId;
    private String signName;
}

@Data
public class OssConfig implements ChannelConfig {

    private String endpoint;
    private String bucket;
    private String accessKey;
}

@Data
public class ChannelSetting {

    private String type;
    private ChannelConfig config;
}
```

开放键值参数集（键集运行期定义、值类型统一）用显式泛型 `Map<K, V>` 装命名载体字段；值类型异构的 `Map<String, Object>` 是匿名结构体，违例：

```java
@Data
public class SmsNotification {

    private String mobile;
    private String templateId;
    private Map<String, String> params;
}
```

### 任务与异步

`AbstractJob` 统一异常处理与失败标记（任务执行记录见 mv-architecture-design integration-patterns 租约方案），入口写 MDC；触发 cron 值定义在配置文件，不进代码默认值：

```java
public abstract class AbstractJob {

    private static final Logger log = LoggerFactory.getLogger(AbstractJob.class);

    public void run() {
        MDC.put("requestId", UUID.randomUUID().toString());
        try {
            doRun();
        } catch (Exception e) {
            log.error("job failed: {}", getClass().getSimpleName(), e);
            markFailure(e);
        } finally {
            MDC.remove("requestId");
        }
    }

    protected abstract void doRun();

    protected abstract void markFailure(Exception e);
}
```

```java
public class OrderTimeoutJob extends AbstractJob {

    private final OrderService orderService;
    private final JobRunService jobRunService;

    public OrderTimeoutJob(OrderService orderService, JobRunService jobRunService) {
        this.orderService = orderService;
        this.jobRunService = jobRunService;
    }

    @Scheduled(cron = "${app.jobs.order-timeout.cron}")
    public void scheduledRun() {
        run();
    }

    @Override
    protected void doRun() {
        orderService.closeTimedOutOrders();
    }

    @Override
    protected void markFailure(Exception e) {
        jobRunService.markFailed("order-timeout", e);
    }
}
```

`@Async` 指定专用命名执行器，`ThreadPoolExecutor` 显式参数建池（判据见 java-guide「集合与并发」）；下方示例参数仅为形态示意——池核心数、最大数与队列容量按实际负载确定后替换（同 spring-guide「Web 与校验」示例值句式）：

```java
@Configuration
@EnableAsync
public class AsyncConfig {

    @Bean("orderImportExecutor")
    public ThreadPoolExecutor orderImportExecutor() {
        return new ThreadPoolExecutor(2, 4, 60, TimeUnit.SECONDS,
            new ArrayBlockingQueue<>(100),
            new ThreadPoolExecutor.CallerRunsPolicy());
    }
}
```


## 载体与分层样板（形态标准答案）

用户模块样板照抄形态、填业务字段；样板随条款同批演进，演进判据见文件头。

### 实体与仓储

```java
@Getter
@Setter
@Entity
@Table(name = "users")
public class UserEntity extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 64)
    private String username;

    @Column(nullable = false)
    private String passwordHash;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 32)
    private UserStatusEnum status;


    @Version
    @Column(nullable = false)
    private Integer version;
}
```

```java
public interface UserRepository extends JpaRepository<UserEntity, Long> {

    Optional<UserEntity> findByUsername(String username);

    Page<UserEntity> findByUsernameContaining(String username, Pageable pageable);
}
```

### 值域枚举与错误码

```java
public enum UserStatusEnum implements Localizable {
    ACTIVE, ARCHIVED, DISABLED
}
```

```java
public enum UserErrorCodeEnum implements ErrorCode {

    USER_NOT_FOUND(HttpStatus.NOT_FOUND, 201001);
}
```

### 载体族

```java
@Data
public class PageUserReq extends PageReq {

    @Size(max = 64, message = "{validation.pageUser.username.size}") private String username;
}
```

```java
@Data
public class GetUserResp {

    private Long id;
    private String username;
    private UserStatusEnum status;
    private Instant createdAt;

    public GetUserResp(UserEntity user) {
        this.id = user.getId();
        this.username = user.getUsername();
        this.status = user.getStatus();
        this.createdAt = user.getCreatedAt();
    }
}
```

```java
@Data
public class PageUserItem {

    private Long id;
    private String username;
    private Instant createdAt;

    public PageUserItem(UserEntity user) {
        this.id = user.getId();
        this.username = user.getUsername();
        this.createdAt = user.getCreatedAt();
    }
}
```

### Controller（五动词，一行委托）

```java
@RestController
@RequestMapping("/api/v1/users")
public class UserController {

    private final UserService userService;
    private final MessageSourceAccessor messageSourceAccessor;

    public UserController(UserService userService, MessageSourceAccessor messageSourceAccessor) {
        this.userService = userService;
        this.messageSourceAccessor = messageSourceAccessor;
    }

    @GetMapping
    public Result<PageResp<PageUserItem>> page(PageUserReq pageUserReq) {
        return Result.success(userService.page(pageUserReq));
    }

    @GetMapping("/{id}")
    public Result<GetUserResp> get(@PathVariable Long id) {
        return Result.success(userService.get(id));
    }

    @PostMapping
    public Result<CreateUserResp> create(@Valid @RequestBody CreateUserReq createUserReq) {
        return Result.success(userService.create(createUserReq));
    }

    @PutMapping("/{id}")
    public Result<UpdateUserResp> update(@PathVariable Long id, @Valid @RequestBody UpdateUserReq updateUserReq) {
        return Result.success(userService.update(id, updateUserReq));
    }

    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        userService.delete(id);
        return Result.success();
    }

    @GetMapping("/export")
    public ResponseEntity<StreamingResponseBody> export() {
        return CsvExporter.response("users.csv", messageSourceAccessor,
            List.of(new CsvExporter.ExportColumn<>(UserExportHeaderEnum.USERNAME, UserEntity::getUsername),
                new CsvExporter.ExportColumn<>(UserExportHeaderEnum.CREATED_AT, UserEntity::getCreatedAt)),
            page -> userService.exportPage(page));
    }
}
```

### Service（五动词，实体禁出、转换在出口）

```java
@Service
public class UserService {

    private final UserRepository userRepository;

    public UserService(UserRepository userRepository) {
        this.userRepository = userRepository;
    }

    public PageResp<PageUserItem> page(PageUserReq pageUserReq) {
        Page<UserEntity> page = userRepository.findByUsernameContaining(pageUserReq.getUsername(),
            PageRequest.of(pageUserReq.safePageNumber() - 1, pageUserReq.safePageSize(),
                Sort.by(Sort.Direction.DESC, "id")));
        return PageResp.of(page, PageUserItem::new);
    }

    public GetUserResp get(Long id) {
        UserEntity user = Asserts.notNull(userRepository.findById(id).orElse(null),
            UserErrorCodeEnum.USER_NOT_FOUND, id);
        return new GetUserResp(user);
    }

    @Transactional
    public CreateUserResp create(CreateUserReq createUserReq) {
        UserEntity user = new UserEntity();
        user.setUsername(createUserReq.getUsername());
        user.setStatus(UserStatusEnum.ACTIVE);
        return new CreateUserResp(userRepository.save(user).getId());
    }

    @Transactional
    public UpdateUserResp update(Long id, UpdateUserReq updateUserReq) {
        UserEntity user = Asserts.notNull(userRepository.findById(id).orElse(null),
            UserErrorCodeEnum.USER_NOT_FOUND, id);
        user.setUsername(updateUserReq.getUsername());
        return new UpdateUserResp(user);
    }

    @Transactional
    public void delete(Long id) {
        UserEntity user = Asserts.notNull(userRepository.findById(id).orElse(null),
            UserErrorCodeEnum.USER_NOT_FOUND, id);
        user.setStatus(UserStatusEnum.ARCHIVED);
    }

    /** 导出取数：机制件按页回调，单页只读短事务；禁全量聚合，行数/时长超上限改异步导出任务（分化条件件）。 */
    @Transactional(readOnly = true)
    public List<UserEntity> exportPage(int page) {
        return userRepository.findByStatusNot(UserStatusEnum.ARCHIVED,
            PageRequest.of(page, 1000, Sort.by(Sort.Direction.DESC, "id"))).getContent();
    }
}
```



### 权限点与初始管理员

权限点码无 Java 枚举定义——码唯一真源是版本化种子（V2 迁移，见「Flyway V2」），判定以字面串 exact-match 引用（`@PreAuthorize("hasAuthority('server:list:update')")`），权限码溯源落构建期机检（判定字面串必须存在于种子码集）。异人群双端的管理面准入装配如下（独立管理账号表 `admin_users`，非 RBAC；同人群团队工具不建 `admin_users` 域，单 `users` 表 + 固定 `role` 枚举或同域 RBAC）；管理面独立会话 cookie 定名（Security 6 的 sessionCookieCustomizer）在 Security 7 已移除且无 DSL 替代，落地通道待官方迁移文档查证后补全，双链双 cookie 隔离判据不变；RBAC 全件见样板区「RBAC 分化档」：

```java
@Service
public class UserAccountUserDetailsService implements UserDetailsService {

    private final UserRepository userRepository;

    public UserAccountUserDetailsService(UserRepository userRepository) {
        this.userRepository = userRepository;
    }

    @Override
    public UserDetails loadUserByUsername(String username) throws UsernameNotFoundException {
        UserEntity user = userRepository.findByUsername(username)
            .orElseThrow(() -> new UsernameNotFoundException(username));
        if (user.getStatus() != UserStatusEnum.ACTIVE) {
            throw new DisabledException(username);
        }
        return User.withUsername(user.getUsername())
            .password(user.getPasswordHash())
            .roles("USER")   // 用户面会话惯例保底——用户面无权限判定；管理面账号在独立认证域（AdminUserDetailsService）
            .build();
    }
}
```

管理面准入（独立管理账号表 `admin_users`，异人群双端必须实现，非 RBAC——准入是独立账号域不是权限集合）；同人群团队工具不建 `admin_users` 域，单身份域、单登录入口、单 `users` 表：固定二元管理特权（ADMIN/USER）用 `users.role` 枚举，出现多角色、细粒度权限矩阵、角色作用域或权限管理界面时升同一身份域内 RBAC（`users` 经用户-角色关联接入 `roles`/`permissions`/`role_permissions`，`PermissionResolver` 展开角色全部权限码装配 authorities）；异人群双端的 RBAC 只服务管理端且完全看用户要求。RBAC 默认不实现，用户需求明示权限分化才升（样板区「RBAC 分化档」为触发时形态标准答案）：`permissions` 权限树 + `roles` 表 + `role_permissions` 授予关联，装载经 `PermissionResolver` 展开角色全部权限码装配 authorities，判定以种子码字面串 exact-match。

```java
@Getter
@Setter
@Entity
@EntityListeners(AuditingEntityListener.class)
public class AdminUserEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 64)
    private String username;

    @Column(nullable = false)
    private String passwordHash;

    @Version
    @Column(nullable = false)
    private Integer version;

    /** 不继承审计基类（机制表，种子初始化器写行无会话操作人）——时间戳经 JPA auditing 注入（JpaAuditingConfig）；RBAC 升档时加 role 关联与状态列（见「RBAC 分化档」）。 */
    @CreatedDate
    @Column(nullable = false, updatable = false)
    private Instant createdAt;

    @LastModifiedDate
    @Column(nullable = false)
    private Instant updatedAt;
}
```

```java
public interface AdminUserRepository extends JpaRepository<AdminUserEntity, Long> {

    Optional<AdminUserEntity> findByUsername(String username);
}
```

```java
@Service
public class AdminUserDetailsService implements UserDetailsService {

    private final AdminUserRepository adminUserRepository;

    public AdminUserDetailsService(AdminUserRepository adminUserRepository) {
        this.adminUserRepository = adminUserRepository;
    }

    @Override
    public UserDetails loadUserByUsername(String username) throws UsernameNotFoundException {
        AdminUserEntity admin = adminUserRepository.findByUsername(username)
            .orElseThrow(() -> new UsernameNotFoundException(username));
        return User.withUsername(admin.getUsername())
            .password(admin.getPasswordHash())
            .roles("ADMIN")   // 管理面会话身份——users 表账号不在本认证域，管理面登录对账号不存在与凭据错误同返回 COMMON_LOGIN_FAILED
            .build();
    }
}
```

```java
@RestController
@RequestMapping("/api/v1/admin/sessions")
public class AdminSessionsController {

    private static final Logger log = LoggerFactory.getLogger(AdminSessionsController.class);

    private final AuthenticationManager authenticationManager;
    private final RateLimitFilter rateLimitFilter;
    private final AuditService auditService;
    private final SecurityContextRepository securityContextRepository = new HttpSessionSecurityContextRepository();

    public AdminSessionsController(
        @Qualifier("adminAuthenticationManager") AuthenticationManager authenticationManager,
        RateLimitFilter rateLimitFilter, AuditService auditService) {
        this.authenticationManager = authenticationManager;
        this.rateLimitFilter = rateLimitFilter;
        this.auditService = auditService;
    }

    @PostMapping
    public Result<Void> login(@Valid @RequestBody LoginReq loginReq,
        HttpServletRequest httpRequest, HttpServletResponse httpResponse) {
        if (rateLimitFilter.isLocked(loginReq.getUsername())) {
            log.info("admin login locked: {}", loginReq.getUsername());
            auditService.record(new AuditEvent("ADMIN", loginReq.getUsername(), null,
                AuditActionEnum.LOGIN, null, null, "LOCKED", httpRequest.getRemoteAddr(),
                List.of(loginReq.getUsername())));
            throw new ServiceException(CommonErrorCodeEnum.COMMON_LOGIN_FAILED);
        }
        try {
            Authentication authentication = authenticationManager.authenticate(
                UsernamePasswordAuthenticationToken.unauthenticated(loginReq.getUsername(),
                    loginReq.getPassword()));
            SecurityContext context = SecurityContextHolder.createEmptyContext();
            context.setAuthentication(authentication);
            SecurityContextHolder.setContext(context);
            securityContextRepository.saveContext(context, httpRequest, httpResponse);
            log.info("admin login success: {}", loginReq.getUsername());
            rateLimitFilter.recordSuccess(loginReq.getUsername());
            auditService.record(new AuditEvent("ADMIN", loginReq.getUsername(), null,
                AuditActionEnum.LOGIN, null, null, "SUCCESS", httpRequest.getRemoteAddr(),
                List.of(loginReq.getUsername())));
            return Result.success();
        } catch (AuthenticationException e) {
            log.info("admin login failed: {}", loginReq.getUsername());
            rateLimitFilter.recordFailure(loginReq.getUsername());
            auditService.record(new AuditEvent("ADMIN", loginReq.getUsername(), null,
                AuditActionEnum.LOGIN, null, null, "FAILED", httpRequest.getRemoteAddr(),
                List.of(loginReq.getUsername())));
            throw new ServiceException(CommonErrorCodeEnum.COMMON_LOGIN_FAILED);
        }
    }
}
```

```java
@Data
@ConfigurationProperties(prefix = "admin")
public class AdminProperties {

    private String username;
    private String passwordHash;
}
```

```java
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
        log.info("admin bootstrap: {}", existing.isEmpty() ? "created" : "updated");
    }
}
```



### RBAC 分化档（权限矩阵）

分化档是条件件：默认不实现，用户需求明示要求权限分化时才落（升档触发判据见 java-guide「角色与权限」——异人群双端必须实现的管理面准入同见「角色与权限」）；异人群双端落管理端，同人群团队工具落在同一身份域内（`users` 经用户-角色关联接入），不另建 `admin_users` 域。本节是需求触发时的形态标准答案。权限点树种子化后无 Java 枚举定义（码唯一真源是 V2 种子，判定以字面串 exact-match 引用）；节点类型枚举实现 Localizable：

```java
public enum PermissionNodeTypeEnum implements Localizable {

    DIRECTORY,

    PAGE,

    ACTION;

    @Override
    public String getLocaleKey() {
        return LocaleKeys.baseKey("dict", this);
    }
}
```

```java
@Getter
@Setter
@Entity
@Table(name = "roles")
public class RoleEntity extends BaseEntity {

    @Column(name = "name", nullable = false, length = 64)
    private String name;

    @Column(name = "description", length = 255)
    private String description;

    @Column(name = "is_system", nullable = false)
    private Boolean system = false;

    @ManyToMany(fetch = FetchType.LAZY)
    @JoinTable(name = "role_permissions",
            joinColumns = @JoinColumn(name = "role_id"),
            inverseJoinColumns = @JoinColumn(name = "permission_id"))
    private Set<PermissionEntity> permissions;
}
```

```java
@Getter
@Setter
@Entity
@Table(name = "permissions")
public class PermissionEntity extends BaseEntity {

    @Column(name = "code", nullable = false, length = 64)
    private String code;

    @Column(name = "parent_code", length = 64)
    private String parentCode;

    @Enumerated(EnumType.STRING)
    @Column(name = "node_type", nullable = false, length = 16)
    private PermissionNodeTypeEnum nodeType;

    @Column(name = "sort_order", nullable = false)
    private int sortOrder;

    @Column(name = "route_path", length = 128)
    private String routePath;

    @Column(name = "label_key", length = 128)
    private String labelKey;

    @Column(name = "icon_key", length = 64)
    private String iconKey;
}
```

```java
public interface RoleRepository extends JpaRepository<RoleEntity, Long> {

    @EntityGraph(attributePaths = "permissions")
    Optional<RoleEntity> findByName(String name);

    boolean existsByName(String name);
}
```

角色展开全部权限码装配 authorities（`ROLE_` 前缀角色 authority + 种子码 authority）：

```java
@Component
public class PermissionResolver {

    private final RoleRepository roleRepository;

    public PermissionResolver(RoleRepository roleRepository) {
        this.roleRepository = roleRepository;
    }

    public List<SimpleGrantedAuthority> authoritiesFor(String roleName) {
        List<SimpleGrantedAuthority> authorities = new ArrayList<>();
        if (roleName != null) {
            authorities.add(new SimpleGrantedAuthority("ROLE_" + roleName));
        }
        for (String permission : resolveCodes(roleName)) {
            authorities.add(new SimpleGrantedAuthority(permission));
        }
        return authorities;
    }

    public Set<String> resolveCodes(String roleName) {
        if (roleName == null) {
            return Set.of();
        }
        return roleRepository.findByName(roleName)
            .map(role -> role.getPermissions().stream()
                .map(PermissionEntity::getCode)
                .collect(Collectors.toSet()))
            .orElse(Set.of());
    }
}
```

分化档管理账号装配改走 Resolver（异人群双端形态；同人群团队工具以 `users` 表用户-角色关联装配；`adminUser.getRole()` 为 RBAC 角色关联名——角色挂管理账号表 `AdminUserEntity`，升档时随「RBAC 分化档」建角色关联；管理面准入字面见「角色与权限」）：

```java
return User.withUsername(user.getUsername())
    .password(user.getPasswordHash())
    .authorities(permissionResolver.authoritiesFor(adminUser.getRole()))
    .build();
```

### 集成（RestClient 出口门面）

```java
public interface FeishuApi {

    @PostExchange("/im/v1/messages")
    FeishuApiResp send(@RequestBody FeishuMessageReq feishuMessageReq);
}
```

```java
public record FeishuMessageReq(String receiveId, String content) {
}
```

```java
@Data
public class FeishuApiResp {

    private Integer code;
    private String msg;
}
```

```java
@Component
public class FeishuClient {

    private final FeishuApi feishuApi;
    private final BoundaryMetrics boundaryMetrics;

    public FeishuClient(FeishuApi feishuApi, BoundaryMetrics boundaryMetrics) {
        this.feishuApi = feishuApi;
        this.boundaryMetrics = boundaryMetrics;
    }

    /** 出口门面即打点位置：接口层每响应各记一条、通信异常记 CONNECT_FAIL，业务层在包络成功标志校验后记录（两层判定见 java-guide「外部调用与外部数据」）。 */
    public String sendMessage(String receiveId, String content) {
        FeishuApiResp response;
        try {
            response = feishuApi.send(new FeishuMessageReq(receiveId, content));
        } catch (RuntimeException e) {
            boundaryMetrics.recordRequest(BoundaryDirection.OUT, "feishu", "send-message", BoundaryResult.CONNECT_FAIL);
            throw e;
        }
        boundaryMetrics.recordRequest(BoundaryDirection.OUT, "feishu", "send-message", BoundaryResult.OK);
        boolean businessSuccess = response.getCode() == 0;
        boundaryMetrics.recordBusiness(BoundaryDirection.OUT, "feishu", "send-message", businessSuccess);
        if (!businessSuccess) {
            throw new ServiceException(CommonErrorCodeEnum.COMMON_INTERNAL_ERROR, response.getMsg());
        }
        return response.getMsg();
    }
}
```

```java
@Configuration
public class FeishuClientConfig {

    @Bean
    public FeishuApi feishuApi(RestClient.Builder builder) {
        RestClient restClient = builder
            .baseUrl("https://open.feishu.cn")
            .requestFactory(ClientHttpRequestFactories.get(
                ClientHttpRequestFactorySettings.DEFAULTS
                    .withConnectTimeout(Duration.ofSeconds(3))
                    .withReadTimeout(Duration.ofSeconds(10))))   // 显式超时：基线 3s/10s，长响应调用按特性放宽并显式声明
            .build();
        return HttpServiceProxyFactory.builderFor(RestClientAdapter.create(restClient))
            .build()
            .createClient(FeishuApi.class);
    }
}
```

线格式件（`FeishuMessageReq`/`FeishuApiResp`）仅同包消费，包外只见门面与本方命名类型（集成域判据）；HTTP Interface 声明式为默认，编程式 RestClient 仅声明式不可达时使用；出站打点只经 `BoundaryMetrics` 在门面承载，业务调用点直接打点即违例（判据见 java-guide「外部调用与外部数据」）。

### 集成（LLM 出口门面与能力登记）

业务模块 `integration/llm/`：模型能力唯一消费面，`ChatClient` 止步此处（G29）；会话与压缩消费官方 Session API，压缩参数与能力登记属留白域、机制件承载，配置经 `app.ai.*` 声明（判据见 spring-guide「官方配置留白收敛」）：

```java
@ConfigurationProperties("app.ai.session.compaction")
public class SessionCompactionProperties {

    /** 压缩触发轮数基线（官方 TurnCountTrigger 入参），可上调不下调。 */
    private int triggerTurns = 20;

    /** 压缩窗口保留轮数基线（官方 WindowCompactionStrategy.lastTurns），可上调不下调。 */
    private int windowTurns = 10;

    /** 压缩摘要所用模型：空=当前会话模型。 */
    private String summaryModel = "";

    public int getTriggerTurns() {
        return triggerTurns;
    }

    public void setTriggerTurns(int triggerTurns) {
        this.triggerTurns = triggerTurns;
    }

    public int getWindowTurns() {
        return windowTurns;
    }

    public void setWindowTurns(int windowTurns) {
        this.windowTurns = windowTurns;
    }

    public String getSummaryModel() {
        return summaryModel;
    }

    public void setSummaryModel(String summaryModel) {
        this.summaryModel = summaryModel;
    }
}
```

```java
@ConfigurationProperties("app.ai.model.capabilities")
public class ModelCapabilityProperties {

    /** 模型能力登记：model → 支持模态闭集（词形对齐官方 Media 媒体族 image/audio/video/document，新增值立法同批）。 */
    private List<ModelCapability> models = new ArrayList<>();

    /** 登记项：上传白名单与出站预检的唯一派生源。 */
    public static class ModelCapability {

        private String model;

        private Set<String> modalities;

        public String getModel() {
            return model;
        }

        public void setModel(String model) {
            this.model = model;
        }

        public Set<String> getModalities() {
            return modalities;
        }

        public void setModalities(Set<String> modalities) {
            this.modalities = modalities;
        }
    }

    public List<ModelCapability> getModels() {
        return models;
    }

    public void setModels(List<ModelCapability> models) {
        this.models = models;
    }
}
```

```java
@Component
public class ModelCapabilityRegistry {

    /** 模态 → 放行 content-type 闭集：机制件代码闭集，随模型网关实测演进、立法同批更新；模型→模态登记在 ModelCapabilityProperties 配置面，两层分工。 */
    private static final Map<String, Set<String>> MODALITY_CONTENT_TYPES = Map.of(
            "document", Set.of("text/plain", "text/markdown", "application/pdf"),
            "image", Set.of("image/png", "image/jpeg", "image/webp"),
            "audio", Set.of("audio/mpeg", "audio/wav"),
            "video", Set.of("video/mp4"));

    private final ModelCapabilityProperties properties;

    public ModelCapabilityRegistry(ModelCapabilityProperties properties) {
        this.properties = properties;
    }

    /** 模型是否登记支持该模态：未登记即不支持（闭集外判否，不猜能力）。 */
    public boolean supports(String model, String modality) {
        return properties.getModels().stream()
                .filter(capability -> capability.getModel().equals(model))
                .findFirst()
                .map(capability -> capability.getModalities().contains(modality))
                .orElse(false);
    }

    /** 放行文件类型闭集：登记模态聚合派生——上传白名单与出站预检唯一消费点。 */
    public Set<String> allowedContentTypes(String model) {
        return properties.getModels().stream()
                .filter(capability -> capability.getModel().equals(model))
                .findFirst()
                .map(capability -> capability.getModalities().stream()
                        .flatMap(modality -> MODALITY_CONTENT_TYPES.getOrDefault(modality, Set.of()).stream())
                        .collect(Collectors.toSet()))
                .orElse(Set.of());
    }
}
```

门面形态：`LlmClient` 会话入口 `declare(String conversationId, String context)`（声明会话上下文——官方形态为会话内 system 消息，每会话一份、覆盖式声明）与 `chat(String conversationId, String message)`（会话对话，历史由官方 Session API 承载、压缩经 `SessionAdvisors` 自动触发——`TurnCountTrigger`/`WindowCompactionStrategy`/`ChatModelSummarizer` 装配，session id 每调用必传，出站按 `ModelCapabilityRegistry` 预检）。`LlmClient` 接线体（ChatClient/SessionAdvisors 装配）随栈内 Spring AI 2.1+ 实测后回填字面——foundation 装配同批，缺口登记不杜撰（sessionCookie 同法）。


## 配置、迁移与测试样板

### application.yml（配置原语形态）

默认值直写、不预写占位符定义环境变量（部署覆盖按宽松绑定规范映射注入）；敏感配置生产走 env 外置，样例值仅本地开发默认：

```yaml
spring:
  application:
    name: user-service
  datasource:
    url: jdbc:postgresql://localhost:5432/app
    username: app
    password: app
  jpa:
    hibernate:
      ddl-auto: none
    open-in-view: false
  messages:
    basename: messages
  flyway:
    enabled: true
server:
  servlet:
    session:
      cookie:
        same-site: lax
        http-only: true
management:
  endpoints:
    web:
      exposure:
        include: health,info
  endpoint:
    health:
      probes:
        enabled: true
logging:
  level:
    root: INFO
```

### Flyway V1（建表形态）

审计列与 `BaseEntity` 对应、唯一索引 `uk_{表}_{列}`、状态受 CHECK 约束；异人群双端 `users`（终端用户）与 `admin_users`（管理面账号）分表（同人群团队工具单 `users` 表并以 `role` 或域内 RBAC 关联区分，不建 `admin_users` 表）：

```sql
CREATE TABLE users (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    username VARCHAR(64) NOT NULL,
    password_hash VARCHAR(100) NOT NULL,
    status VARCHAR(32) NOT NULL,
    version INTEGER NOT NULL DEFAULT 0,
    created_by BIGINT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_by BIGINT,
    updated_at TIMESTAMPTZ,
    CONSTRAINT ck_users_status CHECK (status IN ('ACTIVE', 'ARCHIVED', 'DISABLED'))
);
CREATE UNIQUE INDEX uk_users_username ON users (username);
CREATE TABLE admin_users (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    username VARCHAR(64) NOT NULL,
    password_hash VARCHAR(100) NOT NULL,
    version INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ
);
CREATE UNIQUE INDEX uk_admin_users_username ON admin_users (username);
```

### Flyway V2（RBAC 分化档：权限树与角色）

permissions 为权限点三级树（目录/页面/操作，码 `域:页面:操作` 冒号分层，父 code=子 code 去尾段——树是码的投影不设第二真源，种子链一致性落构建期机检），route_path/label_key/icon_key 承载管理台菜单渲染，展示名走 label_key i18n 键不设 name 列；role_permissions 为纯授予关联（无审计列）：

```sql
CREATE TABLE roles (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    name VARCHAR(64) NOT NULL,
    description VARCHAR(255),
    is_system BOOLEAN NOT NULL DEFAULT false,
    created_by BIGINT,
    created_at TIMESTAMP NOT NULL DEFAULT now(),
    updated_by BIGINT,
    updated_at TIMESTAMP
);
CREATE UNIQUE INDEX uk_roles_name ON roles (name);

CREATE TABLE permissions (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    code VARCHAR(64) NOT NULL,
    parent_code VARCHAR(64),
    node_type VARCHAR(16) NOT NULL,
    sort_order INTEGER NOT NULL DEFAULT 0,
    route_path VARCHAR(128),
    label_key VARCHAR(128),
    icon_key VARCHAR(64),
    created_by BIGINT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_by BIGINT,
    updated_at TIMESTAMPTZ,
    CONSTRAINT ck_permissions_code_format CHECK (code ~ '^[A-Za-z0-9_]+(:[A-Za-z0-9_]+){0,3}$'),
    CONSTRAINT ck_permissions_node_type CHECK (node_type IN ('DIRECTORY', 'PAGE', 'ACTION'))
);
CREATE UNIQUE INDEX uk_permissions_code ON permissions (code);

CREATE TABLE role_permissions (
    role_id BIGINT NOT NULL,
    permission_id BIGINT NOT NULL,
    PRIMARY KEY (role_id, permission_id)
);
ALTER TABLE role_permissions ADD CONSTRAINT fk_role_permissions_role FOREIGN KEY (role_id) REFERENCES roles;
ALTER TABLE role_permissions ADD CONSTRAINT fk_role_permissions_permission FOREIGN KEY (permission_id) REFERENCES permissions;
```

种子形态（结构定义幂等 upsert 随代码发布，无运行时管理入口）：

```sql
insert into permissions (code, parent_code, node_type, sort_order, route_path, label_key, created_at, updated_at)
values ('server', null, 'DIRECTORY', 2, null, 'permission.server.label', localtimestamp, localtimestamp)
on conflict (code) do nothing;

insert into permissions (code, parent_code, node_type, sort_order, route_path, label_key, created_at, updated_at)
values ('server:list', 'server', 'PAGE', 1, '/servers', 'permission.serverList.label', localtimestamp, localtimestamp)
on conflict (code) do nothing;

insert into permissions (code, parent_code, node_type, sort_order, label_key, created_at, updated_at)
values ('server:list:update', 'server:list', 'ACTION', 1, 'permission.serverListUpdate.label', localtimestamp, localtimestamp)
on conflict (code) do nothing;

insert into roles (name, description, is_system, created_at, updated_at)
values ('ADMIN', '管理员', true, localtimestamp, localtimestamp)
on conflict (name) do update set updated_at = localtimestamp;
```

### Flyway V3（开放 API 分化档：接入凭据）

条件件：对外提供 API 供第三方程序调用才落（默认不实现，触发判据见 java-guide「角色与权限」分化条款同款）。`api_keys` 为固定机制表——key 本体即主体（`name` 为用途标签），无归属列，归属（应用/接入方）是业务概念随业务另建关联；key 签发格式与存储/验证机制见 spring-guide「认证配置」开放 API 条款（签发格式同 credentials 分级表客户端 API key，服务端只落 SHA-256 哈希，完整 key 只在创建响应出现一次）；`api_keys` 不进迁移种子（key 是运行时签发数据，同迁移脚本不含账号行判据）：

```sql
CREATE TABLE api_keys (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    name VARCHAR(64) NOT NULL,
    key_prefix VARCHAR(16) NOT NULL,
    key_hash CHAR(64) NOT NULL,
    status VARCHAR(16) NOT NULL DEFAULT 'ACTIVE',
    last_used_at TIMESTAMP,
    expires_at TIMESTAMP,
    created_by BIGINT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_by BIGINT,
    updated_at TIMESTAMPTZ,
    CONSTRAINT ck_api_keys_status CHECK (status IN ('ACTIVE', 'REVOKED')),
    CONSTRAINT ck_api_keys_key_hash_format CHECK (key_hash ~ '^[0-9a-f]{64}$')
);
CREATE UNIQUE INDEX uk_api_keys_key_hash ON api_keys (key_hash);
```

### 测试样板

ArchUnit 机检规则单测（规则判据与条款同源，违例即构建失败）：

```java
class LayeredArchitectureTest {

    private static final JavaClasses CLASSES = new ClassFileImporter().importPackages("com.example");

    @Test
    void controllersMustNotDependOnRepositories() {
        noClasses().that().areAnnotatedWith(RestController.class)
            .should().dependOnClassesThat().areAssignableTo(JpaRepository.class)
            .check(CLASSES);
    }
}
```

集成测试（Testcontainers 真库 + MockMvc 断言包络三段：HTTP 状态、包络 code、业务字段）：

```java
@SpringBootTest
@AutoConfigureMockMvc
@Testcontainers
class UserApiIntegrationTest {

    @Container
    @ServiceConnection
    static PostgreSQLContainer<?> postgres = new PostgreSQLContainer<>("postgres:17-alpine");

    @Autowired
    MockMvc mockMvc;

    @Test
    void listReturnsEnvelopeAndItems() throws Exception {
        mockMvc.perform(get("/api/v1/users").param("pageNumber", "1").param("pageSize", "20"))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.code").value(100000))
            .andExpect(jsonPath("$.data.items").isArray());
    }
}
```

边界：本文件是 `-common` 机制固定件的字面定义；行为判据与条款解释见 [java-guide.md](java-guide.md) 与 [spring-guide.md](spring-guide.md)，骨架符合度机检见 `scripts/backend-checks/`。
