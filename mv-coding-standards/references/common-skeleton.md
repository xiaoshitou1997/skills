# 通用骨架目录（字面定义）

本文件是**机制固定件的集合**，不是抄写模板：包络、异常、认证出口、会话与字典端点、断言与守卫一类机制代码以固定实现入件，项目直接依赖，**不复制机制源码**——项目里出现第二份相同机制即设计错误。判定法：新代码先过「机制还是业务」二分，机制进固定件、业务留项目；载体与分层样板（文件尾专区）是 AI 生成业务载体与分层代码的形态标准答案，照样板形态填业务字段、不另创形态；固定件的项目差异只以装配或声明表达（如 AuthenticationManager 装配、`DictRegistry.register` 枚举声明），不以复制源码方式特化。骨架字面优先取标杆项目（mockx）已验证实现——mockx 跑通的形态直接入骨架字面，不经第二次设计；立法与骨架同批生效，mockx 对齐状态追踪见 `docs/alignment-mockx.md`。

本文件同时是固定件的**字面定义**——不是判据描述，是逐字可拷贝的代码（供 `-common` 模块按件落位）。行为判据（何时用、如何扩展）见 [java-guide.md](java-guide.md) 与 [spring-guide.md](spring-guide.md) 对应条款。骨架统一形态：载体按可变性分治——需 setter 的可变载体（请求、消息、变体、配置属性）用 `@Data` 类，不可变载体（响应、包络）用 `record`，枚举字段访问器经 `@Getter`，需继承的基类与异常用 `class`。代码零注释，语义由命名承担；示例包根为 `shop`，import 按需补齐。固定件类清单封闭：项目不增删固定件类、不改固定件公共签名与语义（`util/` 纯工具随项目增）；骨架演进即规范修订，改字面与改条款同批生效，项目随同批升级（判据见 java-guide「包与模块分层」）。

## error/

包 `shop.common.error`：

```java
public interface Localizable {
    String getLocaleKey();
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
    COMMON_UPSTREAM_INVALID(HttpStatus.BAD_GATEWAY, 100013);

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
public record GetDictResponse(List<Option> options) {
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
    public GetDictResponse render(String name) {
        Localizable[] values = enums.get(name);
        if (values == null) {
            throw new ServiceException(CommonErrorCodeEnum.COMMON_PARAM_INVALID, name);
        }
        List<Option> options = Arrays.stream(values)
            .map(value -> new Option(((Enum<?>) value).name(),
                messageSourceAccessor.getMessage(value.getLocaleKey() + ".label")))
            .toList();
        return new GetDictResponse(options);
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
dict.user-status.active.label=在职
validation.listUser.username.size=用户名长度不能超过 64 个字符
validation.login.username.notBlank=用户名不能为空
```

```properties
# messages_en_US.properties
error.user.not-found.message=User not found
dict.user-status.active.label=Active
validation.listUser.username.size=Username must be at most 64 characters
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
    public Result<GetDictResponse> dict(@PathVariable String name) {
        return Result.success(dictService.render(name, LocaleContextHolder.getLocale()));
    }
}
```

```java
@RestController
@RequestMapping("/api/v1/sessions")
public class SessionsController {

    private static final Logger log = LoggerFactory.getLogger(SessionsController.class);

    private final AuthenticationManager authenticationManager;
    private final SecurityContextRepository securityContextRepository = new HttpSessionSecurityContextRepository();

    public SessionsController(AuthenticationManager authenticationManager) {
        this.authenticationManager = authenticationManager;
    }

    @GetMapping("/csrf")
    public ResponseEntity<Void> csrf(CsrfToken csrfToken) {
        csrfToken.getToken();
        return ResponseEntity.noContent().build();
    }

    @PostMapping
    public Result<Void> login(@Valid @RequestBody LoginRequest request,
        HttpServletRequest httpRequest, HttpServletResponse httpResponse) {
        try {
            Authentication authentication = authenticationManager.authenticate(
                UsernamePasswordAuthenticationToken.unauthenticated(request.getUsername(),
                    request.getPassword()));
            SecurityContext context = SecurityContextHolder.createEmptyContext();
            context.setAuthentication(authentication);
            SecurityContextHolder.setContext(context);
            securityContextRepository.saveContext(context, httpRequest, httpResponse);
            log.info("login success: {}", request.getUsername());
            return Result.success();
        } catch (AuthenticationException e) {
            log.info("login failed: {}", request.getUsername());
            throw new ServiceException(CommonErrorCodeEnum.COMMON_LOGIN_FAILED);
        }
    }

    @GetMapping("/current")
    public Result<GetSessionResponse> current(Authentication authentication) {
        return Result.success(new GetSessionResponse(authentication.getName()));
    }

    @DeleteMapping("/current")
    public Result<Void> delete(HttpServletRequest request, HttpServletResponse response,
        Authentication authentication) {
        new SecurityContextLogoutHandler().logout(request, response, authentication);
        return Result.success();
    }
}
```

```java
@Data
public class LoginRequest {

    @NotBlank(message = "{validation.login.username.notBlank}")
    private String username;

    @NotBlank(message = "{validation.login.password.notBlank}")
    private String password;
}
```

```java
public record GetSessionResponse(String username) {
}
```

```java
@Data
public class ListResponse<E> {

    private Integer pageNumber;
    private Integer pageSize;
    private Long total;
    private List<E> items = List.of();

    public static <E> ListResponse<E> of(Integer pageNumber, Integer pageSize, long total, List<E> items) {
        ListResponse<E> resp = new ListResponse<>();
        resp.pageNumber = pageNumber;
        resp.pageSize = pageSize;
        resp.total = total;
        resp.items = items == null ? List.of() : List.copyOf(items);
        return resp;
    }

    public static <T, E> ListResponse<E> of(Page<T> page, Function<T, E> mapper) {
        return of(page.getNumber() + 1, page.getSize(), page.getTotalElements(),
            page.getContent().stream().map(mapper).toList());
    }

    public static <E> ListResponse<E> singlePage(List<E> items) {
        int size = items == null ? 0 : items.size();
        return of(1, size, size, items);
    }
}
```

```java
@Data
public class ListRequest {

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

    public RestAccessDeniedHandler(MessageSourceAccessor messageSourceAccessor, ObjectMapper objectMapper) {
        this.messageSourceAccessor = messageSourceAccessor;
        this.objectMapper = objectMapper;
    }

    @Override
    public void handle(HttpServletRequest request, HttpServletResponse response,
        AccessDeniedException accessDeniedException) throws IOException {
        RestAuthenticationEntryPoint.render(response, CommonErrorCodeEnum.COMMON_FORBIDDEN,
            messageSourceAccessor, objectMapper);
    }
}
```

脱敏注解与序列化器，掩码格式按 java-guide 脱敏条款：

```java
@JsonSerialize(using = SensitiveSerializer.class)
@Retention(RetentionPolicy.RUNTIME)
@Target({ElementType.FIELD, ElementType.METHOD})
public @interface Sensitive {
    SensitiveType value();
}
```

```java
public enum SensitiveType {
    PHONE, ID_CARD, NAME, EMAIL, BANK_CARD
}
```

```java
public class SensitiveSerializer extends JsonSerializer<String> implements ContextualSerializer {

    private SensitiveType type;

    public SensitiveSerializer() {
    }

    private SensitiveSerializer(SensitiveType type) {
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

    private static String mask(String value, SensitiveType type) {
        if (value == null || value.length() <= 4) {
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

    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity http,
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

    @Bean
    public AuthenticationManager authenticationManager(UserDetailsService userDetailsService,
        PasswordEncoder passwordEncoder) {
        DaoAuthenticationProvider provider = new DaoAuthenticationProvider();
        provider.setUserDetailsService(userDetailsService);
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
    public AuditorAware<Long> auditorProvider(UserRepository userRepository) {
        return () -> {
            Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
            if (authentication == null || !authentication.isAuthenticated()
                || authentication instanceof AnonymousAuthenticationToken) {
                return Optional.empty();
            }
            return Optional.of(userRepository.findByUsername(authentication.getName())
                .map(UserEntity::getId)
                .orElse(null));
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

列表入参继承基类 `ListRequest`（分页字段、归一 setter 与常量一次声明全继承，业务字段平铺子类），校验键格式 `validation.{载体}.{字段}.{约束}`：

```java
@Data
public class ListUserRequest extends ListRequest {

    @Size(max = 64, message = "{validation.listUser.username.size}") private String username;
}
```

```java
public record CreateUserResponse(Long id) {
}
```

Controller 显式返回 `Result`（自动包络装配机制禁止，判据见 spring-guide「Web 与校验」）：

```java
@PostMapping("/users")
public Result<CreateUserResponse> create(@Valid @RequestBody CreateUserRequest request) {
    return Result.success(userService.create(request));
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

`AbstractJob` 统一异常处理与失败标记（任务执行记录见 mv-design-standards integration-patterns 租约方案），入口写 MDC；触发 cron 值定义在配置文件，不进代码默认值：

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

用户模块样板照抄形态、填业务字段；样板随条款同批演进，演进判据见文件头（优先取标杆项目 mockx 已验证实现）。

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

    @Column(nullable = false, length = 32)
    private String role;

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
public class ListUserRequest extends ListRequest {

    @Size(max = 64, message = "{validation.listUser.username.size}") private String username;
}
```

```java
@Data
public class GetUserResponse {

    private Long id;
    private String username;
    private UserStatusEnum status;
    private Instant createdAt;

    public GetUserResponse(UserEntity user) {
        this.id = user.getId();
        this.username = user.getUsername();
        this.status = user.getStatus();
        this.createdAt = user.getCreatedAt();
    }
}
```

```java
@Data
public class ListUserResponseItem {

    private Long id;
    private String username;
    private Instant createdAt;

    public ListUserResponseItem(UserEntity user) {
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

    public UserController(UserService userService) {
        this.userService = userService;
    }

    @GetMapping
    public Result<ListResponse<ListUserResponseItem>> list(ListUserRequest request) {
        return Result.success(userService.list(request));
    }

    @GetMapping("/{id}")
    public Result<GetUserResponse> get(@PathVariable Long id) {
        return Result.success(userService.get(id));
    }

    @PostMapping
    public Result<CreateUserResponse> create(@Valid @RequestBody CreateUserRequest request) {
        return Result.success(userService.create(request));
    }

    @PutMapping("/{id}")
    public Result<UpdateUserResponse> update(@PathVariable Long id, @Valid @RequestBody UpdateUserRequest request) {
        return Result.success(userService.update(id, request));
    }

    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        userService.delete(id);
        return Result.success();
    }

    @GetMapping("/export")
    public ResponseEntity<byte[]> export() {
        return ResponseEntity.ok()
            .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=users.csv")
            .contentType(MediaType.APPLICATION_OCTET_STREAM)
            .body(userService.export());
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

    public ListResponse<ListUserResponseItem> list(ListUserRequest request) {
        Page<UserEntity> page = userRepository.findByUsernameContaining(request.getUsername(),
            PageRequest.of(request.safePageNumber() - 1, request.safePageSize(),
                Sort.by(Sort.Direction.DESC, "id")));
        return ListResponse.of(page, ListUserResponseItem::new);
    }

    public GetUserResponse get(Long id) {
        UserEntity user = Asserts.notNull(userRepository.findById(id).orElse(null),
            UserErrorCodeEnum.USER_NOT_FOUND, id);
        return new GetUserResponse(user);
    }

    @Transactional
    public CreateUserResponse create(CreateUserRequest request) {
        UserEntity user = new UserEntity();
        user.setUsername(request.getUsername());
        user.setStatus(UserStatusEnum.ACTIVE);
        return new CreateUserResponse(userRepository.save(user).getId());
    }

    @Transactional
    public UpdateUserResponse update(Long id, UpdateUserRequest request) {
        UserEntity user = Asserts.notNull(userRepository.findById(id).orElse(null),
            UserErrorCodeEnum.USER_NOT_FOUND, id);
        user.setUsername(request.getUsername());
        return new UpdateUserResponse(user);
    }

    @Transactional
    public void delete(Long id) {
        UserEntity user = Asserts.notNull(userRepository.findById(id).orElse(null),
            UserErrorCodeEnum.USER_NOT_FOUND, id);
        user.setStatus(UserStatusEnum.ARCHIVED);
    }

    public byte[] export() {
        StringBuilder csv = new StringBuilder("id,username,createdAt\n");
        userRepository.findAll(Sort.by(Sort.Direction.DESC, "id")).forEach(user -> {
            String safeUsername = user.getUsername().replace("\"", "\"\"");
            csv.append(user.getId()).append(",\"").append(safeUsername).append("\",")
                .append(user.getCreatedAt()).append('\n');
        });
        return csv.toString().getBytes(StandardCharsets.UTF_8);
    }
}
```



### 权限点与初始管理员

```java
public enum PermissionEnum {

    USER_MANAGE("user:manage"),
    ORDER_EXPORT("order:export");

    private final String authority;

    PermissionEnum(String authority) {
        this.authority = authority;
    }

    public String getAuthority() {
        return authority;
    }
}
```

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
            .authorities(user.getRole().startsWith("ROLE_") ? user.getRole() : "ROLE_" + user.getRole())
            .build();
    }
}
```

起步档固定角色（如上 `role` 字段）；权限矩阵出现即升分化档：`role` 表 + `role_permission` 关联表 + 权限点枚举，装载时查角色展开全部权限点装配 authorities。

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

    private final UserRepository userRepository;
    private final PasswordEncoder passwordEncoder;
    private final AdminProperties adminProperties;

    public AdminInitializer(UserRepository userRepository, PasswordEncoder passwordEncoder,
        AdminProperties adminProperties) {
        this.userRepository = userRepository;
        this.passwordEncoder = passwordEncoder;
        this.adminProperties = adminProperties;
    }

    @Override
    public void run(ApplicationArguments args) {
        String username = adminProperties.getUsername();
        String passwordHash = adminProperties.getPasswordHash();
        Optional<UserEntity> existing = userRepository.findByUsername(username);
        if (existing.isEmpty() && passwordHash == null) {
            throw new IllegalStateException("admin credentials not configured: set *_ADMIN_USERNAME and *_ADMIN_PASSWORD_HASH");
        }
        if (passwordHash != null && !passwordHash.startsWith("$2")) {
            throw new IllegalStateException("admin password must be a BCrypt hash, plaintext rejected");
        }
        UserEntity user = existing.orElseGet(() -> {
            UserEntity created = new UserEntity();
            created.setRole("ROLE_ADMIN");
            return created;
        });
        user.setUsername(username);
        user.setStatus(UserStatusEnum.ACTIVE);
        if (passwordHash != null) {
            user.setPasswordHash(passwordHash);
        }
        userRepository.save(user);
        log.info("admin bootstrap: {}", existing.isEmpty() ? "created" : "updated");
    }
}
```



### 集成（RestClient 出口门面）

```java
public interface FeishuApi {

    @PostExchange("/im/v1/messages")
    FeishuApiResponse send(@RequestBody FeishuMessageRequest request);
}
```

```java
public record FeishuMessageRequest(String receiveId, String content) {
}
```

```java
@Data
public class FeishuApiResponse {

    private Integer code;
    private String msg;
}
```

```java
@Component
public class FeishuClient {

    private final FeishuApi feishuApi;

    public FeishuClient(FeishuApi feishuApi) {
        this.feishuApi = feishuApi;
    }

    public String sendMessage(String receiveId, String content) {
        FeishuApiResponse response = feishuApi.send(new FeishuMessageRequest(receiveId, content));
        if (response.getCode() != 0) {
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
        RestClient restClient = builder.baseUrl("https://open.feishu.cn").build();
        return HttpServiceProxyFactory.builderFor(RestClientAdapter.create(restClient))
            .build()
            .createClient(FeishuApi.class);
    }
}
```

线格式件（`FeishuMessageRequest`/`FeishuApiResponse`）仅同包消费，包外只见门面与本方命名类型（集成域判据）；HTTP Interface 声明式为默认，编程式 RestClient 仅声明式不可达时使用。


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

审计列与 `BaseEntity` 对应、唯一索引 `uk_{表}_{列}`、状态与角色受 CHECK 约束：

```sql
CREATE TABLE users (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    username VARCHAR(64) NOT NULL,
    password_hash VARCHAR(100) NOT NULL,
    status VARCHAR(32) NOT NULL,
    role VARCHAR(32) NOT NULL,
    version INTEGER NOT NULL DEFAULT 0,
    created_by BIGINT,
    created_at TIMESTAMP NOT NULL DEFAULT now(),
    updated_by BIGINT,
    updated_at TIMESTAMP,
    CONSTRAINT ck_users_status CHECK (status IN ('ACTIVE', 'ARCHIVED', 'DISABLED'))
);
CREATE UNIQUE INDEX uk_users_username ON users (username);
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
