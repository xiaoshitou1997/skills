# Java 后端通用规范

本规范汇总 mv 团队 Java 后端编码条款，是独立的通用规范文档，自包含、不依赖仓库其他文件即可对照使用；适用于任何 Agent 或开发者在 mv 团队项目中编写、修改、重构或审查 Java 后端代码。本文按 mv-coding-standards skill 当前基线生成，skill 原文是唯一全文源；本快照用于仓外对照阅读，skill 基线演进后按同口径重新生成。

优先级：用户明确需求和项目已正式采纳的规范 / ADR → 本规范 → 框架默认约定。项目偏离基线时项目规范优先并记录理由。本规范只管编码实现层条款：需求、架构与选型决策、工程文档属设计阶段；镜像构建与部署属交付阶段；交付后稳态运维属运维阶段，均不在本规范范围内。规范中的举例和阈值（如覆盖率门槛、主键策略）不应覆盖项目实际库版本、性能特征或已确立基线。

## 技术栈基线

| 类别 | 基线 | 禁止 / 边界 |
| --- | --- | --- |
| Java 版本 | JDK 25（LTS） | |
| 应用框架 | Spring Boot（Spring Framework 7；与项目已确立基线冲突时以项目为准） | |
| JSON 序列化 | Jackson（Jackson 3，`tools.jackson` 命名空间），全局唯一容器单例 `JsonMapper` | fastjson、gson；自建 mapper 实例、第二只 mapper bean |
| 持久层 | JPA（团队持久层基线，新项目与新模块默认采用） | |
| 数据库 | PostgreSQL（团队基线，业务真相库，Redis 不承载数据真相） | |
| 缓存 | Redis（Spring Data Redis，客户端默认 Lettuce；实例不持久化、可丢弃） | 代码不得依赖重启后仍存在的数据 |
| 消息队列 | RabbitMQ（异步消息资源命名按固定公式） | |
| HTTP 客户端 | RestClient（团队基线，复用项目 Jackson 转换器与既有拦截器）；外部调用优先声明式 Spring HTTP Interface；非 Spring 场景用 JDK HttpClient | RestTemplate（维护模式，不用于新代码）、Retrofit；WebClient 仅响应式栈 |
| 密码编码 | BCrypt（团队基线） | |
| API 文档 | springdoc/OpenAPI（接口文档与代码同源生成） | |
| 对象映射 | Request/Response 与 Entity 转换优先显式代码或项目既有 MapStruct | 未受控的反射拷贝 |
| 工具类库 | JDK 标准库、Spring 自带工具类、Apache Commons | Hutool |
| LLM 应用框架 | Spring AI（OpenAI 兼容 starter `spring-ai-starter-model-openai`） | Spring AI Alibaba、provider 专属 starter/SDK；自研 HTTP 客户端直连模型 API |
| schema 迁移 | Flyway（版本化迁移脚本，与代码同仓库同版本发布） | Liquibase（不引入） |

## 模块与分层

### 模块命名

模块名 = `<项目>-[切片词]-<后缀>`，后缀取自固定闭集，不造集合外后缀：

| 后缀 | 语义 | 形态与拆分判据 |
|---|---|---|
| `-common` | 公共异常、常量、工具 | 库；必建——统一包络、错误码契约（`ErrorCode`、`ServiceException`、`CommonErrorCodeEnum`）等横切骨架与跨模块公共契约落点，全部后端模块依赖，不并入 service（实体并入 service 分包的豁免不适用于此） |
| `-api` | 跨项目契约：服务接口 + DTO | 库；有外部集成方才拆 |
| `-sdk` | 客户端封装（重试、鉴权、序列化） | 库；对外发布才拆 |
| `-service` | 可运行后端入口，唯一含 main | 应用 |
| `-web` / `-mp` / `-mobile` | 浏览器前端 / 小程序 / App | 前端工程，不进后端聚合 pom；两端共用 Web 工程命名 `shop-web`，独立工程带端词（如 `shop-user-web`、`shop-admin-web`、`shop-user-mp`、`shop-user-mobile`） |

切片词 = 端词或域词。端词固定占用 `user`（用户端）、`admin`（管理端）；域词按业务划定（`order`、`member`、`product` 等），不得与端词重合（账号/会员域用 `member`，`user` 留给用户端）。同一层级不混用按端切与按域切。单体后端不切片：`<项目>-service` 一个部署单元服务全部端（切片词的语义是「该模块服务哪个切片」，单体无可标切片）；前端工程按端切片（`shop-user-web`、`shop-admin-web`）或双端共用 `shop-web`。多服务形态不在本规范范围。

依赖方向单向且全库可查：`-common` 不依赖任何业务模块，业务模块依赖 `-common` 单向（反向禁止）；业务实现与数据永远私有于拥有它的业务服务，服务内各入口（web、admin 一类面级子包）之间互不依赖，共用逻辑下沉所属服务层。跨模块共享的只有横切骨架 `-common`（无业务语义、公共资产、聚合仓库同版本构建）。实体与仓储是拥有该数据的服务的私有件（`entity/`、`repository/` 子包）；`-orm`、`-core`、`-entity`、`-repo`、`-mapper` 一类共享数据访问模块不存在，任何名字的变体同样不设立——多端共用同一份数据时，共用的是拥有它的那一套实体与仓储，不另立共享数据访问模块。多服务形态的依赖方向与契约共享属微服务，不在本规范范围。

类型词汇表（依赖倒置总则，上条管模块间、本条管代码行内）：业务代码的数据结构与方法签名只用 JDK 类型与本方命名类型；第三方类型只出现在机制层、防腐层之内（Repository、`Converter`/`Serializer` 一类），离开即转本方类型——第三方库的版本生命周期不进领域模型（Jackson 2→3 包改名 `com.fasterxml` → `tools.jackson` 即一次实弹检验）。分则各归其位：动态容器禁令与开放键值集（「枚举与类型安全」条款）、JSON 只经容器单例 `JsonMapper`（「代码与命名」JSON 序列化条款）、三方载荷防腐层转换（「外部调用与外部数据」条款）、Repository 接口依赖（「数据库与事务」条款）；注解是声明性元数据、不构成结构耦合（`@NotNull`/`@Schema` 随各自机制条款）；基线选型（JDK、Spring、Jackson）的机制句柄（`RestClient`、`JsonMapper`、`Clock` 一类基础设施句柄）随各自条款使用，不属第三方库——「第三方」指基线选型之外的库。

**五名同串**：服务名（serviceName）、Maven 模块名、目录名、构建产物包文件名前缀（`finalName` 去掉版本号的部分）、`spring.application.name` 五者同一字符串，逐字取目录名（如 `shop-order-service`），不另起名、不改写大小写与连字符；工具侧定义的模块名必须与文件夹名完全一致，不允许工具层重命名——Maven 的 `artifactId` 与聚合 `<module>`、Gradle settings 的 project 名与 `rootProject.name`、npm 的 `package.json` `name` 都直接取目录名，根 POM、根 settings 的项目名与仓库根目录名同理。Java 包名是语言标识符不在此列，按包根条款映射。

### 布局形态

任意后端聚合 POM 最少两个 Maven 模块：一个 `-common`（必建，判据见上表）加至少一个可运行 `-service`；其余模块按上表拆分判据增拆。

**单入口**（多数项目默认）：前端按端拆工程（`shop-user-web`、`shop-admin-web`，双端共用时 `shop-web`），后端一个部署单元 `shop-service`；授权按 RBAC 权限点判定，双端并存时管理端边界进路径；`controller/` 平铺，端点统一 `/api/v1/{资源}`——同一资源同一操作是一个端点、按角色授权（`@PreAuthorize` 权限点集中在入口层校验），数据范围随主体与权限点收敛；不同操作用不同资源词或子资源。双端并存（用户端与管理端同一项目交付、同一后端服务承载）时管理端是独立暴露面：管理端端点 `/api/v1/admin/{资源}`、控制器落 `controller/admin/`（类名不叠面词——包位扛作用域；与前台同名控制器按模块分包条款显式 bean 名消歧）；`/admin` 段是面边界标记——安全配置 matcher、审计、网关与部署规则按面收口，授权判定仍 RBAC 权限点、不因路径段改判；纯管理端项目（无用户端）不设 `/admin` 段。前端各工程独立构建部署；仅有 H5/小程序时不强制创建用户 Web。按端切/按域切的多服务布局形态不在本规范范围。

**服务暴露面与路径前缀**：所有暴露面统一 `/api/v1` 根，资源段取业务语义名词，按消费方分面。web 面向用户端（浏览器、App、小程序）：`XxxController` 落 `controller/` 平铺，路径 `/api/v1/{资源}`。admin 面向管理端（双端并存时）：`XxxController` 落 `controller/admin/`，路径 `/api/v1/admin/{资源}`，面级匹配（安全配置等）用 `/api/v1/admin/**`。external 面向外部系统开放（按需）：`XxxController` 落 `controller/external/`，端点为 `/api/v1/external/{资源}` 形态（资源段规则同 web 面），面级匹配（安全配置等）用 `/api/v1/external/**`——面子包控制器类名一律不叠面词（包位扛作用域，admin 与 external 同判据）。external 面载体不以面词复制同功能载体——同一功能一个接口，外部最小公开集走同功能变体（`GetUserLiteResponse`）。internal 面属微服务形态，不在本规范范围。

业务模块包结构固定，一级子包为闭集：`controller/`（含 `admin/`、`external/` 面子包）、`service/`（含 `admin/` 一类模块分包）、`repository/`、`entity/`、`request/`、`response/`、`message/`、`integration/`（三方集成子包）、`config/`、`handler/`、`job/`（定时任务，`XxxJob`）、`listener/`（消息与事件消费）——业务模块包根下的一级子包只在此闭集内，表外一级目录不设立，新职责先修订本闭集再落码；`util/` 不入业务模块闭集，纯工具收敛 `-common` `util/`；子包只挂角色目录之下（互斥子域判据见下条），二级包位各有条款锚定（external 面、模块分包、协议子包）。一级包闭集落构建期机检（「构建期机检」分层与命名组），闭集外包即构建失败。包名一律单数——包名是职责域名词，答「这里是什么角色的件、哪个域」，数量不是包的信息（Spring 包名通体单数：`org.springframework.web.servlet.handler`、`org.springframework.kafka.listener`、`org.springframework.batch.core.job`、`org.springframework.data.repository`）；本判据域是 Java 包名，前端目录按前端生态惯例（`components/`、`hooks/`）不入此判。

包内细分判据：细分评估不看类数——类数是结果不是判据：载体包（`request/`/`response/`/`message/`）随实体与动作线性增长，同质无互斥子域，百类也保持平铺；业务包聚了互斥子域，类数再少也拆。同包类聚成两个以上互斥子域（每组 ≥3 类）时按子域建子包（`request/order/`、`service/refund/`，包名即子域名词），角色目录不变、子包挂角色目录之下；不按技术类型拆（`util/string/` 一类）、不按单类拆（一类一包）；归位正确但无互斥子域的大包不拆；子域之间职责发散到需要独立部署或独立契约时按布局判据拆模块，不以拆子包替代拆模块。

`-common` 包结构固定：`web/` 承载 `Result`、`ListResponse`、`ListRequest`、`GlobalExceptionHandler`、认证异常出口（`RestAuthenticationEntryPoint`/`RestAccessDeniedHandler`，未认证与授权失败按「认证与会话」错误码映射渲染包络）与脱敏注解 `@Sensitive`；`error/` 承载错误码契约三件（`ErrorCode`、`CommonErrorCodeEnum`、`ServiceException`）与业务断言工具 `Asserts`；`i18n/` 承载 locale 解析、MessageSource 装配（`I18nConfig`）与枚举展示契约（`Localizable`）；`config/` 承载 `JacksonConfig`（`JsonMapper` 容器单例 bean，JSON 契约唯一声明点）——业务设施属性载体（`XxxProperties`）不进 `-common`，落业务模块 `config/`（生态空白判据见 spring-guide「配置绑定」）；`util/` 承载其余纯工具（首个出现时建，无工具类不建空目录）。包根映射：`-common` 的 Java 包根为 `{项目根包}.common`；其余模块包根 = `{项目根包}.{模块语义名}`，模块语义名 = 模块名去掉项目前缀段、余段去连字符小写拼接（`shop-order-service` → `shop.orderservice`、`shop-user-api` → `shop.userapi`）；一级子包闭集目录（`controller/`、`service/`、`request/` 等）作为子包挂各自模块包根之下。启动类置于 `{项目根包}`（`-service` 模块内），默认组件扫描覆盖全部模块组件，不另配扫描路径。骨架类（`-common` 各包基类与固定载体）字面定义（逐字 Java）见 mv-coding-standards 仓库 `references/common-skeleton.md`。`-common` 的骨架代码固定：固定件类清单按骨架字面全集封闭——`web/`、`error/`、`i18n/`、`config/` 全部类（`util/` 纯工具随项目增），项目不增删固定件类、不改固定件公共签名与语义；骨架演进即规范修订，改字面与改条款同批生效、项目随同批升级，业务公共件不进 `-common`。骨架符合度落构建期机检：类清单与固定件公共签名按骨架字面扫描断言，漂移即构建失败。

### 类分层

1. `Controller`/`Service`/`Repository` 按角色命名（`UserController`、`UserService`、`UserRepository`）；Controller 处理路由、校验、协议映射，不编写核心业务逻辑，不直接操作数据访问层；Controller 薄：方法体一行委托 Service，不写业务条件与数据组装——载体转换（含行投影到载体）属 Service 出口职责，Controller 不做任何转换；业务 if 出现在 Controller 即分层违规。
2. `Service` 处理业务/事务（事务置于 Service 真实业务边界）；`Repository` 处理数据库持久化。
3. 服务组件按所在用户模块的业务功能命名，模块扛作用域、类名不叠前缀：前台用户模块 `UserService`（登录注册一类准入业务动作，登录凭证校验走认证机制件）与 `MeService`（`/api/v1/me` 自助：查详情、改资料、改密）；后台用户模块（管理侧）`UserService`（完整管理功能：建、改、删、启停、列表、统计）。同一服务承载前后台两模块时按模块分包（前台 `service/`、后台 `service/admin/`——管理端边界跨层同名落位，controller 侧为 `controller/admin/` 面），各模块服务自含业务、互不引用，仓储是共享原语；前台服务方法名用业务动词不以存储动词顶替。Spring 默认 bean 名取类简名，同名类并存即显式命名消冲突（前台 `@Service("userSelfService")`、后台 `@Service("userService")`）——注入仍按类型解析（两类不同型），显式名仅消默认名冲突。
4. 策略不分化时不为命名造形式化接口+实现两件套；分层以项目实际边界为准。

## 代码与命名

### 载体与签名

- 载体命名 `${Action}${Entity}Request`/`${Action}${Entity}Response`，按端点成对出现（`CreateUserRequest`/`CreateUserResponse`、`ListUserRequest`/`ListUserResponse`、`GetUserRequest`/`GetUserResponse`）；裸 `UserRequest`/`UserResponse`（顶层实体名 + 后缀）禁止——名字须能回答「服务于哪个行为」。Model/DTO/VO/View 一律不作载体后缀，裸 `XxxItem`（实体名 + Item、不带动作与方向）同样禁止（只读引用数据的固定结构 `Dict`/`Option` 例外，判据见字典条款）；方向与行为由 Action 前缀加 Request/Response 后缀表达，既有项目沿用旧后缀的按「用户明确需求 → 本规范」偏离链记录理由；不用 `UpdatingXxx`/`UpdatedXxx` 一类时态对命名。异步消息体同族：`${Entity}${Event}Message`（`OrderCreatedMessage`、`UserSyncMessage` 一类），同为强类型契约载体，落 `message/` 目录；消息体用 `@Data` 类（消费端反序列化走 setter 绑定），公共包络字段 `eventId`（UUID 字符串，消费幂等键）与 `occurredAt`（`Instant`）必带，业务字段跟随其后，消费端以 `eventId` 幂等去重。
- Controller 入参出参只认载体对象形态。出参 `Result<T>` 的 `T` 为闭集三族：`Void`；功能载体 `${Action}${Entity}Response`（含非分页全量容器 `List${Entity}Response`）；固定通用结构（与 `Result` 同级的骨架固定件：`ListResponse`、字典结构 `Dict`/`Option`，闭集随骨架演进增减）——三族皆为跨服务通用 pojo（白名单为形、pojo 为准入：新增固定件须 pojo 且随骨架演进纪律入闭集），裸标量、JDK 集合（`List`/`Map`）、实体、裸业务对象一律不作 `T`（创建返回 id 也包进 `CreateUserResponse` 的 `id` 字段返回 `Result<CreateUserResponse>`，不直接返回 `String`/`Long`）；入参为「`@PathVariable` 标识（可带）+ `${Action}${Entity}Request`（可带）」四种组合——标识与载体（`PUT /users/{id}` + `UpdateUserRequest`）、纯载体（`POST /users` + `CreateUserRequest`）、仅标识（`GET /users/{id}`、`DELETE /users/{id}`，RESTful 资源寻址是入参唯一的非对象形态）、全 Void（无入参端点）；单对象响应以字段承载（`GetUserResponse` 平铺业务字段，不包装嵌套行对象），批量入参以字段承载，字段名标量标识取 `ids`、结构化元素取复数实体词（`DeleteUsersRequest` 内 `ids` 字段）；标量集合字段名带元素类型语义——`ids`/`codes`/`names`（装权限码叫 `permissionCodes`，不用被误读为对象列表的裸复数 `permissions`）；结构化批量元素立 `Item` 后缀族——请求容器内 `${Action}${Entity}RequestItem`（`CreateUsersRequest` 内 `List<CreateUserRequestItem> users`）；批量容器载体名同公式、实体词取复数（`CreateUsersRequest`/`DeleteUsersRequest`），容器名答「装的是什么」。集合元素一律 `Item` 族，方向后缀标语境：请求容器内 `${Action}${Entity}RequestItem`（批量创建/更新元素、高级筛选项），响应容器内 `${Action}${Entity}ResponseItem`（列表行、批量回执、导入结果项）——`Row` 后缀退役，原「投影行 vs 非投影」分族判据随之退役；投影约束条款化：列表行字段随实体演进，由条款与评审承载、不靠名字；方向由容器机械可导，但同一动作两侧集合的撞名场景（导入的请求元素与结果回执同族）必须区分——方向后缀一律式零例外，方向一致性落构建期机检；方向词与元素词双 token 定身份——尾缀 `Item` 定元素身份、`Request`/`Response` 方向词定语境；元素形状自主演进不与单项载体互相牵动——批量更新元素逐项携带标识即 `UpdateUserRequestItem` 自带 `id` 字段，单项 `UpdateUserRequest` 仍无 `id`（标识走路径）；契约件不互为数据源——载体转换的源是领域实体，载体不声明以其他载体或集合元素为参数的构造器与静态工厂（`CreateConversationResponse(ListConversationResponseItem)` 一类即契约间编译期耦合），各自从实体投影；单对象响应顶层平铺业务字段、不造行投影类；单字段直通包装禁令：响应载体唯一业务字段恰为另一本方载体时，平铺其字段或直接复用该载体（形态相同复用判据），不造零信息包装层（`ExportTemplateResponse` 内仅装 `ServerTemplate` 一类）——包装层必须自带聚合语义（多源组装、操作结果、文件下载分流）；分页列表端点响应为统一列表容器 `ListResponse<E>`（见下方列表条款）；非分页全量列表同容器 `ListResponse<E>`（单页全集形态），`items` 元素复用该功能的行元素类或按业务物命名，不因分页与否另造；公式域两层封顶不递归：载体内部更深层的嵌套对象（Item 内嵌套、载体内单对象字段、更深集合的元素）一律按业务物直接命名 pojo（树的 `Node`、条目 `Entry`、值对象 `Money`/`GeoPoint` 一类），不延续公式拼接——分界判据是一类一用与一类多用：直挂元素绑定单一功能的单一侧（请求侧待写数据与响应侧回执天然不同构），名字带功能与方向语境、受方向一致性机检；单对象载体携带的从属集合（查询角色详情返回权限列表）同属业务命名域——Action 语境归端点动作（查角色），集合元素是载体组成部分不是功能操作对象，按业务物命名（`Permission`/`RolePermission` 一类，中性可复用）；深层嵌套是跨载体跨侧复用的共享业务物，名字必须中性，公式语境会杀死复用；后缀即入域——类名带 `RequestItem`/`ResponseItem` 尾缀即进公式域受方向一致性检查，业务命名 pojo 无后缀天然域外；业务命名仍受语义主体条款管辖（泛指禁词照旧）；形态相同的端点可复用同一载体类。
- 层间协作对象：非 HTTP 契约的层间协作对象——工具回执（LLM 工具调用结果）、内部视图、操作快照，只在本方进程内流转、经栈内机制件序列化、不出 HTTP 边界——不入 `request/`/`response/`/`message/` 载体包，落所在服务包并以 package-private 限界，命名按业务物即名（中性业务名，语义主体条款管辖，不用 Request/Response 后缀）；跨模块复用需求出现时按布局判据演进，不预建共享包。
- 同一功能一个接口：一个功能一对载体（Request/Response 各一），消费方按需取用字段、前端容忍未知字段——容忍未知字段是演进宽容，不等于容忍出口永不履约的恒空承诺：载体字段集与出口真实提供的字段集一致，出口恒不赋值的字段（为形状一致保留的 `permissions` 一类死字段）即删除信号，恒空判定（字段在模块内无写点）落构建期机检；字段过多才拆同功能变体（`GetUserLiteResponse` 最小公开集 / `GetUserFullResponse` 全量），变体共享功能名、不加面词；不以消费面复制载体——查详情的管理端与用户自助共用 `GetUserResponse`，外部公开集即 lite 变体；不同功能各自载体（注册 `RegisterUserRequest` ≠ 建用户 `CreateUserRequest`，改资料 `UpdateMeRequest` ≠ 更新用户 `UpdateUserRequest`），判据是字段集与校验规则是否同一。一资源一控制器：同一资源路径只挂一个控制器类，资源子动作（注册）并入该控制器，不出同资源近名对（`UsersController`/`UserController` 同现即违例）。
- 载体与分层命名硬约束由构建期机检拦截（机检清单与机制分组见「构建期机检」），违例即构建失败，不靠评审兜底。
- 列表机制分层各归其位：列表入参基类 `ListRequest`（落 `-common` `web/` 包——`pageNumber`/`pageSize` 字段、归一 setter（判空赋默认、`pageSize` 上限 `MAX_PAGE_SIZE=100` 静默封顶）与常量 `DEFAULT_PAGE_NUMBER`/`DEFAULT_PAGE_SIZE`/`MAX_PAGE_SIZE` 一次声明全继承；分页列表入参继承基类、业务字段平铺子类，非分页列表入参（字典/树形等全集场景）不继承基类、按业务字段平铺）；分页参数消费一律经 `safePageNumber()`/`safePageSize()`（读侧归一兜底——Lombok 全参构造等路径可绕过归一 setter；无 get 前缀故不入 Jackson 序列化），不裸读字段；排序不入 API 入参——`ListRequest` 无排序字段，前端不传排序字段，列表统一由后端定序，默认 `order by id desc`（自增主键唯一即天然稳定：新数据在前、翻页不重不漏），特定端点需要其他排序时后端在查询内定死——排序是查询实现细节不是 API 契约，可排序白名单与注入防护随排序入参退役。`Pageable`/`PageRequest` 与 Spring 的 `Page<T>` 止步 Service 内部——仓库返回的 `Page<T>` 在 Service 消费并转成本方统一列表容器 `ListResponse<E>`，`PageImpl` 不出 Service（序列化形态随版本漂移、等价性只按 items 与 total 判定）。列表出参统一通用容器 `ListResponse<E>`（与 `Result` 同级的固定通用结构，落 `-common` `web/` 包，字段 `pageNumber`/`pageSize`/`total`/`items`）——分页场景回显入参页参数与 `total`，非分页全量场景单页全集（`pageNumber`=1、`pageSize`/`total`=items 大小，静态工厂 `singlePage` 组装）；行元素 `${Action}${Entity}ResponseItem`，分页与非分页同容器复用、不因分页与否另造，包络 `data` 直接为 `ListResponse<ListUserResponseItem>`，列表端点不另造任何列表响应容器类，其余端点仍按 `XxxRequest`/`XxxResponse` 成对。Top-N 有界查询（`findTop200` 一类 `findTop`/`Limit` 截断）是截断丢失不是分页替代——查询型真实增长数据的对外列表端点一律真分页，Top-N 只许内部消费（如 LLM 上下文构建）；其余端点仍按 `XxxRequest`/`XxxResponse` 成对。
- 方法参数默认以 POJO 参数对象传递，散装形参上限三个——「签名过长」的判定线即第四个形参：第四个起必须封装参数对象（普通 POJO，命名承载业务语义，不进 API 契约——对外边界仍是 Request/Response 载体）；仅一至三个互不相关的简单标量可直接传参；带 `Object... args` 尾参的断言与工具签名不受此限。
- 调用点实参与形参对应、实参语义明确：同类型相邻参数（两个 `String`、两个 `Long`）传参逐位核对形参声明，不凭位置臆对；实参用具名语义变量或具名常量，不以裸字面量或含糊变量（`data`、`flag`、`temp`、`str` 一类）传参。
- 协作对象变量——注入字段、方法形参、局部变量、测试替身字段——按该协作者在所在上下文承担的实际功能命名，名字回答「这个协作者在这里做什么」：功能即类型整体语义时名字与类型名重合（`UserRepository userRepository`、`PasswordEncoder passwordEncoder`，多数场景的自然形态，可机械核对）；功能特化或同类型多实例时名字跟功能走，注入字段并经 `@Qualifier` 对应（两个 `Clock` 注入 `orderDeadlineClock`/`paymentTimeoutClock`）；违例判据是名字与实际功能脱节，不是与类型名不等——集合复数（`accounts`，那是集合与分页变量的语义）与描述不存在机制的别称（`accountMapper`、`userDao`）均因脱节而违例；数据变量不在本条域内，名字跟值的语义走（集合与分页可复数），归「词性位格」条款管辖；注入按类型解析，字段名不作候选区分依据。
- 结构确定（编译期写得出字段与类型清单）的业务数据一律命名类型承载：载体（可变 `@Data`、不可变 `record`，判据见「命名与风格」Lombok 条款）、实体、专用参数对象。动态容器闭集禁用——Jackson 系 `JsonNode`、`ObjectNode`、`ArrayNode`、`TreeNode`，fastjson/org.json 系 `JSONObject`、`JSONArray`；裸 `Map`/`List` 不作业务数据形态（`List<Map<String, Object>>` 行集不裸出现在方法签名与契约 `data`）；万能型 `Object` 与无界通配符 `?` 不作方法参数、返回值、集合元素与字段类型（PECS 有界通配符 `? extends`/`? super` 按 JDK 惯例不受限）；进程内缓存持有 JSON 解析结果豁免为 `Map<String, Object>`（未知结构与统一表达双轨的分工见「命名与风格」JSON 序列化条款），不入契约 `data`、不落业务载体字段；`Pair`/`Tuple`/`Object[]` 匿名组装改命名 `record`；多值字段用集合类型，不用分隔符拼接字符串承载；二进制内容（文件、摘要、加密结果）不是结构化业务数据，`byte[]` 合法；真正的键值索引（code → 名称查找表、分组聚合）用明确泛型并命名用途，不作业务对象形态。序列化与转换机制层（Jackson 封装、Converter、Serializer/Deserializer）内部处理动态结构豁免、即转即离；三方协议载荷在防腐层内转换为命名类型，离开防腐层即为本方类型。
- 变体配置按值类型分治：类型切换、字段异构的配置（通知渠道、支付渠道、存储渠道一类）不是结构不确定——每个变体的字段清单编译期写得出，按命名类型承载：`sealed interface` 变族 + 每变体一个 `@Data` 类，统一载体装 `(type, 变族接口)` 字段；`Map` 只允许出现在解析与存储的直通瞬间（多态反序列化工厂、`jsonb` 列透传），即转即离，不进契约与业务层；新增变体 = 新 `@Data` 类 + 工厂分支。键集运行期定义、值类型统一的开放键值集（短信模板占位符、标签、元数据一类）允许显式泛型 `Map<K, V>` 装命名载体字段（如 `SmsNotification.params` 的 `Map<String, String>`）；判据是值类型必须统一——值类型异构的 `Map<String, Object>` 是匿名结构体冒充类型，违例，按变体配置建模。
- 具备独立业务语义的类定义为顶层类，不以嵌套类、静态内部类形式存在；一次性匿名实现不受限。
- Request/Response 载体与 Entity 转换优先显式代码或项目既有 MapStruct；避免未受控的反射拷贝造成字段漏填/泄露。

### 命名与风格

- 命名按英文习惯表达语义，不做中文大白话直译：先定语义再选词，不以中文语序拼英文；布尔判断用 is/has/can + 形容词（`isNormal`），不写 `judgeIfNormal`、`checkIsNormal` 这类逐字翻译。
- 词性位格：包名用名词；类型（具体类、枚举、异常）与变量回答「是什么」，用名词命名；动作方法回答「做什么」，用动词性命名、动宾优先。位格错装即按「先改名」重写：变量名动词化（`calculateTotal` 作变量）、动作方法名词化（`orderCreation` 一类）都是信号。既定例外各有具名先例，按对应条款执行、不视错装：能力接口形容词名（`Comparable`、`Ordered`、`Localizable`）；布尔判断 is/has/can + 形容词（访问器 `isXxx()` 由 Lombok 派生）；事件回调 `onXxx` 与生命周期 `before`/`after` 对；静态工厂按其条款词表；不可变 `record` 访问器随组件名（语言规范钉死）；语言自带成员（`Enum.name()`/`ordinal()` 一类）随语言规范。
- 命名元判据——机械可导的信息不进名字：凡可由使用处机械导出的信息（容器语境、传输方向、端点动作）不由名字承载，名字只承载使用处导不出的判断——业务物是什么、服务于哪个功能、本体归属哪族；已按此裁决的形态——环境变量名由 key 机械可导故不预写占位符、集合元素方向由容器机械可导故撞名场景才进名、深层嵌套语境由载体承载故按业务物即名、操作时态由端点与容器承载故分词前缀（`Merged`/`Updated` 一类）不作命名语境（指向物独立存在时用语义词正名，如 `MergeAuditEntry`）；新命名候选先问「名字里的信息，使用处导得出吗」，导得出即删。
- 语义主体：类型与变量名必须自含业务对象——名字里要找得到「这是个什么业务物」；方向与关系词只说方位与结果、不说承载物，不作语义主体——方位/流转 `Input`/`Output`/`In`/`Out`/`Upstream`/`Downstream`/`Source`/`Target`、结果 `Return`/`Outcome`、泛指 `Info`/`Data`/`Detail`/`Payload`/`Content`/`Value`/`Item`/`Element`、包装与泛对象 `Wrapper`/`Context`/`Object`/`Obj`/`Bean`/`Pojo`/`Thing`/`Stuff`/`Entity`、万能角色与占位 `Helper`/`Support`/`Worker`/`Assistant`/`Temp`/`Misc`/`Foo`/`Bar`（例词不尽，判据为准；`ApiOutcome` → `FeishuApiResponse`）；词表词本身是领域业务物时入名合格（任务域的 `Task`、助手产品的 `AIAssistant`）——拦截的是裸用与泛指组合（`InfoHolder`、`DataWrapper`）。
- 对象补全：动作与范围名必须补全对象——「最近发送」回答发送什么（`RecentSend` → `RecentSendMessage`，方向词可省为 `RecentMessage`）；命名不设长度上限，不为省字符牺牲语义，`msg`/`at` 一类截断同罪。
- 万能词不作方法名，例词（例词不尽，判据为准）：处置 `handle`/`handleData`/`process`/`processData`/`deal`/`manage`/`operate`、泛执行 `execute`/`perform`/`invoke`/`call`/`trigger`、转换 `convert`/`transform`/`transfer`、校验 `check`/`verify`/`ensure`/`test`；判定标准：看名字与所在类说不出它处理什么、产出什么即换业务动词；例词是复核清单不是禁用清单——词表词与领域业务对象组合即合格（`executeTask`、`createReport`、`syncOrders`，动作与对象俱全），违例是词表词裸用或配泛指词（`execute()`、`processData()`、`handleInfo`）；非行业通用缩写不用；既定词表动词（CRUD 五动词、查询动词分级、成对动词、静态工厂词表、`do` 前缀工作方法、`onXxx` 回调）由各自动词表条款管辖。
- 访问器按载体形态分治：可变 POJO（`@Data`）与契约接口走 JavaBeans——读 `getXxx`、布尔字段 `isXxx`、写 `setXxx`（`getStatus()`、`getCode()`、`getPage()`），接口、类、枚举同一套，手写或 Lombok 生成皆此形；不可变 `record` 访问器随组件名（`username()` 一类）。键基座访问器以键服务的域命名并挂 get：`getLocaleKey()`（locale 渲染域），不预支属性段；属性全键方法 `getMessage()`（`message` 属性的完整资源键）。
- 查询动词分级编码返回契约，同一接口对同一数据只用其一：`getXxx` 必得，缺失抛业务异常；`findXxx` 可空，缺失返回 null 或 Optional；`resolveXxx` 经策略把输入规范化为目标值（占位符、locale、视图名一类）；`loadXxx` 装载或刷新可缓存状态；`obtainXxx` 内部获取必然就绪的实例，未就绪即失败。调用点不查实现即可判定缺失行为。
- 成对操作动词对称且全库唯一（register/remove、before/after、pre/post）；同一概念不出现第二套动词。近邻概念用复合名词写全作用对象消歧（`BeanFactoryPostProcessor` 与 `BeanPostProcessor` 各自作用于工厂与实例），不用未加说明的缩写。
- 命名角色后缀取固定词表，一词一义：`Resolver` 策略式转换裁决、`Handler` 输入处置组件、`Processor` 流水线钩子、`Adapter` 接口桥接、`Registry` 可注册容器、`Holder` 对象载体、`Client` 三方集成出口门面（integration/{系统}/ 内包外消费该系统的唯一入口）、`Template` 操作模板、`Configurer` 配置定制装配（`WebMvcConfigurer`）、`Listener` 事件监听（`ApplicationListener`）、`Interceptor` 拦截横切（`HandlerInterceptor`）、`Properties` 类型化配置载体（`@ConfigurationProperties` 的 `XxxProperties`）、`Utils` 纯静态工具类（`StringUtils`，配 private 构造器防实例化）。新增类名从词表选词；表外职责词先给出仓外既定用法证据再使用，同一职责不另造同义词。
- 接口的实现类以策略命名，不用 `Impl` 后缀：类名说明选择的路线（`JpaOrderRepository`、`InMemoryOrderRepository`、`DefaultUserService` 一类），`OrderServiceImpl` 式命名只说明「它是实现」，不说明是什么实现；策略不分化时不为命名造形式化接口+实现两件套。`Manager` 仅限拥有某资源族生命周期的所有者角色（`TransactionManager`、`CacheManager` 一类），不作模糊职责词；说不出「拥有什么资源的生命周期」的类按角色词表另选词。
- 对外方法薄封装，真实逻辑下沉到 `do` 前缀的内部工作方法（`doGetBean` 一类），`do` 方法不直接对外暴露；静态工厂动词按语义选词——聚合组件用 `of`、转换既有值用 `from`/`valueOf`（`HttpStatus.valueOf`）、按已知上下文定位用 `for`（`ResolvableType.forClass`）、解析文本用 `parse`（`MediaType.parseMediaType`）、无实例族用 `empty`/`none`（`Optional.empty()`、`Collections.emptyList()`）、构建器入口用 `builder()`（`Stream.builder()`）；事件与回调方法用 `on` + 事件名（`onApplicationEvent` 式，业务侧如 `onOrderCreated`）；组件生命周期收口到框架注解或接口（`@PostConstruct`/`@PreDestroy`/`InitializingBean.afterPropertiesSet`），自定义生命周期对沿用成对动词条款。
- 接口小而单一，接口名即能力名（`Ordered`、`InitializingBean`、`BeanNameAware` 一类，一句话说不出能力的不建接口）；能力通过组合与接口注入装配，不靠继承层级堆叠；常量定义在所属类上（`HttpStatus.OK`、`MediaType.APPLICATION_JSON`），随类组织，不建 `XxxConstants` 收容类。
- 禁止通配符导入（`import xxx.*`），按类显式列出依赖；禁止在代码正文中使用全限定名，统一通过 `import` 语句引用并保持 import 顺序稳定——同名类并存（前后台 `UserService` 分包）是唯一例外，一方经全限定名引用消歧；不引入未使用的 import，新产生的多余 import、代码块与类一律删除，不依赖 IDE 自动清理兜底；存量冗余按最小变更原则不扩散、不随本次变更重写。
- 项目无格式化配置时 Java 代码缩进 4 空格；行宽上限取项目 Checkstyle/Spotless 配置，有配置以配置为准；避免注释掉的旧实现。
- 不散落魔法值；字面量收敛为具名常量并按功能归类，不维护单一巨型 Constants 杂糅类；可变状态取值优先用枚举承载；`long` 赋值用大写 `L`。
- if/for/while/switch 即使单行也加花括号；switch case 一律以 break/return 结束，不允许 fall-through；嵌套超过 3 层用卫语句（early return）、策略或状态模式重构；少用取反逻辑；`Boolean` 对象用于条件前注意 null 语义（仅 getXxx/isXxx 场景可直接判断）；覆盖 `equals` 必须同时覆盖 `hashCode`；浮点数等值判断用 `BigDecimal` 或精度阈值，不用 `==`。
- **代码零注释**：命名、方法提炼与类型承担全部可读性——需要靠注释才能看懂的代码按「先改名、再提炼方法」重写，不写注释补位；Javadoc、行内注释、`//` 与 `/* */` 一律不出现，类签名、枚举元素与参数的含义全部由名字表达；注释掉的旧实现删除，历史追溯交给版本管理。
- Lombok 与 record 按可变性分治：需要 setter 的可变 POJO（请求载体、消息体、`@ConfigurationProperties`、变体）用 `@Data` 类——无参构造 + setter 绑定是 Jackson 反序列化通道，归一字段手写归一版 setter（Lombok 对手写 setter 不重复生成），含敏感字段的类加 `@ToString.Exclude`（防 toString 进日志泄漏）；不可变载体（响应、包络、只读值对象）用 `record`——组件名即属性名、规范构造器即 creator，Jackson 零配置，归一写 compact constructor；`@Builder` 禁用（绕过 setter 与归一的校验旁路）；JPA 实体禁 `@Data`（自动 equals/hashCode/toString 触发懒加载代理灾难），用 `@Getter`、`@Setter` 与需要业务构造函数时的 `@NoArgsConstructor(access = PROTECTED)`（JPA 无参构造要求）；枚举字段访问器用 `@Getter`（如 `CommonErrorCodeEnum` 的 `getStatus()`/`getCode()`），禁 `@Setter`（值域不可变）；Service/组件手写构造注入，依赖注入不用 Lombok。
- JSON 序列化统一 Jackson（团队基线，Jackson 3 `tools.jackson` 命名空间），不引入 fastjson、gson。全局统一一只 `JsonMapper`，以 Spring 容器单例承载：`-common` 定义唯一的 `JsonMapper` `@Bean`（`JacksonConfig`，团队契约全部集中在此显式声明——日期时间 ISO-8601 UTC（与 `Instant`/`timestamptz` 存储口径一致）、未知字段容忍（同「外部调用与外部数据」条款口径），不走 `spring.jackson.*` 双轨配置）；自定义 bean 即接管 Boot 自动装配，Spring Boot HTTP 编解码 converter 与业务注入消费的是同一只——契约单点声明、读写两侧零漂移。业务代码用 mapper 一律注入容器这只，直接调用实例方法（`writeValueAsString`/`readValue`/`readTree`），不引入第二序列化路径：禁止 `new ObjectMapper()`/`JsonMapper` 自建实例、禁止定义第二只 mapper bean；测试夹具可就地构建。`Map` 与 `JsonNode` 双轨只建立在运行期接口不明确或确需统一表达时——结构编译期写得清字段清单的一律命名类型绑定走 `readValue`，不绕树不走 `Map`；双轨按去处分治：网络对象（三方载荷一类）以树承接，`readTree` 得 `JsonNode`，在防腐/转换层随即转换为目标命名类型，直通瞬间口径同变体配置条款，不以 `Map<String, Object>` 承接网络对象（逐层强转、缺失与 null 语义不可分）；内部缓存等进程内持有解析结果用 `Map<String, Object>`（`readValue` 配 `TypeReference`），重复读直取值，不逐次树导航；`JsonNode` 树模型仅序列化机制层（Converter、Serializer/Deserializer、防腐层）与未知结构承接瞬间使用、即转即离，不落业务载体字段、不跨方法传递（动态容器闭集禁令同源）；第三方库内部自建的 mapper 不受此限。
- 依赖一律构造器注入：协作 bean 声明为 `private final` 字段、经构造器装配（手写构造器），不使用 `@Autowired` 字段注入与 setter 注入——不可变、可脱离容器单测、漏依赖在启动期即暴露。
- 字符串、对象、集合判空用 StringUtils/ObjectUtils/CollectionUtils 等标准工具类，不手写空值判断，不保留冗余判空；返回集合时返回空集合，不返回 null。
- 工具方法优先 JDK 标准库、Spring 自带工具类与 Apache Commons（判空、集合、断言、IO 等）；不引入 Hutool（团队基线）。
- 有状态组件按职责命名，避免伪装成工具类；使用 Lombok 等注解时检查嵌套类型是否遮蔽注解名。

## API 与错误

### REST 契约

- RESTful 动词语义清晰：查询 GET、新增 POST、更新 PUT、删除 DELETE，路由声明绑定具体 HTTP 方法（`@GetMapping`、`@PostMapping` 等，不用未指定方法的 `@RequestMapping`）；URL 小写名词复数、不含动词，可带版本前缀（`/api/v1/users`）；URL 资源段不投影代码结构——Service/Controller/Registry 一类实现角色词不进路径。
- CRUD 五件套端点形态固定：`GET /users` 列表、`GET /users/{id}` 详情、`POST /users` 新增、`PUT /users/{id}` 更新、`DELETE /users/{id}` 删除，Controller 方法名即该动词（`list`/`get`/`create`/`update`/`delete`），Service 方法名按查询动词分级条款；非 CRUD 动作（重置密码、导出等）用 POST 加动词子路径（`POST /users/{id}/reset-password`），方法名即动作。导出/下载类端点返回文件（`ResponseEntity<byte[]>` + `Content-Disposition: attachment`，循附件下载先例），不造 `Result<XxxResponse>` JSON 载体——业务本质先行：先定用户拿到的是什么（文件/数据页/选项/回执），再选端点与载体形态。
- 入口业务动作有业务专名的以专名为方法名，不以存储视角的 CRUD 动词顶替——注册即 `POST /users/register`（方法名 `register`，载体 `RegisterUserRequest`/`RegisterUserResponse`），即便存储层是插入一行；会话资源同判据——`POST /api/v1/sessions` 方法名 `login`、`DELETE /api/v1/sessions/current` 方法名 `logout`（用户认知是登录/登出，不是创建/删除会话），载体以专名起头（`LoginRequest`，实体词由专名蕴含，不拼 `LoginSessionRequest`），`csrf`/`current` 为机制语义保留；当前主体的自服务资源固定 `/api/v1/me`：`GET /me` 详情、`PUT /me` 资料更新、动作子路径 `PUT /me/password` 改密，鉴权取会话主体——`me` 是寻址别名不是实体词，载体仍按 `${Action}${Entity}` 用真实实体词命名（`GetUserResponse`、`UpdateUserRequest`）。存量路由不批量改写，新端点按本条执行；确需偏离时显式记录。
- 响应按统一包络返回（基线类名 `Result`，`code`/`message`/`data`，项目既有包络连同类名优先）：成功路径 Controller 方法签名显式返回 `Result<XxxResponse>`（或 `Result<Void>`），以静态工厂 `Result.success(data)` 装配，HTTP 状态固定 200，不手工构造 `ResponseEntity`；业务失败以异常表达——`throw new ServiceException(...)`，由全局异常处理器统一映射为真实 HTTP 状态与包络错误结构；禁止 `ResponseBodyAdvice` 一类自动包络装配机制——接口签名必须与真实响应结构一致，自动包装让 Controller 签名说谎，误导调用方、文档与联调；确需自定义响应头或流式输出的特殊场景按「用户明确需求 → 本规范」偏离链记录理由。`Result` 定型：泛型 `Result<T>`（`record`），`code` 为 Integer——成功即 `CommonErrorCodeEnum.COMMON_SUCCESS`（`HttpStatus.OK`、`100000`，占通用域 100 的 000 号，成功也走六位错误码空间不留例外）、成功 `message` 固定 `"success"`（协议字面量，不参与 i18n），工厂闭集 `success()`（空包络）/`success(data)` 供 Controller 显式调用、`fail(ErrorCode, String message)`（message 由全局异常处理器按 locale 渲染后传入）仅全局异常处理器调用，`isSuccess()` 按 code 判定。
- 区分 HTTP 状态、平台包络码和内层业务码；HTTP 200 不保证业务成功。确认码的字符串/数值类型和真实响应结构，不凭字段名推断契约。业务状态冲突（库存不足、状态机不允许的转移、重复提交命中唯一约束）统一 `409 Conflict`；`422` 不使用，请求体语义错误并入 `400`。
- API 改动考虑兼容老客户端、分页约定、幂等请求、限流与鉴权权限边界。
- 接口契约与文档：团队基线经 springdoc/OpenAPI 暴露机器可读契约（`springdoc-openapi` starter，`/v3/api-docs`），接口文档与代码同源生成；每个端点方法标 `@Operation(summary = 中文一句话说明)`，载体类与字段标 `@Schema` 描述用途与约束，注解缺失的端点按未完成处理；手工文档与生成契约不一致时先核实代码现状再改。接口文档明确方法、路径、请求与响应字段的类型、必填条件、枚举值以及成功/失败示例；示例须与契约一致，足以让调用方直接准备联调请求；公共鉴权、签名、幂等与重试约定集中说明，区分公共错误和接口特有错误；字段命名与真实提供方契约一致，不把调用方字段名直接替换进去。密钥、密码等凭据不作为普通业务接口响应字段返回；外部尚未确认的字段、参数或行为显式标为待确认，不写成已验证事实。用户指定目录、编号或文档结构时按约束编写，交付前检查跨文件链接、示例与正文一致性，以及变更是否同步到关联文档。
- 手机号、证件号等隐私数据（敏感数据识别按 mv-security-standards「数据分级」）在响应载体（Response/ResponseItem）层脱敏后返回，不暴露原始敏感数据；掩码格式固定：手机号保留前 3 后 4（`138****5678`）、证件号保留前 6 后 4、姓名保留姓氏、邮箱保留首字符与域名（`u***@example.com`）、银行卡号保留后 4 位；机制统一经 `-common` 的 Jackson 脱敏注解 `@Sensitive(SensitiveType.PHONE)` 加类型化序列化器实现，序列化时统一掩码，业务代码不手写星号。

### 错误码

- 每个独立业务失败场景对应唯一错误码枚举常量，一个 code 唯一映射一个业务语义；不复用既有错误码扩展语义，新增失败场景同步新增枚举。常量名与语义必须落到具体失败场景（`ORDER_NOT_FOUND`、`INSUFFICIENT_STOCK` 一类），`OPERATION_FAILED`、`REQUEST_FAILED`、`BIZ_ERROR` 一类不指向具体场景的笼统常量禁止——它们天然一码多场景，直接违反唯一映射；系统级兜底由 `-common` 的公共枚举承担（`COMMON_INTERNAL_ERROR` 语义即「未捕获异常」），业务枚举内不自造同类兜底。前端按 code 分支，前后端语义严格对齐。
- **三元分离，一词一职**：`enumName` 是代码侧标识——以模块语义前缀开头（`ORDER_NOT_FOUND`、`USER_NOT_FOUND`），供代码引用与可读性；`code` 是数字契约——客户端与监控消费的唯一数字编号，`int` 类型，6 位数字、高三位业务域标识、低三位域内错误码标识；`getMessage()` 是文案键——完整资源键由接口派生（见下）。三者互不派生、互不混用：`code` 与枚举常量名没有任何派生关系，域号由域分配表人工维护、每业务域一号（100 为通用错误域 `COMMON_*`，全集见下条目录），域分配表是 `code` 唯一事实源（项目 ADR 或错误码字典登记）；序号 000 全表仅成功码 `100000` 占用，业务错误从所在域 `001` 起；全集唯一性（域号不越表、域内序号不重复）由单元测试扫描全部错误码枚举校验。错误码枚举按模块分域段，不设全模块合计的大合并枚举：一个业务域一个 `${Module}ErrorCodeEnum`（通用域 `CommonErrorCodeEnum`），只装本域段码——同一枚举内所有 `code` 高三位同段与全集唯一性同批扫描校验，跨域段即违例；域内序号自 `001` 顺序分配、容量 999，弃用码不回收复用。
- 错误码载体定型：每模块一个错误码枚举，类名 `XxxErrorCodeEnum`（模块语义名），统一实现公共 `ErrorCode` 接口；接口继承 `Localizable` 获得 `getLocaleKey()` 键基座，自声明三个成员——`HttpStatus getStatus()`（类型 `org.springframework.http.HttpStatus`，不以 int/String 承载）、`int getCode()`、`String getMessage()`（默认方法组合 `getLocaleKey()` + `.message` 为完整错误文案键，不参与构造函数），是 `ServiceException`、全局异常处理器与文案解析共同依赖的唯一类型，处理器与框架接线不耦合具体模块枚举。枚举构造函数只装 `status` 与 `code` 两个值，message 族一律不参与构造——键与文案是派生物不是字段。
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
| `COMMON_UPSTREAM_INVALID` | 100013 | 502 | 三方载荷反序列化与校验失败 |

- `getLocaleKey` 不作为枚举存储字段，由继承的 `Localizable` 按固定公式派生：`error.{枚举语义名}.{取值}`——枚举语义名去 `ErrorCodeEnum` 家族后缀（`OrderErrorCodeEnum.ORDER_NOT_FOUND` → `error.order.not-found`），与值域的 `dict.` 公式同构、仅类别前缀不同；`getMessage()` 默认方法组合基座 + `.message` 为完整错误文案资源键；将来扩展 `hint`（提示）、`suggestion`（建议解决手段）一类属性即加属性段与 properties 条目，枚举与接口不动；派生规则一处实现，文案键双语同批补齐按「国际化」完整性条款纳入项目检查。
- 业务失败统一抛 `ServiceException`（`RuntimeException` 子类，落 `-common` 模块）：构造只接受 `ErrorCode` 与占位符 args，args 只装数据值（名称、单号、数量一类，同「国际化」持久化形态口径）；不提供裸文案构造——文案在输出时刻按 locale 渲染，异常携带成品文案即绕过国际化。项目自定义异常有且只有 `ServiceException` 一个：业务代码不自建异常继承树、不定义第二个异常类（不定义 `XxxException` 家族），框架与第三方库自身异常原样抛出、由全局异常处理器兜底；需要携带业务语义时一律包装为 `ServiceException(ErrorCode, args)` 再抛。业务失败断言经 `Asserts` 表达，不手写 `throw new ServiceException(...)`：`isTrue(condition, errorCode, args...)` 业务条件断言，`notNull(obj, errorCode, args...)` 与 `notEmpty(collection, errorCode, args...)` 存在性断言且返回原值供直接赋值（`User user = Asserts.notNull(repository.findById(id).orElse(null), UserErrorCodeEnum.USER_NOT_FOUND, id)`）；不提供字符串基础校验断言——必填、格式属入口 Bean Validation，Service 不重复；新增断言方法按同一签名规约扩展（条件在前、`ErrorCode` 与 args 在后，失败即抛 `ServiceException(errorCode, args)`），不适用断言形态的复杂失败才直接 `throw`。跨界包络消费的零信任断言分层属微服务形态，不在本规范范围；单体形态下 `Result` 只保留 `success()`/`success(data)`/`fail(ErrorCode, String message)` 工厂与 `isSuccess` 判定，边界校验即入口 Bean Validation 与出参载体结构，外部响应与内部服务响应同守零信任，校验义务以控制边界划分，跨界即不可信。
- 全局异常处理器（类名 `GlobalExceptionHandler`，`@RestControllerAdvice`，落 `-common` 模块 `web/` 包）统一映射 `ServiceException`：HTTP 状态取 `getStatus()`，包络 `code` 取 `getCode()`，`message` 按 `getMessage()`（`getLocaleKey()` 基座组合 `.message` 属性段的完整键）经 `MessageSource` 以请求 locale 渲染、占位符参数取异常携带的 args；路由级异常显式映射——`NoResourceFoundException` 映射 `COMMON_NOT_FOUND`、`HttpRequestMethodNotSupportedException` 映射 `COMMON_METHOD_NOT_ALLOWED`、`HttpMediaTypeNotSupportedException` 映射 `COMMON_UNSUPPORTED_MEDIA_TYPE`、`OptimisticLockingFailureException`（未预判并发修改，判据见「数据库与事务」乐观锁条款）映射 `COMMON_CONFLICT`；未捕获的其余异常兜底映射 `COMMON_INTERNAL_ERROR`，响应不带堆栈。Bean Validation 入口校验失败（`MethodArgumentNotValidException` 一类）统一映射 `COMMON_PARAM_INVALID`，字段级明细以列表放包络 `data`（每项含字段名与按请求 locale 渲染的提示）；明细提示即约束 `messageKey` 的渲染结果，不在处理器逐字段拼成品句；校验失败必有字段明细，包络 message 与明细成对出现，不以通用提示替代明细。
- HTTP 状态取值一律用标准定义，不自定义：接口成员与 `ResponseEntity` 路径用 `org.springframework.http.HttpStatus` 枚举常量，过滤器等 servlet 层直写响应状态用 `jakarta.servlet.http.HttpServletResponse` 的 `SC_*` 常量；不另造状态数值、常量或枚举。
- 生产错误仅返回错误码、message 与 requestId，不返回堆栈；错误经全局异常处理器统一记录，不制造日志风暴。
- 用户可见文案（异常提示、响应信息）不在业务代码中硬编码中英文字符串；统一维护在 i18n 资源文件，经项目国际化机制（命令式渲染走 `MessageSourceAccessor`，判据见「国际化」）或 `ErrorCode` 关联的 messageKey 获取。

### 输入校验

- **所有外部输入均不可信：即使前端已限制，后端仍须独立校验并授权。** 浏览器、App、脚本、内部调用方、回调、消息和导入文件的输入均不可信；前端限制只用于交互体验，不能替代后端校验、认证或授权；各入口在解析与使用前独立检查来源、结构和约束；可信签名或认证只证明来源，不证明数据合法或已获业务授权。
- 基础校验（必填、类型、长度、范围、格式、集合数量及允许值）一律以 Bean Validation 约束注解声明，不手写等价判断；每个注解必须声明 `message` 且无豁免（messageKey 格式 `validation.{entity}.{field}.{constraint}`，如 `validation.user.username.notBlank`，实体、字段、约束三段缺一不可，`param.invalid` 一类不落到具体字段与约束的笼统键禁止），不依赖内置默认英文文案；Validator 经 `LocalValidatorFactoryBean` 接入项目 `MessageSource` 按请求 locale 解析，字段级明细即该键的渲染结果，禁止「参数异常」「输入有误」「格式不正确」一类不定位字段与原因的通用提示。HTTP 入口按接口契约约束必填、类型、长度、范围、集合数量及允许值：Controller `@RequestBody` 参数加 `@Valid`，嵌套对象与容器元素自身带约束注解时加 `@Valid`，并分别声明非空和数量上限；路径、查询、表单与文件等入口也须生效，方法参数校验按项目 Spring 版本配置并用实际请求验证；请求体及上传大小在网关或服务器配置上限，具体值按项目契约确定。
- Service 层在真实事务边界检查跨字段关系、业务状态、资源归属及操作权限，不重复基础校验——必填、长度、格式、范围已在入口经 Bean Validation 完成，方法体内手写等价判断即违规；从已认证安全上下文取得主体和租户，以服务端记录或可信配置确定价格、权限、状态等敏感事实，不以客户端提交值作最终依据。涉及并发的余额、库存、唯一性等不变量用数据库约束、条件更新或锁保证，不能只依赖先查后写。
- DTO 注解不会自动保护非 HTTP 入口：MQ 消费与内部方法调用经 `@Validated` 方法级约束或 `Validator` 显式执行。
- 同一字段的必填、长度、取值域、唯一性在数据库约束、后端校验、前端校验三处对应落地且口径一致，后端契约为权威口径；后端做拆分、加密、派生等字段变换时在契约记录变换前后映射，前端与库层对变换后字段建模；变更字段口径时三层约束与对应测试同变更提交。
- 校验失败按项目契约返回可定位字段及稳定错误码，按业务失败处理并记日志（字段名、错误码与 requestId），不静默降级；不进入业务写入、不泄露堆栈或敏感输入，避免输出 Token 和完整请求体。第三方响应、MQ 消息与回调按各自协议验证来源及结构，并在执行副作用前检查业务约束；文件内容校验不能只依赖扩展名或客户端声明的 MIME。

### 日志

- SLF4J 参数化占位符，不使用 System.out；日志文案一律英文（日志面向统一检索、聚合与跨语言排障，不按请求 locale 渲染），无敏感信息；避免日志打印账户机密与用户私密资料，敏感字段标记/脱敏。
- 级别判据：`ERROR` 需要人介入的失败（带堆栈与关键上下文）、`WARN` 可自动恢复或降级的异常路径、`INFO` 业务关键动作与外部调用出入、`DEBUG` 诊断细节（生产默认关闭）。
- `traceId` 与 `requestId` 经 MDC 写入并在日志格式中统一输出；凡开启新执行上下文的请求入口（HTTP 过滤器、MQ 消费、定时任务等）负责写入、异步子任务负责复制上下文，日志行不手工拼接这两键。
- 不重复记录同一 stacktrace；不泄露 Token/密码/PII 或全量请求体。

## 国际化

- 国际化是系统基本要求，不是可选项：任意系统最低支持双语——`zh-CN`（默认）与 `en-US`，从第一个对外接口起落地，不接受「先中文、后补英文」。
- 工程文案不参与 i18n：日志文案一律英文，不按请求 locale 渲染；业务代码零注释（判据见「代码与命名」）；i18n 的对象是「出系统边界给人看」的文案（接口响应、页面、通知、导出）。
- 请求语言解析：按 `Accept-Language`（或项目既定的 locale 载体）解析目标 locale，用户手动切换语言时以项目定义的覆盖载体（自定义 header 或参数）优先，解析失败回落 `zh-CN`；locale 一经解析，本次请求的全部用户可见输出（响应文案、错误 message、导出与通知内容）使用同一语言，不混排。
- 生成方判据：谁生成语义，谁负责翻译。前端界面文案由前端国际化；系统生成并在响应或载荷中输出的描述性文案（原因、备注、审批意见模板、通知、导出内容）由后端在生成时刻按目标 locale 输出译文，不以 messageKey 交前端二次翻译——这些文案会被持久化、异步消费或送出系统边界，生成时不翻译就没有可靠的翻译时机。
- 持久化形态：可能入库的系统生成文案（原因、备注、审计描述）落库存语义结构而非译文——`messageKey` + args；`remark`、`description`、`reason` 一类描述字段由系统写入时必须存 messageKey + args，不以任何语种的成品文案入库，出库展示按请求 locale 渲染；args 只装数据值（名称、单号、数量）与枚举型子原因（子原因同样 key 化），用户自由输入的原文属于数据，原样直存，不作为 i18n 对象。系统生成文案的 messageKey 一律挂枚举常量派生（判据见「枚举与类型安全」），不以裸字符串键入库。
- 渲染时机：库内存 key，出库必渲染——接口默认按请求 locale 渲染为译文返回（前端原样展示），导出、邮件、第三方推送在后端渲染成目标语言；项目声明需要客户端即时切换语言时，接口改返 `{key, args}` 由前端渲染。
- key 生命周期：key 只增不改语义，废弃 key 的译文长期保留，保证历史数据始终可渲染；仅审计强需求场景（要求留存「当时呈现的原话」）额外增加生成时快照字段并标注其 locale。
- 错误响应双层：`code` 是契约，前端可映射通用文案；系统判定的描述由后端按 locale 渲染为包络 `message`，前端原样展示。错误译文须可定位——说明哪个对象、什么错、怎么改，或同响应携带定位明细（字段级明细、requestId）；「参数异常」「操作失败」「请求失败」一类两样皆无的通用提示禁止。
- **后端需要国际化的文案按承载机制三分，代码定义语义的用户可见文案一律枚举承载**：`dict.` 前缀即 `Localizable` 家族——值域展示名（字典端点渲染）与系统生成文案枚举（审计原因、通知、导出表头一类）都落此家族；`error.` 前缀即 `ErrorCode` 家族——错误文案；`validation.` 前缀即 Bean Validation 注解家族——结构化字面量 `{entity}.{field}.{constraint}`，由实体、字段、约束推导，无枚举承载点，是唯一非枚举派生家族。键的全集即枚举常量全集（validation 除外），裸字符串键与散落 key 常量禁止，properties 每个键必须能溯源到枚举常量派生并由单测扫描校验。另两类边界除外：运营维护与开放值域的文案属数据，走数据字典表多语言列与内容管理；国家、币种、时区、语言一类平台展示名走 JDK/ICU 真源（`getDisplayName(locale)` 一类），不自建枚举与文案重复维护。
- 键语法全域四段 `{类别前缀}.{语义名}.{取值}.{属性}`，类别前缀与机制一一对应——前缀的唯一职能是把键路由到机制，同机制的第二前缀路由结果完全重合、纯冗余；现有三个：`dict.` 对应 `Localizable` 家族（值域展示名与文案枚举）、`error.` 对应 `ErrorCode` 家族（错误文案）、`validation.` 对应 Bean Validation 注解家族（校验文案，结构 `{entity}.{field}.{constraint}`），新前缀仅当出现新机制（新承载接口或新渲染路径）；末段必为属性段且无隐式默认——错误与系统文案默认属性 `message`、值域展示名 `label`、附加槽位 `desc`/`hint` 一类按需扩展，属性取全域统一属性词表；前三段是枚举派生的键基座（validation 除外）；模块信息全 key 只出现一次，不随文件拆分分家。
- 载体与放置判据：语言资源一律 `messages_zh_CN.properties` / `messages_en_US.properties`，与代码同源同审同回滚，不用数据库表存语言资源——表内改文案绕过审查与回滚、缺 key 无法静态发现；文案变更主语是运营的活动类内容属于内容数据，走内容管理方案，不冒充语言资源。语言资源由可运行 `-service` 模块持有——单入口一对、只装本服务渲染的 key；`-common`、`-api` 等库模块不携带 properties 文件——跨 jar 同名 basename 只有一个生效、另一个静默丢失（缺 key 不报错），公共库聚合全域 key 亦构成所有权错位；公共骨架键（`COMMON_*` 一类）的文案随各服务文件维护，齐备性按完整性条款逐服务核对。
- 枚举与数据字典：枚举展示名是语言资源，走 key 化 properties（如 `dict.order-status.pending.label`，基座加属性段派生判据见「枚举与类型安全」）随代码维护；数据字典表中运营维护的业务配置值属于数据，名称列需要多语言时用多语言列或关联语言资源，按内容管理处理，与「语言资源不进库」不冲突。
- 格式化与时区：日期、数字、货币按目标 locale 格式化（`DateTimeFormatter`/`NumberFormat` with locale），不硬编码格式模板；时间戳存储一律 UTC 或带时区，展示按目标受众 locale 与项目声明的展示时区换算，不存本地化字符串；复数等语法形态用 `MessageFormat`/ICU 机制表达，不靠拼接句子实现单复数。
- 命令式渲染入口：业务代码渲染文案统一经 `MessageSourceAccessor`（`I18nConfig` 装配），`getMessage(key)`/`getMessage(key, args)` 内部按 `LocaleContextHolder` 解析 locale，不直接注入 `MessageSource` 手取 locale；`getMessage` 的合法调用点仅机制层——全局异常处理器、字典端点渲染、通知与导出文案组装、认证出口渲染（入口点与拒绝处理器），业务散点大面积出现即文案未归位信号（应归位错误/校验/字典三条通道）。
- 完整性：新增 messageKey 必须双语文件同批补齐；错误码枚举关联的 messageKey 双语齐备纳入项目检查；前端文案硬编码由 lint 机器拦截（frontend-guide「构建期机检」）。运行期缺键不掩盖——`MessageSource` 不开启 `useCodeAsDefaultMessage`，缺键即抛异常由全局异常处理器兜底；构建期双语齐备检查是主防线，运行期 fail-fast 防漏网键带病进生产。

## 枚举与类型安全

- 实体中的状态、类型、角色、协议等枚举型字段用 Java 枚举承载，并全链路使用（存储、方法入参、返回值、查询条件、业务判断），不以 String 中转。
- 数据库存储的枚举值必须用可读语义字面量（如 `STARTING`/`STOPPED`/`PAUSED`），禁止用数字（1/2/3 等）作为状态值；落库映射遵循所选持久层框架（JPA 用 `@Enumerated(EnumType.STRING)` 保证存储值可读）的既定方案，同一项目不混用；映射变更涉及历史数据与兼容性，作为独立迁移评估。
- 值域封闭/开放判定与三种落库形态（枚举加 CHECK、版本化种子表、真表加真外键）按 mv-design-standards「关键规则」值域条款判定，本节定封闭值域在代码中的承载：封闭值域列带 CHECK 约束兜住封闭性，新增值随发版走 CHECK 迁移，只插数据行、无代码配合的「死值」不允许出现；封闭值域全链路标识用 code 不用自增 id——出入参、存储值、日志与对接报文一律携带 code，id 是存储实现细节（跨环境不可复现、重建即漂移），不进契约与日志；种子表以 code 作唯一键，暴露给运行时行真外键引用。
- 枚举承载完整类型：数据属性挂构造字段（枚举引用、数字、标识一类），需要国际化的属性一律不参与构造——实现为 `getLocaleKey() + "." + 属性名` 派生完整资源键（`getMessage()` → `error.order.not-found.message`），不硬编码文案也不存键；行为挂枚举方法或常量级覆写；按值分支的 switch/if 散落在多个 Service 中是行为未归位信号，分支收敛到枚举本体。值域枚举统一实现公共展示接口 `Localizable`（能力接口用真实形容词命名，如 localize 的形容词形 localizable，不用拼接缩写造词；`Enum` 后缀留给具体枚举；`getLocaleKey()` 访问器——键基座，即枚举名的键化形态，落 `-common` 的 `i18n/` 包）。`getLocaleKey()` 是派生不是存储：由接口按固定公式 `dict.{枚举语义名}.{取值}` 派生——枚举语义名去 `Enum` 后缀转 kebab-case、与字典端点 URL 段同源，取值小写、下划线转连字符（`OrderStatusEnum.PENDING` → `dict.order-status.pending`），派生规则一处实现；枚举自身不存键、不存翻译值。资源键 = `getLocaleKey()` 基座 + `.` + 属性段，属性词表全域统一维护（`message`/`label`/`desc`/`hint` 起步，新词登记后使用，单测校验键末段都在词表内）：值域展示名默认属性 `label`（字典端点渲染），错误与系统文案默认属性 `message`；枚举需要更多 i18n 字段时不再新增访问器——加属性段与对应 properties 条目即可，文案位扩展零代码；属性词一词一义——展示名就是 `label`，不设 `name`/`title` 同义属性；槽位只装自由文案位——字段本身是取值域时建模独立枚举、构造装枚举引用（如 `DataTypeEnum` 展示名走 `label` 属性段，分类 `kind` 建模 `TypeKindEnum implements Localizable`、展示名各自派生，均不设 `name`/`kind` 之外的重复属性）；运营可改的文案位不是枚举槽位，走数据字典表。
- 复杂流程策略化：行为需要依赖注入（Repository、RestClient 等容器 bean）或流程超出枚举方法承载时，升级为策略接口加每值一个 Handler/Adapter bean；枚举拿不到容器 bean，索引由 Spring 注入全部策略实现按 code 组装，枚举只作 key，不在枚举内持有 bean 或静态单例。新增封闭值 = 新枚举常量加新策略（如有）加 CHECK 迁移，一次发版完成。
- 开放值域（真表承载）的取值与展示名经该值域的列表或字典接口按请求 locale 返回，供给形态与实体 list 接口一致；前端消费约束见 mv-coding-standards 前端指南。前端需要枚举取值全集的场景（筛选、下拉等）提供枚举字典端点，URL 形态固定 `GET /api/v1/dicts/{枚举名}`（如 `/api/v1/dicts/order-status`），响应为 `Result<GetDictResponse>`（载体装 `options` 字段——`Option(value, label)` 字典选项是跨服务通用 pojo；裸 `List` 不是 pojo 不作 `data`，判据见「代码与命名」入参出参条款；label 已按请求 locale 渲染）；取值全集以该端点为唯一来源，不在多个接口各自重复定义。字典端点是 `-common` 固定件：`DictService`（枚举注册与渲染，`render` 返回 `GetDictResponse`）与 web 面 `DictController` 由 `-common` 提供，服务以 `DictService.register(枚举类)` 声明本服务值域，不自行实现渲染；`Option` 与 `GetDictResponse` 是固定通用载体（与 `Result`/`ListResponse` 同族，落 `-common`），不适用业务载体命名法。

## 角色与权限（RBAC）

- RBAC 按服务形态适用，不是所有服务的默认件：多用户系统（存在用户表、多人按角色分管操作）采用 RBAC 模型——用户经角色关联权限，授权判定只认权限点，不做用户与权限的直接绑定。单管理员工具端不建 RBAC——无用户表、无权限点与角色种子，入口防护按「认证与会话」单管理员工具端形态（env 哈希 + 内存用户）。无人类入口的组件（MQ 消费者、定时任务一类）同样不建 RBAC——RBAC 授权判定只发生在人类会话入口，非人类入口按其通道形态防护（消息通道走消息认证，任务入口不对外暴露），不属 RBAC。引入判据（毕业条款，见 mv-security-standards「认证」）：出现第二个真实操作者或权限需要分化，即接 IdP 迁正式用户管理与 RBAC 授予。
- RBAC 实现按权限分化程度分两档，升档判据是权限矩阵出现（≥2 个可授权操作语义需按角色区分），用户量与表数量不是判据：**起步档**不建 RBAC 表——角色落在用户表的角色信息上（会话主体 `ROLE_USER` 一类固定角色），管理侧走单管理员 env 形态（`ROLE_ADMIN`，见「认证与会话」），授权点即角色（`hasRole('ADMIN')` 一类）；**分化档**三件套——`role` 表、`role_permission` 关联表（角色↔权限点多对多）与权限点枚举（`PermissionEnum`，判据见下条），`UserDetailsService` 装载用户时查角色、展开角色下全部权限点、装配为 authorities 进安全上下文；降档不设——已分化权限不回退为角色字段。
- 权限点是 RBAC 的唯一判定单元，授权判定只认权限点、不做用户与权限直接绑定：权限点编译期枚举承载（类名 `PermissionEnum`，家族后缀判据同值域枚举条款），一个权限点 = 一个可授权操作语义（`user:manage`、`order:export` 一类），authority 值即权限点。功能权限点在入口层用 `@PreAuthorize("hasAuthority('权限标识')")` 统一校验（权限标识即 authority，与 RBAC 种子同源），不散落手写 `if (!hasPerm(...))`，自定义权限注解与集中拦截器不并用——特例按「用户明确需求 → 本规范」偏离链记录；Service 层不重复鉴权、只做数据范围过滤——资源归属、数据范围及状态相关授权在 Service 真实业务边界校验，使用当前可信主体与服务端数据（「只看自己的数据」属业务规则，不属 RBAC），统一功能授权不能替代对象级授权；前端无权限不渲染入口仅为体验优化，权限真源在后端。
- 权限点按业务操作定义且前后端共用同一权限标识：前端列表页面与后端列表接口是同一个权限点，前端删除按钮与后端删除接口是同一个权限点；页面可见性与接口授权不拆成两个权限分别设计。权限标识是稳定契约：统一定义、纳入接口文档交付，前端按标识控制入口可见性，后端按标识做接口授权；权限标识变更按契约变更管理，不前后端各自改名。
- 权限粒度判据：写操作一接口一点——POST/PUT/DELETE 及带副作用的动作接口各对应一个权限点（`order:create` 与 `order:export` 分开），写操作是审计与追责的最小单位；读操作一页面一点——列表、详情、下拉等查询合并为页面查询权限点，导出与敏感字段查看单独成点；页面受控入口（按钮、菜单项）必须绑定权限标识，某入口找不到应绑权限点即粒度拆分有误——要么并入页面级，要么对应写接口缺权限点。层级基线三级：域/目录、页面、操作，页面内出现操作分组时到四级，不再深。评审试金石：撤销一个权限点只影响一个操作、新增接口只需种子新增一个叶子，两条同时成立即粒度合适。
- 权限点组织为一棵树（节点即权限点，根为域/目录，父标识承载层级），树承载菜单渲染、角色授予勾选（父子联动展示）与种子归组；菜单不另立一棵树——菜单节点即权限树中的目录与页面节点，管理端按当前用户授予集渲染菜单与勾选授予。授权判定 exact-match 功能权限标识、不递归祖先节点，授予集合即勾选集合（含目录与页面节点）；数据权限不入树——「能做什么操作」属功能权限入树，「能操作哪些数据」走 Service 真实业务边界的对象级授权，树内不出现「只看本部门」一类数据范围节点。
- 权限点、菜单等结构定义没有运行时管理入口，作为版本化种子数据随代码发布（迁移脚本幂等 upsert，空库一键拉起，权限标识变更与代码同版本生效）；运行时只管理角色、角色-权限授予与用户-角色关系，授权调整是数据操作，不增删权限定义。

## 认证与会话

- 多用户系统（有用户表、多个可登录账号）认证通道按项目需求从两类承载中选配，可单用也可并存：本地原生密码账号（用户表 + BCrypt 哈希 + 本地注册/登录/改密，写法见下）与 OIDC 联邦登录（对接项目已确认的 IdP；IdP 选型是多用户系统的设计前置，见 mv-design-standards，未确认不开建 OIDC 通道）。双通道并存时身份归一：同一用户记录既可绑定本地凭据也可关联 OIDC 主体，两个登录入口并存，审计操作人从任一通道的主体解析到同一用户 id。
- OIDC 通道接入必须完整形态，四项缺一按未完成处理：授权码登录并校验 ID Token（签名、`iss`、`aud`、`exp`、`nonce`）；RP 发起登出跳 IdP `end_session_endpoint` 并同步失效本地会话，不以清本地会话冒充联邦登出；令牌生命周期闭环（过期刷新或重新授权，失效与过期令牌按未认证处理）；身份映射衔接（claims 映射本地用户与角色，审计操作人从 OIDC 主体解析）。不交付只含登录的半截接入。Spring 承载：`spring-boot-starter-oauth2-client` 对接 IdP，登录走授权码流程（`oauth2Login()`；公共客户端框架自动 PKCE，机密客户端按 IdP 能力启用并记录）；ID Token 校验由框架完成，不自研解析；登出配 `OidcClientInitiatedLogoutSuccessHandler` 跳 IdP `end_session_endpoint` 并失效本地 session；令牌过期经 refresh 或重新授权，过期令牌按未认证处理；身份经 `OAuth2UserService` 把 claims 映射本地用户与角色，`AuditorAware` 从 OIDC 主体解析操作人衔接审计基类；会话模型服务端 session。
- 认证与授权分离：入口层校验令牌并建立可信主体，按 RBAC 统一校验功能权限点；Service 从安全上下文取主体，按「角色与权限」检查对象级授权，不自行解析令牌。Spring Security 按认证形态配置过滤器链，不按端分段：多用户（本地密码账号或 OIDC）用服务端 session，无浏览器会话的纯 API 服务 STATELESS；端与角色以 RBAC 权限点区分（`@PreAuthorize` 入口层校验）；CSRF 按 API 形态显式决策并记录理由。浏览器自动携带凭据（session cookie）保护的写入与登出端点须实施 CSRF 防护，并核对 Origin 与 SameSite 策略；仅手工设置 Authorization 头且不接受自动凭据的 API 可评估关闭对应 CSRF 检查，记录适用范围，不因 STATELESS 全局关闭。
- SPA 会话与 CSRF 形态：会话资源端点固定——`POST /api/v1/sessions` 登录（方法名 `login`，载体 `LoginRequest`）、`DELETE /api/v1/sessions/current` 登出（方法名 `logout`）、`GET /api/v1/sessions/current` 会话状态（前端路由守卫的查询端点）、`GET /api/v1/sessions/csrf` 预取 CSRF cookie（返回 204，处理器参数注入 `CsrfToken` 触发签发）；四端点由 `-common` 固定 `SessionsController` 提供，服务装配 `AuthenticationManager` 即得，不自行实现控制器。CSRF 用 `CookieCsrfTokenRepository.withHttpOnlyFalse()` 并显式配 `CsrfTokenRequestAttributeHandler`——SPA 从 cookie 读原值直作 `X-XSRF-TOKEN` 头，默认 Xor 处理器对 cookie 原值校验不过即 403；非浏览器调用面（服务账号 Basic、内部契约路径）豁免 CSRF 并保留 Basic 认证；会话 cookie 显式声明 `SameSite=Lax` 与 `HttpOnly`。
- admin 端与 user 端会话相互独立：两端在 IdP 注册独立客户端（scope 区分授权边界），本地服务端会话各自建立互不互认；单端登出失效本端本地会话，IdP 统一会话注销后两端均需重新认证。
- 多用户本地密码账号认证：账号落用户表（唯一用户名、BCrypt 哈希、状态），只存哈希不存明文与可逆加密，经 `PasswordEncoder`（BCrypt）编码与比对；登录走 `AuthenticationManager` + `DaoAuthenticationProvider`（`UserDetailsService` 从用户表装载，禁用状态账号拒绝登录），会话模型服务端 session；注册与改密走用户自服务端点，改密先校验旧密码，改密后当前会话保持有效；密码强度最低限以 Bean Validation 在入口声明；公网可达时登录端点加限流，登录成败留审计日志（政策见 mv-security-standards「认证」）；审计操作人从会话主体解析衔接审计基类。
- 认证授权异常统一映射公共错误码：未认证映射 `COMMON_UNAUTHORIZED`，会话或令牌过期映射 `COMMON_SESSION_EXPIRED`，入口层功能授权失败（`AccessDeniedException` 一类）映射 `COMMON_FORBIDDEN`；登录端点失败响应统一 `COMMON_LOGIN_FAILED`，不区分账号不存在与凭据错误，防账号枚举；Service 层资源归属与数据范围失败按业务语义走业务错误码枚举，不统一吞成 `COMMON_FORBIDDEN`。不向客户端泄漏堆栈。
- 管理员口令哈希用 BCrypt/Argon2 一类自适应慢散列，经环境变量注入哈希值（`*_ADMIN_USERNAME`、`*_ADMIN_PASSWORD_HASH` 存 BCrypt 哈希，生成命令见 mv-delivery-standards credentials 分级表）；登录失败统一 `COMMON_LOGIN_FAILED`。无后台工具端用内存用户认证，不建用户表：自定义 `InMemoryUserDetailsManager` bean，从环境变量取管理员用户名与哈希（编码器 `matches` 做恒定时间比较），该 bean 存在时 Boot 自动配置的随机密码默认用户退位；会话模型服务端 session（登出即失效自然成立），不自建令牌认证；公网可达时登录端点加限流，登录成败留审计日志。有后台项目由启动期初始化器（`ApplicationRunner`）在 Flyway 迁移完成后按 env 幂等 upsert 管理员账号及角色授予（env 为准，每次启动对齐；env 未配置且账号缺失时抛出明确错误终止启动，日志记 created/updated/skipped 不记凭据值），口令以 BCrypt 哈希形态注入（部署侧离线生成，cost ≥10，passphrase 级口令），不注入明文，启动校验哈希形态（`$2` 前缀），误配明文拒绝启动；该账户不提供 UI 改密入口，改密 = 改 env 重启。种子脚本只含权限点、菜单、字典与内置角色定义，不含任何账号行。系统需要种子用户（初始管理员之外）用播种式：种子账号随启动期初始化器按 env 幂等 upsert（可与管理员同器批量播种，口令哈希按本条款形态注入），空库一键拉起即含可用账号，初始管理员是播种式的管理员特例；不用引导式——不设首次访问 setup 向导与一次性初始化端点（初始化状态靠运行时标志判定、装完即废的一次性通道是不可审计的常驻攻击面），需要自助建号走常驻注册端点（注册是常驻业务功能，不因初始化设立一次性通道），不引入「是否已初始化」运行时标志。
- 密码编码器用 BCrypt（团队基线）；CORS 显式白名单来源，不放开 `*` 与凭据并用的组合；开发期跨域经前端 dev proxy 承担，不为此放宽生产 CORS。
- 会话过期返回 `COMMON_SESSION_EXPIRED`，前端据此引导重新认证。

## 外部调用与外部数据

- 第三方平台联调先采用用户提供的测试环境信息，再查项目集成文档和已有测试配置，确认测试端点、应用身份、签名凭据配置方式及回调地址；缺项向用户询问，不在对话中索取密钥。凭据从项目密钥管理或未跟踪配置注入，不输出到日志；测试环境或凭据不可用时记录未验证的接口和阻塞项，不将单测冒充真实验签通过。
- **不默认信任外部系统：外部接口响应、MQ 消息、第三方回调与导入数据先校验结构、取值与来源（验签、来源标识）再使用；反序列化与校验失败映射 `COMMON_UPSTREAM_INVALID`（`BAD_GATEWAY`，三方载荷解包失败专用码）按业务失败处理并记日志，不静默降级、不用兜底默认值掩盖失败。外部返回的成功标志不替代本方执行结果的确认，以本地事务状态或幂等记录为准；外部传入的标识与取值不直接用作授权、资金等敏感决策依据，先按本方规则校验归属与合法性。**
- **三方协议线格式模型落 `integration/{系统}/` 独立子包：段名取协议词或三方系统词、一家三方一段（boss/crm/erp/llm）；类名跟本方词表不随三方原文——载体公式全库唯一 `${Action}${Entity}Request`/`Response`，本方与三方载体同式、归属由包位答（`request/`/`response/` 本方，`integration/{系统}/` 该系统），包络 `${系统词}Result`；字段名随三方线格式——它们是线格式件不是本方契约载体，载体机检以 request/、response/ 包位圈定范围（integration/ 不在其列）；各家响应结构不同构各自建模，不造跨三方统一响应模型——差异由防腐层出口转换吸收，出口转本方命名类型；三方自带响应包络定名 `${系统词}Result`（`BossResult`——机制同词、所有权靠系统词前缀，`JavaMailSender`/`KafkaTemplate` 同构思想），字段随各家线格式、包络家内泛型（`BossResult<T>`）；本方 `Result` 与三方包络无类型关系（词族相同不认同物，方向由前缀判），出口先验包络成功标志再解数据转换。**
- **integration/ 是三方集成域唯一落点，不限协议——HTTP/REST、TCP 二进制协议、三方消息平台、SFTP/文件、私有 SDK、适配器包装同按系统落位，一系统一段哪怕只有一个适配器类；项目栈内中间件不属三方集成域（消费与访问件按既有包位 `repository/`、`listener/`，回调端点落 external 面）；出口门面 `${系统词}Client` 为包外消费唯一入口，方法签名只认本方命名类型，单实现不造接口+实现两件套；包装三方 SDK 接口的适配件按词表用 `Adapter`。**
- 调用外部系统显式设置连接与读取超时，超时值小于上游请求预算；失败路径明确：重试只用于瞬时故障，指数退避 + 抖动 + 次数上限，非幂等、参数错误、鉴权失败不重试；熔断按失败率与慢调用比例触发，半开探测恢复，降级返回明确业务语义，不静默吞错；入口与关键下游设置限流，限流阈值来自容量评估，被限流返回 `COMMON_TOO_MANY_REQUESTS`（100010）并记录；解析容忍未知字段、不放过缺失必填字段，外部契约变更按「接口契约与文档」条款管理。
- Spring 应用统一用 RestClient（团队基线），复用项目 Jackson 转换器与既有拦截器；RestTemplate 已是维护模式，不用于新代码；WebClient 仅响应式栈。外部 HTTP 调用（第三方平台、外部系统）优先声明式（Spring HTTP Interface）：接口方法标 `@HttpExchange` 系注解（`@GetExchange`、`@PostExchange` 等），`HttpServiceProxyFactory` 配 `RestClientAdapter` 生成实现，引擎仍是 RestClient；不引 Retrofit。仅当必须编程实现时用编程式 RestClient：动态 URL、运行时才能确定请求形态的调用（如通用网关转发）等固定接口签名覆盖不了的场景。非 Spring 场景用 JDK 原生 HttpClient（`java.net.http.HttpClient`）。微服务间调用不在单体规范范围，不走本条款。
- 对接第三方平台按平台一个出口门面（`${系统词}Client`，判据见「外部调用与外部数据」集成出口门面条款）；签名、公共头、错误码归一等公共逻辑放 RestClient 拦截器（`ClientHttpRequestInterceptor`），不写进业务方法。防腐层：第三方 SDK、协议与数据模型在边界处转换成本方业务模型，不让外部类型渗透到 Service 层——防腐层负责鉴权签名、协议包络、超时、重试、错误码映射、字段校验与脱敏，业务层只依赖集成出口门面，换供应商时只改防腐层（三方载荷转换判据见「代码与命名」类型词汇表）；防腐层必须有契约测试或真实环境联调证据。

## 异步任务与后台作业

- 检查调度器、任务基类、异步执行器和异常处理器是否会捕获异常并误报成功；按框架机制明确返回失败、标记失败状态或传播异常，**日志不是失败状态的替代品**。
- 定时任务基线：触发用 Spring `@Scheduled`，不引 Quartz/xxl-job——多实例防重已由「状态扫描 + SKIP LOCKED 租约」方案（PostgreSQL，见 mv-design-standards integration-patterns）承载，任务框架自带协调属于重复机制；任务类命名 `XxxJob`，公共基类 `AbstractJob` 统一异常处理与失败标记。
- 异步消息资源命名公式：exchange `{项目}.{域}.{事件}`（topic 型，如 `shop.order.created`）、routing key 即点分事件名（与消息体 `OrderCreatedMessage` 对应 `order.created`）、queue `{消费服务}.{事件}`（如 `shop-service.order.created`），死信队列加 `.dead` 后缀；资源命名与消息体类一一对应，不另造第二套事件名。
- `@Async` 方法必须显式指定专用 executor（如 `@Async("orderImportExecutor")`），不落框架默认执行器——默认执行器不隔离，慢任务拖垮全局异步；每个异步域一个命名线程池（显式参数建池判据见「集合与并发」），池内任务复制 MDC 上下文（判据见「日志」）。
- 区分已接收、执行中、成功、失败，确保调用方或运维能关联任务标识并查询最终结果。重试考虑幂等、部分成功、次数上限及耗尽后的处理，避免只重跑整批造成重复副作用。

## 集合与并发

- 集合转数组用 `toArray(T[] array)` 传同类型空数组；不在 foreach 中 remove/add，删除用 Iterator；遍历 Map 用 entrySet，不 keySet 后逐个 get。
- `Arrays.asList` 与 `subList` 结果不可强转 ArrayList；原集合结构性修改会使 subList 抛 `ConcurrentModificationException`。
- 集合初始化指定预期容量；`ConcurrentHashMap` 键值均不支持 null，并发场景不依赖 HashMap 的线程安全。
- 线程池用 `ThreadPoolExecutor` 显式声明参数，不用 Executors 工厂直接创建，规避无界队列 OOM 与线程数失控。
- `SimpleDateFormat` 不定义为 static 共享，用 `DateTimeFormatter` 或 ThreadLocal（用后 remove）；`ThreadLocal` 用后 remove；volatile 不保证原子性，计数累加用原子类。
- 加锁顺序一致、锁范围仅覆盖临界区；并发修改同一条记录用行级锁、乐观锁或分布式锁。

## 数据库与事务

### 事务

- `@Transactional` 置于 Service 真实业务边界，明确事务的传播、隔离与 checked exception 回滚语义；业务方法抛 checked 异常且要求回滚事务时指定 `rollbackFor`（Spring 默认仅回滚 `RuntimeException` 与 `Error`），不模板式声明。查询型方法（list/get/export 一类只读场景）标 `@Transactional(readOnly = true)`——驱动层优化并防护误写；写方法不标 readOnly。
- 理解 Spring 代理与自调用问题：同类内部调用不经代理，事务等注解不生效；不在长事务中执行远程 HTTP 请求或慢操作（事务内不做网络 IO 或长时间等待）。
- 分布式事务优先讨论 Outbox 等替代方案并与团队确认。Outbox 模式要点：业务表与 outbox 表同一本地事务写入（事件 ID 全局唯一，记录状态、重试次数、下次重试时间、租约令牌与到期时间），PostgreSQL 默认采用状态扫描 + 租约领取——`SELECT ... FOR UPDATE SKIP LOCKED` 加行锁后写入新租约令牌与到期时间再提交，事务提交后投递、收到消息中间件持久化确认后按事件 ID 与租约令牌条件更新为已发送，租约被接管时旧投递器不得覆盖新状态；投递至少一次语义，消费端以事件 ID 去重并将去重记录与业务副作用置于同一事务，外部副作用使用对方幂等键或对账，不声称恰好一次；只清理已发送且超过保留期的记录，监控待发送积压、最老记录年龄、失败数与租约过期数。Saga 编排式优先，每步写明成功动作、失败动作、补偿动作、超时、重试上限与人工介入条件，不可自动补偿的外部副作用先做状态预留或对账；幂等写接口按业务唯一键或客户端请求 ID 去重，数据库唯一约束是最后防线。

### 数据访问

- **列表查询必须分页，不执行无边界全量查询；SQL 参数一律预编译占位符，不拼接。**
- 查询按本次所需指定列，不取全列；列表与报表场景用投影（DTO projection）替代实体全字段查询，即 `SELECT *` 的同等约束；分页大集合，限制最大 page size；避免 N+1 查询，考虑批量查询/缓存权衡。
- JPQL 中可能为 null 的参数显式 `cast(:param as string)` 再参与 `is null` 判断与函数调用——Hibernate 7 对 PostgreSQL 把无类型 null 绑定为 `bytea`，`lower(:p)` 一类函数调用即报表不存在。
- Repository 方法名用 Spring Data 派生动词（`findBy`/`existsBy`/`countBy`/`deleteBy`），两个以内条件用派生查询；条件更多、需投影或联表的查询改 `@Query` JPQL，`nativeQuery = true` 仅 JPQL 表达不了时使用并在交付说明记录理由；单行返回用 `Optional<T>`。
- 关联加载显式化：需要关联数据时用 fetch join 或 `@EntityGraph` 明确获取路径，默认保持懒加载，避免在事务外触发懒加载异常；此为默认行为，可按项目既有取数风格覆盖。
- 数据访问只经 Repository 接口承载：禁用 `JdbcTemplate` 与 `Connection` 层 `executeQuery`/`executeUpdate` 一类裸 JDBC 通道，SQL 与查询声明收口在 Repository（派生方法名或 `@Query`），Service 只消费接口方法；需要会话级控制（flush/clear、批量分段）时封装为 Repository 自定义实现，`EntityManager` 不出现在 Service 与 Controller。
- 新增或修改查询时核对索引、事务、幂等与并发安全。

### schema 与迁移

- 库层约束逐字段落位作为最后防线：必填列 `NOT NULL`，长度定类型上限并与后端校验同口径，取值域用 CHECK、字典表外键或受控枚举列，业务唯一性用 UNIQUE；迁移、脚本、并发与缺陷都可能绕过应用写入，不以「应用已校验」为由省略库层约束；确需免约束的列（如 JSON 内部结构、条件生效约束）在迁移说明记录理由。
- 字典是只读引用数据，生命周期判据定建模：凡生命周期由用户（业务操作）驱动的数据就不是字典——走业务实体建模：单独建表（类型化列与约束）、各自 CRUD 载体与端点，不做成字典。禁止统一字典大表：不建 `dict_type`/`dict_code`/`dict_value` 一类键值对通用表装载多类字典——键值对把每类数据的天然结构压成字符串，类型约束与引用完整性全失；每类引用数据各自建模——结构化引用数据各自建表（字典项天然同构，`dict_item` 单表类型化列不属被禁形态），小而稳的枚举型走 Java 枚举（`@Enumerated STRING`）；字典项由初始化/迁移通道预置（与账号播种同器），不设字典管理写端点；值域与权限点集合出口唯一——树形/字典端点是唯一事实源端点，不另设码集或 ID 列表端点（与权限树重复事实源的码集端点不设立），码与展示名随集合端点下发。消费载体为固定通用结构：`Option`（`value`/`label`，一个选项，骨架已有）与 `Dict`（`type`/`label`/`items`，一类字典的分组整体）——record 定义、裸业务名不带功能语境前后缀（功能词为多功能并存区分而生，只读引用数据只有一种消费语境，与 `Result`/`ListResponse` 同理）；实体仍不出 Service，存库字典的转换在 Service 出口完成。查询形态：按类型查选项返回 `Result<ListResponse<Option>>`，全量分组拉取返回 `Result<ListResponse<Dict>>`；机制侧枚举字典端点（`GET /dict/{name}`，骨架件 `DictService`）承载封闭值域，业务字典接口承载开放值域——消费判据见 frontend-guide「数据获取与服务层」。
- 主键策略：代理主键 `BIGINT` 自增（`IDENTITY`），是业务实体的 REST 寻址标识——CRUD 五件套 `{id}` 与创建响应返回值即它；字典与值域行的对外标识不用自增 id、用业务 code（跨环境重建漂移，封闭值域标识条款同源）；存在并发写同一行（状态机实体一类）的表加整型 `version` 乐观锁列，JPA `@Version` 承载：业务预判的冲突在 Service 显式翻译为域内冲突码，未预判的 `OptimisticLockingFailureException` 由全局异常处理器映射 `COMMON_CONFLICT`（HTTP 409）。存量项目已有既定主键方案（如雪花 ID）时沿用且不混用其他方案，新项目按本条默认。
- `spring.jpa.hibernate.ddl-auto` 固定 `none`——schema 真源唯一是 Flyway 迁移脚本，Hibernate 只承载映射、不参与建表改表；统一使用 Flyway（版本化迁移随应用启动执行），不引 Liquibase；默认不得随应用镜像回滚反向执行，schema 迁移与大表 DDL 执行策略见 mv-coding-standards 仓库 `references/schema-migrations.md`。
- schema 全量版本化：建表、索引、约束、种子/字典数据一律进版本化迁移脚本（Flyway；账号行除外——账号播种经启动期初始化器，判据见「认证与会话」），与代码同仓库同版本发布，空库一键拉起，部署与回滚不做手工 SQL；种子/字典数据同样版本化，不以手工导入 dump 作为初始化手段。
- 执行通道：migrate 由流水线自动执行，人工只参与审批、不手工逐库执行 SQL，发布窗口不承担长 DDL——开发/测试随应用启动自动执行，生产仅 validate、migrate 走发布流水线步骤或 init job，工单治理团队经变更平台（Bytebase/Archery 等）审批通过后自动执行。
- 脚本纪律：版本号用全局单调递增整数（`V1__`、`V2__`…），不用日期时间戳式；同一版本脚本全环境只提交一份；脚本一经任一环境应用即不可修改，修正以追加新脚本实现（改动已应用脚本会因校验和不一致使 validate 失败）；多库项目迁移按方言分目录（`db/migration/{vendor}`），方言专属 SQL 不进公共目录；Flyway 脚本描述段用 `动词_对象` 英文 snake_case（如 `V23__add_order_status_index.sql`）。
- 大表 DDL（千万行级或预计执行超分钟级）先判定执行路径，再决定能否直接进迁移脚本：能走秒级/在线算法的显式声明算法，不兼容时快速失败，防静默降级成阻塞重建；执行前排查长事务，设小锁等待超时（PG `lock_timeout`），锁等待超时即失败重试，防锁请求排队阻塞全表；预检（`EXPLAIN ALTER TABLE`、squawk 等 lint）只证明算法、不证明执行瞬间锁队列状态，锁等待超时设置不可省。方言等价写法（团队基线 PostgreSQL，其余方言服务既有项目，不作新项目选型依据）：秒级加列用常量默认值，在线建索引用 `CREATE INDEX CONCURRENTLY`（迁移须关闭事务），收紧约束 `NOT VALID` + `VALIDATE` 两步，重建类兜底 pg_repack / reshape；MySQL 8 用 `ALGORITHM=INSTANT`、`ALGORITHM=INPLACE, LOCK=NONE`、gh-ost/pt-osc；TiDB/OceanBase 原生在线 DDL。重建类变更按数据库版本、表规模与具体 DDL 分别评估锁、扫描及数据重写，不把改类型、加约束和删列统一判为重建；PostgreSQL 唯一约束可先 `CREATE UNIQUE INDEX CONCURRENTLY` 再 `ADD CONSTRAINT ... UNIQUE USING INDEX` 关联，CHECK / 外键按支持范围用 `NOT VALID` + `VALIDATE`，不把该写法套到 UNIQUE；并发建索引须在事务外执行，失败后检查并处理无效索引；确需外部工具时 migration 记录实际执行与验证结果，无在线条件时安排维护窗口，不在业务高峰直接执行。
- 结构演进走 expand–contract，应用对上一版 schema 兼容：新增列先可空/带默认（与在用版本兼容），回填或双写后切读，旧列延迟到后续版本删除，每步可与在用版本共存；回填按主键游标分批限速，不放单条大 UPDATE，收紧 `NOT NULL`/`UNIQUE` 前先回填并核实无冲突；schema 不依赖反向 DDL 回滚。

### 实体与字段

- 业务表统一审计字段 `created_at`、`updated_at`、`created_by`、`updated_by` 并实现自动填充；同一组审计字段只在公共基类声明一次：≥2 个实体携带同一组审计字段时，字段集中到 `@MappedSuperclass` 基类 `BaseEntity`（基类落实体所在模块），挂 `@EntityListeners(AuditingEntityListener.class)`，字段用 `@CreatedDate`、`@LastModifiedDate`、`@CreatedBy`、`@LastModifiedBy` 标注，配置类加 `@EnableJpaAuditing` 启用，业务实体继承取得，不在各实体重复声明；操作人经 `AuditorAware` Bean 从当前认证上下文解析，不在业务代码逐实体手写填充；`created_by`/`updated_by` 存本地用户 id，不存 username 或 OIDC subject——id 稳定，不随改名或换 IdP 漂移。
- 删除即物理删除（`DELETE`），不设逻辑删除列；需要回收站语义由业务状态承载（状态机值如 `ARCHIVED`）。
- 时间按语义选型：绝对时刻用 `Instant` / `OffsetDateTime`（PostgreSQL `timestamptz`），业务日期用 `LocalDate`（`date`），不带时区的业务本地时间才用 `LocalDateTime`（`timestamp without time zone`）并明确所属业务时区；`timestamptz` 不保留原始时区标识，业务需要重现用户原始时区（如按用户本地时区展示）时另存 zone ID 列；不混用 `Date`。
- 实体类名 `${Entity}Entity` 落 `entity/`（`UserEntity`），与 Controller/Service/Repository 角色后缀同族；表名取业务实体词的 snake_case 复数形态（`users`、`order_items`），与 URL 资源词同形态——此为内部一致性选型，JPA 隐式命名策略默认单数，故表名显式 `@Table(name = ...)` 声明；数据库对象名（表、列）一律 snake_case，Java camelCase 字段经 `@Column` 或等价注解显式映射，禁止依赖隐式命名策略。
- 数据库对象命名公式：索引 `idx_{表}_{列}`（多列下划线连列）、唯一约束 `uk_{表}_{列}`、外键 `fk_{表}_{引用表}`、检查约束 `ck_{表}_{语义}`。

## 缓存与 Redis

- **任意 Redis key 写入必须带过期时间**：字符串写入带 EX/PX（`opsForValue().set(key, value, Duration)`），集合与结构类写入后用 `expire(key, Duration)` 补齐约定 TTL，不出现无 TTL 写入路径；清理一律靠过期，不做人工清理任务；分布式锁持有租约 TTL 与续期机制显式设计，不出现永不过期的 key；确需长期驻留的键先确认其属于可再生成数据并记录理由。
- Redis key 命名格式 `{模块}:{对象}:{标识}` 冒号分段（如 `user:profile:123`、`order:pay-lock:202501010001`），模块段保证全库唯一；禁止无分段裸 key，禁止跨模块复用同前缀。
- Redis 是可丢弃的缓存与临时状态承载，不是数据真相：业务真相在 PostgreSQL，缓存不可用或缺失时回源数据库即恢复正确；需要持久保存的数据落库。
- Redis 实例不开启持久化（RDB/AOF 均关闭），代码不得依赖重启后仍存在的数据；实例或进程重启后的数据丢失不构成业务影响。
- 业务不强依赖 Redis：应用可独立于 Redis 启动（惰性连接）；运行中 Redis 不可用时，缓存类功能降级回源继续服务，借 Redis 表达的互斥、幂等等语义按安全侧失败（拒绝执行或显式排队，不放行并发），不出现数据错误；降级路径与受影响功能在设计阶段写明。调度防重等强协调优先用 PostgreSQL 或任务框架自带机制，不依赖 Redis 状态。
- Redis 接入用 Spring Data Redis，客户端用默认 Lettuce；`@Cacheable` 声明式缓存的 TTL 统一在 `RedisCacheManager` 按 cacheName 配置（`RedisCacheConfiguration.entryTtl`），不在调用点散落硬编码时间；方法级不一致的过期需求改用显式模板调用承载。

## 配置

- **配置与 Secret 分离：敏感配置（密钥、令牌、连接串）统一走环境变量或配置中心，不提交仓库、不硬编码；`.env.prod` 等生产配置不提交 Git。**
- 多环境差异用框架 profile 机制管理（Spring profile）；配置文件优先 YAML（`application.yml`、`application-{profile}.yml`）。
- 每个新增配置项必须先在配置文件定义，不在代码里散落（字段初始化、构造器默认参均不允许）。
- 环境变量覆盖默认经宽松绑定生效：环境变量名由 key 机械可导——点与连字符都转下划线、整体转大写（`app.mail.host` → `APP_MAIL_HOST`、`spring.ai.openai.api-key` → `SPRING_AI_OPENAI_API_KEY`、`cache-expire-minutes` → `CACHE_EXPIRE_MINUTES`）；配置文件只写默认值原语（`host: 127.0.0.1`），部署覆盖直接注入对应环境变量，不预写 `${ENV:default}` 占位符定义环境变量——自造前缀的占位符（`MOCKX_REDIS_HOST` 映射不到 `spring.data.redis.host`）是与宽松绑定并存的第二套命名，不设立；环境变量不用与文件拼写一致的小写变体。
- 业务自定义配置用 `@ConfigurationProperties` 类型化绑定并按业务域拆分，不合并为单一巨量配置类，载体落业务模块 `config/`（`-common` 无业务语义，属性载体不进），属性载体用 Lombok `@Data`（无参构造 + setter 绑定），启用经 `@ConfigurationPropertiesScan`；属性载体只自定义 Spring 生态无官方实现的设施——Spring Boot/官方 starter 已带属性绑定的（mail 的 `spring.mail.*`、LLM 经 spring-ai-starter 的 `spring.ai.openai.*`）直接用官方前缀，不自建同名载体、不复制官方字段；生态空白成立时载体名随设施词：业务设施词随项目取词（`SmsProperties`/`app.sms` 按需设立），协议锚定的设施按官方装配定属性空间——对象存储统一 S3 协议，客户端走 spring-cloud-aws starter：`S3Client` bean 与 `spring.cloud.aws.s3.*` 属性由 starter 官方装配绑定，官方绑定存在、生态空白不成立，不自建属性载体；供应商与端点差异（MinIO/RustFS/公有云 S3 兼容端点）全部走配置吸收，不按供应商分载体、不设第二套属性类；禁止 `@Value` 注入；key 用 kebab-case（如 `app.cache.expire-minutes`）。

## 健康探测与运行期约束

- 可运行服务暴露 readiness 与 liveness 双探针端点：`application.yml` 显式设置 `management.endpoint.health.probes.enabled: true`（部署到 k8s 时自动启用，Compose 等环境必须显式开启），端点为 `/actuator/health/readiness` 与 `/actuator/health/liveness`；`management.endpoints.web.exposure.include` 最小化放开（health 必开，每多开一个端点须写明消费方——探针、监控台或运维脚本，默认不开）。
- 两个端点检查内容分离：liveness 只反映进程内状态（死锁、关键线程停摆），不聚合任何外部依赖——基础设施抖动若进入 liveness 会放大成容器重启风暴；readiness 反映可接流状态，聚合关键依赖（连接池等）检查，失败时摘除流量、恢复后自动回归，不重启进程；可降级的非强依赖（缓存 Redis 等）不进 readiness 聚合，经运行指标与告警观测（告警判据见 mv-ops-standards）。readiness 端点同时是交付门禁探活地址。
- 自定义 `HealthIndicator` 只做组件可用性判定，不在健康检查里跑慢查询或重逻辑；镜像 HEALTHCHECK 用 `start_period` 覆盖启动期，防止启动中被判死。
- 指标暴露：Spring Boot 应用暴露 Micrometer 指标（`/actuator/prometheus`），最小指标集为 JVM 内存与 GC、HTTP 请求量与耗时分布、数据库连接池活跃数、消息队列积压；暴露端点不公网开放。
- 运行期行为必须明确并文档化：schema 策略（`create-drop` 仅限临时环境，生产禁止自动重建）、惰性依赖（应用可独立于缓存/MQ 启动，依赖宕机时的失败范围）、调度任务周期与数据保留策略、重启后恢复运行态资源。
- 发布版本遵循语义化版本 `vMAJOR.MINOR.PATCH`，产物含 commit 溯源信息；分支模型与主分支保护按 mv-git-publisher 团队 Git 基线执行：默认分支 `main`、日常开发在 `dev` 分支（开发提交不直接落 `main`）、线性提交历史、禁止 merge commit 与强制推送。

## LLM 集成

- LLM 集成统一使用 Spring AI（团队基线）：对话补全、流式输出、结构化输出（`.entity()` 类型化映射）、Function/Tool Calling、RAG（Embedding、VectorStore、Advisor）等一切模型调用都从 `ChatClient` 起步，不自研 HTTP 客户端直连模型 API，不重复实现其已有的鉴权包络、重试与流式解析；多步编排优先用 Spring AI 自身能力（`ChatClient` 链、Advisor 链、工具调用组合）实现，编排逻辑随业务代码维护，不引入平行编排栈。
- 不引入 Spring AI Alibaba（团队基线）；模型接线统一用 OpenAI 兼容 starter（`spring-ai-starter-model-openai`）指向网关或各家 OpenAI 兼容端点，不引入 provider 专属 starter 或 SDK（如 ollama、dashscope）；换模型只改配置（base-url、model、api-key），不改代码。
- 连接信息（baseUrl、apiKey 等）按「配置」条款经配置文件注入，不硬编码；模型与参数随配置切换，不写死在代码。
- 模型响应按外部系统对待：结构校验不过按业务失败处理并记日志，不静默降级。

## 集成组件边界

- 集成组件封装鉴权、协议包络、超时等技术机制，业务侧保留业务接口与决策；只实现组件的任务，不自动扩展成服务接线与业务编排。
- 修改拦截器、结果转换、重试器或自动配置时，检查当前依赖版本的实际执行链；确认结果转换影响的是最终类型绑定，而不只是响应对象的某个访问器。
- 用最小运行时集成覆盖真实客户端、序列化、Spring 注册与配置绑定；保留正常响应、业务失败包络、连接失败和重试耗尽场景；不要 mock 掉待验证的框架扩展点。
- 重试必须有明确上限、计数递增和终止路径；只有可安全重放的操作才重试；检查成功响应是否会误入重试，以及框架是否会重新执行请求前置钩子。
- token 失效重试时，确认刷新后的凭据已写入实际重放请求——仅驱逐缓存不保证旧请求头被替换；多实例共享 token 时，结合服务端失效语义设计刷新锁、缓存与并发测试。
- 配置含路径模式或特殊字符 Map 键时，通过真实 Spring 绑定检查最终键值；新增接口包后检查扫描注册、Bean 注入以及拦截器的作用范围。
- 保持模块依赖无环，技术装配与核心逻辑耦合时经端口接口隔离；装配根负责接线，不将业务决策藏入技术拦截器。

## 测试

定「哪层测什么、测到什么程度」与后端测试代码写法；测试的构建期执行通道（CI 步骤、流水线）由项目承担，本规范只定测试内容与底线。

### 分层与口径

- 分层默认口径：**单测覆盖纯逻辑（工具、计算、状态转换、边界条件），集成测试覆盖持久化与事务（真实隔离数据库），业务 E2E 按业务风险覆盖完整用户旅程**；不用全量 E2E 追求覆盖率。
- 后端每个新增或修改的 Service 公有方法至少有一条失败路径用例；Controller 层不重复测 Service 已覆盖逻辑，经 Web 层切片测试只测参数校验、错误码映射与鉴权。
- 业务 E2E 按业务风险选择完整用户旅程并验收到业务结果：带认证的 CRUD 项目默认覆盖登录、核心列表、一条核心写操作、登出，公开站点、API 服务与批处理按实际入口裁剪；按业务适用性与风险覆盖替代和异常流程、失败恢复、状态转换、跨系统一致性、重复与并发操作、金额计算及外部副作用，记录选择和裁剪依据。**真实业务 E2E 必须连接测试环境中的实际后端服务，验证业务结果及适用的跨系统状态与副作用；全 Mock 不算真实 E2E。** 测试环境或依赖缺失时继续不依赖该环境的工作，记录真实联调和 E2E 未执行、阻塞原因及待补验证，不以替身结果冒充。
- 业务逻辑与行为改动必须写单元测试，涉及金额计算、授权、状态机或并发的逻辑另加集成测试；测试覆盖正常路径、边界条件、异常和并发/事务场景。
- 覆盖率基线：后端核心包行覆盖 ≥70%、分支 ≥50%（项目可上调，下调须项目 ADR 记录）；统计范围排除生成代码与纯载体类（Request/Response/ResponseItem），经构建工具覆盖率插件（Maven 常用 JaCoCo）产出；项目未配置覆盖率门槛时不擅自引入，先与团队确立。
- 缺陷修复先补一条复现该缺陷的失败用例再修复，修复后该用例转绿；不补用例的修复在交付说明说明原因。
- 测试代码与产品代码同一分层纪律：一个测试类对应一个被测单元，命名 `<被测单元>Test`；测试随产品代码同一变更提交；使用项目现有测试工具栈，不为规范而更换框架。
- API 测试直接调用 HTTP/API，按接口适用性验证请求参数、响应契约、状态码、业务规则、认证授权、边界、错误处理和数据影响；可使用受控依赖，不能将其结果当作真实业务 E2E。
- 性能与负载测试按项目风险安排：有明确吞吐/延迟目标、高并发或大促场景时，先定负载模型与阈值，再选工具与场景；压测结论写明环境、数据量、并发与瓶颈，不以一次压测代替容量规划。
- **未实际运行的检查与测试明确写「未执行」，不虚构通过。**

### 写法要点

- 测试框架用项目既有栈（基线 JUnit 5 + Mockito + AssertJ 断言），不为统一而更换；断言用 AssertJ 链式断言，异常路径用 `assertThatThrownBy` 断言异常类型与业务语义；参数化场景（同一逻辑多组输入）用 `@ParameterizedTest`，不在一个测试方法里循环多组断言；测试方法名表达场景与预期（`createUser_duplicateEmail_throwsException` 一类）或用 `@DisplayName` 中文描述场景。
- 只测被测单元的对外行为，不锁内部实现细节（私有方法调用次数一类）；mock 只用于被测单元的直接协作者；Service 纯逻辑单测可替身 Repository，查询、事务与数据约束仍须由真实数据库集成测试验证。
- Controller 用 `@WebMvcTest` 切片：绕过前端直接构造 HTTP 请求，只测参数校验、错误码映射、鉴权与序列化；覆盖缺失、null、空白、长度及上下界、非法枚举、嵌套对象和集合上限，合法边界值也须通过，并针对路径、查询、表单等实际入口验证约束确实生效；断言错误码和字段、无敏感信息泄露，且非法输入未触发业务写入；响应断言落到包络结构（`code`/`message`/`data`）与错误码枚举值，不只断言 HTTP 200。Bean 注入替身用 `@MockitoBean`（Spring Boot 3.4+ 基线），不用已移除的 `@MockBean`。
- **验证查询、映射、约束、事务与并发语义时必须用真实隔离数据库，不以 mock 结果代替。** 持久层与事务链路用真实数据库验证：受控容器运行时的 CI 或测试服务器可用 Testcontainers 起 PostgreSQL（容器随测试会话复用），宿主不安装或操作 Docker；运行时不可用时使用专供测试的隔离数据库实例，独立凭据与数据、迁移及清理，禁止连接生产，测试服务地址与凭据引用走项目 env（未跟踪），记录执行位置与隔离方式。schema 经版本化迁移脚本建立（Flyway 随应用启动执行），集成测试不手工建表、不用 `ddl-auto` 生成生产 schema；集成测试入口按范围选切片——持久层用 `@DataJpaTest` 与隔离数据库，跨层业务回环用 `@SpringBootTest` + 随机端口（`WebEnvironment.RANDOM_PORT`），经真实 HTTP 客户端从入口请求到数据库回环验证。
- 关键库层约束在集成测试抽验真实生效：绕过应用直连数据库写入违反 `NOT NULL`/`UNIQUE`/`CHECK` 的数据，断言写入被拒且存量数据不变；唯一性并发场景验证库层约束兜底，不只依赖先查后写。对关键操作覆盖越权资源 ID、伪造主体或价格、非法状态转换和并发争用，在真实授权链及数据库集成测试中验证后端拒绝并保持数据不变；消息、回调与导入分别覆盖来源验证和非法载荷，不假设经过 HTTP 校验。
- 用例内自建自清数据：前置数据经被测 API 或仓储构造，清理按用例隔离（事务回滚或显式删除），用例间不依赖执行顺序，不共享可变夹具实例；涉及认证上下文的集成测试设置真实主体对象，不用静态 mock 替代认证链路；覆盖登出后会话重放被拒、未认证请求访问受保护资源被拒、越权资源 ID 不可读取或修改。
- 外部依赖替身：HTTP 外部依赖用 WireMock 一类 HTTP 桩（按契约模拟响应结构与超时、失败路径），不 mock 项目内部的 HTTP 客户端封装类；时间敏感逻辑注入 `Clock` 构造固定时刻，轮询场景在测试内断言状态而非 sleep 等待；测试专属配置经测试 profile 注入，不修改生产配置文件。
- 验证 Redis 过期、原子操作与锁，RabbitMQ 投递，以及 SFTP 认证、目录权限和传输失败时使用真实服务与客户端；受控测试服务器或 CI 可用隔离实例，验证全局配置、管理命令或无法按资源隔离的行为时必须使用独立测试实例，记录位置、隔离方式及结果。
- 异步任务验证最终状态、失败记录与重试行为：覆盖处理器抛异常、部分完成场景，不只断言任务被接受。
- 变更回归范围依风险确定；执行命令与结果如实记录，替身结果单独标识。
- 机械判据条款由构建期机检兜住，机检清单见「构建期机检」。
- 修改拦截器、结果转换、重试器或自动配置时，用最小运行时集成覆盖真实客户端、序列化、Spring 注册与配置绑定，不 mock 掉待验证的框架扩展点（判据见「集成组件边界」）。

## 可读性修剪

规范合规是交付前置；本清单处理「合规但不优雅」的部分，交付前对本次变更直接影响范围执行一遍修剪。优先级：用户明确需求与项目既有约定 → 本清单 → 个人风格偏好；判定不过且不修剪的项在交付说明记录原因。

### 结构信号

- 单一抽象层次：一个方法内全部语句处于同一粒度——要么全是业务步骤，要么全是技术细节，不混层；判定是逐行读出声是同一份提纲，业务步骤与技术细节交错即混层；修法是把技术细节块提炼为命名表意的方法。
- 复杂度预算：单方法 ≤30 行，单方法分支（if、case、循环）总数 ≤10；嵌套深度按 3 层卫语句条款判定。超预算且提炼方法无法降到预算内时，在交付说明说明原因。
- 万能词命名：类与方法名删掉后仅凭所在类与调用上下文说不出其职责即判为万能词，换业务动词与业务名词（词表见「代码与命名」）。
- 重复三遍才抽象：同一段逻辑第二次重复先容忍，第三次出现时提炼；新抽象必须有至少两个现役使用点或已确认的第二个变更方向，不为「将来可能」提前抽象。
- 注释补位判定：需要注释向读者解释「这段在做什么」或「为什么这样写」时，先改名或提炼方法，直到读者不需要注释——重构后注释一律不保留。
- 模型对齐：类、方法、字段与状态名使用需求分析确认的业务术语，代码不另造同义词，代码词汇与业务规则文档对得上。

### 修剪流程与反目标

1. 规范合规先行：先过「交付自查清单」，合规项不重复修剪。
2. 逐条过结构信号：对本次新增或实质修改的方法逐条判定；存量代码按最小变更原则不追溯，仅本次触碰的方法不达标时顺带修剪。
3. 删除项清理：未用 import、注释掉的旧实现按条款删除。
4. 复跑验证：修剪是行为等价变换，完成后复跑编译与受影响测试；行为有变的不是修剪，按测试条款补测试后另行提交。
5. 记录：交付说明列出修剪点（文件与方法）、对应信号、未修剪项及原因；未执行明确写「未执行」。

反目标：过度抽象——抽象必须有至少两个现役实现或已确认变更方向，单实现的策略模式与形式化接口+实现两件套不加；为优雅而重写——判据是新人可读、改动落点单一，不是行数更少或技巧更炫，无关代码不追溯达标；**修剪保持行为等价是硬边界**，借修剪夹带行为变化按重构流程处理并补测试。本清单是编码规范的补充，不替代静态检查与测试；项目已有可读性与重构约定优先。

## 构建期机检

机械判据条款一律落构建期机检，违例即构建失败，不靠评审兜底；语义判据条款（本体分族归属、方法名业务动词、协作对象变量功能对齐、外部零信任校验）靠评审与例词复核，不硬造机械规则误伤合法形态。机检清单按机制分组、随条款同批维护——新增机械判据条款同批落规则，废除条款同批摘除规则；机检规则随项目代码同审同回滚，规则判据与条款判据不一致按双真源漂移处理。

- 分层与命名（ArchUnit 规则单测）：载体动作词白名单（`List`/`Get`/`Create`/`Update`/`Delete`/`Change`/`Register`/`Login`/`Logout`）、集合元素 `Item` 动作词起头限定与方向一致性（`*RequestItem` 仅 `*Request` 容器声明、`*ResponseItem` 仅 `*Response` 容器声明；检查域限 `request/`/`response/` 包，`entity/` 实体与 `-common` 固定结构不进集合元素检查）、公式载体转换形态（带公式后缀的类——`*Request`/`*Response`/`*RequestItem`/`*ResponseItem`——构造器与静态工厂参数不得为公式后缀类型，`request/`/`response/` 包域内参数与返回值同为公式后缀类型的方法即拦：契约件不互为数据源，各自从实体投影；深层业务命名 pojo 与实体参数豁免，Service 出口映射与 `-common` 固定件在包域外不受限）、载体包入包资格（`request/`/`response/`/`message/` 包内类须为公式后缀类或被公式后缀类声明为字段类型，两不沾即层间协作物落错包）、载体恒空字段（出口载体类字段在模块内无写点即违例，可选字段有条件赋值不误伤）、单字段直通包装（响应载体业务字段仅一枚且类型为同包载体即拦）、错误码枚举 `ErrorCodeEnum` 家族后缀、值域枚举 `Enum` 后缀、角色后缀词表、载体包位（`request/` 与 `response/` 分装；机制固定件载体落 `-common`，不适用业务载体包位）、实体 `XxxEntity` 落 `entity/` 且 `@Table` 显式声明表名、异步消息体必带 `eventId` 与 `occurredAt` 包络字段、错误码枚举构造器只装 `(HttpStatus, int)` 两参、面控制器映射路径与面子包一致（`controller/admin/` → `/api/v1/admin`、`controller/external/` → `/api/v1/external`）、业务模块一级包闭集（包根下一级子包名只在闭集内）。
- 依赖与注入（ArchUnit 规则单测，主代码范围、测试夹具豁免）：`JsonMapper` bean 声明唯一落 `-common` `JacksonConfig`、主代码禁 `new ObjectMapper()`/`new JsonMapper()` 自建实例、`ServiceException` 构造器调用收口 `-common`（业务失败一律经 `Asserts`）、业务包内继承 `RuntimeException` 的类只有 `ServiceException`、`@Autowired`/`@Resource` 字段与 setter 注入禁令、`@Value` 禁令、`@Builder` 禁用、JPA 实体禁 `@Data`、枚举禁 `@Setter`、`@Enumerated` 限 `STRING`、Controller 方法返回类型只认 `Result` 形态且 Controller 不注入 Repository 与 `EntityManager`、`EntityManager` 止步 repository 实现包、`PageImpl`/`Pageable` 与 Spring `Page` 止步 Service、`JdbcTemplate` 与裸 JDBC 通道禁令、`@Transactional` 限 Service 层、`@Async` 必须显式 executor、`@Scheduled` 方法所在类名 `XxxJob`、`Executors` 工厂方法禁用、`SimpleDateFormat` 不作 static 字段、线格式件不出包（`integration/{系统}/` 内载体与包络类仅同包消费，包外只见本方命名类型）、集成出口门面（`{系统词}Client`）方法签名只认本方命名类型。
- 语句级静态检查（Checkstyle 一类，以项目既有流水线为准）：代码零注释（行注释、块注释、Javadoc 全拦截）、禁通配符 import、未使用 import、代码正文全限定名（同名类并存消歧豁免）、单行语句花括号、switch fall-through、equals/hashCode 成对覆盖、`System.out` 禁令、日志参数字符串拼接拦截、日志文案中文字符正则拦截（日志文案一律英文）。
- 依赖闸（Maven Enforcer 一类）：禁引库经 bannedDependencies 钉死——fastjson、gson、Hutool、Liquibase、spring-cloud 全族（含 Feign 与注册发现组件）；五名同串机械断言（artifactId、目录名、`finalName` 前缀、`spring.application.name`）。
- 资源扫描单测：错误码全集唯一性与同枚举高三位同段、国际化键溯源与键末段属性词表、双语齐备、Flyway 脚本命名 `V{n}__动词_对象` 与索引/约束公式（`idx_{表}_{列}`/`uk_{表}_{列}`/`fk_{表}_{引用表}`/`ck_{表}_{语义}`）、配置断言（`spring.jpa.hibernate.ddl-auto=none`、`MessageSource` 不开 `useCodeAsDefaultMessage`、readiness/liveness 探针齐备）、骨架符合度（`-common` 类清单与固定件公共签名按骨架字面扫描断言）。
- 前端机检清单见 [frontend-guide.md](frontend-guide.md)「构建期机检」。

合并前 CI 检查点（编译、机检、单测、覆盖率、依赖安全扫描如 OWASP dependency-check）全绿后合并；静态分析用 SpotBugs/SonarQube、机检工具以项目既有流水线为准，不为规范而重建流水线。

## 交付自查清单

变更交付前按任务及其直接影响范围逐项确认；与项目实际基线冲突时以项目为准。清单不要求未修改的代码追溯达标，兼容性导致未应用的条款说明原因；历史问题与本次新增问题分别报告：

- [ ] 无魔法值，命名合规（角色后缀词表、查询动词分级），equals/hashCode 成对覆盖
- [ ] 本次变更按可读性修剪清单执行：结构信号逐条判定，修剪点与未修剪原因已记录
- [ ] 无未使用的 import、无本次新增的多余代码块/类、无注释、无注释掉的旧实现
- [ ] 删功能时同批清理配套——配置键、Properties 字段、专用 Repository 方法、前端 api 方法与 e2e 断言，不留死配置与死代码
- [ ] 集合与并发合规：toArray、Iterator 删除、entrySet、ThreadPoolExecutor 显式建池、ThreadLocal 用后 remove
- [ ] 异常未用于流程控制，finally 无 return，无空 catch；日志 SLF4J 占位符，无敏感信息与 System.out
- [ ] 分层单向依赖，无跨层调用与循环依赖；业务数据 POJO 化，无 Map/JsonNode 替代，无承载业务语义的内部类
- [ ] 枚举字段全链路枚举类型；错误码一场景一码，`code` 与枚举常量名没有派生关系（三元分离）、全集唯一且有扫描校验；用户可见文案走国际化资源
- [ ] 多用户系统角色权限走 RBAC（单管理员工具端与纯内部服务不建 RBAC）：功能权限点在入口层统一校验，Service 校验资源归属与数据范围；前后端共用权限点标识，权限点/菜单为种子数据、无运行时管理入口；账号播种走启动期初始化器，不设 setup 向导与一次性初始化端点
- [ ] 配置类型化绑定、kebab-case，配置项全部定义在配置文件（优先 YAML），默认值直写配置文件、环境变量覆盖按宽松绑定规范映射注入、默认值不进代码、无 `@Value`，敏感配置外置
- [ ] 审计字段、时间类型、分页、SQL 参数化符合项目基线；REST 动词/URL/载体校验/统一响应/响应载体脱敏合规
- [ ] 新增或改口径的字段：库层约束、后端校验、前端校验三处同口径落地，变换字段有映射记录，各层校验测试已补
- [ ] 可运行服务暴露 readiness/liveness 双探针：liveness 不聚合外部依赖，readiness 聚合关键依赖并作为部署门禁探活地址
- [ ] schema 全量版本化（空库一键拉起、脚本只追加、生产 migrate 与启动解耦），大表 DDL 走在线路径并设锁等待超时，应用与上一版 schema 兼容
- [ ] 外部调用与外部数据：响应/回调/消息先校验再用，超时与重试幂等明确，未用外部成功标志替代本方确认
- [ ] 业务逻辑与行为改动有对应单元测试，覆盖正常/边界/异常路径，覆盖率达标，CI 全绿
- [ ] 运行期约束（schema 策略、惰性依赖、调度、启动恢复）已文档化

## 硬约束

- **所有外部输入均不可信：即使前端已限制，后端仍须独立校验并授权；可信签名或认证只证明来源，不证明数据合法或已获业务授权。**
- **捕获异常必须有实际处理意图，不吞异常，不用 `printStackTrace()`。**
- **全局统一一只 `JsonMapper`（Spring 容器单例承载），业务代码注入容器这只、直接调用实例方法；禁止 `new ObjectMapper()`/`JsonMapper` 自建实例、禁止第二只 mapper bean，不走 `spring.jackson.*` 双轨配置。**
- **成功路径 Controller 方法签名显式返回 `Result<XxxResponse>`/`Result<Void>`，禁止 `ResponseBodyAdvice` 一类自动包络装配。**
- **请求/响应载体与 API Contract 不直接泄露持久层 Entity。**
- **禁止无界全表列表，列表查询必须分页；SQL 参数一律预编译占位符，不拼接。**
- **敏感信息经运行时环境变量或 Secret Store 注入，不硬编码密钥；`.env.prod` 等生产配置不提交 Git。**
- **不默认信任外部系统：外部接口响应、MQ 消息、第三方回调与导入数据先校验结构、取值与来源再使用；反序列化与校验失败映射 `COMMON_UPSTREAM_INVALID`，校验不过按业务失败处理并记日志，不静默降级。**
- **外部返回的成功标志不替代本方执行结果的确认；外部传入的标识与取值不直接用作授权、资金等敏感决策依据。**
- **验证查询、映射、约束、事务与并发语义时必须用真实隔离数据库，不以 mock 结果代替。**
- **真实业务 E2E 必须连接测试环境中的实际后端服务，全 Mock 不算真实 E2E；不以替身结果冒充执行结果。**
- **运行期缺键不掩盖：`MessageSource` 不开启 `useCodeAsDefaultMessage`，缺键即抛异常由全局异常处理器兜底。**
- **未实际运行的检查与测试明确写「未执行」，不虚构通过。**
