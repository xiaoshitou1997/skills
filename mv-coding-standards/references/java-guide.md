# Java 后端编码指南

框架中立主体，承载 Java 后端通用工程条款（团队 Java 后端基线为 Spring Boot，基线见 mv-design-standards）。使用 Spring Boot 时并读 [spring-guide.md](spring-guide.md)（含 JPA 数据访问条款）。

## 目录

- 包与模块分层
- 代码与命名
- 常量、控制语句与注释
- 集合与并发
- API 与错误
- 角色与权限
- 枚举与类型安全
- 接口契约与文档交付
- 异步任务与后台作业
- 外部调用与外部数据
- 数据库与事务
- 测试
- 配置与运行期约束
- 交付自查清单

## 包与模块分层

在已有项目约定不冲突时，模块命名与分层按本节规则。

### 模块命名

模块名 = `<项目>-[切片词]-<后缀>`，后缀取自固定闭集，不造集合外后缀：

| 后缀 | 语义 | 形态与拆分判据 |
|---|---|---|
| `-common` | 公共异常、常量、工具 | 库；必建——统一包络、错误码契约（`ErrorCode`、`ServiceException`、`CommonErrorCodeEnum`）等横切骨架与跨模块公共契约落点，全部后端模块依赖，不并入 service（实体并入 service 分包的豁免不适用于此） |
| `-api` | 跨项目契约：服务接口 + DTO | 库；有外部集成方才拆 |
| `-sdk` | 客户端封装（重试、鉴权、序列化） | 库；对外发布才拆 |
| `-spring-boot-starter` | 技术组件自动装配 | 库；按 Spring 官方惯例命名 |
| `-api` | 跨服务契约：`InternalXxxApi` 接口与 `Internal` 载体 | 库；被其他服务消费才建（跨数据边界判据见「服务间调用契约」） |
| `-service` | 可运行后端入口，唯一含 main | 应用 |
| `-web` / `-mp` / `-mobile` | 浏览器前端 / 小程序 / App | 前端工程，不进后端聚合 pom；两端共用 Web 工程命名 `shop-web`，独立工程带端词（如 `shop-user-web`、`shop-admin-web`、`shop-user-mp`、`shop-user-mobile`） |

切片词 = 端词或域词。端词固定占用 `user`（用户端）、`admin`（管理端）；域词按业务划定（`order`、`member`、`product` 等），不得与端词重合（账号/会员域用 `member`，`user` 留给用户端）。同一层级不混用按端切与按域切；接入层端入口（`user`/`admin` 切片）与域服务（域词切片）属两个功能层级，微服务双端项目可同时存在，端入口聚合域服务对外。

依赖方向单向且全库可查：`-common` 不依赖任何业务模块；`-api` 只依赖 `-common`；`-service` 可依赖 `-common` 与其消费的 `-api`；`-api`、`-common` 依赖 `-service` 禁止；`-service` 各入口之间互不依赖，跨服务协作走接口或事件（同 mv-design-standards「边界与数据所有权」）。跨模块与服务间共享的只有两类：横切骨架 `-common`（无业务语义、公共资产、聚合仓库同版本构建）与暴露的契约 `-api`（提供方拥有、发包共享，只含接口签名与载体形状）；业务实现与数据永远私有于拥有它的服务。实体与仓储是拥有该数据的服务的私有件（`entity/`、`repository/` 子包）；`-orm`、`-core`、`-entity`、`-repo`、`-mapper` 一类跨服务共享数据访问模块不存在，任何名字的变体同样不设立——跨服务数据访问只经 `-api` 契约。
- 类型词汇表（依赖倒置总则，上条管模块间、本条管代码行内）：业务代码的数据结构与方法签名只用 JDK 类型与本方命名类型；第三方类型只出现在机制层、防腐层与本方门面之内（`JsonUtils`、Repository、`Converter`/`Serializer` 一类），离开即转本方类型——第三方库的版本生命周期不进领域模型（Jackson 2→3 包改名 `com.fasterxml` → `tools.jackson` 即一次实弹检验）。分则各归其位：动态容器禁令与开放键值集（「枚举与类型安全」条款）、JSON 只经 `JsonUtils` 门面（「JSON 序列化」条款）、三方载荷防腐层转换（「外部调用与外部数据」条款）、Repository 接口依赖（spring-guide「JPA 数据访问」）；注解是声明性元数据、不构成结构耦合（`@NotNull`/`@Schema` 随各自机制条款），「工具方法」条款钦定的行为工具不在此列；基线选型（JDK、Spring）的机制句柄（`RestClient`、`Clock` 一类基础设施句柄）随各自条款使用，不属第三方库——「第三方」指基线选型之外的库。

**五名同串**：服务名（serviceName）、Maven 模块名、目录名、构建产物包文件名前缀（`finalName` 去掉版本号的部分）、`spring.application.name` 五者同一字符串，逐字取目录名（如 `shop-order-service`），不另起名、不改写大小写与连字符；工具侧定义的模块名必须与文件夹名完全一致，不允许工具层重命名——Maven 的 `artifactId` 与聚合 `<module>`、Gradle settings 的 project 名与 `rootProject.name`、npm 的 `package.json` `name` 都直接取目录名，根 POM、根 settings 的项目名与仓库根目录名同理。Java 包名是语言标识符不在此列，按包根条款映射。

### 三种布局

任意后端聚合 POM 最少两个 Maven 模块：一个 `-common`（必建，判据见上表）加至少一个可运行 `-service`；其余模块按上表拆分判据增拆。

单入口——多数项目默认两端共用 `shop-service` 与 `shop-web`；端以 RBAC 权限点区分，不用路径分端：

```text
shop-service/            唯一入口：controller/ 平铺，端点按域资源组织
shop-common/
```

端点统一 `/api/v1/{资源}`：同一资源同一操作是一个端点、按角色授权（`@PreAuthorize` 权限点集中在入口层校验），数据范围随主体与权限点收敛；不同操作用不同资源词或子资源；不建分端路径段，`controller/` 不按端分包。

按端切与按域切同属微服务形态——域可以按端划（用户域、管理侧域），也可以按业务域划（订单、会员），判据相同：**每服务独占自己的数据库与实体，跨服务数据访问只经 `-api` 契约**：

```text
shop-user-service/       用户域服务：独占用户数据与库（entity/、repository/ 自持）
shop-admin-service/      管理域服务：独占管理侧数据；访问用户域经 shop-user-api 契约
shop-task-service/       定时任务与消息消费进程（数据归所服务的域）
shop-common/
```

前端分别按需创建 `shop-user-web`、`shop-admin-web`，各入口和前端独立构建部署；仅有 H5/小程序时不强制创建用户 Web。不设跨服务共享的数据访问模块：实体与仓储是拥有该数据的服务私有件，共享实体 jar 即共享数据库反模式。

按域切——微服务化，每域一个可运行服务：

```text
shop-order-service/  shop-member-service/  shop-product-service/
shop-order-api/         被其他服务调用即必建（契约与载体发包共享）
shop-common/
```

**服务暴露面与路径前缀**：所有暴露面统一 `/api/v1` 根，资源段取业务语义名词；按消费方分三面。web 面向自家端（浏览器、App、小程序）：`XxxController` 落 `controller/`（平铺，不按端分包——端是 RBAC 角色维度，不是路径维度），路径 `/api/v1/{资源}`。external 面向外部系统开放（按需）：`ExternalXxxController` 落 `controller/external/`，端点为 `/api/v1/external/{资源}` 形态（资源段规则同 web 面），面级匹配（安全配置等）用 `/api/v1/external/**`。internal 面向其他微服务：实现 `InternalXxxController` 落 `controller/internal/`，端点为 `/api/v1/internal/{资源}` 形态（资源段规则同 web 面），面级匹配（安全配置等）用 `/api/v1/internal/**`。面词前缀族全名单：`InternalXxxApi`/`InternalXxxController`/`InternalXxx` 载体、`ExternalXxxController`/`ExternalXxx` 载体——三类类名互不同名，bean 名无冲突。载体命名三面同守 `${Action}${Entity}` 规则（成对出现、裸 `UserRequest`/`UserResponse` 禁止，判据见「API 与错误」载体命名条款；列表端点按分页条款用 `Page<${Action}${Entity}Row>` 不另造 Response 类）；面词只叠加于 internal/external 面——web 面无前缀（`CreateUserRequest`、`GetUserResponse`、`ListUserRow`），internal 面载体一律 `Internal` 前缀并按端点动作命名（`InternalCreateUserRequest`、`InternalGetUserResponse`），external 面载体一律 `External` 前缀并按端点动作命名（`ExternalGetUserResponse`），三面不落裸资源名。springdoc 按 web 与 external 分组导出契约文档（前端类型真源与第三方文档分开），internal 面永不导出。

**服务间调用契约（-api 模块与 Feign）**：跨数据边界的服务间调用统一走 OpenFeign（`spring-cloud-starter-openfeign`），不用 RestClient 直调其他自家服务；跨数据边界的判据是**各守各的数据库且不共享 ORM 层**——暴露 `-api` 的目的就是不让消费方随意访问数据库，同一仓库内多入口共享 `-orm` 模块（同一数据库）时数据访问本就共享，不建 `-api`、不走 Feign，入口间经共享 `-orm` 的 service 进程内协作；微服务形态统一 Nacos 做注册中心（`spring-cloud-starter-alibaba-nacos-discovery`，Spring Cloud Alibaba 版本对齐 Spring Cloud 列车），Feign 服务名寻址经注册中心解析，不引 Nacos 配置中心——配置统一 env 注入；外部系统与第三方平台的出站调用按「外部 HTTP 调用」条款走 RestClient。提供方声明 `-api` 模块（`shop-order-service` → `shop-order-api`），构建发包共享；消费方仅以 Maven 依赖引用该模块、注入契约接口调用——不复制契约源码，不定义对方契约，不引提供方 `-service`/`-orm` 模块。api 模块包根按包根映射（`shop.orderapi`）：契约接口落包根（`InternalOrderApi`），`request/` 放 `@Data` 请求载体（`Internal` 前缀），`response/` 放 record 响应载体（`Internal` 前缀）；internal 面代码件——契约接口、controller、载体——一律 `Internal` 前缀，共享业务核心不属任何一面，不加面词前缀。契约接口标注 `@FeignClient(name = 目标服务名)`（服务名即 `spring.application.name`，五名同串），方法标 Spring MVC 注解（`@GetMapping`、`@PostMapping` 等），注解即契约：消费方按注解生成请求，提供方按注解映射，不重复声明路径；契约方法出参统一 `Result<InternalXxxResponse>` 包装（与 web 面包络同规），api 模块依赖 `-common` 取 `Result`。GET 查询条件载体经 `@SpringQueryMap` 传参——无注解参数会被消费方当作请求体、提供方绑不到查询参数；消费方 Feign 调用透传请求 locale——`RequestInterceptor` 把 `LocaleContextHolder` 解析出的 locale 写入 `Accept-Language`，提供方按其渲染 envelope message，链路语言一致；上游 envelope 非成功（`data` 缺省）时消费方透传 `code` 与 `message`，不吞码、不自行编造错误文案。契约接口不标类级 `@RequestMapping`（SC 2025.1 起 `SpringMvcContract` 直接拒绝契约上的类级映射），路径全量写在方法注解；消费方显式引入 `spring-cloud-starter-loadbalancer`（服务名寻址依赖，`nacos-discovery` starter 不自带）；消费方类路径有 spring-data 时，openfeign 5.0.x 的默认 Encoder/Decoder 两个条件源互斥失效，消费方经 `@EnableFeignClients(defaultConfiguration = ...)` 自持 Jackson 编解码器——编解码配置类不加 `@Configuration`（组件扫描会把同批 bean 在主上下文重复实例化、拦截器双注册），只经 defaultConfiguration 实例化于 Feign 子上下文。自持解码器即跨界信封的边界校验点：204（成功无 body）归一为成功空包络，2xx 空体与结构不完备信封（`code` 非数字、`message` 缺失）属上游契约违例、在边界抛 `COMMON_UPSTREAM_INVALID`（消费方拿到的 envelope 恒非 null 且结构完备、无需空判；业务成败判定不经解码器，收编在 `Result.map` 与透传直返形态中，判据见「API 与错误」零信任条款）；非 2xx 由 ErrorDecoder 抛 `FeignException`、经全局处理器透传 envelope。提供方应用自身的 Feign 客户端扫描会为自己的契约接口注册自指客户端，不注入即无网络行为，属机制产物，不据此拆包或排除扫描。

```java
@FeignClient(name = "order-service")
public interface InternalOrderApi {

    @GetMapping("/api/v1/internal/orders/{id}")
    Result<InternalOrderResponse> getOrder(@PathVariable Long id);

    @PostMapping("/api/v1/internal/orders")
    Result<InternalCreateOrderResponse> create(@RequestBody InternalCreateOrderRequest request);
}
```

单模块常见目录：`controller/`、`service/`、`repository/`、`entity/`、`request/`、`response/`、`message/`、`config/`、`handler/`。

包内细分判据：细分评估不看类数——类数是结果不是判据：载体包（`request/`/`response/`/`message/`）随实体与动作线性增长，同质无互斥子域，百类也保持平铺；业务包聚了互斥子域，类数再少也拆。同包类聚成两个以上互斥子域（每组 ≥3 类）时按子域建子包（`request/order/`、`service/refund/`，包名即子域名词），角色目录不变、子包挂角色目录之下；不按技术类型拆（`util/string/` 一类）、不按单类拆（一类一包）；归位正确但无互斥子域的大包不拆；子域之间职责发散到需要独立部署或独立契约时按布局判据拆模块，不以拆子包替代拆模块。

`-common` 包结构固定：`web/` 承载 `Result`、`Page`、`PageQuery`、`GlobalExceptionHandler`、认证异常出口（`RestAuthenticationEntryPoint`/`RestAccessDeniedHandler`，未认证与授权失败按「认证配置」错误码映射渲染包络）与脱敏注解 `@Sensitive`；`error/` 承载错误码契约三件（`ErrorCode`、`CommonErrorCodeEnum`、`ServiceException`）与业务断言工具 `Asserts`；`i18n/` 承载 locale 解析、MessageSource 装配（`I18nConfig`）与枚举展示契约（`Localizable`）；`config/` 承载 `XxxProperties` 类型化配置骨架；`util/` 承载 `JsonUtils` 与其余纯工具（`JsonUtils` 必建，判据见「JSON 序列化」条款，其余纯工具首个出现时建，无工具类不建空目录）。`-common` 的 Java 包根为 `{项目根包}.common`；其余模块同一映射：包根 = `{项目根包}.{模块语义名}`，模块语义名 = 模块名去掉项目前缀段、余段去连字符小写拼接（`shop-order-service` → `shop.orderservice`、`shop-user-api` → `shop.userapi`）；单模块常见目录（`controller/`、`service/`、`request/` 等）作为子包挂各自模块包根之下。启动类置于 `{项目根包}`（`-service` 模块内），默认组件扫描覆盖全部模块组件，不另配扫描路径。骨架类字面定义见 [common-skeleton.md](common-skeleton.md)。

## 代码与命名

- Controller `UserController`; Service `UserService`; Repository `UserRepository`; 载体 `CreateUserRequest`/`CreateUserResponse`、`ListUserRequest`/`ListUserResponse`。Controller 薄：方法体一行委托 Service，不写业务条件与数据组装——业务 if 出现在 Controller 即分层违规。
- 服务组件按所在用户模块的业务功能命名，模块扛作用域、类名不叠前缀：前台用户模块 `UserService`（登录注册一类准入业务动作，登录凭证校验走认证机制件）与 `MeService`（`/api/v1/me` 自助：查详情、改资料、改密）；后台用户模块（管理侧）`UserService`（完整管理功能：建、改、删、启停、列表、统计）。同一服务承载前后台两模块时按模块分包（前台 `service/`、后台 `service/admin/`），各模块服务自含业务、互不引用，仓储是共享原语；前后台分属独立服务时分包不存在——后台模块在提供方服务内，消费方经 `-api` 契约（`InternalUserApi`）调用，不见服务类。`internal` 是服务间暴露面词（`/api/v1/internal/**` 面级匹配与 `InternalXxx` 载体前缀），只属多服务形态，不作模块分包词。判据是名字回答「本模块的这个服务做什么」——前台模块的 `UserService` 即登录注册，管理侧的 `UserService` 即完整管理，不加 `Self` 一类作用域前缀；前台服务方法名用业务动词不以存储动词顶替。
- 载体命名 `${Action}${Entity}Request`/`${Action}${Entity}Response`，按端点成对出现（`CreateUserRequest`/`CreateUserResponse`、`ListUserRequest`/`ListUserResponse`、`GetUserRequest`/`GetUserResponse`）；裸 `UserRequest`/`UserResponse`（顶层实体名 + 后缀）禁止——名字须能回答「服务于哪个行为」。Model/DTO/VO/View 一律不作载体后缀，裸 `XxxRow`（实体名 + Row、不带动作）同样禁止；方向与行为由 Action 前缀加 Request/Response 后缀表达，既有项目沿用旧后缀的按「用户明确需求 → 本规范」偏离链记录理由；不用 `UpdatingXxx`/`UpdatedXxx` 一类时态对命名。异步消息体同族：`${Entity}${Event}Message`（`OrderCreatedMessage`、`UserSyncMessage` 一类），同为强类型契约载体，落 `message/` 目录。消息体用 `@Data` 类（消费端反序列化走 setter 绑定），公共信封字段 `eventId`（UUID 字符串，消费幂等键）与 `occurredAt`（`Instant`）必带，业务字段跟随其后；消费端以 `eventId` 幂等去重。
- Controller 入参出参只认载体对象形态：出参为 `Result<${Action}${Entity}Response>` 或 `Result<Void>`——包络 `data` 要么 `Void` 要么跨服务通用 pojo 载体（`${Action}${Entity}Response`，或与 `Result` 同级的固定分页结构 `Page<...Row>`；判据是 pojo：`Page` 跨服务通用且自身是 pojo 故可作 `data`，裸 `List`/`Map` 是 JDK 集合类型不是 pojo 故不作 `data`），不作裸标量与业务对象的裸 List/Map（创建返回 id 也包进 `CreateUserResponse` 的 `id` 字段返回 `Result<CreateUserResponse>`，不直接返回 `String`/`Long`）；入参为「`@PathVariable` 标识（可带）+ `${Action}${Entity}Request`（可带）」四种组合——标识与载体（`PUT /users/{id}` + `UpdateUserRequest`）、纯载体（`POST /users` + `CreateUserRequest`）、仅标识（`GET /users/{id}`、`DELETE /users/{id}`，RESTful 资源寻址是入参唯一的非对象形态）、全 Void（无入参端点）；单对象响应以字段承载（`GetUserResponse` 平铺业务字段，不包装嵌套行对象），批量入参以字段承载（`DeleteUsersRequest` 内 `ids` 字段）；`XxxRow` 只在列表/分页场景定义（行元素），单对象响应不定义 Row；列表端点响应载体为固定分页结构 `Page<...Row>`（见下方分页条款）；形态相同的端点可复用同一载体类。载体与分层命名硬约束由 ArchUnit 规则单测在构建期拦截——载体动作词白名单（`List`/`Get`/`Create`/`Update`/`Delete`/`Change`/`Register`）、`XxxRow` 列表限定（行元素以 `List` 起头命名）、错误码枚举 `ErrorCodeEnum` 家族后缀、值域枚举 `Enum` 后缀、角色后缀词表、载体包位（`request/` 与 `response/` 分装；机制固定件载体落 `-common`，不适用业务载体包位），规则清单随本节条款同批维护，违例即构建失败，不靠评审兜底；机检范围限机械判据条款，语义判据条款（协作对象变量功能对齐、方法名业务动词）靠评审与例词复核，不硬造机械规则误伤合法形态。
- 分页机制分层各归其位：分页入参在各 `ListXxxRequest` 内平铺声明并实现固定接口 `PageQuery`（落 `-common` `web/` 包，`getPage()`/`getSize()`/`getSort()` 三个访问器由接口钉死，字段名漂移即编译失败；不用基类继承，接口即固定契约；不嵌套分页对象）；默认 `page` 为 1、`size` 为 20（常量钉在 `PageQuery`，缺省值手写归一版 setter 归一——`setPage`/`setSize` 判空赋默认，Lombok 对手写 setter 不再生成），`size` 上限按项目契约以约束注解声明（骨架默认钉在 `PageQuery.MAX_SIZE`，项目契约不同时按项目值覆盖），`sort` 为 `字段,方向` 格式字符串（如 `createdAt,desc`），方向仅 `asc`/`desc`（大小写不敏感），排序字段必须在查询声明的可排序字段白名单内，白名单外字段或非法方向即 `COMMON_PARAM_INVALID`——白名单同时封住 order by 注入与未知列异常；列表查询必须有稳定默认排序（兜底 `created_at,id`），`sort` 只调整顺序不替代稳定性——无稳定排序的分页在不同页之间会重复或丢行；入口可用 `@PageableDefault` 绑定。`Pageable`/`PageRequest` 与 Spring 的 `Page<T>` 止步 Service 内部——仓库返回的 `Page<T>` 在 Service 消费并转成本方分页结构，`PageImpl` 不出 Service（序列化形态随版本漂移、等价性只按 content 与 total 判定）。列表端点响应载体用固定分页结构 `Page<T>`（与 `Result` 同级的固定通用结构，落 `-common` `web/` 包，字段固定为 `rows`/`total`，行元素 `${Action}${Entity}Row`，包络 `data` 直接为 `Page<ListUserRow>`）；列表端点不另造 `ListXxxResponse` 类，其余端点仍按 `XxxRequest`/`XxxResponse` 成对。
- 方法参数默认以 POJO 参数对象传递，散装形参上限三个——「签名过长」的判定线即第四个形参：第四个起必须封装参数对象（普通 POJO，命名承载业务语义，不进 API 契约——对外边界仍是 Request/Response 载体）；仅一至三个互不相关的简单标量可直接传参；带 `Object... args` 尾参的断言与工具签名不受此限。不含业务语义的万能词不作方法名，例词（例词不尽，判据为准）：处置 `handle`/`handleData`/`process`/`processData`/`deal`/`manage`/`operate`、泛执行 `execute`/`perform`/`invoke`/`call`/`trigger`、转换 `convert`/`transform`/`transfer`、校验 `check`/`verify`/`ensure`/`test`；判定标准：看名字与所在类说不出它处理什么、产出什么即换业务动词；例词是复核清单不是禁用清单——词表词与领域业务对象组合即合格（`executeTask`、`createReport`、`syncOrders`，动作与对象俱全），违例是词表词裸用或配泛指词（`execute()`、`processData()`、`handleInfo`）；非行业通用缩写不用——与「语义主体」「对象补全」条款同源：动词位说不出做什么、名词位说不出是什么，同一病根双向适用；既定词表动词（CRUD 五动词、查询动词分级、成对动词、静态工厂词表、`do` 前缀工作方法、`onXxx` 回调）由各自动词表条款管辖，不入此列。
- 调用点实参与形参对应、实参语义明确：同类型相邻参数（两个 `String`、两个 `Long`）传参逐位核对形参声明，不凭位置臆对；实参用具名语义变量或具名常量，不以裸字面量或含糊变量（`data`、`flag`、`temp`、`str` 一类）传参。
- 协作对象变量——注入字段、方法形参、局部变量、测试替身字段——按该协作者在所在上下文承担的实际功能命名，名字回答「这个协作者在这里做什么」：功能即类型整体语义时名字与类型名重合（`UserRepository userRepository`、`PasswordEncoder passwordEncoder`，多数场景的自然形态，可机械核对）；功能特化或同类型多实例时名字跟功能走，注入字段并经 `@Qualifier` 对应（两个 `Clock` 注入 `orderDeadlineClock`/`paymentTimeoutClock`）；违例判据是名字与实际功能脱节，不是与类型名不等——集合复数（`accounts`，那是集合与分页变量的语义）与描述不存在机制的别称（`accountMapper`、`userDao`）均因脱节而违例；数据变量不在本条域内，名字跟值的语义走（集合与分页可复数），归「词性位格」条款管辖；注入按类型解析，字段名不作候选区分依据。
- 命名按英文习惯表达语义，不做中文大白话直译：先定语义再选词，不以中文语序拼英文；布尔判断用 is/has/can + 形容词（如 `isNormal`），不写 `judgeIfNormal`、`checkIsNormal` 这类逐字翻译。
- 词性位格：包名用名词；类型（具体类、枚举、异常）与变量回答「是什么」，用名词命名；动作方法回答「做什么」，用动词性命名、动宾优先（Controller 五动词、查询动词分级、成对动词条款同源）。位格错装即按「先改名」重写：变量名动词化（`calculateTotal` 作变量）、动作方法名词化（`orderCreation` 一类）都是信号。既定例外各有具名先例（语言规范或既定 API），按对应条款执行、不视错装：能力接口形容词名（接口名即能力名条款，`Comparable`、`Ordered`、`Localizable`）；布尔判断 is/has/can + 形容词（字段名谓词形，访问器 `isXxx()` 由 Lombok 派生）；事件回调 `onXxx` 与生命周期 `before`/`after` 对；静态工厂按其条款词表（含无实例族 `empty`/`none` 与构建器入口 `builder()`）；不可变 `record` 访问器随组件名（语言规范钉死，访问器命名条款）；语言自带成员（`Enum.name()`/`ordinal()` 一类）随语言规范，不归本条款。
- 语义主体：类型与变量名必须自含业务对象——名字里要找得到「这是个什么业务物」；方向与关系词只说方位与结果、不说承载物，不作语义主体——方位/流转 `Input`/`Output`/`In`/`Out`/`Upstream`/`Downstream`/`Source`/`Target`、结果 `Return`/`Outcome`、泛指 `Info`/`Data`/`Detail`/`Payload`/`Content`/`Value`/`Item`/`Element`、包装与泛对象 `Wrapper`/`Context`/`Object`/`Obj`/`Bean`/`Pojo`/`Thing`/`Stuff`/`Entity`、万能角色与占位 `Helper`/`Support`/`Worker`/`Assistant`/`Temp`/`Misc`/`Foo`/`Bar`（例词不尽，判据为准；`ApiOutcome` → `FeishuApiResponse`）；词表词本身是领域业务物时入名合格（任务域的 `Task`、助手产品的 `AIAssistant`）——拦截的是裸用与泛指组合（`InfoHolder`、`DataWrapper`）；既定词表与闭集角色词（角色后缀词表十二词、`Manager` 限制、`Impl` 禁令、载体后缀族、`-entity` 等模块后缀、骨架结构角色名 `Result`/`Page`）由各自条款管辖，不入此列。
- 对象补全：动作与范围名必须补全对象——「最近发送」回答发送什么（`RecentSend` → `RecentSendMessage`，方向词可省为 `RecentMessage`）；命名不设长度上限，不为省字符牺牲语义，`msg`/`at` 一类截断同罪（含糊变量条款同源）。
- 访问器按载体形态分治：可变 POJO（`@Data`）与契约接口走 JavaBeans——读 `getXxx`、布尔字段 `isXxx`、写 `setXxx`（`getStatus()`、`getCode()`、`getPage()`），手写或 Lombok 生成皆此形（具名先例：`Pageable.getPageSize()`、`LocalDate.getYear()`）；不可变 `record` 访问器随组件名（语言规范钉死，`username()` 一类）。键基座访问器以键服务的域命名并挂 get：`getLocaleKey()`（locale 渲染域），不预支属性段——属性是变量、服务域是不变量，基座名跟着不变量走；属性全键方法 `getMessage()`（`message` 属性的完整资源键）。
- Lombok 与 record 按可变性分治：需要 setter 的可变 POJO（请求载体、消息体、`@ConfigurationProperties`、变体）用 `@Data` 类——无参构造 + setter 绑定是 Jackson 反序列化通道，归一字段手写归一版 setter（Lombok 对手写 setter 不重复生成），含敏感字段的类加 `@ToString.Exclude`（防 toString 进日志泄漏）；不可变载体（响应、包络、只读值对象）用 `record`——访问器与反序列化由语言原生承载（组件名即属性名、规范构造器即 creator，Jackson 零配置），归一写 compact constructor；`@Builder` 禁用（绕过 setter 与归一的校验旁路）；JPA 实体禁 `@Data`（自动 equals/hashCode/toString 触发懒加载代理灾难），用 `@Getter`、`@Setter` 与需要业务构造函数时的 `@NoArgsConstructor(access = PROTECTED)`（JPA 无参构造要求）；枚举字段访问器用 `@Getter`（如 `CommonErrorCodeEnum` 的 `getStatus()`/`getCode()`），禁 `@Setter`（值域不可变）；Service/组件手写构造注入，依赖注入不用 Lombok。
- 实现需求时禁止 import 未使用的类；新产生的多余 import、代码块与类一律删除，不依赖 IDE 自动清理兜底；存量冗余按最小变更原则不扩散、不随本次变更重写。
- 项目无格式化配置时 Java 代码缩进 4 空格；行宽上限取项目 Checkstyle/Spotless 配置，有配置以配置为准；避免注释掉的旧实现。
- Request/Response 载体与 Entity 转换优先显式代码或项目既有 MapStruct；避免未受控的反射拷贝造成字段漏填/泄露。
- JSON 序列化统一 Jackson（团队基线，Jackson 3 `tools.jackson` 命名空间），不引入 fastjson、gson；`-common` 必建 `JsonUtils`（落 `util/`），业务代码唯一的 JSON 入口：内部自建并定制一个 `JsonMapper`，团队契约全部集中在此显式声明——日期时间 ISO-8601 UTC（与 `Instant`/`timestamptz` 存储口径一致）、未知字段容忍（同「外部调用与外部数据」条款口径），不依赖 `spring.jackson.*`。该 mapper 只供 `JsonUtils` 内部使用，与 Spring 容器互不相干——HTTP 层的 mapper 归 Spring Boot 自动装配，不在本条款约束内；Feign 编解码、消息 Converter 一类序列化机制件注入容器 mapper（与 HTTP 层同源同契约），不自建实例，业务代码仍禁注入 mapper；业务代码两侧都不许碰：禁止 `new ObjectMapper()`/`JsonMapper`、禁止注入 mapper（Spring 的也不注）、禁止直接调 mapper 读写 JSON，一律 `JsonUtils.toJson()/fromJson()`——方法闭集三件起步：`String toJson(Object)`、`T fromJson(String, Class<T>)`、`T fromJson(String, TypeReference<T>)`，新方法须有真实消费点才增；`JsonNode` 树模型仅 `JsonUtils` 内部与序列化机制层（Converter、Serializer/Deserializer、防腐层）使用、即转即离（动态容器闭集禁令同源）；运行期才知道结构的解析不走树模型——`fromJson` 配 `TypeReference<Map<String, Object>>` 或对应泛型容器在解析瞬间承接，随即转换为目标命名类型，直通瞬间口径同变体配置条款；第三方库内部自建的 mapper 不受此限。
- 依赖一律构造器注入：协作 bean 声明为 `private final` 字段、经构造器装配（手写构造器），不使用 `@Autowired` 字段注入与 setter 注入——不可变、可脱离容器单测、漏依赖在启动期即暴露。
- 工具方法优先 JDK 标准库、Spring 自带工具类与 Apache Commons（判空、集合、断言、IO 等）；不引入 Hutool（团队基线）。
- 有状态组件按职责命名，避免伪装成工具类。使用 Lombok 等注解时检查嵌套类型是否遮蔽注解名。重复出现的拼写错误使用限定范围的扫描或重命名工具校验，并以编译结果确认引用完整。
- 禁止通配符导入（`import xxx.*`），按类显式列出依赖；禁止在代码正文中使用全限定名（如 `java.util.List`），统一通过 `import` 语句引用，避免与同包同名类混淆并保持 import 顺序稳定。
- 命名角色后缀取固定词表，一词一义：`Resolver` 策略式转换裁决、`Handler` 输入处置组件、`Processor` 流水线钩子、`Adapter` 接口桥接、`Registry` 可注册容器、`Holder` 对象载体、`Template` 操作模板、`Configurer` 配置定制装配（`WebMvcConfigurer`）、`Listener` 事件监听（`ApplicationListener`）、`Interceptor` 拦截横切（`HandlerInterceptor`）、`Properties` 类型化配置载体（`@ConfigurationProperties` 的 `XxxProperties`）、`Utils` 纯静态工具类（`StringUtils`，配 private 构造器防实例化）。新增类名从词表选词；表外职责词先给出仓外既定用法证据再使用，同一职责不另造同义词。
- 查询动词分级编码返回契约，同一接口对同一数据只用其一：`getXxx` 必得，缺失抛业务异常；`findXxx` 可空，缺失返回 null 或 Optional；`resolveXxx` 经策略把输入规范化为目标值（占位符、locale、视图名一类）；`loadXxx` 装载或刷新可缓存状态；`obtainXxx` 内部获取必然就绪的实例，未就绪即失败。调用点不查实现即可判定缺失行为。
- 成对操作动词对称且全库唯一：register/remove、before/after、pre/post；同一概念不出现第二套动词（如 register 与 unregister 并存）。
- 近邻概念用复合名词写全作用对象消歧（如 `BeanFactoryPostProcessor` 与 `BeanPostProcessor` 各自作用于工厂与实例），不用未加说明的缩写。
- 接口的实现类以策略命名，不用 `Impl` 后缀：类名说明选择的路线（`JpaOrderRepository`、`InMemoryOrderRepository`、`DefaultUserService` 一类），`OrderServiceImpl` 式命名只说明"它是实现"，不说明是什么实现；策略不分化时不为命名造形式化接口+实现两件套（主规范「分层与命名」既有条款）。
- `Manager` 仅限拥有某资源族生命周期的所有者角色（`TransactionManager`、`CacheManager` 一类），不作模糊职责词；说不出"拥有什么资源的生命周期"的类按角色词表另选词。
- 对外方法薄封装，真实逻辑下沉到 `do` 前缀的内部工作方法（`AbstractBeanFactory.doGetBean`、`doResolveDependency` 一类），`do` 方法不直接对外暴露；静态工厂动词按语义从 `of`/`from`/`valueOf`/`for`/`parse` 选词——聚合组件用 `of`、转换既有值用 `from`/`valueOf`（`HttpStatus.valueOf`）、按已知上下文定位用 `for`（`ResolvableType.forClass`）、解析文本用 `parse`（`MediaType.parseMediaType`）；无实例族用 `empty`/`none`（`Optional.empty()`、`Collections.emptyList()`）、构建器入口用 `builder()`（`Stream.builder()`）——先例具名可查，不硬套动词；事件与回调方法用 `on` + 事件名（`onApplicationEvent` 式，业务侧如 `onOrderCreated`）；组件生命周期收口到框架注解或接口（`@PostConstruct`/`@PreDestroy`/`InitializingBean.afterPropertiesSet`），自定义生命周期对沿用成对动词条款。
- 接口小而单一，接口名即能力名（`Ordered`、`InitializingBean`、`BeanNameAware` 一类，一句话说不出能力的不建接口）；能力通过组合与接口注入装配，不靠继承层级堆叠；常量定义在所属类上（`HttpStatus.OK`、`MediaType.APPLICATION_JSON`），随类组织不建 `XxxConstants` 收容类（衔接「不维护巨型 Constants」条款）。

## 常量、控制语句与注释

- 不散落魔法值；字面量收敛为具名常量并按功能归类，不维护单一巨型 Constants 杂糅类。可变状态取值优先用枚举承载。`long` 赋值用大写 `L`。
- if/for/while/switch 即使单行也加花括号；switch case 一律以 break/return 结束，不允许 fall-through。
- 嵌套超过 3 层用卫语句（early return）、策略或状态模式重构；少用取反逻辑；`Boolean` 对象用于条件前注意 null 语义（仅 getXxx/isXxx 场景可直接判断）。
- 覆盖 `equals` 必须同时覆盖 `hashCode`；浮点数等值判断用 `BigDecimal` 或精度阈值，不用 `==`。
- 代码零注释：命名、方法提炼与类型承担全部可读性——需要靠注释才能看懂的代码按「先改名、再提炼方法」重写，不写注释补位；Javadoc、行内注释、`//` 与 `/* */` 一律不出现，类签名、枚举元素与参数的含义全部由名字表达；注释掉的旧实现删除，历史追溯交给版本管理。

## 集合与并发

- 集合转数组用 `toArray(T[] array)` 传同类型空数组；不在 foreach 中 remove/add，删除用 Iterator；遍历 Map 用 entrySet，不 keySet 后逐个 get。
- `Arrays.asList` 与 `subList` 结果不可强转 ArrayList；原集合结构性修改会使 subList 抛 `ConcurrentModificationException`。
- 集合初始化指定预期容量；`ConcurrentHashMap` 键值均不支持 null，并发场景不依赖 HashMap 的线程安全。
- 线程池用 `ThreadPoolExecutor` 显式声明参数，不用 Executors 工厂直接创建，规避无界队列 OOM 与线程数失控。
- `SimpleDateFormat` 不定义为 static 共享，用 `DateTimeFormatter` 或 ThreadLocal（用后 remove）；volatile 不保证原子性，计数累加用原子类。
- 加锁顺序一致、锁范围仅覆盖临界区；并发修改同一条记录用行级锁、乐观锁或分布式锁。

## API 与错误

- 约定统一的错误编码、HTTP 状态、参数校验和 requestId/traceId。
- 使用 Bean Validation（如 `@Valid`/`@Validated`）做入口校验，基础校验一律约束注解声明，且每个注解必须声明 `messageKey`（格式 `validation.{entity}.{field}.{constraint}`，禁 `param.invalid` 一类笼统键）引用语言资源，不手写等价判断，Service 不重复基础校验；业务规则同时在 Service 层确认，避免直接相信入参。
- 生产错误仅返回错误码、message 与 requestId，不返回堆栈；错误经全局异常处理器统一记录，不制造日志风暴。
- 日志纪律：级别判据——`ERROR` 需要人介入的失败（带堆栈与关键上下文）、`WARN` 可自动恢复或降级的异常路径、`INFO` 业务关键动作与外部调用出入、`DEBUG` 诊断细节（生产默认关闭）；`traceId` 与 `requestId` 经 MDC 写入并在日志格式中统一输出，入口（凡开启新执行上下文的请求入口：HTTP 过滤器、MQ 消费、定时任务等）负责写入、异步子任务负责复制上下文，日志行不手工拼接这两键；日志文案一律英文（同 spring-guide「国际化」工程文案边界），统一 SLF4J 占位符，无敏感信息。
- API 改动考虑兼容老客户端、分页约定、幂等请求、限流与鉴权权限边界。
- 区分 HTTP 状态、平台包络码和内层业务码；HTTP 200 不保证业务成功。确认码的字符串/数值类型和真实响应结构，不凭字段名推断契约。业务状态冲突（库存不足、状态机不允许的转移、重复提交命中唯一约束）统一 `409 Conflict`；`422` 不使用，请求体语义错误并入 `400`。
- 每个独立业务失败场景对应唯一错误码枚举常量，一个 code 唯一映射一个业务语义；不复用既有错误码扩展语义，新增失败场景同步新增枚举。常量名与语义必须落到具体失败场景（`ORDER_NOT_FOUND`、`INSUFFICIENT_STOCK` 一类），`OPERATION_FAILED`、`REQUEST_FAILED`、`BIZ_ERROR` 一类不指向具体场景的笼统常量禁止——它们天然一码多场景，直接违反唯一映射；系统级兜底由 `-common` 的公共枚举承担（`COMMON_INTERNAL_ERROR` 语义即「未捕获异常」），业务枚举内不自造同类兜底。前端按 code 分支，前后端语义严格对齐。
- 用户可见文案（异常提示、响应信息）不在业务代码中硬编码中英文字符串；统一维护在 i18n 资源文件，经项目国际化机制（命令式渲染走 `MessageSourceAccessor`，spring-guide「国际化」）或 `ErrorCode` 关联的 messageKey 获取。
- 错误码载体定型：每模块一个错误码枚举，类名 `XxxErrorCodeEnum`（模块语义名），统一实现公共 `ErrorCode` 接口；接口继承 `Localizable` 获得 `getLocaleKey()` 键基座，自声明三个成员——`HttpStatus getStatus()`、`int getCode()`、`String getMessage()`（默认方法组合 `getLocaleKey()` + `.message` 为完整错误文案键，不参与构造函数），是 `ServiceException`、全局异常处理器与文案解析共同依赖的唯一类型，处理器与框架接线不耦合具体模块枚举。枚举构造函数只装 `status` 与 `code` 两个值，message 族一律不参与构造——键与文案是派生物不是字段（派生判据见下条）。
- 三元分离，一词一职：`enumName` 是代码侧标识——以模块语义前缀开头（`ORDER_NOT_FOUND`、`USER_NOT_FOUND`），供代码引用与可读性；`code` 是数字契约——客户端与监控消费的唯一数字编号，`int` 类型，6 位数字、高三位业务域标识、低三位域内错误码标识；`getMessage()` 是文案键——完整资源键由接口派生（见下条）。三者互不派生、互不混用：`code` 与枚举常量名没有任何派生关系，域号由域分配表人工维护、每业务域一号（100 为通用错误域 `COMMON_*`，全集见下条目录），域分配表是 `code` 唯一事实源（项目 ADR 或错误码字典登记）；序号 000 全表仅成功码 `100000` 占用，业务错误从所在域 `001` 起；全集唯一性（域号不越表、域内序号不重复）由单元测试扫描全部错误码枚举校验。
- 通用错误域全域定死，域 `100` 由 `-common` 的 `CommonErrorCodeEnum` 承载，全集如下——通用码是系统级具体场景（有明确 HTTP 语义与触发机制），不受笼统常量禁令限制，但业务代码不得复用通用域语义、也不得在业务域内另造同类兜底；新增通用码评审后接续序号进本目录：

| 常量 | code | HTTP | 场景 |
|---|---|---|---|
| `COMMON_SUCCESS` | 100000 | 200 | 成功 envelope（域内 000，全表唯一非错误成员；envelope message 为协议字面量，不经枚举键渲染） |
| `COMMON_INTERNAL_ERROR` | 100001 | 500 | 未捕获异常兜底 |
| `COMMON_PARAM_INVALID` | 100002 | 400 | 入口校验失败，字段明细在包络 `data` |
| `COMMON_UNAUTHORIZED` | 100003 | 401 | 未认证——无会话/令牌、令牌无效或伪造 |
| `COMMON_SESSION_EXPIRED` | 100004 | 401 | 会话/令牌过期 |
| `COMMON_LOGIN_FAILED` | 100005 | 401 | 登录失败，不区分账号不存在与凭据错误 |
| `COMMON_FORBIDDEN` | 100006 | 403 | 无所需权限点 |
| `COMMON_NOT_FOUND` | 100007 | 404 | 请求路由与资源不存在（`NoResourceFoundException` 一类） |
| `COMMON_METHOD_NOT_ALLOWED` | 100008 | 405 | HTTP 方法不支持 |
| `COMMON_UNSUPPORTED_MEDIA_TYPE` | 100009 | 415 | 请求媒体类型不支持 |
| `COMMON_TOO_MANY_REQUESTS` | 100010 | 429 | 限流命中 |
| `COMMON_SERVICE_UNAVAILABLE` | 100011 | 503 | 依赖不可用或熔断降级 |
| `COMMON_CONFLICT` | 100012 | 409 | 乐观锁冲突与未预判并发修改 |
- `getLocaleKey` 不作为枚举存储字段，由继承的 `Localizable` 按固定公式派生：`error.{枚举语义名}.{取值}`——枚举语义名去 `ErrorCodeEnum` 家族后缀（`OrderErrorCodeEnum.ORDER_NOT_FOUND` → `error.order.not-found`），与值域的 `dict.` 公式同构、仅类别前缀不同；`getMessage()` 默认方法组合基座 + `.message` 为完整错误文案资源键；将来扩展 `hint`（提示）、`suggestion`（建议解决手段）一类属性即加属性段与 properties 条目，枚举与接口不动；派生规则一处实现，文案键双语同批补齐按 spring-guide「国际化」完整性条款纳入项目检查。`ErrorCode` 继承 `Localizable`：`getLocaleKey()` 广义化为键基座后继承无槽位冲突（错误码是可本地化对象），`getMessage()` 的组合逻辑复用继承的基座访问器。
- 业务失败统一抛 `ServiceException`（`RuntimeException` 子类，落 `-common` 模块）：构造只接受 `ErrorCode` 与占位符 args，args 只装数据值（名称、单号、数量一类，同 spring-guide「国际化」持久化形态口径）；不提供裸文案构造——文案在输出时刻按 locale 渲染，异常携带成品文案即绕过国际化。项目自定义异常有且只有 `ServiceException` 一个：业务代码不自建异常继承树、不定义第二个异常类（不定义 `XxxException` 家族），框架与第三方库自身异常原样抛出、由全局异常处理器兜底；需要携带业务语义时一律包装为 `ServiceException(ErrorCode, args)` 再抛。业务失败断言经 `Asserts` 表达，不手写 `throw new ServiceException(...)`：`isTrue(condition, errorCode, args...)` 业务条件断言，`notNull(obj, errorCode, args...)` 与 `notEmpty(collection, errorCode, args...)` 存在性断言且返回原值供直接赋值（`User user = Asserts.notNull(repository.findById(id).orElse(null), UserErrorCodeEnum.USER_NOT_FOUND, id)`）；不提供字符串基础校验断言——必填、格式属入口 Bean Validation，Service 不重复；新增断言方法按同一签名规约扩展（条件在前、`ErrorCode` 与 args 在后，失败即抛 `ServiceException(errorCode, args)`），不适用断言形态的复杂失败才直接 `throw`。跨服务消费方对上游 envelope 零信任，断言分两层：结构断言在解码器边界——`Result` 信封在消费方代码中的唯一来源是 Feign 调用（内部调用只走 Feign），解码器即 envelope 唯一入口、结构断言一处即全覆盖：Feign 解码器将 204 归一为成功空包络，2xx 空体、解析绑定失败与结构不完备信封（`code` 出六位域、`message` 缺失）属上游契约违例、在边界抛 `COMMON_UPSTREAM_INVALID`，消费方拿到的 envelope 恒非 null 且结构完备，无需空判；结构断言在绑定后的本方类型上做（缺失字段经类型缺省即拦），不走树模型；业务成败判定不进解码器、也收编进固定件不落业务代码：重包装端点经 `Result.map` 一行完成——失败保码换型（`fail(上游 code, 上游 message)` 重铸泛型，泛型不变上游 envelope 不能直返本方载体形态）、成功映射 data 重包装；同形通用载体响应原样直返透传（不吞码不翻译）。解码器断言成败即吞上游 code，成败语义只在消费方形态（map 或直返）中表达；非 2xx 由 ErrorDecoder 抛 `FeignException`，消费方声明直通处理器回写原始 envelope——上游失败响应的字节原样透传（保上游 code/message/HTTP status/locale 渲染，不重解析不重译），无 body 的传输层异常归一 `COMMON_SERVICE_UNAVAILABLE`；上游 2xx 失败信封（防御路径）按包络码走 200，客户端以 code 为准。外部响应与内部服务响应同守零信任，校验义务以控制边界划分，跨界即不可信。
- RESTful 动词语义清晰：查询 GET、新增 POST、更新 PUT、删除 DELETE，路由声明绑定具体 HTTP 方法；URL 小写名词复数、不含动词，可带版本前缀（`/api/v1/users`）；URL 资源段不投影代码结构——Service/Controller/Registry 一类实现角色词不进路径。CRUD 五件套端点形态固定：`GET /users` 列表、`GET /users/{id}` 详情、`POST /users` 新增、`PUT /users/{id}` 更新、`DELETE /users/{id}` 删除，Controller 方法名即该动词（`list`/`get`/`create`/`update`/`delete`），Service 方法名按查询动词分级条款；非 CRUD 动作（重置密码、导出等）用 POST 加动词子路径（`POST /users/{id}/reset-password`），方法名即动作。入口业务动作有业务专名的以专名为方法名，不以存储视角的 CRUD 动词顶替——注册即 `POST /users/register`（方法名 `register`，载体 `RegisterUserRequest`/`RegisterUserResponse`），即便存储层是插入一行。存量路由不批量改写，新端点按本条执行；确需偏离时显式记录。当前主体的自服务资源固定 `/api/v1/me`：`GET /me` 详情、`PUT /me` 资料更新、动作子路径 `PUT /me/password` 改密，鉴权取会话主体——`me` 是寻址别名不是实体词，载体仍按 `${Action}${Entity}` 用真实实体词命名（`GetUserResponse`、`UpdateUserRequest`），会话资源形态见 spring-guide「认证配置」。
- 手机号、证件号等隐私数据（敏感数据识别按 mv-security-standards「数据分级」）在响应载体（Response/Row）层脱敏后返回，不暴露原始敏感数据；掩码格式固定：手机号保留前 3 后 4（`138****5678`）、证件号保留前 6 后 4、姓名保留姓氏、邮箱保留首字符与域名（`u***@example.com`）、银行卡号保留后 4 位；机制统一经 `-common` 的 Jackson 脱敏注解 `@Sensitive(SensitiveType.PHONE)` 加类型化序列化器实现，序列化时统一掩码，业务代码不手写星号。

## 角色与权限

- RBAC 按服务形态适用，不是所有服务的默认件：多用户系统（存在用户表、多人按角色分管操作）采用 RBAC 模型——用户经角色关联权限，授权判定只认权限点，不做用户与权限的直接绑定；单管理员工具端不建 RBAC——无用户表、无权限点与角色种子，入口防护按 spring-guide「认证配置」单管理员工具端形态（env 哈希 + 内存用户）；纯服务间调用的内部服务（MQ 消费者、task-service 一类无人类入口）同样不建 RBAC，入口防护走服务间认证与网络边界；引入判据见 mv-security-standards「原则」毕业条款——出现第二个真实操作者或权限需要分化，即接 IdP 迁正式用户管理与 RBAC 授予。
- 功能权限点在入口层用 `@PreAuthorize("hasAuthority('权限标识')")` 统一校验（权限标识即 authority，与 RBAC 种子同源），不散落手写 `if (!hasPerm(...))`，自定义权限注解与集中拦截器不并用——特例按「用户明确需求 → 本规范」偏离链记录；资源归属、数据范围及状态相关授权在 Service 真实业务边界校验，使用当前可信主体与服务端数据。统一功能授权不能替代对象级授权。
- 权限点按业务操作定义且前后端共用同一权限标识：前端列表页面与后端列表接口是同一个权限点，前端删除按钮与后端删除接口是同一个权限点；页面可见性与接口授权不拆成两个权限分别设计。
- 权限标识是稳定契约：统一定义、纳入接口文档交付，前端按标识控制入口可见性，后端按标识做接口授权；权限标识变更按契约变更管理，不前后端各自改名。
- 权限粒度判据：写操作一接口一点——POST/PUT/DELETE 及带副作用的动作接口各对应一个权限点（`order:create` 与 `order:export` 分开），写操作是审计与追责的最小单位；读操作一页面一点——列表、详情、下拉等查询合并为页面查询权限点，导出与敏感字段查看单独成点；页面受控入口（按钮、菜单项）必须绑定权限标识，某入口找不到应绑权限点即粒度拆分有误——要么并入页面级，要么对应写接口缺权限点。层级基线三级：域/目录、页面、操作，页面内出现操作分组时到四级，不再深。评审试金石：撤销一个权限点只影响一个操作、新增接口只需种子新增一个叶子，两条同时成立即粒度合适。
- 权限点组织为一棵树（节点即权限点，根为域/目录，父标识承载层级），树承载菜单渲染、角色授予勾选（父子联动展示）与种子归组；菜单不另立一棵树——菜单节点即权限树中的目录与页面节点，管理端按当前用户授予集渲染菜单与勾选授予。授权判定 exact-match 功能权限标识、不递归祖先节点，授予集合即勾选集合（含目录与页面节点）；数据权限不入树——「能做什么操作」属功能权限入树，「能操作哪些数据」走 Service 真实业务边界的对象级授权，树内不出现「只看本部门」一类数据范围节点。
- 权限点、菜单等结构定义没有运行时管理入口，作为版本化种子数据随代码发布（迁移脚本幂等 upsert，空库一键拉起，权限标识变更与代码同版本生效）；运行时只管理角色、角色-权限授予与用户-角色关系，授权调整是数据操作，不增删权限定义。

## 认证与会话

- 多用户系统（有用户表、多个可登录账号）认证通道按项目需求从两类承载中选配，可单用也可并存：本地原生密码账号（用户表 + BCrypt 哈希 + 本地注册/登录/改密，写法见 spring-guide「认证配置」）与 OIDC 联邦登录（对接项目已确认的 IdP；IdP 选型是多用户系统的设计前置（见 mv-design-standards），未确认不开建 OIDC 通道）。双通道并存时身份归一：同一用户记录既可绑定本地凭据也可关联 OIDC 主体，两个登录入口并存，审计操作人从任一通道的主体解析到同一用户 id。OIDC 通道接入必须完整形态，四项缺一按未完成处理：授权码登录并校验 ID Token（签名、`iss`、`aud`、`exp`、`nonce`）；RP 发起登出跳 IdP `end_session_endpoint` 并同步失效本地会话，不以清本地会话冒充联邦登出；令牌生命周期闭环（过期刷新或重新授权，失效与过期令牌按未认证处理）；身份映射衔接（claims 映射本地用户与角色，审计操作人从 OIDC 主体解析）。不交付只含登录的半截接入；Spring 承载写法见 spring-guide「认证配置」。
- 认证与授权分离：入口层校验令牌并建立可信主体，按 RBAC 统一校验功能权限点；Service 从安全上下文取主体，按「角色与权限」检查对象级授权，不自行解析令牌。
- admin 端与 user 端会话相互独立：两端在 IdP 注册独立客户端（scope 区分授权边界），本地服务端会话各自建立互不互认；单端登出失效本端本地会话，IdP 统一会话注销后两端均需重新认证。
- 管理员口令哈希用 BCrypt/Argon2 一类自适应慢散列，经环境变量注入哈希值（见「初始管理员」条款）；登录失败统一返回 `COMMON_LOGIN_FAILED`，不区分「用户不存在」与「密码错误」，防账号枚举。
- 会话过期返回 `COMMON_SESSION_EXPIRED`，前端据此引导重新认证；Spring 侧过滤器链配置见 spring-guide「认证配置」。
- 初始管理员凭据不进迁移脚本与代码默认值，经环境变量注入：变量名如实承载形态（`*_ADMIN_USERNAME`、`*_ADMIN_PASSWORD_HASH` 存 BCrypt 哈希，生成命令见 mv-delivery-standards credentials 分级表）。无后台工具端用内存用户认证，不建用户表；有后台项目由启动期初始化器按 env 为准幂等 upsert 管理员账号及角色授予，该账户不提供 UI 改密入口，改密=改 env 重启；账号缺失且 env 未配置时拒绝启动并明确报错，日志记 created/updated/skipped 不记凭据值。适用范围与毕业判据见 mv-security-standards「认证」；Spring 接线见 [spring-guide.md](spring-guide.md)「认证配置」。

## 枚举与类型安全

- 实体中的状态、类型、角色、协议等枚举型字段用 Java 枚举承载，并全链路使用（存储、方法入参、返回值、查询条件、业务判断），不以 String 中转。
- 数据库存储的枚举值必须用可读语义字面量（如 `STARTING`/`STOPPED`/`PAUSED`），禁止用数字（1/2/3 等）作为状态值；落库映射遵循所选持久层框架（JPA 见 [spring-guide.md](spring-guide.md)「JPA 数据访问」）的既定方案，同一项目不混用。
- 值域封闭/开放判定与三种落库形态（枚举加 CHECK、版本化种子表、真表加真外键）按 mv-design-standards「关键规则」值域条款判定；本节定封闭值域在代码中的承载。封闭值域列带 CHECK 约束兜住封闭性，新增值随发版走 CHECK 迁移；只插数据行、无代码配合的「死值」不允许出现。封闭值域全链路标识用 code 不用自增 id：出入参、存储值、日志与对接报文一律携带 code；id 是存储实现细节（跨环境不可复现、重建即漂移），不进契约与日志。种子表以 code 作唯一键，暴露给运行时行真外键引用。
- 枚举承载完整类型：数据属性挂构造字段（枚举引用、数字、标识一类），需要国际化的属性一律不参与构造——实现为 `getLocaleKey() + "." + 属性名` 派生完整资源键（`getMessage()` → `error.order.not-found.message`），不硬编码文案也不存键；行为挂枚举方法或常量级覆写；按值分支的 switch/if 散落在多个 Service 中是行为未归位信号，分支收敛到枚举本体。值域枚举统一实现公共展示接口 `Localizable`（能力接口用真实形容词命名，如 localize 的形容词形 localizable，不用拼接缩写造词；`Enum` 后缀留给具体枚举；`getLocaleKey()` 访问器——键基座，即枚举名的键化形态（广义不预支属性），落 `-common` 的 `i18n/` 包）。`getLocaleKey()` 是派生不是存储：由接口按固定公式 `dict.{枚举语义名}.{取值}` 派生——枚举语义名去 `Enum` 后缀转 kebab-case、与字典端点 URL 段同源，取值小写、下划线转连字符（`OrderStatusEnum.PENDING` → `dict.order-status.pending`），派生规则一处实现；枚举自身不存键、不存翻译值。资源键 = `getLocaleKey()` 基座 + `.` + 属性段，属性词表全域统一维护（`message`/`label`/`desc`/`hint` 起步，新词登记后使用，单测校验键末段都在词表内）：值域展示名默认属性 `label`（字典端点渲染），错误与系统文案默认属性 `message`；枚举需要更多 i18n 字段时不再新增访问器——加属性段与对应 properties 条目即可，文案位扩展零代码；属性词一词一义——展示名就是 `label`，不设 `name`/`title` 同义属性（一词一义）；槽位只装自由文案位——字段本身是取值域时建模独立枚举、构造装枚举引用（如 `DataTypeEnum` 展示名走 `label` 属性段，分类 `kind` 建模 `TypeKindEnum implements Localizable`、展示名各自派生，均不设 `name`/`kind` 之外的重复属性）；运营可改的文案位不是枚举槽位，走数据字典表（spring-guide「枚举与数据字典」条款）。
- 后端需要国际化的文案按承载机制三分，代码定义语义的用户可见文案一律枚举承载：`dict.` 前缀即 `Localizable` 家族——值域展示名（字典端点渲染）与系统生成文案枚举（审计原因、通知、导出表头一类）都落此家族；`error.` 前缀即 `ErrorCode` 家族——错误文案；`validation.` 前缀即 Bean Validation 注解家族——结构化字面量 `{entity}.{field}.{constraint}`，由实体、字段、约束推导，无枚举承载点，是唯一非枚举派生家族。键的全集即枚举常量全集（validation 除外），裸字符串键与散落 key 常量禁止，properties 每个键必须能溯源到枚举常量派生并由单测扫描校验。另两类边界除外：运营维护与开放值域的文案属数据，走数据字典表多语言列与内容管理；国家、币种、时区、语言一类平台展示名走 JDK/ICU 真源（`getDisplayName(locale)` 一类），不自建枚举与文案重复维护。
- 复杂流程策略化：行为需要依赖注入（Repository、RestClient 等容器 bean）或流程超出枚举方法承载时，升级为策略接口加每值一个 Handler/Adapter bean；枚举拿不到容器 bean，索引由 Spring 注入全部策略实现按 code 组装，枚举只作 key，不在枚举内持有 bean 或静态单例。新增封闭值 = 新枚举常量加新策略（如有）加 CHECK 迁移，一次发版完成。
- 开放值域（真表承载）的取值与展示名经该值域的列表或字典接口按请求 locale 返回，供给形态与实体 list 接口一致；前端消费约束见 [frontend-guide.md](frontend-guide.md)「数据获取与服务层」。
- 前端需要枚举取值全集的场景（筛选、下拉等）提供枚举字典端点，URL 形态固定 `GET /api/v1/dicts/{枚举名}`（如 `/api/v1/dicts/order-status`），响应为 `Result<GetDictResponse>`（`GetDictResponse` 载体装 `options` 字段——`Option(value, label)` 字典选项是跨服务通用 pojo；裸 `List` 不是 pojo 不作 `data`，入参出参条款同源；label 已按请求 locale 渲染，展示名渲染见 [spring-guide.md](spring-guide.md) 国际化条款）；取值全集以该端点为唯一来源，不在多个接口各自重复定义。字典端点是 common 固定件：`DictService`（枚举注册与渲染，`render` 返回 `GetDictResponse`）与 web 面 `DictController` 由 `-common` 提供，服务以 `DictService.register(枚举类)` 声明本服务值域，不自行实现渲染；跨服务消费经内部契约的通用方法 `GET /api/v1/internal/dicts/{枚举名}`（`InternalDictApi.getByName` 一个方法承载全部值域，不为值域在契约加专用方法），机制端点不做服务账号 Basic 校验。`Option` 与 `GetDictResponse` 是固定通用载体（与 `Result`/`Page` 同族，落 `-common`），不适用业务载体命名法。
- 结构确定（编译期写得出字段与类型清单）的业务数据一律命名类型承载：载体（可变 `@Data`、不可变 `record`，判据见「代码与命名」Lombok 条款）、实体、专用参数对象。动态容器闭集禁用——Jackson 系 `JsonNode`、`ObjectNode`、`ArrayNode`、`TreeNode`，fastjson/org.json 系 `JSONObject`、`JSONArray`；裸 `Map`/`List` 不作业务数据形态（`List<Map<String, Object>>` 行集不裸出现在方法签名与契约 `data`）；万能型 `Object` 与无界通配符 `?` 不作方法参数、返回值、集合元素与字段类型（PECS 有界通配符 `? extends`/`? super` 按 JDK 惯例不受限）；`Pair`/`Tuple`/`Object[]` 匿名组装改命名 `record`；多值字段用集合类型，不用分隔符拼接字符串承载；二进制内容（文件、摘要、加密结果）不是结构化业务数据，`byte[]` 合法；真正的键值索引（code → 名称查找表、分组聚合）用明确泛型并命名用途，不作业务对象形态。序列化与转换机制层（Jackson 封装、Converter、Serializer/Deserializer）内部处理动态结构豁免、即转即离；三方协议载荷在防腐层内转换为命名类型，离开防腐层即为本方类型。
- 变体配置按值类型分治：类型切换、字段异构的配置（通知渠道、支付渠道、存储渠道一类）不是结构不确定——每个变体的字段清单编译期写得出，按命名类型承载：`sealed interface` 变族 + 每变体一个 `@Data` 类，统一载体装 `(type, 变族接口)` 字段；`Map` 只允许出现在解析与存储的直通瞬间（多态反序列化工厂、`jsonb` 列透传），即转即离，不进契约与业务层；新增变体 = 新 `@Data` 类 + 工厂分支。键集运行期定义、值类型统一的开放键值集（短信模板占位符、标签、元数据一类）允许显式泛型 `Map<K, V>` 装命名载体字段（如 `SmsNotification.params` 的 `Map<String, String>`）；判据是值类型必须统一——值类型异构的 `Map<String, Object>` 是匿名结构体冒充类型，违例，按变体配置建模。
- 具备独立业务语义的类定义为顶层类，不以嵌套类、静态内部类形式存在；一次性匿名实现不受限。
- 字符串、对象、集合判空用 StringUtils/ObjectUtils/CollectionUtils 等标准工具类，不手写空值判断，不保留冗余判空；返回集合时返回空集合，不返回 null。

## 接口契约与文档交付

- 团队基线经 springdoc/OpenAPI 暴露机器可读契约（`springdoc-openapi` starter，`/v3/api-docs`），接口文档与代码同源生成；每个端点方法标 `@Operation(summary = 中文一句话说明)`，载体类与字段标 `@Schema` 描述用途与约束，注解缺失的端点按未完成处理；手工文档与生成契约不一致时先核实代码现状再改。前端类型来源与同步责任见 mv-design-standards「共享契约与类型同步」。
- 接口文档明确方法、路径、请求与响应字段的类型、必填条件、枚举值以及成功/失败示例；示例须与契约一致，足以让调用方直接准备联调请求。
- 公共鉴权、签名、幂等与重试约定集中说明，区分公共错误和接口特有错误；字段命名与真实提供方契约一致，不把调用方字段名直接替换进去。
- 密钥、密码等凭据不作为普通业务接口响应字段返回；凭据交付或专用认证接口遵循团队安全契约，示例使用占位值。外部尚未确认的字段、参数或行为显式标为待确认，不写成已验证事实。
- 用户指定目录、编号或文档结构时按约束编写，不自行增删、重编号或重组；发现缺项先说明。交付前检查跨文件链接、示例与正文一致性，以及变更是否同步到关联文档。

## 异步任务与后台作业

- 检查调度器、任务基类、异步执行器和异常处理器是否会捕获异常并误报成功；按框架机制明确返回失败、标记失败状态或传播异常，日志不是失败状态的替代品。
- 定时任务基线：触发用 Spring `@Scheduled`，不引 Quartz/xxl-job——多实例防重已由「状态扫描 + SKIP LOCKED 租约」方案（PostgreSQL，见 mv-design-standards integration-patterns）承载，任务框架自带协调属于重复机制；任务类命名 `XxxJob`，公共基类 `AbstractJob` 统一异常处理与失败标记。
- 异步消息资源命名公式：exchange `{项目}.{域}.{事件}`（topic 型，如 `shop.order.created`）、routing key 即点分事件名（与消息体 `OrderCreatedMessage` 对应 `order.created`）、queue `{消费服务}.{事件}`（如 `shop-task-service.order.created`），死信队列加 `.dead` 后缀；资源命名与消息体类一一对应，不另造第二套事件名。
- `@Async` 方法必须显式指定专用 executor（如 `@Async("orderImportExecutor")`），不落框架默认执行器——默认执行器不隔离，慢任务拖垮全局异步；每个异步域一个命名线程池（显式参数条款见「集合与并发」），池内任务复制 MDC 上下文（见「API 与错误」日志纪律）。
- 区分已接收、执行中、成功、失败，确保调用方或运维能关联任务标识并查询最终结果。重试考虑幂等、部分成功、次数上限及耗尽后的处理，避免只重跑整批造成重复副作用。

## 外部调用与外部数据

- 第三方平台联调先采用用户提供的测试环境信息，再查项目集成文档和已有测试配置，确认测试端点、应用身份、签名凭据配置方式及回调地址；缺项向用户询问，不在对话中索取密钥。凭据从项目密钥管理或未跟踪配置注入，不输出到日志；测试环境或凭据不可用时记录未验证的接口和阻塞项，不将单测冒充真实验签通过。
- 不默认信任外部系统：外部接口响应、MQ 消息、第三方回调与导入数据先校验结构、取值与来源（验签、来源标识）再使用；反序列化与校验失败按业务失败处理并记日志，不静默降级、不用兜底默认值掩盖失败。
- 外部返回的成功标志不替代本方执行结果的确认，以本地事务状态或幂等记录为准；外部传入的标识与取值不直接用作授权、资金等敏感决策依据，先按本方规则校验归属与合法性。
- 调用外部系统显式设置连接与读取超时，失败路径明确：重试考虑幂等与次数上限，熔断与降级是显式设计而非隐式吞错；解析容忍未知字段、不放过缺失必填字段，外部契约变更按「接口契约与文档交付」条款管理。

## 数据库与事务

- 查询按本次所需指定列，不取全列；分页大集合，限制最大 page size；避免 N+1 查询，考虑批量查询/缓存权衡。JPQL 中可能为 null 的参数显式 `cast(:param as string)` 再参与 `is null` 判断与函数调用——Hibernate 7 对 PostgreSQL 把无类型 null 绑定为 `bytea`，`lower(:p)` 一类函数调用即报表不存在。
- 代理主键 `BIGINT` 自增（`IDENTITY`），是业务实体的 REST 寻址标识——CRUD 五件套 `{id}` 与创建响应返回值即它；字典与值域行的对外标识不用自增 id、用业务 code（跨环境重建漂移，封闭值域标识条款同源）；存在并发写同一行（状态机实体一类）的表加整型 `version` 乐观锁列，JPA `@Version` 承载：业务预判的冲突在 Service 显式翻译为域内冲突码，未预判的 `OptimisticLockingFailureException` 由全局异常处理器映射 `COMMON_CONFLICT`（HTTP 409）。
- 库层约束逐字段落位作为最后防线：必填列 `NOT NULL`，长度定类型上限并与后端校验同口径，取值域用 CHECK、字典表外键或受控枚举列，业务唯一性用 UNIQUE；迁移、脚本、并发与缺陷都可能绕过应用写入，不以「应用已校验」为由省略库层约束；确需免约束的列（如 JSON 内部结构、条件生效约束）在迁移说明记录理由。
- DDL / migration 用项目已有 Flyway/Liquibase/SQL 流程，默认不得随应用镜像回滚反向执行；schema 迁移与大表 DDL 执行策略见 [schema-migrations.md](schema-migrations.md)。
- schema 全量版本化：建表、索引、约束、种子/字典数据一律进版本化迁移脚本，与代码同仓库同版本发布，空库一键拉起，部署与回滚不做手工 SQL。
- 脚本一经任一环境应用不可修改、只追加新脚本，全环境共用一份，方言差异按方言目录（如 `db/migration/{vendor}`）承载；migrate 由流水线自动执行（开发/测试随应用启动，生产与应用启动解耦），人工只审批不执行。
- 结构演进走 expand–contract，应用对上一版 schema 兼容：新增列先可空/带默认，回填或双写后切读，旧列延迟删除；回填按主键游标分批限速，收紧 `NOT NULL`/`UNIQUE` 前先回填查重。
- 事务置于 Service 真实业务边界：不在长事务中执行远程 HTTP 或慢操作；分布式事务优先讨论 Outbox 等替代方案并与团队确认。事务代理、传播与自调用语义按所用框架理解（Spring 见 spring-guide.md）。
- 避免日志打印账户机密、令牌或用户私密资料；敏感字段标记/脱敏。
- 业务表统一审计字段 `created_at`、`updated_at`、`created_by`、`updated_by` 并实现自动填充；`created_by`/`updated_by` 存本地用户 id（`AuditorAware` 从认证主体解析本地用户），不存 username 或 OIDC subject——id 稳定，不随改名或换 IdP 漂移；删除即物理删除（`DELETE`），不设逻辑删除列，需要回收站语义由业务状态承载（状态机值如 `ARCHIVED`）；时间按语义选型：绝对时刻用 `Instant` / `OffsetDateTime`（PostgreSQL `timestamptz`），业务日期用 `LocalDate`（`date`），不带时区的业务本地时间才用 `LocalDateTime`（`timestamp without time zone`）并明确所属业务时区；`timestamptz` 不保留原始时区标识，业务需要重现用户原始时区（如按用户本地时区展示）时另存 zone ID 列。不混用 `Date`。实体类名 `${Entity}Entity` 落 `entity/`（`UserEntity`），与 Controller/Service/Repository 角色后缀同族；表名取业务实体词的 snake_case 复数形态（`users`、`order_items`），与 URL 资源词同形态——此为内部一致性选型，JPA 隐式命名策略默认单数，故表名显式 `@Table(name = ...)` 声明；数据库对象名（表、列）一律 snake_case，Java camelCase 字段经 `@Column` 或等价注解显式映射，禁止依赖隐式命名策略。
- 同一组审计字段只在公共基类声明一次：多个类重复声明同一审计字段时抽取公共基类，业务类继承取得，不在各类重复声明；JPA 承载写法见 spring-guide「JPA 数据访问」。
- 存量项目已有既定主键方案（如雪花 ID）时沿用且不混用其他方案；新项目按前条默认代理主键 `BIGINT` 自增（`IDENTITY`）。
- 列表查询必须分页，不执行无边界全量查询；SQL 参数一律预编译占位符，不拼接。
- 数据访问只经 Repository 接口承载：禁用 `JdbcTemplate` 与 `Connection` 层 `executeQuery`/`executeUpdate` 一类裸 JDBC 通道，SQL 与查询声明收口在 Repository（派生方法名或 `@Query`），Service 只消费接口方法；需要会话级控制（flush/clear、批量分段）时封装为 Repository 自定义实现，`EntityManager` 不出现在 Service 与 Controller。
- 数据库对象命名公式：索引 `idx_{表}_{列}`（多列下划线连列）、唯一约束 `uk_{表}_{列}`、外键 `fk_{表}_{引用表}`、检查约束 `ck_{表}_{语义}`；Flyway 脚本描述段用 `动词_对象` 英文 snake_case（如 `V23__add_order_status_index.sql`）。

## 缓存与 Redis

- 任意 Redis key 写入必须带过期时间：字符串写入带 EX/PX，集合与结构类写入后补 expire 约定 TTL；清理一律靠过期，不做人工清理任务。分布式锁持有租约 TTL 与续期机制显式设计，不出现永不过期的 key；确需长期驻留的键先确认其属于可再生成数据并记录理由。
- Redis key 命名格式 `{模块}:{对象}:{标识}` 冒号分段（如 `user:profile:123`、`order:pay-lock:202501010001`），模块段保证全库唯一；禁止无分段裸 key，禁止跨模块复用同前缀。
- Redis 是可丢弃的缓存与临时状态承载，不是数据真相：业务真相在 PostgreSQL，缓存不可用或缺失时回源数据库即恢复正确；需要持久保存的数据落库。
- Redis 实例不开启持久化（RDB/AOF 均关闭），代码不得依赖重启后仍存在的数据；实例或进程重启后的数据丢失不构成业务影响。
- 业务不强依赖 Redis：应用可独立于 Redis 启动（惰性连接）；运行中 Redis 不可用时，缓存类功能降级回源继续服务，借 Redis 表达的互斥、幂等等语义按安全侧失败（拒绝执行或显式排队，不放行并发），不出现数据错误；降级路径与受影响功能在设计阶段写明。调度防重等强协调优先用 PostgreSQL 或任务框架自带机制，不依赖 Redis 状态。

## 测试

- 业务逻辑与行为改动必须写测试；测试分层、覆盖率口径、必测场景、测试代码写法与替身规则统一按本 skill SKILL.md「测试」分节（后端条款见 [backend-testing.md](backend-testing.md)）执行，本文不重复展开。
- 使用项目现有测试工具栈，不为规范而更换框架；测试随产品代码同一变更提交，未实际运行不声称通过。

## 配置与运行期约束

- 敏感配置（密钥、令牌、连接串）统一走环境变量或配置中心，不提交仓库、不硬编码；多环境差异用框架 profile 机制管理（Spring 见 spring-guide.md）。
- CI 合并前检查点（编译、lint、单测、覆盖率、依赖安全扫描如 OWASP dependency-check）全绿后合并；静态分析用 SpotBugs/SonarQube，以项目既有流水线为准，不为规范而重建流水线。
- 发布版本遵循语义化版本 `vMAJOR.MINOR.PATCH`，产物含 commit 溯源信息；分支模型与主分支保护按 mv-git-publisher 团队 Git 基线执行：默认分支 `main`、日常开发在 `dev` 分支（开发提交不直接落 `main`）、线性提交历史、禁止 merge commit 与强制推送。
- 运行期行为必须明确并文档化：schema 策略（如 create-drop 仅限临时环境，生产禁止自动重建）、惰性依赖（应用可独立于缓存/MQ 启动，依赖宕机时的失败范围）、调度任务周期与数据保留策略、重启后恢复运行态资源。

## 交付自查清单

变更交付前按任务及其直接影响范围逐项确认；与项目实际基线冲突时以项目为准。清单不要求未修改的代码追溯达标，兼容性导致未应用的条款说明原因；历史问题与本次新增问题分别报告：

- [ ] 无魔法值，命名合规（角色后缀词表、查询动词分级），equals/hashCode 成对覆盖
- [ ] 本次变更按 [readability-refactoring.md](readability-refactoring.md) 修剪：结构信号逐条判定，修剪点与未修剪原因已记录
- [ ] 无未使用的 import、无本次新增的多余代码块/类、无注释、无注释掉的旧实现
- [ ] 集合与并发合规：toArray、Iterator 删除、entrySet、ThreadPoolExecutor 显式建池、ThreadLocal 用后 remove
- [ ] 异常未用于流程控制，finally 无 return，无空 catch；日志 SLF4J 占位符，无敏感信息与 System.out
- [ ] 分层单向依赖，无跨层调用与循环依赖；业务数据 POJO 化，无 Map/JsonNode 替代，无承载业务语义的内部类
- [ ] 枚举字段全链路枚举类型；错误码一场景一码，`code` 等于枚举常量名、全集唯一且有扫描校验；用户可见文案走国际化资源
- [ ] 多用户系统角色权限走 RBAC（单管理员工具端与纯内部服务不建 RBAC）：功能权限点在入口层统一校验，Service 校验资源归属与数据范围；前后端共用权限点标识，权限点/菜单为种子数据、无运行时管理入口
- [ ] 配置类型化绑定、kebab-case，配置项全部定义在配置文件（优先 YAML），含连字符 key 的环境变量用属性占位符显式声明、默认值不进代码、无 `@Value`，敏感配置外置
- [ ] 审计字段、时间类型、分页、SQL 参数化符合项目基线；REST 动词/URL/载体校验/统一响应/响应载体脱敏合规
- [ ] 新增或改口径的字段：库层约束、后端校验、前端校验三处同口径落地，变换字段有映射记录，各层校验测试已补
- [ ] 可运行服务暴露 readiness/liveness 双探针：liveness 不聚合外部依赖，readiness 聚合关键依赖并作为部署门禁探活地址
- [ ] schema 全量版本化（空库一键拉起、脚本只追加、生产 migrate 与启动解耦），大表 DDL 走在线路径并设锁等待超时，应用与上一版 schema 兼容
- [ ] 按项目框架并读对应指南（Spring Boot、持久层）条款后自查
- [ ] 外部调用与外部数据：响应/回调/消息先校验再用，超时与重试幂等明确，未用外部成功标志替代本方确认
- [ ] 业务逻辑与行为改动有对应单元测试，覆盖正常/边界/异常路径，覆盖率达标，CI 全绿
- [ ] 运行期约束（schema 策略、惰性依赖、调度、启动恢复）已文档化
