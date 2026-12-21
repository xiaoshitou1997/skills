# Spring Boot 框架条款

项目实际使用 Spring Boot 时并读本文件；通用条款见 [java-guide.md](java-guide.md)。与项目已确立基线冲突时以项目为准。

## 事务

- `@Transactional` 置于 Service 真实业务边界，明确事务的传播、隔离与 checked exception 回滚语义；业务方法抛 checked 异常且要求回滚事务时指定 `rollbackFor`（如 `rollbackFor = Exception.class`；Spring 默认仅回滚 `RuntimeException` 与 `Error`），不模板式声明。查询型方法（list/get/export 一类只读场景）标 `@Transactional(readOnly = true)`——驱动层优化并防护误写；写方法不标 readOnly。
- 理解 Spring 代理与自调用问题：同类内部调用不经代理，事务等注解不生效；不在长事务中执行远程 HTTP 请求或慢操作。

## Web 与校验

- 信任边界：浏览器、App、脚本、内部调用方、回调、消息和导入文件的输入均不可信；前端限制只用于交互体验，不能替代后端校验、认证或授权。各入口在解析与使用前独立检查来源、结构和约束；可信签名或认证只证明来源，不证明数据合法或已获业务授权。
- 同一字段的必填、长度、取值域、唯一性在数据库约束、后端校验、前端校验三处对应落地且口径一致，后端契约为权威口径；后端做拆分、加密、派生等字段变换时在契约记录变换前后映射，前端与库层对变换后字段建模。变更字段口径时，三层约束与对应测试同变更提交。
- HTTP 入口按接口契约约束必填、类型、长度、范围、集合数量及允许值；请求体 DTO 用 Bean Validation，Controller 的 `@RequestBody` 参数加 `@Valid`，嵌套对象与容器元素自身带约束注解时加 `@Valid`，并分别声明非空和数量上限。路径、查询、表单与文件等入口也须生效；方法参数校验按项目 Spring 版本配置并用实际请求验证。请求体及上传大小在网关或服务器配置上限，具体值按项目契约确定；长度上限与数据库列容量一致（载体 @Size ≤ 实体 @Column length ≤ 迁移 VARCHAR，判据见 mv-integration-engineering api-contract「RESTful 端点形态」容量一致性句）。
- 基础校验（必填、类型、长度、范围、格式、集合数量及允许值）一律以 Bean Validation 约束注解声明，不手写等价判断；携带约束注解的参数必须声明 `message` 且无豁免，messageKey 格式 `validation.{entity}.{field}.{constraint}`（如 `validation.user.username.notBlank`），实体、字段、约束三段缺一不可，`param.invalid` 一类不落到具体字段与约束的笼统键禁止；不依赖内置默认英文文案；键随双语资源同批补齐，Validator 经 `LocalValidatorFactoryBean` 接入项目 `MessageSource` 按请求 locale 解析，字段级明细即该键的渲染结果；键译文按「国际化」错误响应双层条款的可定位判据执行，禁止「参数异常」「输入有误」「格式不正确」一类不定位字段与原因的通用提示。
- Service 层在真实事务边界检查跨字段关系、业务状态、资源归属及操作权限，不重复基础校验——必填、长度、格式、范围已在入口经 Bean Validation 完成，方法体内手写等价判断即违规；基础校验在各自入口触发（HTTP 经 `@Valid`，MQ 消费与内部方法调用经 `@Validated` 方法级约束或 `Validator` 显式执行）。从已认证安全上下文取得主体和租户，以服务端记录或可信配置确定价格、权限、状态等敏感事实，不以客户端提交值作最终依据。涉及并发的余额、库存、唯一性等不变量用数据库约束、条件更新或锁保证，不能只依赖先查后写。

示例（数值仅演示；已引入 Jakarta Bean Validation 实现，Validator 经 `LocalValidatorFactoryBean` 接入 `MessageSource`，统一错误处理随项目统一包络与错误码骨架配置）。载体落 `request/` 与 `response/` 包，入口落 `controller/` 包：

```java
package shop.orderservice.request;

@Data
public class CreateOrderReq {

    @NotNull(message = "{validation.order.productId.notNull}")
    @Positive(message = "{validation.order.productId.positive}")
    private Long productId;

    @NotNull(message = "{validation.order.quantity.notNull}")
    @Min(value = 1, message = "{validation.order.quantity.min}")
    @Max(value = 100, message = "{validation.order.quantity.max}")
    private Integer quantity;

    @NotEmpty(message = "{validation.order.lines.notEmpty}")
    @Size(max = 20, message = "{validation.order.lines.size}")
    private List<@NotNull(message = "{validation.order.lines.notNull}") @Valid OrderLine> lines;
}

@Data
public class OrderLine {

    @NotBlank(message = "{validation.orderLine.sku.notBlank}") @Size(max = 64, message = "{validation.orderLine.sku.size}") private String sku;
}
```

```java
package shop.orderservice.response;

public record CreateOrderResp(Long orderId) {
}
```

```java
package shop.orderservice.controller;

@PostMapping("/orders")
public Result<CreateOrderResp> create(@Valid @RequestBody CreateOrderReq createOrderReq) {
    return Result.success(orderService.create(createOrderReq));
}
```

示例中的 `quantity` 与 `lines` 上限须替换为实际业务契约；Service 仍须确认商品可售、库存、服务端价格和主体是否有权操作。DTO 注解不会自动保护 MQ 消费、内部方法调用等其他入口，须在对应入口显式触发等价校验。
- 用户可见文案统一维护在 `messages*.properties`，经 MessageSource 或错误文案键（`ErrorCode.getMessage()`）获取；国际化细则见下方「国际化」。
- 路由用绑定具体 HTTP 方法的注解（`@GetMapping`、`@PostMapping` 等），不用未指定方法的 `@RequestMapping`。
- 响应按统一包络返回（基线类名 `Result`，`code`/`message`/`data`，项目既有包络连同类名优先）：成功路径 Controller 方法签名显式返回 `Result<XxxResp>`（或 `Result<Void>`），以静态工厂 `Result.success(data)` 装配，HTTP 状态固定 200，不手工构造 `ResponseEntity`；禁止 `ResponseBodyAdvice` 一类自动包络装配机制（`ResultEnvelopeAdvice` 类方案）——接口签名必须与真实响应结构一致，自动包装让 Controller 签名说谎，误导调用方、文档与联调；确需自定义响应头或流式输出的特殊场景按「用户明确需求 → 本规范」偏离链记录理由；业务失败以异常表达——`throw new ServiceException(...)`，由全局异常处理器统一映射为真实 HTTP 状态与包络错误结构。`Result` 定型：泛型 `Result<T>`，`code` 为 Integer——成功即 `CommonErrorCodeEnum.COMMON_SUCCESS`（`HttpStatus.OK`、`100000`，占通用域 100 的 000 号，成功也走六位错误码空间不留例外）、成功 `message` 固定 `"success"`（协议字面量，不参与 i18n），工厂闭集 `success()`（空包络）/`success(data)` 供 Controller 显式调用、`fail(ErrorCode, String message)`（message 由全局异常处理器按 locale 渲染后传入）仅全局异常处理器调用，`isSuccess()` 按 code 判定；骨架字面定义见 [common-skeleton.md](common-skeleton.md)。
- 错误码契约 Spring 定型：`ErrorCode` 继承 `Localizable` 获得 `getLocaleKey()` 键基座（接口内按 `error.{枚举语义名}.{取值}` 派生），自声明成员 `HttpStatus getStatus()`（类型 `org.springframework.http.HttpStatus`，不以 int/String 承载）、`int getCode()`（6 位数字：高三位业务域、低三位域内错误号，域分配表人工维护、与枚举常量名无派生关系，判据同 mv-integration-engineering api-contract「错误码编号公式」三元分离条款）、`String getMessage()`（默认方法组合 `getLocaleKey()` + `.message` 为完整错误文案键，不参与构造函数，各枚举不存文案键）；各模块 `XxxErrorCodeEnum` 实现该接口，`-common` 模块提供 `CommonErrorCodeEnum` 承载无业务归属错误码，全集（常量、code、HTTP 状态与场景）以 mv-integration-engineering api-contract「错误码编号公式」通用错误域目录为唯一全文源。
- HTTP 状态取值一律用标准定义，不自定义：接口成员与 `ResponseEntity` 路径用 `org.springframework.http.HttpStatus` 枚举常量，过滤器等 servlet 层直写响应状态用 `jakarta.servlet.http.HttpServletResponse` 的 `SC_*` 常量；不另造状态数值、常量或枚举。
- 全局异常处理器（类名 `GlobalExceptionHandler`，`@RestControllerAdvice`，落 `-common` 模块 `web/` 包）统一映射 `ServiceException`：HTTP 状态取 `getStatus()`，包络 `code` 取 `getCode()`，`message` 按 `getMessage()`（`getLocaleKey()` 基座组合 `.message` 属性段的完整键）经 `MessageSource` 以请求 locale 渲染、占位符参数取异常携带的 args；路由级异常显式映射——`NoResourceFoundException` 映射 `COMMON_NOT_FOUND`、`HttpRequestMethodNotSupportedException` 映射 `COMMON_METHOD_NOT_ALLOWED`、`HttpMediaTypeNotSupportedException` 映射 `COMMON_UNSUPPORTED_MEDIA_TYPE`、`OptimisticLockingFailureException`（未预判并发修改，判据见 java-guide「数据库与事务」乐观锁条款）映射 `COMMON_CONFLICT`；未捕获的其余异常兜底映射 `COMMON_INTERNAL_ERROR`，响应不带堆栈。
- Bean Validation 入口校验失败（`MethodArgumentNotValidException` 一类）统一映射 `COMMON_PARAM_INVALID`，字段级明细以列表放包络 `data`（每项含字段名与按请求 locale 渲染的提示）；明细提示即约束 `messageKey` 的渲染结果，不在处理器逐字段拼成品句；校验失败必有字段明细，包络 message 与明细成对出现，不以通用提示替代明细。

## 认证配置

- Spring Security 按认证形态配置过滤器链，不按端分段：多用户（本地密码账号或 OIDC）用服务端 session，无浏览器会话的纯 API 服务 STATELESS；端与角色以 RBAC 权限点区分（`@PreAuthorize` 入口层校验）；CSRF 按 API 形态显式决策并记录理由。
- 令牌校验在过滤器层完成，业务代码从安全上下文取当前主体；认证授权异常统一映射公共错误码——未认证映射 `COMMON_UNAUTHORIZED`，会话或令牌过期映射 `COMMON_SESSION_EXPIRED`，入口层功能授权失败（`AccessDeniedException` 一类）映射 `COMMON_FORBIDDEN`；登录端点失败响应统一 `COMMON_LOGIN_FAILED`，不区分账号不存在与凭据错误（口径见 java-guide「认证与会话」）；Service 层资源归属与数据范围失败按业务语义走业务错误码枚举，不统一吞成 `COMMON_FORBIDDEN`。不向客户端泄漏堆栈。认证与会话条款（认证通道、双端隔离、会话）见 java-guide「认证与会话」。
- 密码编码器用 BCrypt（团队基线）；CORS 显式白名单来源，不放开 `*` 与凭据并用的组合；开发期跨域经前端 dev proxy 承担，不为此放宽生产 CORS。
- 浏览器自动携带凭据（session cookie）保护的写入与登出端点须实施 CSRF 防护，并核对 Origin 与 SameSite 策略；仅手工设置 Authorization 头且不接受自动凭据的 API 可评估关闭对应 CSRF 检查，记录适用范围，不因 STATELESS 全局关闭。
- 单管理员工具端：`admin_users` 表种子一个管理员账号（管理面账号独立表，与终端用户表零交集）——同一套认证链与种子机制（启动时从环境变量取 `*_ADMIN_USERNAME` 与 `*_ADMIN_PASSWORD_HASH`，BCrypt 哈希幂等 upsert，编码器 `matches` 做恒定时间比较；字面见骨架 `AdminInitializer`）；不建 `roles`/`permissions`/`role_permissions` 权限表与权限种子。会话模型服务端 session（登出即失效自然成立），不自建令牌认证；CSRF 按 cookie 会话形态显式决策并记录理由；公网可达时登录端点加限流，登录成败经 `AuditService` 审计（判据见 java-guide「审计」；政策见 mv-security-engineering「认证」）；登录端点限流按 java-guide「限流与失败锁定」`RateLimitFilter` 机制（认证类端点必配）。
- 同人群团队工具：不建 `admin_users` 认证域，单身份域、单登录入口、单 `users` 表；管理员是权限更高的用户，管理能力在域内区分——固定二元特权（ADMIN/USER）用 `users.role` 枚举列，出现多角色、细粒度权限矩阵、角色作用域或权限管理界面时升同域 RBAC（`roles`/`permissions`/`role_permissions` 与用户-角色关联，`PermissionResolver` 展开权限码），不另建第二账号域；管理能力与普通用户共用同一登录入口 `/api/v1/sessions` 和会话 cookie（不建独立管理会话），管理端页面路由 `/admin/{页面}`、管理端接口 `/api/v1/admin/{资源}` 按 `hasRole('ADMIN')` 准入，普通用户访问管理接口返回 403；初始管理员落 `users` 表并由 env 注入哈希。用户会话与 CSRF 形态同多用户本地密码账号条款。
- 多用户本地密码账号认证：账号落用户表（唯一用户名、BCrypt 哈希、状态），只存哈希不存明文与可逆加密，经 `PasswordEncoder`（BCrypt）编码与比对；登录走 `AuthenticationManager` + `DaoAuthenticationProvider`（`UserDetailsService` 从用户表装载，禁用状态账号拒绝登录），会话模型服务端 session；注册与改密走用户自服务端点，改密先校验旧密码，改密后当前会话保持有效；密码强度最低限以 Bean Validation 在入口声明；登录端点失败统一 `COMMON_LOGIN_FAILED`，不区分账号不存在与凭据错误；登录端点限流按 java-guide「限流与失败锁定」`RateLimitFilter` 机制（认证类端点必配），登录成败经 `AuditService` 审计（判据见 java-guide「审计」；政策见 mv-security-engineering「认证」）；审计操作人从会话主体解析衔接审计基类。
- SPA 会话与 CSRF 形态：会话资源端点固定——`POST /api/v1/sessions` 登录（方法名 `login`，载体 `LoginReq`）、`DELETE /api/v1/sessions/current` 登出、`GET /api/v1/sessions/current` 会话状态（前端路由守卫的查询端点）、`GET /api/v1/sessions/csrf` 预取 CSRF cookie（返回 204，处理器参数注入 `CsrfToken` 触发签发）；四端点由 `-common` 固定 `SessionsController` 提供，服务装配 `AuthenticationManager` 即得，不自行实现控制器；异人群双端与单管理员工具端的管理端会话端点在 `/api/v1/admin/sessions` 前缀下同构提供（管理端登录 `POST /api/v1/admin/sessions`），同人群团队工具不设独立管理会话、登录走 `/api/v1/sessions`；管理端页面路由统一 `/admin/{页面}`、管理端接口统一 `/api/v1/admin/{资源}`，不与用户面共用管理路由；CSRF 用 `CookieCsrfTokenRepository.withHttpOnlyFalse()` 并显式配 `CsrfTokenRequestAttributeHandler`——SPA 从 cookie 读原值直作 `X-XSRF-TOKEN` 头，默认 Xor 处理器对 cookie 原值校验不过即 403；非浏览器调用面（服务账号 Basic、内部契约路径）豁免 CSRF 并保留 Basic 认证；会话 cookie 显式声明 `SameSite=Lax` 与 `HttpOnly`。
- 多用户系统 OIDC 联邦认证（本地密码账号为默认通道，OIDC 按项目需求加配或并存，原则与完整形态四项见 java-guide「认证与会话」）：`spring-boot-starter-oauth2-client` 对接项目已确认的 IdP，登录走授权码流程（`oauth2Login()`；公共客户端框架自动 PKCE，机密客户端按 IdP 能力启用并记录）；ID Token 校验由框架完成，不自研解析；登出配 `OidcClientInitiatedLogoutSuccessHandler` 跳 IdP `end_session_endpoint` 并失效本地 session；令牌过期经 refresh 或重新授权，过期令牌按未认证处理；身份经 `OAuth2UserService` 把 claims 映射本地用户与角色，`AuditorAware` 从 OIDC 主体解析操作人衔接审计基类；会话模型服务端 session，过滤器链按端分段沿用本节既有条款。
- 分化档下权限点是 RBAC 的唯一判定单元（异人群双端落管理端，同人群团队工具落同一身份域内），授权判定只认权限点、不做用户与权限直接绑定：权限点码无 Java 枚举——码唯一真源是版本化种子，一个权限点 = 一个可授权操作语义（`user:manage`、`order:export` 一类），authority 值即权限码；判定集中在入口层——`@PreAuthorize("hasAuthority('user:manage')")` 以种子码字面串 exact-match 挂 Controller 方法、溯源落构建期机检（判定字面串必须存在于权限树种子码集，判据见 java-guide「角色与权限」），Service 层不重复鉴权、只做数据范围过滤（「只看自己的数据」属业务规则，不属 RBAC）；前端无权限不渲染入口仅为体验优化，权限真源在后端；鉴权失败映射：未认证 `COMMON_UNAUTHORIZED`、越权 `COMMON_FORBIDDEN`、会话过期 `COMMON_SESSION_EXPIRED`。
- 有后台项目的初始管理员：`ApplicationRunner` 在 Flyway 迁移完成后按 env 幂等 upsert 管理员账号与角色授予（env 为准，每次启动对齐；env 未配置且账号缺失时抛出明确错误终止启动，日志记 created/updated/skipped 不记凭据值）——口令以 BCrypt 哈希形态注入（部署侧离线生成，cost ≥10，passphrase 级口令），不注入明文，启动校验哈希形态（`$2` 前缀），误配明文拒绝启动。种子脚本只含权限点、菜单、字典与内置角色定义，不含任何账号行。种子用户（交付即需可用账号的初始业务账号）用播种式：同一初始化器按 env 批量幂等 upsert 种子账号（口令哈希形态同款注入，判据见 java-guide「认证与会话」），不设 setup 向导与一次性初始化端点。
- 开放 API 接入凭据（条件件：对外提供 API 供第三方程序调用才落，分化默认不实现；表 DDL 见骨架「Flyway V3」）：key 签发格式同 credentials 分级表客户端 API key（`sk-` + base64url(32B)，SecureRandom 生成），完整 key 只在创建响应出现一次，服务端只落 SHA-256 哈希——哈希算法选择=熵判据：key 是 256 位高熵随机值穷举物理不可行，快哈希直存即最优（BCrypt 慢散列为低熵口令设计，套 API key 丢索引查找；HMAC pepper 高熵下零增益反添凭据管理面）；此后所有接口只见 key_prefix+掩码不可找回，丢了吊销重建。验证读 `Authorization: Bearer`（RFC 7235 凭据载体 + RFC 6750 持有语义，全平台一致——不用 `X-API-Key` 自定义头（非标准）与查询参数（URL 进日志/代理/Referer 链路即泄漏），401 响应带 `WWW-Authenticate: Bearer` 标准质询头），SHA-256(呈交值) 走 `key_hash` 唯一索引查，`ACTIVE` 且未过期即通过并更新 `last_used_at`；失败统一 401 + 统一错误码（401=RFC 7235 凭据无效域；不区分不存在/已吊销/过期/格式错——细分诊断由管理台 key 状态展示承载，403 是已认证-无权形态不用于此）。`expires_at` 可空（寿命是签发策略不是结构约束，null=不过期）；轮换=新建+吊销旧（衔接 credentials 分级表 90 天轮换政策），吊销只改 `status` 不删行（签发事实保留审计）；日志与审计不落完整 key（日志不记凭据值判据同款）。表固定无归属列——key 本体即主体（name 为用途标签），归属（应用/接入方）是业务概念随业务另建关联；api_keys 不进迁移种子（key 是运行时签发数据，同迁移脚本不含账号行判据）。限流、配额与开放 API 审计政策见 mv-security-engineering。

## 外部 HTTP 调用

- Spring 应用统一用 RestClient（团队基线），复用项目 Jackson 转换器与既有拦截器；RestTemplate 已是维护模式，不用于新代码；WebClient 仅响应式栈。
- 外部 HTTP 调用（第三方平台、外部系统）优先声明式（Spring HTTP Interface）：接口方法标 `@HttpExchange` 系注解（`@GetExchange`、`@PostExchange` 等），`HttpServiceProxyFactory` 配 `RestClientAdapter` 生成实现，引擎仍是 RestClient；不引 Retrofit。微服务间调用不在单体规范范围，不走本条款。
- 仅当必须编程实现时用编程式 RestClient：动态 URL、运行时才能确定请求形态的调用（如通用网关转发）等固定接口签名覆盖不了的场景。
- 对接第三方平台按平台一个出口门面（`${系统词}Client`，判据见 java-guide「外部调用与外部数据」集成出口门面条款）；签名、公共头、错误码归一等公共逻辑放 RestClient 拦截器（`ClientHttpRequestInterceptor`），不写进业务方法。
- 非 Spring 场景用 JDK 原生 HttpClient（`java.net.http.HttpClient`）。

## 国际化

- 国际化是系统基本要求，不是可选项：任意系统最低支持双语——`zh-CN`（默认）与 `en-US`，从第一个对外接口起落地，不接受「先中文、后补英文」。
- 工程文案不参与 i18n：日志文案一律英文——日志面向统一检索、聚合与跨语言排障，不按请求 locale 渲染；业务代码零注释（判据见 java-guide「常量、控制语句与注释」）；i18n 的对象是「出系统边界给人看」的文案（接口响应、页面、通知、导出），判据见下方生成方条款。
- 请求语言解析：按 `Accept-Language`（或项目既定的 locale 载体）解析目标 locale，用户手动切换语言时以项目定义的覆盖载体（自定义 header 或参数）优先，解析失败回落 `zh-CN`；locale 一经解析，本次请求的全部用户可见输出（响应文案、错误 message、导出与通知内容）使用同一语言，不混排。
- 生成方判据：谁生成语义，谁负责翻译。前端界面文案由前端国际化；系统生成并在响应或载荷中输出的描述性文案（原因、备注、审批意见模板、通知、导出内容）由后端在生成时刻按目标 locale 输出译文，不以 messageKey 交前端二次翻译——这些文案会被持久化、异步消费或送出系统边界，生成时不翻译就没有可靠的翻译时机。
- 持久化形态：可能入库的系统生成文案（原因、备注、审计描述）落库存语义结构而非译文——`messageKey` + args；`remark`、`description`、`reason` 一类描述字段由系统写入时必须存 messageKey + args，不以任何语种的成品文案入库，出库展示按请求 locale 渲染（见下方渲染时机条款）；args 只装数据值（名称、单号、数量）与枚举型子原因（子原因同样 key 化），用户自由输入的原文属于数据，原样直存，不作为 i18n 对象。系统生成文案的 messageKey 一律挂枚举常量派生（判据见 java-guide「枚举与类型安全」），不以裸字符串键入库。
- 渲染时机：库内存 key，出库必渲染——接口默认按请求 locale 渲染为译文返回（前端原样展示），导出、邮件、第三方推送在后端渲染成目标语言；项目声明需要客户端即时切换语言时，接口改返 `{key, args}` 由前端渲染。
- key 生命周期：key 只增不改语义，废弃 key 的译文长期保留，保证历史数据始终可渲染；仅审计强需求场景（要求留存「当时呈现的原话」）额外增加生成时快照字段并标注其 locale。
- 错误响应双层：`code` 是契约，前端可映射通用文案；系统判定的描述由后端按 locale 渲染为包络 `message`，前端原样展示。错误译文须可定位——说明哪个对象、什么错、怎么改，或同响应携带定位明细（字段级明细、requestId）；「参数异常」「操作失败」「请求失败」一类两样皆无的通用提示禁止。
- 载体：语言资源一律 `messages_zh_CN.properties` / `messages_en_US.properties`，与代码同源同审同回滚，不用数据库表存语言资源——表内改文案绕过审查与回滚、缺 key 无法静态发现。文案变更主语是运营的活动类内容属于内容数据，走内容管理方案，不冒充语言资源。
- 放置判据：语言资源由可运行 `-service` 模块持有——单入口一对，按域切每服务一对、只装本服务渲染的 key；`-common`、`-api` 等库模块不携带 properties 文件——跨 jar 同名 basename 只有一个生效、另一个静默丢失（缺 key 不报错），公共库聚合全域 key 亦构成所有权错位；公共骨架键（`COMMON_*` 一类）的文案随各服务文件维护，齐备性按完整性条款逐服务核对。key 命名空间全局统一：键语法全域四段 `{类别前缀}.{语义名}.{取值}.{属性}`，类别前缀与机制一一对应——前缀的唯一职能是把键路由到机制，同机制的第二前缀路由结果完全重合、纯冗余；现有四个：`dict.` 对应 `Localizable` 家族（值域展示名与文案枚举）、`error.` 对应 `ErrorCode` 家族（错误文案）、`validation.` 对应 Bean Validation 注解家族（校验文案，结构 `{entity}.{field}.{constraint}`）、`audit.` 对应审计事实描述家族（`AuditActionEnum` 基座+result 机械派生，判据见 java-guide「审计」），新前缀仅当出现新机制（新承载接口或新渲染路径）；末段必为属性段且无隐式默认——错误与系统文案默认属性 `message`、值域展示名 `label`，附加槽位取全域统一属性词表（`message`/`label`/`desc`/`hint` 闭集，判据见 java-guide「枚举与类型安全」属性词表）；前三段是枚举派生的键基座（validation 除外）；模块信息全 key 只出现一次，不随文件拆分分家。
- **枚举与数据字典**：枚举展示名是语言资源，走 key 化 properties（如 `dict.order-status.pending.label`，基座加属性段派生判据见 java-guide「枚举与类型安全」）随代码维护；数据字典表中运营维护的业务配置值属于数据，名称列需要多语言时用多语言列或关联语言资源，按内容管理处理，与「语言资源不进库」不冲突。
- 格式化与时区：日期、数字、货币按目标 locale 格式化（`DateTimeFormatter`/`NumberFormat` with locale），不硬编码格式模板；时间戳存储一律 UTC 或带时区，展示按目标受众 locale 与项目声明的展示时区换算，不存本地化字符串。复数等语法形态用 `MessageFormat`/ICU 机制表达，不靠拼接句子实现单复数。
- 命令式渲染入口：业务代码渲染文案统一经 `MessageSourceAccessor`（`I18nConfig` 装配），`getMessage(key)`/`getMessage(key, args)` 内部按 `LocaleContextHolder` 解析 locale，不直接注入 `MessageSource` 手取 locale；`getMessage` 的合法调用点仅机制层——全局异常处理器、字典端点渲染、通知与导出文案组装、认证出口渲染（入口点与拒绝处理器），业务散点大面积出现即文案未归位信号（应归位错误/校验/字典三条通道）。
- 完整性：新增 messageKey 必须双语文件同批补齐；错误码枚举关联的 messageKey 双语齐备纳入项目检查；前端文案硬编码由 lint 机器拦截（frontend-guide「构建期机检」）。运行期缺键不掩盖——`MessageSource` 不开启 `useCodeAsDefaultMessage`，缺键即抛异常由全局异常处理器兜底；构建期双语齐备检查是主防线，运行期 fail-fast 防漏网键带病进生产。

## 配置绑定与多环境

- 配置文件优先 YAML（`application.yml`、`application-{profile}.yml`）；每个新增配置项必须先在配置文件定义，不在代码里散落。
- 业务自定义配置用 `@ConfigurationProperties` 类型化绑定并按业务域拆分，不合并为单一巨量配置类，载体落业务模块 `config/`（`-common` 是无业务语义横切骨架，属性载体不进 `-common`）；key 用 kebab-case（如 `app.cache.expire-minutes`）。属性载体只自定义 Spring 生态无官方实现的设施——Spring Boot/官方 starter 已带属性绑定的（mail 的 `spring.mail.*`、LLM 经 spring-ai-starter 的 `spring.ai.openai.*`）直接用官方前缀，不自建同名载体、不复制官方字段；自定义判据生态空白成立时载体名随设施词：业务设施词随项目取词（`SmsProperties`/`app.sms` 按需设立），协议锚定的设施按官方装配定属性空间——对象存储统一 S3 协议，客户端走 spring-cloud-aws starter：`S3Client` bean 与 `spring.cloud.aws.s3.*` 属性由 starter 官方装配绑定，官方绑定存在、生态空白不成立，不自建属性载体；供应商与端点差异（MinIO/RustFS/公有云 S3 兼容端点）全部走配置吸收，不按供应商分载体、不设第二套属性类。
- **官方配置留白收敛**：官方客户端在栈而语义无官方承载的（模型能力登记、压缩参数声明一类留白域），由本方机制件承载——留白判定以官方 GA 文档实查为前提（版本与属性清单核对，不凭印象立留白条款）；声明收敛一处，增强配置前缀=官方前缀根替换（`spring`→`app`、树形同构：官方 `spring.ai.session.*` 对本方 `app.ai.session.*`——本方配置即官方配置的增强形态），官方无祖先设施的留白语义才走本方机制件词（生态空白判据既有分支）；机制件内部委托官方客户端，业务调用点零感知；官方承载（API 或属性）出现同语义时机制件只留装配、声明切回官方原位。留白语义散写进业务调用点、散建第二套属性载体即违例。
- 环境变量覆盖默认经宽松绑定生效：环境变量名由 key 机械可导——点与连字符都转下划线、整体转大写（`app.mail.host` → `APP_MAIL_HOST`、`spring.ai.openai.api-key` → `SPRING_AI_OPENAI_API_KEY`、`cache-expire-minutes` → `CACHE_EXPIRE_MINUTES`）；配置文件只写默认值原语（`host: 127.0.0.1`），部署覆盖直接注入对应环境变量，不预写 `${ENV:default}` 占位符定义环境变量——自造前缀的占位符（`CUSTOM_REDIS_HOST` 映射不到 `spring.data.redis.host`）是与宽松绑定并存的第二套命名，不设立；环境变量不用与文件拼写一致的小写变体。
- 禁止 `@Value` 注入配置；代码（字段初始化、构造器默认参）不定义配置默认值。
- 优雅停机基线：`server.shutdown=graceful`——in-flight 请求处理完成后才退出，强杀即截断响应；shutdown 每阶段超时默认 30 秒，交付侧停机宽限期（k8s `terminationGracePeriodSeconds`、compose `stop_grace_period`）须大于该窗口。

## 系统设置与用户偏好

- 运行期可改的业务配置分两级承载，判据是改动影响谁的视野：全站生效的进平台设置——`system_setting` 表一行一份、强类型字段即设置项，管理员经权限点修改；仅本人生效的进用户偏好——`user_preference` 表每用户一行、同样强类型，本人修改。两类都不做行式 key-value 表（字符串值 + 各处解析是值类型漂移的第二套机制，变体配置「值类型异构即类型化建模」判据同理）；加设置项走 Flyway 迁移与前后端同批演进。三类不进这两张表：环境配置（连接、凭据、外部地址，走配置文件与环境注入）、字典（固定值域全集，走字典端点）、纯界面偏好（theme/locale 三态，localStorage 本机真源，不随账号漫游）。
- 配置对前端的可见性当且仅当它运行期可改：前端消费的业务配置只走设置与偏好端点，yml/properties 部署配置对前端不可见，后端不开配置透传端点（把部署配置吐给前端的通道即违例）。同一配置前后端都要消费的（上传大小上限一类）进库做系统设置、后端读库生效，单一真源；框架在请求进入业务代码前强制的那层是部署期硬顶、留在 yml（`spring.servlet.multipart.max-file-size`），系统设置只存业务限额并校验 ≤ 硬顶，前端展示业务限额。
- 平台设置端点：`GET /api/system/settings` 返回 `GetSystemSettingResp`；`PUT /api/system/settings` 全量提交 `UpdateSystemSettingReq`（设置页可分节展示，载荷恒全量，不设分组局部更新端点），返回 `Result<Void>`（回显靠 GET，写操作回显条款同源）；入口 `@PreAuthorize("hasAuthority('system:setting:update')")`，权限码走冒号链（页面码 `system:setting` + ACTION `update`）。凭据永不进设置表；确需对外公开的子集（站点名给用户端展示）另立公开 GET 端点只回公开字段，不开管理端全量端点。设置读路径默认直查库；用户端高频消费（站点名每页展示一类）才加 `@Cacheable` 并在更新时失效（分化条件件）。
- 用户偏好端点：`GET/PUT /api/me/preferences`，载体 `GetUserPreferenceResp`/`UpdateUserPreferenceReq`——`me` 寻址别名语义自带「只能操作自己」，控制器无 id 参数可传，越权防护是机械形态而非逐处校验清单（me 形态见 mv-integration-engineering api-contract「RESTful 端点形态」RESTful 条款）；登录即权、不设权限点——RBAC 不进本人偏好层；校验键四段 `validation.userPreference.{field}.{constraint}`，更新 `Result<Void>`；前端 query key 带主体作用域（`['me','preference']`），登出与账号切换清理按 vite-spa-guide 数据获取条款。

## JPA 数据访问

JPA 为团队持久层基线，新项目与新模块默认采用；通用数据访问条款见 java-guide「数据库与事务」。

- 审计字段统一定义到 `@MappedSuperclass` 基类 `BaseEntity`：≥2 个实体携带同一组审计字段（`created_at`、`updated_at`、`created_by`、`updated_by`，字段集按 java-guide「数据库与事务」基线）时，字段集中到该基类声明，业务实体继承取得，不在各实体重复声明；基类挂 `@EntityListeners(AuditingEntityListener.class)`，字段用 `@CreatedDate`、`@LastModifiedDate`、`@CreatedBy`、`@LastModifiedBy` 标注，配置类加 `@EnableJpaAuditing` 启用，操作人经 `AuditorAware` Bean 从当前认证上下文解析，不在业务代码逐实体手写填充。
- 枚举持久化用 `@Enumerated(EnumType.STRING)` 保证存储值可读；同一项目不混用映射方案；映射变更涉及历史数据与兼容性，作为独立迁移评估。
- Repository 方法名用 Spring Data 派生动词（`findBy`/`existsBy`/`countBy`/`deleteBy`），两个以内条件用派生查询；条件更多、需投影或联表的查询改 `@Query` JPQL，`nativeQuery = true` 仅 JPQL 表达不了时使用并在交付说明记录理由；单行返回用 `Optional<T>`。
- 查询按需取字段：列表与报表场景用投影（DTO projection）替代实体全字段查询，即 `SELECT *` 的同等约束。
- 关联加载显式化：需要关联数据时用 fetch join 或 `@EntityGraph` 明确获取路径，默认保持懒加载，避免在事务外触发懒加载异常；此为默认行为，可按项目既有取数风格覆盖。
- OSIV 关闭基线：`spring.jpa.open-in-view: false`——OSIV 默认开启让懒加载逃逸出事务边界、数据库连接占用贯穿整个请求渲染期；骨架固定 false，显式配置缺位等同开启形态（Spring 默认 true），有 jpa 配置段的应用必须显式声明。

## 缓存与 Redis

- Redis 接入用 Spring Data Redis，客户端用默认 Lettuce；写入即带过期：字符串经 `opsForValue().set(key, value, Duration)`，集合与结构类写入后用 `expire(key, Duration)` 补齐，不出现无 TTL 写入路径；通用原则见 java-guide「缓存与 Redis」。
- `@Cacheable` 声明式缓存的 TTL 统一在 `RedisCacheManager` 按 cacheName 配置（`RedisCacheConfiguration.entryTtl`），不在调用点散落硬编码时间；方法级不一致的过期需求改用显式模板调用承载。
- **分布式锁统一 Redisson**：分布式锁统一 `RedissonClient`（`redisson-spring-boot-starter` 4.x 官方装配——3.x 线与 Boot 4 不兼容）；锁四判据：等待时间显式（`tryLock(waitTime, ...)`，禁无参 `lock()` 无限等待）、持有形态二选一显式（可预估上限传 `leaseTime`，不可预估用 watchdog 续期形态并在锁点注释声明）、unlock 在 finally 且 `isHeldByCurrentThread()` 判定防误释放、锁键带业务域前缀；不自研 setnx 手写锁、不引第二套分布式锁实现。进程内并发用 JDK 并发原语（`ReentrantLock` 一类），跨进程才进本条款域。

## 健康探测

- 可运行服务暴露 readiness 与 liveness 双探针端点：`application.yml` 显式设置 `management.endpoint.health.probes.enabled: true`（部署到 k8s 时自动启用，Compose 等环境必须显式开启），端点为 `/actuator/health/readiness` 与 `/actuator/health/liveness`；`management.endpoints.web.exposure.include` 最小化放开（health 必开，每多开一个端点须写明消费方——探针、监控台或运维脚本，默认不开）。
- 两个端点检查内容分离：liveness 只反映进程内状态（死锁、关键线程停摆），不聚合任何外部依赖——基础设施抖动若进入 liveness 会放大成容器重启风暴；readiness 反映可接流状态，聚合关键依赖（连接池等）检查，失败时摘除流量、恢复后自动回归，不重启进程；可降级的非强依赖（缓存 Redis 等）不进 readiness 聚合，经运行指标与告警观测（告警判据见 mv-reliability-engineering）。
- 自定义 `HealthIndicator` 只做组件可用性判定，不在健康检查里跑慢查询或重逻辑；镜像 HEALTHCHECK 用 `start_period` 覆盖启动期，防止启动中被判死。
- readiness 端点同时是交付门禁探活地址：容器部署 `FF_HEALTH_URL` 指向它，语义与编排映射见 `mv-delivery-engineering` 交付契约「双探针」。

## LLM 集成

- LLM 集成统一使用 Spring AI（团队基线）：对话补全、流式输出、结构化输出（`.entity()` 类型化映射）、Function/Tool Calling、RAG（Embedding、VectorStore、Advisor）等一切模型调用都从 `ChatClient` 起步，不自研 HTTP 客户端直连模型 API，不重复实现其已有的鉴权包络、重试与流式解析；`ChatClient` 消费止步集成出口门面内（integration/llm/ 的 `LlmClient`，判据见 java-guide「外部调用与外部数据」），业务代码经门面消费模型能力。
- 不引入 Spring AI Alibaba（团队基线）；多步编排优先用 Spring AI 自身能力（`ChatClient` 链、Advisor 链、工具调用组合）实现，编排逻辑随业务代码维护，不引入平行编排栈。
- 模型接线统一用 OpenAI 兼容 starter（`spring-ai-starter-model-openai`）指向网关或各家 OpenAI 兼容端点，不引入 provider 专属 starter 或 SDK（如 ollama、dashscope）；换模型只改配置（base-url、model、api-key），不改代码。
- 连接信息（baseUrl、apiKey 等）按「配置绑定与多环境」经配置文件注入，不硬编码；模型与参数随配置切换，不写死在代码。
- 会话与自动压缩消费官方 Session API（Spring AI 2.1+，Session 记忆已替代旧 ChatMemory API）：`SessionService` 事件日志与 `SessionAdvisors` 接线承载、session id 每次调用必传（无默认会话——官方形态防会话串线）；落库走 `JdbcSessionRepository`（`spring-ai-starter-model-session-jdbc`，PostgreSQL 方言）；session 表结构由 Flyway 迁移承载（官方建表 DDL 转写入项目迁移链），官方 `initialize-schema` 不启用——schema 真源唯一是 Flyway（数据库与事务条款同源）。业务经 `LlmClient` 会话入口传会话 id、上下文声明走门面 `declare`——不自建会话记忆机制件，第二套会话记忆实现即设计错误（判据见「官方配置留白收敛」）。
- 压缩参数声明收敛 `SessionCompactionProperties`（`app.ai.session.compaction.*`——官方压缩为代码装配、无属性面，本方声明按根替换镜像承载）：`triggerTurns` 基线 20、`windowTurns` 基线 10、`summaryModel` 空=当前会话模型；参数装配在 `LlmClient` 门面内（官方件 `TurnCountTrigger`/`WindowCompactionStrategy`/`ChatModelSummarizer`），业务调用点零感知。
- 模型能力登记 `ModelCapabilityRegistry` 承载模型→支持模态→放行文件类型闭集映射（登记经 `ModelCapabilityProperties`（`app.ai.model.capabilities`——官方 `spring.ai.model` 空间根替换镜像加叶），模态词形对齐官方 `Media` 媒体族（image/audio/video/document）、不另立枚举）；供模型消费的上传用途白名单从登记派生（与文件上传按用途 content-type 白名单条款合流——用途即模型消费），`LlmClient` 出站按登记预检拦截未登记模态，业务调用点不出现模型型号分支——官方仅有文档级对比矩阵、无运行时登记，登记属留白域。
- 模型响应按外部系统对待：结构校验不过按业务失败处理并记日志，不静默降级。

边界：本文只覆盖 Spring Boot 框架专属条款；Java 通用条款见 [java-guide.md](java-guide.md)，数据库迁移与接口契约真源分别归 mv-database-engineering 与 mv-integration-engineering。
