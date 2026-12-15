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
- 构建期机检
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
| `-service` | 可运行后端入口，唯一含 main | 应用 |
| `-web` / `-mp` / `-mobile` | 浏览器前端 / 小程序 / App | 前端工程，不进后端聚合 pom；两端共用 Web 工程命名 `shop-web`，独立工程带端词（如 `shop-user-web`、`shop-admin-web`、`shop-user-mp`、`shop-user-mobile`） |

切片词 = 端词或域词。端词固定占用 `user`（用户端）、`admin`（管理端）；域词按业务划定（`order`、`member`、`product` 等），不得与端词重合（账号/会员域用 `member`，`user` 留给用户端）。同一层级不混用按端切与按域切。单体后端不切片：`<项目>-service` 一个部署单元服务全部端（切片词的语义是「该模块服务哪个切片」，单体无可标切片）；前端工程按端切片（`shop-user-web`、`shop-admin-web`）或双端共用 `shop-web`。多服务形态不在本规范范围。

依赖方向单向且全库可查：`-common` 不依赖任何业务模块，业务模块依赖 `-common` 单向（反向禁止）；业务实现与数据永远私有于拥有它的业务服务，服务内各入口（web、admin 一类面级子包）之间互不依赖，共用逻辑下沉所属服务层。跨模块共享的只有横切骨架 `-common`（无业务语义、公共资产、聚合仓库同版本构建）。实体与仓储是拥有该数据的服务的私有件（`entity/`、`repository/` 子包）；`-orm`、`-core`、`-entity`、`-repo`、`-mapper` 一类共享数据访问模块不存在，任何名字的变体同样不设立——多端共用同一份数据时，共用的是拥有它的那一套实体与仓储，不另立共享数据访问模块。多服务形态的依赖方向与契约共享属微服务，不在本规范范围。
- 类型词汇表（依赖倒置总则，上条管模块间、本条管代码行内）：业务代码的数据结构与方法签名只用 JDK 类型与本方命名类型；第三方类型只出现在机制层、防腐层之内（Repository、`Converter`/`Serializer` 一类），离开即转本方类型——第三方库的版本生命周期不进领域模型（Jackson 2→3 包改名 `com.fasterxml` → `tools.jackson` 即一次实弹检验）。分则各归其位：动态容器禁令与开放键值集（「枚举与类型安全」条款）、JSON 只经容器单例 `JsonMapper`（「JSON 序列化」条款）、三方载荷防腐层转换（「外部调用与外部数据」条款）、Repository 接口依赖（spring-guide「JPA 数据访问」）；注解是声明性元数据、不构成结构耦合（`@NotNull`/`@Schema` 随各自机制条款），「工具方法」条款钦定的行为工具不在此列；基线选型（JDK、Spring、Jackson）的机制句柄（`RestClient`、`JsonMapper`、`Clock` 一类基础设施句柄）随各自条款使用，不属第三方库——「第三方」指基线选型之外的库。

**五名同串**：服务名（serviceName）、Maven 模块名、目录名、构建产物包文件名前缀（`finalName` 去掉版本号的部分）、`spring.application.name` 五者同一字符串，逐字取目录名（如 `shop-order-service`），不另起名、不改写大小写与连字符；工具侧定义的模块名必须与文件夹名完全一致，不允许工具层重命名——Maven 的 `artifactId` 与聚合 `<module>`、Gradle settings 的 project 名与 `rootProject.name`、npm 的 `package.json` `name` 都直接取目录名，根 POM、根 settings 的项目名与仓库根目录名同理。Java 包名是语言标识符不在此列，按包根条款映射。

### 布局形态

任意后端聚合 POM 最少两个 Maven 模块：一个 `-common`（必建，判据见上表）加至少一个可运行 `-service`；其余模块按上表拆分判据增拆。

单入口——多数项目默认前端按端拆工程（`shop-user-web`、`shop-admin-web`，双端共用时 `shop-web`），后端一个部署单元 `shop-service`；授权按管理面准入与 RBAC 权限点判定（准入默认、RBAC 需求明示），双端并存时管理端边界进路径（`/api/v1/admin` 面，判据见下方服务暴露面条款）：

```text
shop-service/            唯一入口：controller/ 平铺，端点按域资源组织
shop-common/
```

前端各工程独立构建部署；仅有 H5/小程序时不强制创建用户 Web。

端点统一 `/api/v1/{资源}`：同一资源同一操作是一个端点、按管理面准入或 RBAC 权限点授权（分化档 `@PreAuthorize` 权限点集中在入口层校验），数据范围随主体与权限点收敛；不同操作用不同资源词或子资源。双端并存（用户端与管理端同一项目交付、同一后端服务承载）时管理端是独立暴露面：管理端端点 `/api/v1/admin/{资源}`、控制器落 `controller/admin/`（类名不叠面词——包位扛作用域；与前台同名控制器按模块分包条款显式 bean 名消歧）；`/admin` 段是面边界标记——安全配置 matcher、审计、网关与部署规则按面收口，授权判定仍按准入标记与权限点、不因路径段改判；纯管理端项目（无用户端）不设 `/admin` 段——边界判据是双端消歧，单端无可标边界。

按端切/按域切的多服务布局形态不在本规范范围。

**服务暴露面与路径前缀**：所有暴露面统一 `/api/v1` 根，资源段取业务语义名词；按消费方分三面。web 面向用户端（浏览器、App、小程序）：`XxxController` 落 `controller/` 平铺，路径 `/api/v1/{资源}`。admin 面向管理端（双端并存时）：`XxxController` 落 `controller/admin/`，路径 `/api/v1/admin/{资源}`，面级匹配（安全配置等）用 `/api/v1/admin/**`。external 面向外部系统开放（按需）：`XxxController` 落 `controller/external/`，端点为 `/api/v1/external/{资源}` 形态（资源段规则同 web 面），面级匹配（安全配置等）用 `/api/v1/external/**`——面子包控制器类名一律不叠面词（包位扛作用域，admin 与 external 同判据）。external 面载体不以面词复制同功能载体——同一功能一个接口，外部最小公开集走同功能变体（`GetUserLiteResp`，见「同一功能一个接口」条款）。internal 面属微服务形态，不在本规范范围。

业务模块包结构固定，一级子包为闭集：`controller/`（含 `admin/`、`external/` 面子包）、`service/`（含 `admin/` 一类模块分包）、`repository/`、`entity/`、`request/`、`response/`、`message/`、`integration/`（三方集成子包）、`config/`、`handler/`、`job/`（定时任务，`XxxJob`）、`listener/`（消息与事件消费）——业务模块包根下的一级子包只在此闭集内，表外一级目录不设立，新职责先修订本闭集再落码；`util/` 不入业务模块闭集，纯工具收敛 `-common` `util/`；子包只挂角色目录之下（互斥子域判据见下条），二级包位各有条款锚定（external 面、模块分包、协议子包）。一级包闭集落构建期机检（「构建期机检」分层与命名组），闭集外包即构建失败。包名一律单数——包名是职责域名词，答「这里是什么角色的件、哪个域」，数量不是包的信息（Spring 包名通体单数：`org.springframework.web.servlet.handler`、`org.springframework.kafka.listener`、`org.springframework.batch.core.job`、`org.springframework.data.repository`）；包名取职责域名词不取技术分类词——`dto` 一类分类词不作包名：`DTO` 已被载体命名条款逐出词表（任意约定类判据落文即闭集，落选词退出词表），退役词不从包名位复活；包名层级须承担结构职责——`request`/`response` 包位承载载体分装机检、机检扫描域锚定与入包资格三个结构位，零结构职责的纯分类嵌套层级（`dto` 父层一类）不设；Spring 框架包名通体角色与机制词（`web`/`http`/`handler`/`converter`），权威样例（Petclinic、spring.io guides）无 dto 包，约定类候选并列时 Spring 既有先例是默认裁决源；本判据域是 Java 包名，前端目录按前端生态惯例（`components/`、`hooks/`）不入此判。

包内细分判据：细分评估不看类数——类数是结果不是判据：载体包（`request/`/`response/`/`message/`）随实体与动作线性增长，同质无互斥子域，百类也保持平铺；业务包聚了互斥子域，类数再少也拆。同包类聚成两个以上互斥子域（每组 ≥3 类）时按子域建子包（`request/order/`、`service/refund/`，包名即子域名词），角色目录不变、子包挂角色目录之下；不按技术类型拆（`util/string/` 一类）、不按单类拆（一类一包）；归位正确但无互斥子域的大包不拆；子域之间职责发散到需要独立部署或独立契约时按布局判据拆模块，不以拆子包替代拆模块。

`-common` 包结构固定：`web/` 承载 `Result`、`PageResp`、`PageReq`、`GlobalExceptionHandler`、认证异常出口（`RestAuthenticationEntryPoint`/`RestAccessDeniedHandler`，未认证与授权失败按「认证配置」错误码映射渲染包络）、脱敏机制（`@Sensitive` + `SensitiveSerializer`）、会话端点（`SessionsController`/`LoginReq`/`GetSessionResp`）、字典端点（`DictController`）与 `ValidationError`；`error/` 承载错误码契约三件（`ErrorCode`、`CommonErrorCodeEnum`、`ServiceException`）、枚举展示契约 `Localizable`（`ErrorCode` 扩展它，包位随骨架字面落 `error/`）与业务断言工具 `Asserts`；`i18n/` 承载 `LocaleKeys` 键基座、字典固定件（`Option`/`GetDictResp`/`DictService`）与 MessageSource 装配（`I18nConfig`）；`config/` 承载 `JacksonConfig`（`JsonMapper` 容器单例 bean，JSON 契约唯一声明点，判据见「JSON 序列化」条款）与安全审计装配（`SecurityConfig`/`JpaAuditingConfig`）——业务设施属性载体（`XxxProperties`）不进 `-common`，落业务模块 `config/`（生态空白判据见 spring-guide「配置绑定」）；`util/` 承载其余纯工具（首个出现时建，无工具类不建空目录）。`-common` 的 Java 包根为 `{项目根包}.common`；其余模块同一映射：包根 = `{项目根包}.{模块语义名}`，模块语义名 = 模块名去掉项目前缀段、余段去连字符小写拼接（`shop-order-service` → `shop.orderservice`、`shop-user-api` → `shop.userapi`）；一级子包闭集目录（`controller/`、`service/`、`request/` 等）作为子包挂各自模块包根之下。启动类置于 `{项目根包}`（`-service` 模块内），默认组件扫描覆盖全部模块组件，不另配扫描路径。骨架类字面定义见 [common-skeleton.md](common-skeleton.md)。`-common` 的骨架代码固定：固定件类清单按骨架字面全集封闭——`web/`、`error/`、`i18n/`、`config/` 全部类（`util/` 纯工具随项目增），项目不增删固定件类、不改固定件公共签名与语义；骨架演进即规范修订，改字面与改条款同批生效、项目随同批升级，业务公共件不进 `-common`。骨架符合度落构建期机检：类清单与固定件公共签名按骨架字面扫描断言，漂移即构建失败。

## 代码与命名

- Controller `UserController`; Service `UserService`; Repository `UserRepository`; 载体 `CreateUserReq`/`CreateUserResp`、`PageUserReq`（列表查询入参，出参走统一容器 `PageResp` 不另立载体）。Controller 薄：方法体一行委托 Service，不写业务条件与数据组装——载体转换（含行投影到载体）属 Service 出口职责，Controller 不做任何转换；业务 if 出现在 Controller 即分层违规。
- 服务组件按所在用户模块的业务功能命名，模块扛作用域、类名不叠前缀：前台用户模块 `UserService`（登录注册一类准入业务动作，登录凭证校验走认证机制件）与 `MeService`（`/api/v1/me` 自助：查详情、改资料、改密）；后台用户模块（管理侧）`UserService`（完整管理功能：建、改、删、启停、列表、统计）。同一服务承载前后台两模块时按模块分包（前台 `service/`、后台 `service/admin/`——管理端边界跨层同名落位，controller 侧为 `controller/admin/` 面），各模块服务自含业务、互不引用，仓储是共享原语；判据是名字回答「本模块的这个服务做什么」——前台模块的 `UserService` 即登录注册，管理侧的 `UserService` 即完整管理，不加 `Self` 一类作用域前缀；前台服务方法名用业务动词不以存储动词顶替。Spring 默认 bean 名取类简名，同名类并存即显式命名消冲突：前台 `@Service("userSelfService")`、后台 `@Service("userService")`——注入仍按类型解析（两类不同型），显式名仅消默认名冲突。
- 载体命名 `${Action}${Entity\}Req`/`${Action}${Entity\}Resp`，按端点成对出现（`CreateUserReq`/`CreateUserResp`、`GetUserReq`/`GetUserResp`）；列表查询动作词 `Page`（分页与非分页查询统一，`List` 动作退役——既有项目沿用 `List` 的按「用户明确需求 → 本规范」偏离链记录理由），入参 `PageUserReq`、出参走统一容器 `PageResp`（见列表条款）；裸 `UserReq`/`UserResp`（顶层实体名 + 后缀）禁止——名字须能回答「服务于哪个行为」。Model/DTO/VO/View 一律不作载体后缀，裸 `XxxItem`（实体名 + Item、不带动作与方向）同样禁止（只读引用数据的固定结构 `Dict`/`Option` 例外，判据见字典条款）；方向与行为由 Action 前缀加 Request/Response 后缀表达，既有项目沿用旧后缀的按「用户明确需求 → 本规范」偏离链记录理由；不用 `UpdatingXxx`/`UpdatedXxx` 一类时态对命名。异步消息体同族：`${Entity}${Event}Message`（`OrderCreatedMessage`、`UserSyncMessage` 一类），同为强类型契约载体，落 `message/` 目录。消息体用 `@Data` 类（消费端反序列化走 setter 绑定），公共包络字段 `eventId`（UUID 字符串，消费幂等键）与 `occurredAt`（`Instant`）必带，业务字段跟随其后；消费端以 `eventId` 幂等去重。
- Controller 入参出参只认载体对象形态：出参 `Result<T>` 的 `T` 为闭集三族：`Void`；功能载体 `${Action}${Entity\}Resp`；固定通用结构（与 `Result` 同级的骨架固定件：`PageResp`、字典结构 `Dict`/`Option`，闭集随骨架演进增减）——三族皆为跨服务通用 pojo（白名单为形、pojo 为准入：新增固定件须 pojo 且随骨架演进纪律入闭集），裸标量、JDK 集合（`List`/`Map`）、实体、裸业务对象一律不作 `T`（创建返回 id 也包进 `CreateUserResp` 的 `id` 字段返回 `Result<CreateUserResp>`，不直接返回 `String`/`Long`）；入参为「`@PathVariable` 标识（可带）+ `${Action}${Entity\}Req`（可带）」四种组合——标识与载体（`PUT /users/{id}` + `UpdateUserReq`）、纯载体（`POST /users` + `CreateUserReq`）、仅标识（`GET /users/{id}`、`DELETE /users/{id}`，RESTful 资源寻址是入参唯一的非对象形态）、全 Void（无入参端点）；单对象响应以字段承载（`GetUserResp` 平铺业务字段，不包装嵌套行对象），批量入参以字段承载，字段名标量标识取 `ids`、结构化元素取复数实体词（`DeleteUsersReq` 内 `ids` 字段）；标量集合字段名带元素类型语义——`ids`/`codes`/`names`（装权限码叫 `permissionCodes`，不用被误读为对象列表的裸复数 `permissions`）；结构化批量元素立 `Item` 后缀族——请求容器内 `${Action}${Entity\}ReqItem`（`CreateUsersReq` 内 `List<CreateUserReqItem> users`）；批量容器载体名同公式、实体词取复数（`CreateUsersReq`/`DeleteUsersReq`），容器名答「装的是什么」。集合元素一律 `Item` 族，分两族公式：写动作条目带方向中缀（请求容器内 `${Action}${Entity\}ReqItem`（批量创建/更新元素、高级筛选项），响应容器内 `${Action}${Entity\}RespItem`（批量回执、导入结果项）——写动作两侧集合可能同族撞名（导入的请求元素与结果回执），方向中缀是撞名防御）；分页条目独立公式 `Page${Entity}Item`（`Page` 动作响应侧专有元素——读动作恒响应单侧、方向由 `Page` 词与 `PageResp` 容器机械可导，不带回/求方向中缀，`Page${Entity\}RespItem` 一类带方向中缀形态即违例）——`Row` 后缀退役，原「投影行 vs 非投影」分族判据随之退役；投影约束条款化：列表行字段随实体演进，由条款与评审承载、不靠名字；方向中缀在写动作条目族一律式零例外，方向一致性落构建期机检；分页条目族不适用方向中缀（方向由 `Page` 词机械可导），公式域两族互斥：带方向中缀走写动作族、带 `Page` 前缀走分页族，交叉形态（`Page${Entity\}RespItem`）即违例落构建期机检；方向词与元素词双 token 定身份——尾缀 `Item` 定元素身份、`Req`/`Resp` 方向词定语境；元素形状自主演进不与单项载体互相牵动——批量更新元素逐项携带标识即 `UpdateUserReqItem` 自带 `id` 字段，单项 `UpdateUserReq` 仍无 `id`（标识走路径）；契约件不互为数据源——载体转换的源是领域实体，载体不声明以其他载体或集合元素为参数的构造器与静态工厂（`CreateConversationResp(ListConversationRespItem)` 一类即契约间编译期耦合），各自从实体投影——转换方法源参数是实体、构造字段也直取实体（`saved.getId()` 一类），实体到载体的途中不以另一载体（列表条目/行投影）转手字段（`PageAccountItem row = toRow(saved); new UpdateAccountResp(row.id(), row.platformCode(), ...)` 一类链式转手即违例——列表条目是列表功能的投影，不是其他功能的字段源）；单对象响应顶层平铺业务字段、不造行投影类；单字段直通包装禁令：响应载体唯一业务字段恰为另一本方载体时，平铺其字段或直接复用该载体（形态相同复用判据），不造零信息包装层（`ExportTemplateResp` 内仅装 `ServerTemplate` 一类）——包装层必须自带聚合语义（多源组装、操作结果、文件下载分流）；分页列表端点响应为统一容器 `PageResp<E>`（见下方列表条款）；非分页全量列表同容器 `PageResp<E>`（单页全集形态），`items` 元素复用该功能的行元素类或按业务物命名，不因分页与否另造；公式域两层封顶不递归：载体内部更深层的嵌套对象（Item 内嵌套、载体内单对象字段、更深集合的元素）一律按业务物直接命名 pojo（树的 `Node`、条目 `Entry`、值对象 `Money`/`GeoPoint` 一类），不延续公式拼接——分界判据是一类一用与一类多用：直挂元素绑定单一功能的单一侧（请求侧待写数据与响应侧回执天然不同构），名字带功能与方向语境、受方向一致性机检；单对象载体携带的从属集合（查询角色详情返回权限列表）同属业务命名域——Action 语境归端点动作（查角色），集合元素是载体组成部分不是功能操作对象，按业务物命名（`Permission`/`RolePermission` 一类，中性可复用）；深层嵌套是跨载体跨侧复用的共享业务物，名字必须中性，公式语境会杀死复用；后缀即入域——类名带 `ReqItem`/`RespItem` 尾缀即进公式域受方向一致性检查，业务命名 pojo 无后缀天然域外；业务命名仍受语义主体条款管辖（泛指禁词照旧）；形态相同的端点可复用同一载体类。载体与分层命名硬约束由构建期机检拦截（机检清单与机制分组见「构建期机检」条款），违例即构建失败，不靠评审兜底。
- **Service 公有签名**（controller 与 `-common` 之外的全部主代码 public 方法——public 即消费面承诺，模块内协作优先包私有）：出参白名单四族——功能载体（`XxxResp`）；固定通用结构（`PageResp<E>`/`Dict`/`Option`）；标量与 `Optional<标量或载体>`（`long count()`/`boolean exists()` 一类内部边界单值直返，可空查询衔接查询动词分级——Controller 侧才包 `Result` 契约包络）；`Void`。实体禁出——持久化形态不泄漏给消费方（实体入参从宽，同模块托管实体协作惯例保留）；白名单外形态即违例（裸业务对象、JDK 集合装载体、`Result` 包络——那是 Controller 出参形态，列表已统一 `PageResp` 单页全集）；controller 出参照上一条、`-common` 固定件照骨架符合度条款，不在本条域。
- 写操作回显：更新与删除默认 `Result<Void>`——成功确认由包络 code 与 HTTP 状态承载，客户端刚提交的形态字段回显是零信息量投影，不为回显造载体与转换链（`UpdateAccountResp` 一类回显载体默认不建，`toUpdatedResponse` 一类转换方法随之消失）；回显是条件件：出口携带客户端提交之后才知道的服务端衍生字段（状态流转结果、服务端计算值、乐观锁 version、服务端生成 id）时才返回功能载体，字段集=衍生字段+标识，不重复客户端提交的形态字段；upsert 的 created/updated 分支以 id 衍生字段承载。批量删除与批量更新默认同样 `Result<Void>`——全部成功时逐条回执与单条同理零信息量；存在逐条差异（部分失败、逐条校验错误、逐条状态结果）才返回批量回执载体（内装 `List<${Action}${Entity}RespItem>`，形态见方向中缀条款），回执字段=id+逐条结果；fail-fast 批量（一错全回滚）恒 Void。
- 层间协作对象：非 HTTP 契约的层间协作对象——工具回执（LLM 工具调用结果）、内部视图、操作快照，只在本方进程内流转、经栈内机制件序列化、不出 HTTP 边界——不入 `request/`/`response/`/`message/` 载体包，落所在服务包并以 package-private 限界，命名按业务物即名（中性业务名，语义主体条款管辖，不用 Request/Response 后缀）；跨模块复用需求出现时按布局判据演进，不预建共享包。
- **同一功能一个接口**：一个功能一对载体（Request/Response 各一），消费方按需取用字段、前端容忍未知字段——容忍未知字段是演进宽容，不等于容忍出口永不履约的恒空承诺：载体字段集与出口真实提供的字段集一致，出口恒不赋值的字段（为形状一致保留的 `permissions` 一类死字段）即删除信号，恒空判定（字段在模块内无写点）落构建期机检；字段过多才拆同功能变体（`GetUserLiteResp` 最小公开集 / `GetUserFullResp` 全量），变体共享功能名、不加面词；不以消费面复制载体——查详情的管理端与用户自助共用 `GetUserResp`，外部公开集即 lite 变体；不同功能各自载体（注册 `RegisterUserReq` ≠ 建用户 `CreateUserReq`，改资料 `UpdateMeReq` ≠ 更新用户 `UpdateUserReq`），判据是字段集与校验规则是否同一。一资源一控制器：同一资源路径只挂一个控制器类，资源子动作（注册）并入该控制器，不出同资源近名对（`UsersController`/`UserController` 同现即违例）。
- 列表机制分层各归其位：列表查询统一 `Page` 动作（分页与非分页，见载体命名条款）；列表入参基类 `PageReq`（落 `-common` `web/` 包——`pageNumber`/`pageSize` 字段、归一 setter（判空赋默认、`pageSize` 上限 `MAX_PAGE_SIZE=100` 静默封顶）与常量 `DEFAULT_PAGE_NUMBER`/`DEFAULT_PAGE_SIZE`/`MAX_PAGE_SIZE` 一次声明全继承；分页列表入参继承基类、业务字段平铺子类，非分页列表入参（字典/树形等全集场景）不继承基类、按业务字段平铺）；分页参数消费一律经 `safePageNumber()`/`safePageSize()`（读侧归一兜底——Lombok 全参构造等路径可绕过归一 setter；无 get 前缀故不入 Jackson 序列化），不裸读字段；排序不入 API 入参——`PageReq` 无排序字段，前端不传排序字段，列表统一由后端定序，默认 `order by id desc`（自增主键唯一即天然稳定：新数据在前、翻页不重不漏），特定端点需要其他排序时后端在查询内定死——排序是查询实现细节不是 API 契约，可排序白名单与注入防护随排序入参退役。`Pageable`/`PageRequest` 与 Spring 的 `Page<T>` 止步 Service 内部——仓库返回的 `Page<T>` 在 Service 消费并转成本方统一列表容器 `PageResp<E>`，`PageImpl` 不出 Service（序列化形态随版本漂移、等价性只按 items 与 total 判定）。列表出参统一通用容器 `PageResp<E>`（与 `Result` 同级的固定通用结构，落 `-common` `web/` 包，字段 `pageNumber`/`pageSize`/`total`/`items`）——分页场景回显入参页参数与 `total`，非分页全量场景单页全集（`pageNumber`=1、`pageSize`/`total`=items 大小，静态工厂 `singlePage` 组装）；行元素 `Page${Entity}Item`（分页条目独立公式，无方向中缀），分页与非分页同容器复用、不因分页与否另造，包络 `data` 直接为 `PageResp<PageUserItem>`，列表端点不另造任何列表响应容器类，其余端点仍按 `XxxReq`/`XxxResp` 成对。Top-N 有界查询（`findTop200` 一类 `findTop`/`Limit` 截断）是截断丢失不是分页替代——查询型真实增长数据的对外列表端点一律真分页，Top-N 只许内部消费（如 LLM 上下文构建）；其余端点仍按 `XxxReq`/`XxxResp` 成对。
- 方法参数默认以 POJO 参数对象传递，散装形参上限三个——「签名过长」的判定线即第四个形参：第四个起必须封装参数对象（普通 POJO，命名承载业务语义，不进 API 契约——对外边界仍是 Request/Response 载体）；仅一至三个互不相关的简单标量可直接传参；带 `Object... args` 尾参的断言与工具签名不受此限。不含业务语义的万能词不作方法名，例词（例词不尽，判据为准）：处置 `handle`/`handleData`/`process`/`processData`/`deal`/`manage`/`operate`、泛执行 `execute`/`perform`/`invoke`/`call`/`trigger`、转换 `convert`/`transform`/`transfer`、校验 `check`/`verify`/`ensure`/`test`；判定标准：看名字与所在类说不出它处理什么、产出什么即换业务动词；例词是复核清单不是禁用清单——词表词与领域业务对象组合即合格（`executeTask`、`createReport`、`syncOrders`，动作与对象俱全），违例是词表词裸用或配泛指词（`execute()`、`processData()`、`handleInfo`）；非行业通用缩写不用——与「语义主体」「对象补全」条款同源：动词位说不出做什么、名词位说不出是什么，同一病根双向适用；既定词表动词（CRUD 五动词、查询动词分级、成对动词、静态工厂词表、`do` 前缀工作方法、`onXxx` 回调）由各自动词表条款管辖，不入此列。
- 调用点实参与形参对应、实参语义明确：同类型相邻参数（两个 `String`、两个 `Long`）传参逐位核对形参声明，不凭位置臆对；实参用具名语义变量或具名常量，不以裸字面量或含糊变量（`data`、`flag`、`temp`、`str` 一类）传参。
- 协作对象变量——注入字段、方法形参、局部变量、测试替身字段——按该协作者在所在上下文承担的实际功能命名，名字回答「这个协作者在这里做什么」：功能即类型整体语义时名字与类型名重合（`UserRepository userRepository`、`PasswordEncoder passwordEncoder`，多数场景的自然形态，可机械核对）；功能特化或同类型多实例时名字跟功能走，注入字段并经 `@Qualifier` 对应（两个 `Clock` 注入 `orderDeadlineClock`/`paymentTimeoutClock`）；违例判据是名字与实际功能脱节，不是与类型名不等——集合复数（`accounts`，那是集合与分页变量的语义）与描述不存在机制的别称（`accountMapper`、`userDao`）均因脱节而违例；数据变量不在本条域内，名字跟值的语义走（集合与分页可复数），归「词性位格」条款管辖；注入按类型解析，字段名不作候选区分依据。
- 命名按英文习惯表达语义，不做中文大白话直译：先定语义再选词，不以中文语序拼英文；布尔判断用 is/has/can + 形容词（如 `isNormal`），不写 `judgeIfNormal`、`checkIsNormal` 这类逐字翻译。
- 词性位格：包名用名词；类型（具体类、枚举、异常）与变量回答「是什么」，用名词命名；动作方法回答「做什么」，用动词性命名、动宾优先（Controller 五动词、查询动词分级、成对动词条款同源）。位格错装即按「先改名」重写：变量名动词化（`calculateTotal` 作变量）、动作方法名词化（`orderCreation` 一类）都是信号。既定例外各有具名先例（语言规范或既定 API），按对应条款执行、不视错装：能力接口形容词名（接口名即能力名条款，`Comparable`、`Ordered`、`Localizable`）；布尔判断 is/has/can + 形容词（字段名谓词形，访问器 `isXxx()` 由 Lombok 派生）；事件回调 `onXxx` 与生命周期 `before`/`after` 对；静态工厂按其条款词表（含无实例族 `empty`/`none` 与构建器入口 `builder()`）；不可变 `record` 访问器随组件名（语言规范钉死，访问器命名条款）；语言自带成员（`Enum.name()`/`ordinal()` 一类）随语言规范，不归本条款。
- 命名元判据——机械可导的信息不进名字：凡可由使用处机械导出的信息（容器语境、传输方向、端点动作）不由名字承载，名字只承载使用处导不出的判断——业务物是什么、服务于哪个功能、本体归属哪族；已按此裁决的形态——环境变量名由 key 机械可导故不预写占位符、集合元素方向由容器机械可导故撞名场景才进名、深层嵌套语境由载体承载故按业务物即名、操作时态由端点与容器承载故分词前缀（`Merged`/`Updated` 一类）不作命名语境（指向物独立存在时用语义词正名，如 `MergeAuditEntry`）；新命名候选先问「名字里的信息，使用处导得出吗」，导得出即删。数据形参按业务物即名、名实相符：形参名以业务词答业务物，以相位/角色语境词承载使用处导不出的消歧判断（待写、已存、现存、候选一相位——语境词随业务语义取，规范不圈词，词序随修饰语的英语语法自然形态——分词/形容词前置、不定式目的后置）；唯一硬判据是语境词与参数的真实相位一致，名实错位即违例（更新操作入参冠以已存相位、接收已存实体的形参冠以待写目的一类）；单状态直通场景语境词冗余即删，业务词即名。协作对象形参不在此域，照「协作对象变量」条款机械核对（类型小驼峰 + `@Qualifier` 对应）。
- 语义主体：类型与变量名必须自含业务对象——名字里要找得到「这是个什么业务物」；方向与关系词只说方位与结果、不说承载物，不作语义主体——方位/流转 `Input`/`Output`/`In`/`Out`/`Upstream`/`Downstream`/`Source`/`Target`、结果 `Return`/`Outcome`、泛指 `Info`/`Data`/`Detail`/`Payload`/`Content`/`Value`/`Item`/`Element`、包装与泛对象 `Wrapper`/`Context`/`Object`/`Obj`/`Bean`/`Pojo`/`Thing`/`Stuff`/`Entity`、万能角色与占位 `Helper`/`Support`/`Worker`/`Assistant`/`Temp`/`Misc`/`Foo`/`Bar`（例词不尽，判据为准；`ApiOutcome` → `FeishuApiResp`）；词表词本身是领域业务物时入名合格（任务域的 `Task`、助手产品的 `AIAssistant`）——拦截的是裸用与泛指组合（`InfoHolder`、`DataWrapper`）；既定词表与闭集角色词（角色后缀词表十二词、`Manager` 限制、`Impl` 禁令、载体后缀族、`-entity` 等模块后缀、骨架结构角色名 `Result`/`PageResp`）由各自条款管辖，不入此列。
- 对象补全：动作与范围名必须补全对象——「最近发送」回答发送什么（`RecentSend` → `RecentSendMessage`，方向词可省为 `RecentMessage`）；命名不设长度上限，不为省字符牺牲语义，`msg`/`at` 一类截断同罪（含糊变量条款同源）。
- 访问器按载体形态分治：可变 POJO（`@Data`）与契约接口走 JavaBeans——读 `getXxx`、布尔字段 `isXxx`、写 `setXxx`（`getStatus()`、`getCode()`、`getPage()`），手写或 Lombok 生成皆此形（具名先例：`Pageable.getPageSize()`、`LocalDate.getYear()`）；不可变 `record` 访问器随组件名（语言规范钉死，`username()` 一类）。键基座访问器以键服务的域命名并挂 get：`getLocaleKey()`（locale 渲染域），不预支属性段——属性是变量、服务域是不变量，基座名跟着不变量走；属性全键方法 `getMessage()`（`message` 属性的完整资源键）。
- Lombok 与 record 按可变性分治：需要 setter 的可变 POJO（请求载体、消息体、`@ConfigurationProperties`、变体）用 `@Data` 类——无参构造 + setter 绑定是 Jackson 反序列化通道，归一字段手写归一版 setter（Lombok 对手写 setter 不重复生成），含敏感字段的类加 `@ToString.Exclude`（防 toString 进日志泄漏）；不可变载体（响应、包络、只读值对象）用 `record`——访问器与反序列化由语言原生承载（组件名即属性名、规范构造器即 creator，Jackson 零配置），归一写 compact constructor；`@Builder` 禁用（绕过 setter 与归一的校验旁路）；JPA 实体禁 `@Data`（自动 equals/hashCode/toString 触发懒加载代理灾难），用 `@Getter`、`@Setter` 与需要业务构造函数时的 `@NoArgsConstructor(access = PROTECTED)`（JPA 无参构造要求）；枚举字段访问器用 `@Getter`（如 `CommonErrorCodeEnum` 的 `getStatus()`/`getCode()`），禁 `@Setter`（值域不可变）；Service/组件手写构造注入，依赖注入不用 Lombok。
- 实现需求时禁止 import 未使用的类；新产生的多余 import、代码块与类一律删除，不依赖 IDE 自动清理兜底；存量冗余按最小变更原则不扩散、不随本次变更重写。
- 项目无格式化配置时 Java 代码缩进 4 空格；行宽上限取项目 Checkstyle/Spotless 配置，有配置以配置为准；避免注释掉的旧实现。
- Request/Response 载体与 Entity 转换优先显式代码或项目既有 MapStruct；避免未受控的反射拷贝造成字段漏填/泄露。
- **JSON 序列化**统一 Jackson（团队基线，Jackson 3 `tools.jackson` 命名空间），不引入 fastjson、gson。全局统一一只 `JsonMapper`，以 Spring 容器单例承载：`-common` 定义唯一的 `JsonMapper` `@Bean`（`JacksonConfig`，团队契约全部集中在此显式声明——日期时间 ISO-8601 UTC（与 `Instant`/`timestamptz` 存储口径一致）、未知字段容忍（同「外部调用与外部数据」条款口径），不走 `spring.jackson.*` 双轨配置）；自定义 bean 即接管 Boot 自动装配，Spring Boot HTTP 编解码 converter 与业务注入消费的是同一只——契约单点声明、读写两侧零漂移。业务代码用 mapper 一律注入容器这只，直接调用实例方法（`writeValueAsString`/`readValue`/`readTree`），不引入第二序列化路径：禁止 `new ObjectMapper()`/`JsonMapper` 自建实例、禁止定义第二只 mapper bean；测试夹具可就地构建。`Map` 与 `JsonNode` 双轨只建立在运行期接口不明确或确需统一表达时——结构编译期写得清字段清单的一律命名类型绑定走 `readValue`，不绕树不走 `Map`；双轨按去处分治：网络对象（三方载荷一类）以树承接，`readTree` 得 `JsonNode`，在防腐/转换层随即转换为目标命名类型，直通瞬间口径同变体配置条款，不以 `Map<String, Object>` 承接网络对象（逐层强转、缺失与 null 语义不可分）；内部缓存等进程内持有解析结果用 `Map<String, Object>`（`readValue` 配 `TypeReference`），重复读直取值，不逐次树导航；`JsonNode` 树模型仅序列化机制层（Converter、Serializer/Deserializer、防腐层）与未知结构承接瞬间使用、即转即离，不落业务载体字段、不跨方法传递（动态容器闭集禁令同源）；第三方库内部自建的 mapper 不受此限。
- 依赖一律构造器注入：协作 bean 声明为 `private final` 字段、经构造器装配（手写构造器），不使用 `@Autowired` 字段注入与 setter 注入——不可变、可脱离容器单测、漏依赖在启动期即暴露。

判定循环依赖与遗迹前，从注入类型递归闭包（接口→唯一实现→再展开）到叶，不以单层检索结论裁断——编译通过不证明无环，环在启动期暴露（`@Lazy` 只遮蔽不解除）。
- 工具方法优先 JDK 标准库、Spring 自带工具类与 Apache Commons（判空、集合、断言、IO 等）；不引入 Hutool（团队基线）。
- 有状态组件按职责命名，避免伪装成工具类。
- 禁止通配符导入（`import xxx.*`），按类显式列出依赖；禁止在代码正文中使用全限定名（如 `java.util.List`），统一通过 `import` 语句引用，避免与同包同名类混淆并保持 import 顺序稳定；同名类并存（模块分包条款的前后台 `UserService`）是唯一例外——一方经全限定名引用消歧。
- 命名角色后缀取固定词表，一词一义：`Resolver` 策略式转换裁决、`Handler` 输入处置组件、`Processor` 流水线钩子、`Adapter` 接口桥接、`Registry` 可注册容器、`Holder` 对象载体、`Client` 三方集成出口门面（integration/{系统}/ 内包外消费该系统的唯一入口）、`Template` 操作模板、`Configurer` 配置定制装配（`WebMvcConfigurer`）、`Listener` 事件监听（`ApplicationListener`）、`Interceptor` 拦截横切（`HandlerInterceptor`）、`Properties` 类型化配置载体（`@ConfigurationProperties` 的 `XxxProperties`）、`Utils` 纯静态工具类（`StringUtils`，配 private 构造器防实例化）。新增类名从词表选词；表外职责词先给出仓外既定用法证据再使用，同一职责不另造同义词。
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

- 使用 Bean Validation（如 `@Valid`/`@Validated`）做入口校验，基础校验一律约束注解声明，且每个注解必须以 `message = "{...}"` 标准插值声明键（格式 `validation.{entity}.{field}.{constraint}`，禁 `param.invalid` 一类笼统键）引用语言资源——`{key}` 经 Hibernate 插值成 FieldError code、由全局异常处理器经 MessageSourceAccessor 按 locale 解析，stock 约束注解原生承载不自建属性，不手写等价判断，Service 不重复基础校验；业务规则同时在 Service 层确认，避免直接相信入参；格式类字段（手机号、邮箱、URL 一类）用 RFC/区域标准全形态 `@Pattern`，不降级为长度校验、选填不豁免——正则字面与前端校验规则一致（对应判据见 frontend-guide「表单与校验」）；跨字段联动（起止日期、最小/最大、条件必填）用类级 `@AssertTrue` 方法承载，同属约束注解声明且必带 message 键插值，不落 Service 手写等价判断——Service 只做依赖仓库与外部状态的业务规则（唯一性、配额一类）。校验消息矩阵完备——每个载体、每个字段、每条约束的 message 插值键在全部受支持语言资源中齐备（每语言一套齐全），任一格缺失即机检违例（消息缺失运行期退化为裸键名）。校验容量一致性——载体 `@Size` 上限 ≤ 实体 `@Column(length)` ≤ 迁移 `VARCHAR` 容量（实体↔迁移按表名列名机械映射，载体↔实体按字段同名映射、映射不到跳过归评审），任一环超出即机检违例（R13）。
- 生产错误仅返回错误码、message 与 requestId，不返回堆栈；错误经全局异常处理器统一记录，不制造日志风暴。
- 日志纪律：级别判据——`ERROR` 需要人介入的失败（带堆栈与关键上下文）、`WARN` 可自动恢复或降级的异常路径、`INFO` 业务关键动作与外部调用出入、`DEBUG` 诊断细节（生产默认关闭）；`traceId` 与 `requestId` 经 MDC 写入并在日志格式中统一输出，入口（凡开启新执行上下文的请求入口：HTTP 过滤器、MQ 消费、定时任务等）负责写入、异步子任务负责复制上下文，日志行不手工拼接这两键；日志文案一律英文（同 spring-guide「国际化」工程文案边界），统一 SLF4J 占位符，无敏感信息。
- 区分 HTTP 状态、平台包络码和内层业务码；HTTP 200 不保证业务成功。确认码的字符串/数值类型和真实响应结构，不凭字段名推断契约。业务状态冲突（库存不足、状态机不允许的转移、重复提交命中唯一约束）统一 `409 Conflict`；`422` 不使用，请求体语义错误并入 `400`。
- 每个独立业务失败场景对应唯一错误码枚举常量，一个 code 唯一映射一个业务语义；不复用既有错误码扩展语义，新增失败场景同步新增枚举。常量名与语义必须落到具体失败场景（`ORDER_NOT_FOUND`、`INSUFFICIENT_STOCK` 一类），`OPERATION_FAILED`、`REQUEST_FAILED`、`BIZ_ERROR` 一类不指向具体场景的笼统常量禁止——它们天然一码多场景，直接违反唯一映射；系统级兜底由 `-common` 的公共枚举承担（`COMMON_INTERNAL_ERROR` 语义即「未捕获异常」），业务枚举内不自造同类兜底。前端按 code 分支，前后端语义严格对齐。
- 用户可见文案（异常提示、响应信息）不在业务代码中硬编码中英文字符串；统一维护在 i18n 资源文件，经项目国际化机制（命令式渲染走 `MessageSourceAccessor`，spring-guide「国际化」）或 `ErrorCode` 关联的 messageKey 获取。
- 错误码载体定型：每模块一个错误码枚举，类名 `XxxErrorCodeEnum`（模块语义名），统一实现公共 `ErrorCode` 接口；接口继承 `Localizable` 获得 `getLocaleKey()` 键基座，自声明三个成员——`HttpStatus getStatus()`、`int getCode()`、`String getMessage()`（默认方法组合 `getLocaleKey()` + `.message` 为完整错误文案键，不参与构造函数），是 `ServiceException`、全局异常处理器与文案解析共同依赖的唯一类型，处理器与框架接线不耦合具体模块枚举。枚举构造函数只装 `status` 与 `code` 两个值，message 族一律不参与构造——键与文案是派生物不是字段（派生判据见下条）。
- 三元分离，一词一职：`enumName` 是代码侧标识——以模块语义前缀开头（`ORDER_NOT_FOUND`、`USER_NOT_FOUND`），供代码引用与可读性；`code` 是数字契约——客户端与监控消费的唯一数字编号，`int` 类型，6 位数字、高三位业务域标识、低三位域内错误码标识；`getMessage()` 是文案键——完整资源键由接口派生（见下条）。三者互不派生、互不混用：`code` 与枚举常量名没有任何派生关系，域号由域分配表人工维护、每业务域一号（100 为通用错误域 `COMMON_*`，全集见下条目录），域分配表是 `code` 唯一事实源（项目 ADR 或错误码字典登记）；序号 000 全表仅成功码 `100000` 占用，业务错误从所在域 `001` 起；全集唯一性（域号不越表、域内序号不重复）由单元测试扫描全部错误码枚举校验。错误码枚举按模块分立，不设全模块合计的大枚举（`ServiceErrorCodeEnum` 一类不设立）：一个业务域一个 `${Module}ErrorCodeEnum`（通用域 `CommonErrorCodeEnum`），只装本域段码——同一枚举内所有 `code` 高三位同段与全集唯一性同批扫描校验，跨域段即违例；域内序号自 `001` 顺序分配、容量 999，弃用码不回收复用。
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
| `COMMON_OTP_INVALID` | 100014 | 400 | 验证码不匹配或目标无待验码（同态防枚举） |
| `COMMON_OTP_EXPIRED` | 100015 | 400 | 验证码已过期 |
| `COMMON_OTP_EXHAUSTED` | 100016 | 400 | 验证码尝试次数耗尽已焚毁 |
| `COMMON_OTP_RESEND_TOO_FREQUENT` | 100017 | 429 | 重发间隔未到 |
- `getLocaleKey` 不作为枚举存储字段，由继承的 `Localizable` 按固定公式派生：`error.{枚举语义名}.{取值}`——枚举语义名去 `ErrorCodeEnum` 家族后缀（`OrderErrorCodeEnum.ORDER_NOT_FOUND` → `error.order.not-found`），与值域的 `dict.` 公式同构、仅类别前缀不同；`getMessage()` 默认方法组合基座 + `.message` 为完整错误文案资源键；将来扩展 `hint`（提示）、`suggestion`（建议解决手段）一类属性即加属性段与 properties 条目，枚举与接口不动；派生规则一处实现，文案键双语同批补齐按 spring-guide「国际化」完整性条款纳入项目检查。`ErrorCode` 继承 `Localizable`：`getLocaleKey()` 广义化为键基座后继承无槽位冲突（错误码是可本地化对象），`getMessage()` 的组合逻辑复用继承的基座访问器。
- 业务失败统一抛 `ServiceException`（`RuntimeException` 子类，落 `-common` 模块）：构造只接受 `ErrorCode` 与占位符 args，args 只装数据值（名称、单号、数量一类，同 spring-guide「国际化」持久化形态口径）；不提供裸文案构造——文案在输出时刻按 locale 渲染，异常携带成品文案即绕过国际化。项目自定义异常有且只有 `ServiceException` 一个：业务代码不自建异常继承树、不定义第二个异常类（不定义 `XxxException` 家族），框架与第三方库自身异常原样抛出、由全局异常处理器兜底；需要携带业务语义时一律包装为 `ServiceException(ErrorCode, args)` 再抛。业务失败断言经 `Asserts` 表达，不手写 `throw new ServiceException(...)`：`isTrue(condition, errorCode, args...)` 业务条件断言，`notNull(obj, errorCode, args...)` 与 `notEmpty(collection, errorCode, args...)` 存在性断言且返回原值供直接赋值（`User user = Asserts.notNull(repository.findById(id).orElse(null), UserErrorCodeEnum.USER_NOT_FOUND, id)`）；不提供字符串基础校验断言——必填、格式属入口 Bean Validation，Service 不重复；新增断言方法按同一签名规约扩展（条件在前、`ErrorCode` 与 args 在后，失败即抛 `ServiceException(errorCode, args)`），不适用断言形态的复杂失败才直接 `throw`。跨界包络消费的零信任断言分层属微服务形态，不在本规范范围；单体形态下 `Result` 只保留 `success()`/`success(data)`/`fail(ErrorCode, String message)` 工厂与 `isSuccess` 判定，边界校验即入口 Bean Validation 与出参载体结构（本章各条款）。外部响应与内部服务响应同守零信任，校验义务以控制边界划分，跨界即不可信。
- RESTful 动词语义清晰：查询 GET、新增 POST、更新 PUT、删除 DELETE，路由声明绑定具体 HTTP 方法；URL 小写名词复数、不含动词，可带版本前缀（`/api/v1/users`）；URL 资源段不投影代码结构——Service/Controller/Registry 一类实现角色词不进路径。CRUD 五件套端点形态固定：`GET /users` 列表、`GET /users/{id}` 详情、`POST /users` 新增、`PUT /users/{id}` 更新、`DELETE /users/{id}` 删除，Controller 方法名即该动词（`list`/`get`/`create`/`update`/`delete`），Service 方法名按查询动词分级条款；非 CRUD 动作（重置密码、导出等）用 POST 加动词子路径（`POST /users/{id}/reset-password`），方法名即动作。导出/下载类端点返回文件（`ResponseEntity<byte[]>` + `Content-Disposition: attachment`，循附件下载先例），不造 `Result<XxxResp>` JSON 载体——业务本质先行：先定用户拿到的是什么（文件/数据页/选项/回执），再选端点与载体形态。入口业务动作有业务专名的以专名为方法名，不以存储视角的 CRUD 动词顶替——注册即 `POST /users/register`（方法名 `register`，载体 `RegisterUserReq`/`RegisterUserResp`），即便存储层是插入一行；会话资源同判据——`POST /sessions` 方法名 `login`、`DELETE /sessions/current` 方法名 `logout`（用户认知是登录/登出，不是创建/删除会话），载体以专名起头（`LoginReq`，实体词由专名蕴含，不拼 `LoginSessionReq`），`csrf`/`current` 为机制语义保留。存量路由不批量改写，新端点按本条执行；确需偏离时显式记录。当前主体的自服务资源固定 `/api/v1/me`：`GET /me` 详情、`PUT /me` 资料更新、动作子路径 `PUT /me/password` 改密，鉴权取会话主体——`me` 是寻址别名不是实体词，载体仍按 `${Action}${Entity}` 用真实实体词命名（`GetUserResp`、`UpdateUserReq`），会话资源形态见 spring-guide「认证配置」。列表排序服务端固定为默认形态——ORDER BY 服务端代码声明含 id 尾序（分页确定性序），不开放客户端排序参数；客户端可排是分化条件件：可排字段白名单常量集校验（禁客户端列名直拼 ORDER BY），白名单字段才可配方向。
- 写接口幂等键：创建类 POST 与动作子路径端点必须携带客户端生成的 `Idempotency-Key` header（意图标识——同一意图的多次请求携带同一键，键从哪来由客户端定），缺键 400 拒绝；PUT 全量更新、DELETE、GET 天然幂等豁免（HTTP 语义），multipart 上传豁免（大 body 不进缓存域）。服务端按「键+主体+请求指纹」联合校验（不同主体同键不冲突），重放语义三分：同键同指纹已完成→直接返回原响应（不重执行），同键执行中→409，同键不同指纹→409（同键不同请求=客户端缺陷）；记录 TTL 24h 基线（项目可上调不下调），过期后键可安全复用。机制收敛在 `-common` 幂等机制件（Filter+记录表，骨架字面见 common-skeleton「idempotency/」），第二份幂等实现即设计错误。
- 手机号、证件号等隐私数据（敏感数据识别按 mv-security-standards「数据分级」）在响应载体（Response/ResponseItem）层脱敏后返回，不暴露原始敏感数据；掩码格式固定：手机号保留前 3 后 4（`138****5678`）、证件号保留前 6 后 4、姓名保留姓氏、邮箱保留首字符与域名（`u***@example.com`）、银行卡号保留后 4 位；机制统一经 `-common` 的 Jackson 脱敏注解 `@Sensitive(SensitiveTypeEnum.PHONE)` 加类型化序列化器实现（骨架字面见 common-skeleton「web/」脱敏件），序列化时统一掩码，业务代码不手写星号。

## 角色与权限

- 管理面准入与 RBAC 按服务形态适用：**双端单体多用户后端（用户端与管理端同一后端、管理端为独立暴露面）必须实现管理面准入区分**——管理操作者与终端用户是完全不相干的两类主体（不是同一角色轴的两个取值：运营人员也可以是消费用户，员工身份与客户身份是独立维度），管理端敏感操作须与用户端授权隔离，最低安全基线是**管理面账号独立表**——管理账号落 `admin_users`、与终端用户 `users` 表零交集：终端用户表零管理语义（无准入字段、命名空间与注册流程全独立），管理面认证域只查 `admin_users`，操作者双身份（管理账号进管理面、客户账号进用户面，两套凭据独立）；RBAC 判定只发生在管理端暴露面——用户前台无角色概念：自服务功能登录即可用、全员一致，C 端用户差异化（会员等级、实名状态一类）是业务属性不是 RBAC 角色，角色体系不延伸到用户前台；单管理员工具端不建 RBAC——无权限表与权限种子，仅 `admin_users` 表种子一个管理员账号（种子机制见骨架 `AdminInitializer`，入口防护按 spring-guide「认证配置」）；无人类入口的组件（MQ 消费者、定时任务一类）同样不建 RBAC——RBAC 授权判定只发生在人类会话入口，非人类入口按其通道形态防护（消息通道走消息认证，任务入口不对外暴露），不属 RBAC；用户经角色关联权限，授权判定只认权限点，不做用户与权限的直接绑定；引入判据见 mv-security-standards「原则」毕业条款——出现第二个真实操作者或权限需要分化，即接 IdP 迁正式用户管理与 RBAC 授予。
- RBAC 实现按权限分化程度分两档；**RBAC（分化档）默认不实现**——是否实现完全看用户要求：升档触发是用户需求明示（需求明确要求按角色区分授权、权限矩阵交付物或权限管理界面），用户量、表数量与「可授权操作语义需按角色区分」一类形态推断不是判据，AI 不推断预设、不预建分化档；RBAC 只服务管理端（旨在控制后台操作权限），用户前台无 RBAC 需求。**管理面准入**是双端单体的默认档且必须实现（非 RBAC——准入是独立账号域不是权限集合）：管理面账号独立表 `admin_users`，默认一行=环境变量种子管理员（种子机制见骨架 `AdminInitializer`），管理面入口防护 `hasRole('ADMIN')`，管理面会话独立 cookie 名（两端会话互不覆盖互不互认）；`users` 表账号不在管理面认证域，登录失败对账号不存在与凭据错误同态返回 `COMMON_LOGIN_FAILED`（不泄露账号存在性）。**RBAC（分化档）**全套——管理账号表扩为多行+角色关联、`permissions` 权限树表、`roles` 表、`role_permissions` 授予关联与种子迁移（码唯一真源，表结构与装载字面见骨架「RBAC 分化档」与「Flyway V2」样例），装载经 `PermissionResolver` 展开角色下全部权限码装配 authorities；降档不设——已分化权限不回退为角色字段。
- 功能权限点在入口层用 `@PreAuthorize("hasAuthority('权限标识')")` 统一校验（权限标识即 authority，与 RBAC 种子同源），不散落手写 `if (!hasPerm(...))`，自定义权限注解与集中拦截器不并用——特例按「用户明确需求 → 本规范」偏离链记录；资源归属、数据范围及状态相关授权在 Service 真实业务边界校验，使用当前可信主体与服务端数据。统一功能授权不能替代对象级授权。
- 权限点按业务操作定义且前后端共用同一权限标识：前端列表页面与后端列表接口是同一个权限点，前端删除按钮与后端删除接口是同一个权限点；页面可见性与接口授权不拆成两个权限分别设计。
- 权限标识是稳定契约：统一定义、纳入接口文档交付，前端按标识控制入口可见性，后端按标识做接口授权；权限标识变更按契约变更管理，不前后端各自改名。
- 权限粒度判据：写操作一接口一点——POST/PUT/DELETE 及带副作用的动作接口各对应一个权限点（`order:create` 与 `order:export` 分开），写操作是审计与追责的最小单位；读操作一页面一点——列表、详情、下拉等查询合并为页面查询权限点，导出与敏感字段查看单独成点；页面受控入口（按钮、菜单项）必须绑定权限标识，某入口找不到应绑权限点即粒度拆分有误——要么并入页面级，要么对应写接口缺权限点。层级基线三级：目录、页面、操作（树节点类型 DIRECTORY/PAGE/ACTION——一页面一读点、一写操作一点），码内分层 `域:页面:操作` 与树位置机械一致。评审试金石：撤销一个权限点只影响一个操作、新增接口只需种子新增一个叶子，两条同时成立即粒度合适。
- 权限点码为冒号分层标识 `域:页面:操作`（`server:list:update`，最多四段，格式正则 `^[A-Za-z0-9_]+(:[A-Za-z0-9_]+){0,3}$`）——码内分层与树位置机械一致，码自含层级路径；码是稳定契约：后端 `@PreAuthorize("hasAuthority('server:list:update')")` 与前端入口判定 `can("server:list:update")` 共用同一标识（四类同源同批，见前端权限显隐条款）。权限点组织为一棵三级树——目录（域分组与菜单目录）、页面（一页面一读权限点，页面即菜单条目）、操作（一写操作一权限点），节点类型枚举 DIRECTORY/PAGE/ACTION（展示名走 i18n 键，实现 Localizable 同枚举展示判据）；层级由 `parent_code` 承载（父 code=子 code 去尾段——树是码的投影不设第二真源，种子链一致性落构建期机检）、`sort_order` 定菜单序，`route_path`/`label_key`/`icon_key` 使权限树直接承载管理台菜单渲染——菜单树即权限树，管理端按当前用户授予集渲染菜单与勾选授予。授权判定 exact-match 功能权限标识、不递归祖先节点，授予集合即勾选的码集合；授予完整性校验（授予端点与前端提交同判据——联动双端同源）：授予含 ACTION 码则其页面码（码去尾段）须同批授予——操作授权依赖其入口页面，判定仍 exact-match 不递归；数据权限不入树——「能做什么操作」属功能权限入树，「能操作哪些数据」走 Service 真实业务边界的对象级授权，树内不出现「只看本部门」一类数据范围节点。权限点无运行时管理入口（见种子条款），permissions 表平铺承载树定义（code 唯一/parent_code/node_type/sort_order/route_path/label_key/icon_key 与审计列）；树形态先例：RuoYi `sys_menu` 与 jeecg-boot `sys_permission` 单表权限树（带管理台后台的权限树事实标准，目录/页面/按钮三层+权限码挂节点）。
- 角色层级按需引入，不是默认件：出现「某角色应隐含另一角色全部权限」的授予需求时，用角色继承表达（Spring Security `RoleHierarchy`，一条声明声明继承链，如 `ROLE_ADMIN > ROLE_OPERATOR`），不给权限树加层级、不复制权限点授予——权限点保持平铺，层级的唯一合法位置在角色维度（ANSI INCITS 359 分层 RBAC 同判：标准允许有层级的是角色不是权限点）。
- 权限点、菜单等结构定义没有运行时管理入口，作为版本化种子数据随代码发布（迁移脚本幂等 upsert，空库一键拉起，权限标识变更与代码同版本生效）；运行时只管理角色、角色-权限授予与用户-角色关系，授权调整是数据操作，不增删权限定义。

## 认证与会话

- 多用户系统（有用户表、多个可登录账号）认证通道默认本地密码账号：本地原生密码账号（用户表 + BCrypt 哈希 + 本地注册/登录/改密，写法见 spring-guide「认证配置」）是默认承载；OIDC 联邦登录（对接项目已确认的 IdP）按项目需求加配，与本地通道可并存；IdP 选型是 OIDC 加配的设计前置（见 mv-design-standards），未确认不开建 OIDC 通道。双通道并存时身份归一：同一用户记录既可绑定本地凭据也可关联 OIDC 主体，两个登录入口并存，审计操作人从任一通道的主体解析到同一用户 id。OIDC 通道接入必须完整形态，四项缺一按未完成处理：授权码登录并校验 ID Token（签名、`iss`、`aud`、`exp`、`nonce`）；RP 发起登出跳 IdP `end_session_endpoint` 并同步失效本地会话，不以清本地会话冒充联邦登出；令牌生命周期闭环（过期刷新或重新授权，失效与过期令牌按未认证处理）；身份映射衔接（claims 映射本地用户与角色，审计操作人从 OIDC 主体解析）。不交付只含登录的半截接入；Spring 承载写法见 spring-guide「认证配置」。
- 认证与授权分离：入口层校验令牌并建立可信主体，按 RBAC 统一校验功能权限点；Service 从安全上下文取主体，按「角色与权限」检查对象级授权，不自行解析令牌。
- admin 端与 user 端会话相互独立：两端在 IdP 注册独立客户端（scope 区分授权边界），本地服务端会话各自建立互不互认；单端登出失效本端本地会话，IdP 统一会话注销后两端均需重新认证。
- 管理员口令哈希用 BCrypt/Argon2 一类自适应慢散列，经环境变量注入哈希值（见「初始管理员」条款）；登录失败统一返回 `COMMON_LOGIN_FAILED`，不区分「用户不存在」与「密码错误」，防账号枚举。
- 会话过期返回 `COMMON_SESSION_EXPIRED`，前端据此引导重新认证；Spring 侧过滤器链配置见 spring-guide「认证配置」。
- **初始管理员**凭据不进迁移脚本与代码默认值，经环境变量注入：变量名如实承载形态（`*_ADMIN_USERNAME`、`*_ADMIN_PASSWORD_HASH` 存 BCrypt 哈希，生成命令见 mv-delivery-standards credentials 分级表）。单管理员工具端与多用户后端同一套种子机制——由启动期初始化器按 env 为准幂等 upsert 管理员账号（工具端仅种子这一个账号、不建权限表；多用户后端另附带角色授予），该账户不提供 UI 改密入口，改密=改 env 重启；账号缺失且 env 未配置时拒绝启动并明确报错，日志记 created/updated/skipped 不记凭据值。适用范围与毕业判据见 mv-security-standards「认证」；Spring 接线见 [spring-guide.md](spring-guide.md)「认证配置」。
- 找回密码（本地密码通道项目；OIDC-only 项目凭据恢复归 IdP 自带流程，无自研件）：提交邮箱/用户名同态响应（不泄露注册状态，防枚举判据与登录失败同态同源）→ 发放一次性高熵重置 token（邮件链接形态，非验证码——验证码承载业务确认，找回密码已裁不经验证码）→ 用户经链接设置新口令。token 特性：高熵（≥128bit 随机）→ SHA-256 快哈希存储（熵定哈希判据直接适用——高熵可穷举性趋零，慢哈希是无谓开销）、时效 30 分钟、消费即焚、同表 `purpose=password-reset` 承载（机制件泛化，见「验证码（OTP）」）；**重置成功后吊销该用户全部既有会话**（凭据变更后旧会话不得存活）。管理面账号（`admin_users`）不设自助找回——管理账号凭据走 env 注入机制（改密=改 env 重启，初始管理员条款）。
- 系统需要种子用户（交付即需可用账号的初始化，初始管理员之外）用播种式承载，不用引导式：种子用户是交付数据不是运行时流程——种子账号随启动期初始化器按 env 幂等 upsert（口令哈希形态与注入按初始管理员条款，可与管理员同器批量播种；迁移脚本不含账号行——脚本静态装不下 env 值，账号播种通道只有启动初始化器一条），空库一键拉起即含可用账号；初始管理员是播种式的管理员特例（形态按其条款）。不设首次访问的 setup 向导与一次性初始化端点——初始化状态靠运行时标志判定、装完即废的一次性端点是不可审计的常驻攻击面；需要自助建号的系统按注册条款走常驻用户自服务端点（注册是常驻业务功能，不因初始化设立一次性通道）。引导式（onboarding 向导）引入运行期一次性路径与「是否已初始化」状态机，与空库一键拉起的交付判据相悖，不采用。

## 验证码（OTP）

- 验证码走 `-common` 固定机制件（`OtpService`，骨架字面见 common-skeleton「otp/」）：`issue` 发码（生成+哈希存储+重发限流）与 `verify` 校验（慢比对+尝试计数+消费即焚）两个出口，生命周期机制全收敛在机制内；业务只声明用途（purpose 词）与目标标识，验证成功后的业务动作（建会话、重置凭据、放行敏感操作）在业务侧执行——第二份验证码生成/校验实现即设计错误。错误四态走通用域错误码：`COMMON_OTP_INVALID`（不匹配与目标无待验码同态，不泄露目标存在性）、`COMMON_OTP_EXPIRED`、`COMMON_OTP_EXHAUSTED`、`COMMON_OTP_RESEND_TOO_FREQUENT`（全集见「API 与错误」通用域表）。purpose 用途集只含业务确认——验证通过即「当前请求者控制此目标标识」命题成立，业务动作（绑定生效、敏感操作放行、注销执行）在业务侧执行；认证因子不入用途集：验证码登录归认证通道承载方（联邦项目在 IdP 侧启用短信/邮箱验证码登录，自研后端不自建认证验证码），本地密码通道的凭据恢复不经验证码承载。
- 验证码值不入库明文，存 BCrypt 慢哈希、校验走慢比对——熵定哈希判据：低熵值（口令、数字验证码，空间可穷举）用慢哈希拉高批量暴力成本，高熵凭据（API key，不可穷举）快哈希直存索引查找（开放 API 凭据条款同判据轴）；熵是哈希选型的唯一变量，低熵值走快哈希等于把穷举成本降回零。
- 生命周期基线数值（项目可上调不下调）：TTL 5 分钟；同一验证码尝试上限 5 次、耗尽即焚毁（再验须重发）；验证成功即焚毁（单用途）；同目标同用途重发间隔 60 秒，同目标日发送上限阈值随项目定。
- 归属按目标标识建模，不挂 user_id：`otp_codes` 表列固定——`target`（手机号/邮箱，归一化存储）+ `purpose`（用途词）+ `code_hash` + `attempt_count` + `expires_at`；注册、找回密码发生在无用户的时刻，user_id 归属建不了码，已登录场景的主体由业务侧验证成功后从会话关联。表是机制表，不继承审计基类（发码场景无会话主体，操作人列恒空）；Spring 承载字面见 common-skeleton「otp/」。验证码机制件泛化承载一次性凭据族：`purpose` 按用途扩展（找回密码=长熵重置 token，见「认证与会话」找回密码条款），哈希选型按熵定哈希判据参数化——低熵值 BCrypt 慢哈希、高熵值 SHA-256 快哈希，熵是机制内部参数不另立第二套生命周期机制。

## 限流与失败锁定

- 端点级限流走 `-common` 固定机制件（`RateLimitFilter`，骨架字面见 common-skeleton「ratelimit/」）：内存固定窗口计数不落库——限流是滥用防御不是审计，重启清零是形态不是缺陷；第二份实现即设计错误。分布式限流属微服务域，不在本规范范围。
- 适用范围机械划定：认证类端点（登录、OTP 发码、找回密码提交）与开放 API 全端点必配，普通业务端点是分化条件件（滥用面真实时启用）——规则按端点前缀配置（env 可上调），未配置规则的端点不进限流域。OTP 重发间隔（60 秒基线）是机制内业务节奏限流，与端点级防滥用限流并存不互替。
- 键双形态参数化：请求可识别主体（已认证用户/开放 API 客户端凭据）按主体计数，不可识别（未认证请求）按 IP 计数；反代部署配 `server.forward-headers-strategy=FRAMEWORK` 使 `getRemoteAddr` 承载真实客户端 IP。
- 超限与失败锁定两层响应：窗口超限（Filter 层，与账号无关）返回 429 `COMMON_TOO_MANY_REQUESTS`（100010）+ `Retry-After` 头（窗口剩余秒）；登录失败锁定在登录端点入口检查（主体名在请求体内，Filter 层不可得）——连续失败达阈值锁定固定窗口，锁定拒与登录失败同返回 `COMMON_LOGIN_FAILED`（防账号枚举同态，不泄露账号存在性），认证成功清零，不分立第二套 lockout 机制——security-review 失败锁定/限流检查项即本机制。

## 审计

- 审计走 `-common` 固定机制件（`AuditService`，骨架字面见 common-skeleton「audit/」）：审计写入口唯一（`record(AuditEvent)`，第二份审计写实现即设计错误）；`audit_log` 表 append-only——机制只提供 append 与查询、Repository 无更新删除方法（防篡改单体形态=应用层 append-only，独立存储/WORM 承载是分化条件件）；审计写走独立事务（`REQUIRES_NEW`——业务回滚不吞审计事实），写失败不阻断业务动作（ERROR 日志即告警语义），不静默吞。
- 审计范围（security-review「失败与审计」检查项同源）：登录成功/失败/锁定（会话端点出口）、登出、授权失败（`RestAccessDeniedHandler` 出口）由骨架固定件接线承载；敏感操作与管理操作（资金、状态流转、配置变更、管理端写操作一类）由业务在动作完成点显式调 `AuditService.record`——哪些操作算敏感是评审域，判据是操作出错后需要追溯「谁在何时做了什么」。
- 审计行形态固定：`occurred_at`/`actor_domain`（USER/ADMIN/SYSTEM——行内自含，审计是历史事实不依赖会话现状，双域消歧判据与 AuditorAware 同源）/`actor_name`（尝试或操作主体名）/`actor_id`（已认证主体 id，登录失败等无身份场景可空）/`action`（`AuditActionEnum` 常量名，骨架 LOGIN/LOGOUT/ACCESS_DENIED 起步、项目业务动作加常量扩展）/`target_type`/`target_id`/`detail_key`+`detail_args`（系统生成事实描述走 messageKey+args 持久化形态——国际化持久化条款同源，出库按请求 locale 渲染；detail_key 由 `AuditActionEnum` 基座与 result 机械派生（基座.result.message），零散落键）/`result`（SUCCESS/FAILED/DENIED/LOCKED）/`ip_address`。
- 留存与清理：留存基线 365 天（项目按合规上调不下调）；到期清理走定时任务（`job/` 闭集，`XxxAuditCleanupJob`），机制件不内嵌清理调度。审计查询经 Repository 只读方法，审计数据不进业务列表与导出通道。

## 文件上传与文件记录

- 上传走 `-common` 文件机制件：`file_record` 表（`original_name` 原名、`storage_name` 存储名、`content_type`、`size_bytes`、`storage_channel` 落盘通道）+ 存储门面 `FileStorage`（`store`/`open`/`stream`/`delete`，骨架字面见 common-skeleton「file/」）——业务只持 file id 引用，不感知物理存储；第二份文件落盘实现即设计错误。`storage_name` 由机制生成（UUID 或内容哈希，不用原名落盘——路径穿越与覆盖风险隔离）；上传端点校验**文件头 magic bytes + 按用途声明的 content-type 白名单**（判据是攻击者改不了的文件内容签名，扩展名与 multipart content-type 头均可伪造、仅作展示），病毒扫描按业务敏感性分化；`size_bytes` 与入口上限校验，上限走系统设置（平台设置条款——上传大小上限双层形态）。
- 下载通道默认受控端点流式：下载走业务端点（`FileStorage.stream` 承载），权限判定与审计过应用——吊销即时生效；presigned URL 直连是分化条件件（大文件带宽成本真实时启用，接受吊销延迟窗口）。存储通道按部署栈判：对象存储在栈（RustFS/MinIO/S3 兼容端点）→ S3 通道默认（spring-cloud-aws starter，「对象存储统一 S3 协议」判据适用）；无对象存储部署 → 本地盘通道——`storage_channel` 记录落盘通道，通道迁移业务零改（存储门面同一接口）。

## 枚举与类型安全

- 实体中的状态、类型、角色、协议等枚举型字段用 Java 枚举承载，并全链路使用（存储、方法入参、返回值、查询条件、业务判断），不以 String 中转。
- 数据库存储的枚举值必须用可读语义字面量（如 `STARTING`/`STOPPED`/`PAUSED`），禁止用数字（1/2/3 等）作为状态值；落库映射遵循所选持久层框架（JPA 见 [spring-guide.md](spring-guide.md)「JPA 数据访问」）的既定方案，同一项目不混用。
- 值域封闭/开放判定与三种落库形态（枚举加 CHECK、版本化种子表、真表加真外键）按 mv-design-standards「关键规则」值域条款判定；本节定封闭值域在代码中的承载。封闭值域列带 CHECK 约束兜住封闭性，新增值随发版走 CHECK 迁移；只插数据行、无代码配合的「死值」不允许出现。封闭值域全链路标识用 code 不用自增 id：出入参、存储值、日志与对接报文一律携带 code；id 是存储实现细节（跨环境不可复现、重建即漂移），不进契约与日志。种子表以 code 作唯一键，暴露给运行时行真外键引用。
- 枚举承载完整类型：数据属性挂构造字段（枚举引用、数字、标识一类），需要国际化的属性一律不参与构造——实现为 `getLocaleKey() + "." + 属性名` 派生完整资源键（`getMessage()` → `error.order.not-found.message`），不硬编码文案也不存键；行为挂枚举方法或常量级覆写；按值分支的 switch/if 散落在多个 Service 中是行为未归位信号，分支收敛到枚举本体。值域枚举统一实现公共展示接口 `Localizable`（能力接口用真实形容词命名，如 localize 的形容词形 localizable，不用拼接缩写造词；`Enum` 后缀留给具体枚举；`getLocaleKey()` 访问器——键基座，即枚举名的键化形态（广义不预支属性），落 `-common` 的 `i18n/` 包）。`getLocaleKey()` 是派生不是存储：由接口按固定公式 `dict.{枚举语义名}.{取值}` 派生——枚举语义名去 `Enum` 后缀转 kebab-case、与字典端点 URL 段同源，取值小写、下划线转连字符（`OrderStatusEnum.PENDING` → `dict.order-status.pending`），派生规则一处实现；枚举自身不存键、不存翻译值。资源键 = `getLocaleKey()` 基座 + `.` + 属性段，属性词表全域统一维护（`message`/`label`/`desc`/`hint` 起步，新词登记后使用，单测校验键末段都在词表内）：值域展示名默认属性 `label`（字典端点渲染），错误与系统文案默认属性 `message`；枚举需要更多 i18n 字段时不再新增访问器——加属性段与对应 properties 条目即可，文案位扩展零代码；属性词一词一义——展示名就是 `label`，不设 `name`/`title` 同义属性（一词一义）；槽位只装自由文案位——字段本身是取值域时建模独立枚举、构造装枚举引用（如 `DataTypeEnum` 展示名走 `label` 属性段，分类 `kind` 建模 `TypeKindEnum implements Localizable`、展示名各自派生，均不设 `name`/`kind` 之外的重复属性）；运营可改的文案位不是枚举槽位，走数据字典表（spring-guide「枚举与数据字典」条款）。
- 后端需要国际化的文案按承载机制三分，代码定义语义的用户可见文案一律枚举承载：`dict.` 前缀即 `Localizable` 家族——值域展示名（字典端点渲染）与系统生成文案枚举（审计原因、通知、导出表头一类）都落此家族；`error.` 前缀即 `ErrorCode` 家族——错误文案；`validation.` 前缀即 Bean Validation 注解家族——结构化字面量 `{entity}.{field}.{constraint}`，由实体、字段、约束推导，无枚举承载点，是唯一非枚举派生家族。键的全集即枚举常量全集（validation 除外），裸字符串键与散落 key 常量禁止，properties 每个键必须能溯源到枚举常量派生并由单测扫描校验。另两类边界除外：运营维护与开放值域的文案属数据，走数据字典表多语言列与内容管理；国家、币种、时区、语言一类平台展示名走 JDK/ICU 真源（`getDisplayName(locale)` 一类），不自建枚举与文案重复维护。
- 复杂流程策略化：行为需要依赖注入（Repository、RestClient 等容器 bean）或流程超出枚举方法承载时，升级为策略接口加每值一个 Handler/Adapter bean；枚举拿不到容器 bean，索引由 Spring 注入全部策略实现按 code 组装，枚举只作 key，不在枚举内持有 bean 或静态单例。新增封闭值 = 新枚举常量加新策略（如有）加 CHECK 迁移，一次发版完成。
- 开放值域（真表承载）的取值与展示名经该值域的列表或字典接口按请求 locale 返回，供给形态与实体 list 接口一致；前端消费约束见 [frontend-guide.md](frontend-guide.md)「数据获取与服务层」。
- 前端需要枚举取值全集的场景（筛选、下拉等）提供枚举字典端点，URL 形态固定 `GET /api/v1/dicts/{枚举名}`（如 `/api/v1/dicts/order-status`），响应为 `Result<GetDictResp>`（`GetDictResp` 载体装 `options` 字段——`Option(value, label)` 字典选项是跨服务通用 pojo；裸 `List` 不是 pojo 不作 `data`，入参出参条款同源；label 已按请求 locale 渲染，展示名渲染见 [spring-guide.md](spring-guide.md) 国际化条款）；取值全集以该端点为唯一来源，不在多个接口各自重复定义。字典端点是 common 固定件：`DictService`（枚举注册与渲染，`render` 返回 `GetDictResp`）与 web 面 `DictController` 由 `-common` 提供，服务以 `DictService.register(枚举类)` 声明本服务值域，不自行实现渲染；`Option` 与 `GetDictResp` 是固定通用载体（与 `Result`/`PageResp` 同族，落 `-common`），不适用业务载体命名法。
- 结构确定（编译期写得出字段与类型清单）的业务数据一律命名类型承载：载体（可变 `@Data`、不可变 `record`，判据见「代码与命名」Lombok 条款）、实体、专用参数对象。动态容器闭集禁用——Jackson 系 `JsonNode`、`ObjectNode`、`ArrayNode`、`TreeNode`，fastjson/org.json 系 `JSONObject`、`JSONArray`；裸 `Map`/`List` 不作业务数据形态（`List<Map<String, Object>>` 行集不裸出现在方法签名与契约 `data`）；万能型 `Object` 与无界通配符 `?` 不作方法参数、返回值、集合元素与字段类型（PECS 有界通配符 `? extends`/`? super` 按 JDK 惯例不受限）；进程内缓存持有 JSON 解析结果豁免为 `Map<String, Object>`（未知结构与统一表达双轨的分工见「JSON 序列化」条款），不入契约 `data`、不落业务载体字段；`Pair`/`Tuple`/`Object[]` 匿名组装改命名 `record`；多值字段用集合类型，不用分隔符拼接字符串承载；二进制内容（文件、摘要、加密结果）不是结构化业务数据，`byte[]` 合法；真正的键值索引（code → 名称查找表、分组聚合）用明确泛型并命名用途，不作业务对象形态。序列化与转换机制层（Jackson 封装、Converter、Serializer/Deserializer）内部处理动态结构豁免、即转即离；三方协议载荷在防腐层内转换为命名类型，离开防腐层即为本方类型。
- 变体配置按值类型分治：类型切换、字段异构的配置（通知渠道、支付渠道、存储渠道一类）不是结构不确定——每个变体的字段清单编译期写得出，按命名类型承载：`sealed interface` 变族 + 每变体一个 `@Data` 类，统一载体装 `(type, 变族接口)` 字段；`Map` 只允许出现在解析与存储的直通瞬间（多态反序列化工厂、`jsonb` 列透传），即转即离，不进契约与业务层；新增变体 = 新 `@Data` 类 + 工厂分支。键集运行期定义、值类型统一的开放键值集（短信模板占位符、标签、元数据一类）允许显式泛型 `Map<K, V>` 装命名载体字段（如 `SmsNotification.params` 的 `Map<String, String>`）；判据是值类型必须统一——值类型异构的 `Map<String, Object>` 是匿名结构体冒充类型，违例，按变体配置建模。
- 具备独立业务语义的类定义为顶层类，不以嵌套类、静态内部类形式存在；一次性匿名实现不受限。
- 字符串、对象、集合判空用 StringUtils/ObjectUtils/CollectionUtils 等标准工具类，不手写空值判断，不保留冗余判空；返回集合时返回空集合，不返回 null。

## 接口契约与文档交付

- 团队基线经 springdoc/OpenAPI 暴露机器可读契约（`springdoc-openapi` starter，`/v3/api-docs`），接口文档与代码同源生成；每个端点方法标 `@Operation(summary = 中文一句话说明)`，载体类与字段标 `@Schema` 描述用途与约束，注解缺失的端点按未完成处理；手工文档与生成契约不一致时先核实代码现状再改。前端类型来源与同步责任见 mv-design-standards「共享契约与类型同步」。生产环境关闭契约端点（`springdoc.api-docs.enabled=false` 与 `springdoc.swagger-ui.enabled=false`，prod profile 或 env 注入）——契约消费（类型生成、文档核对）是构建期与开发期动作，从 dev 环境取 api-docs 即可，生产暴露 api-docs 与 swagger-ui 是内部 API 全结构（端点、参数、约束、错误码）的公网泄露面。
- 接口文档明确方法、路径、请求与响应字段的类型、必填条件、枚举值以及成功/失败示例；示例须与契约一致，足以让调用方直接准备联调请求。
- 公共鉴权、签名、幂等与重试约定集中说明，区分公共错误和接口特有错误；字段命名与真实提供方契约一致，不把调用方字段名直接替换进去。
- 密钥、密码等凭据不作为普通业务接口响应字段返回；凭据交付或专用认证接口遵循团队安全契约，示例使用占位值。外部尚未确认的字段、参数或行为显式标为待确认，不写成已验证事实。
- 用户指定目录、编号或文档结构时按约束编写，不自行增删、重编号或重组；发现缺项先说明。交付前检查跨文件链接、示例与正文一致性，以及变更是否同步到关联文档。

## 异步任务与后台作业

- 检查调度器、任务基类、异步执行器和异常处理器是否会捕获异常并误报成功；按框架机制明确返回失败、标记失败状态或传播异常，日志不是失败状态的替代品。
- 定时任务基线：触发用 Spring `@Scheduled`，不引 Quartz/xxl-job——多实例防重已由「状态扫描 + SKIP LOCKED 租约」方案（PostgreSQL，见 mv-design-standards integration-patterns）承载，任务框架自带协调属于重复机制；任务类命名 `XxxJob`，公共基类 `AbstractJob` 统一异常处理与失败标记。
- `@Async` 方法必须显式指定专用 executor（如 `@Async("orderImportExecutor")`），不落框架默认执行器——默认执行器不隔离，慢任务拖垮全局异步；每个异步域一个命名线程池（显式参数条款见「集合与并发」），池内任务复制 MDC 上下文（见「API 与错误」日志纪律）。
- 区分已接收、执行中、成功、失败，确保调用方或运维能关联任务标识并查询最终结果。

## 导出

- 导出走统一导出机制件（`-common` 的 `CsvExporter`，骨架字面见 common-skeleton「export/」）：流式写、公式注入防御、`Content-Disposition` 与文件名编码（RFC 5987 `filename*`）收敛在机制内，业务只声明列模型（文案枚举表头 + 取值函数）与分页取数函数；项目出现第二份 CSV/Excel 拼接实现即设计错误（G35 机检拦业务模块直用 POI Workbook 与手写 text/csv）。默认格式 CSV（UTF-8 带 BOM，表格软件打开中文不乱码，零依赖流式写）；Excel（Apache POI）是分化条件件——需要多 sheet、样式、合并单元格时按依赖引入评估引入，实现在机制件内扩展，不经业务代码直用。
- 公式注入统一机械防御：所有单元格经引号包裹统一通道写出，值首字符 ∈ {`=`、`+`、`-`、`@`、TAB、CR} 即防御性前缀——零字段分类、零白名单，不做「哪些字段用户可控」判断；误转义代价（个别值多一个前缀字符）远小于漏防代价（表格软件打开即执行公式）。
- 流式为默认形态：机制件按页回调取数、逐行写、写一行丢一行，业务侧禁全量 `List` 聚合后再交出（全量聚合是大数据量内存事故面）；导出权限点单独成点（「角色与权限」导出单独成点判据）、内容按目标 locale 后端渲染（spring-guide「国际化」生成方判据）、脱敏与租户隔离照常适用。
- 异步导出是分化条件件：超行数或时长上限（阈值随项目定）改异步导出任务——任务态持久化、产物文件化、完成经任务列表领取下载（任务判据见「异步任务与后台作业」）。

- 批量导入（Excel/CSV）防御三件：入口上限（文件大小与行列数上限，超限拒解析）、类型安全解析（按列声明类型解析单元格，不执行单元格公式——公式注入面与导出同源）、行级错误回报（逐行校验错误收集返回，带行号与原因——不整包失败也不静默跳过，修正后重传）。导入是业务语义（每张表校验规则不同），不设统一导入机制件。
- 导入模板复用导出机制件生成（`CsvExporter` 按列模型写出模板，列头即列声明）——模板与导入解析共用同一列模型单一真源。

## 外部调用与外部数据

- 第三方平台联调先采用用户提供的测试环境信息，再查项目集成文档和已有测试配置，确认测试端点、应用身份、签名凭据配置方式及回调地址；缺项向用户询问，不在对话中索取密钥。凭据从项目密钥管理或未跟踪配置注入，不输出到日志；测试环境或凭据不可用时记录未验证的接口和阻塞项，不将单测冒充真实验签通过。
- 三方协议线格式模型（OpenAI 兼容 `ChatReq`/`ChatCompletion` 一类）落 `integration/{系统}/` 独立子包——integration/ 是三方集成域唯一落点，承载与外部系统的全部集成件，不限 HTTP/REST：TCP 二进制协议、三方消息平台、SFTP/文件、私有 SDK、适配器包装同按系统落位，一系统一段，哪怕该系统只有一个适配器类；项目栈内中间件（数据库、缓存、消息中间件）不属三方集成域——消费与访问件按既有包位落位（`repository/`、`listener/`），三方调用我方的回调端点落 external 面；段名取协议词或三方系统词、一家三方一段（`integration/llm/`、`integration/boss/`、`integration/crm/`、`integration/erp/`），类名跟本方词表不随三方原文——载体公式全库唯一，三方载体与本方载体同式 `${Action}${Entity\}Req`/`Resp`（BOSS 订单查询即 `QueryOrderReq`），归属由包位回答：`request/`/`response/` 即本方，`integration/{系统}/` 即该系统——包位已答所有权，系统词不进类名（名字不重复作答，模块扛作用域、类名不叠前缀判据同源）；三方与本方载体偶合同名按同名类并存既有例外经全限定名消歧；语义段取三方接口语义的驼峰，不逐字复刻三方原文拼写，动作动词取三方接口语义、不套本方动作词白名单；字段名随三方线格式——字段是协议数据，随三方是反序列化映射必需，仅此一层随三方——它们是线格式件不是本方契约载体，机检载体规则以 request/、response/ 包位圈定范围（integration/ 不在其列）；各家响应结构不同构是常态，每家各自独立建模，不造跨三方统一响应模型、公共响应基类或跨三方泛型包装抹平差异——差异由防腐层出口转换吸收，出口仍转换为本方命名类型，业务代码只见本方载体、不感知三方差异。
- 三方自带响应包络（各家包装成功标志、码、文案与数据的壳）定名 `${系统词}Result`（`BossResult`、`CrmResult`、`ErpResult`）——包络与本体 `Result` 是同一机制（装状态与数据的壳），机制同词、所有权靠系统词前缀区分（本方无前缀即默认域，三方带系统词即进边界；Spring 第三方机制类 `JavaMailSender`/`KafkaTemplate`/`RedisConnectionFactory` 同构：技术词 + 机制词）；字段名随各家线格式原文（BOSS `code`/`message`/`data`、CRM `success`/`errorCode`/`result` 各随各线），包络家内泛型参数化（`BossResult<T>` 装当次数据——跨三方统一包络禁令不变，禁的是抹平各家差异的公共包络）；本方 `Result` 不复用、不继承、不包装三方包络——本方包络是出系统边界的契约、三方包络是进系统边界的线格式，词族相同不认同物，方向由前缀判；出口转换先校验各家包络的成功标志与码再解数据转换为本方命名类型，包络本身也是零信任对象，解包失败映射 `COMMON_UPSTREAM_INVALID`（同「外部调用与外部数据」条款）。
- 集成出口门面定名 `${系统词}Client`（`BossClient`、`LlmClient`），`Client` 入角色后缀词表（一词一义：integration/{系统}/ 出口件、包外消费该系统的唯一入口）——方法签名入参出参只认本方命名类型，线格式件不出包判据由此承载；单实现时不造接口+实现两件套（策略条款判据），具体类直落；包装三方 SDK 接口的适配件按角色词表用 `Adapter`（`XxxAdapter`），仍限同包；集成形态不分协议——协议型集成有线格式载体与包络，非协议型可以只有出口件，出口判据不变。
- 集成出口门面定名 `${系统词}Client`（`BossClient`、`LlmClient`），`Client` 入角色后缀词表（一词一义：integration/{系统}/ 出口件、包外消费该系统的唯一入口）——方法签名入参出参只认本方命名类型，线格式件不出包判据由此承载；单实现时不造接口+实现两件套（策略条款判据），具体类直落；包装三方 SDK 接口的适配件按角色词表用 `Adapter`（`XxxAdapter`），仍限同包；集成形态不分协议——协议型集成有线格式载体与包络，非协议型可以只有出口件，出口判据不变。
- 不默认信任外部系统：外部接口响应、MQ 消息、第三方回调与导入数据先校验结构、取值与来源（验签、来源标识）再使用；反序列化与校验失败映射 `COMMON_UPSTREAM_INVALID`（`BAD_GATEWAY`，三方载荷解包失败专用码）按业务失败处理并记日志，不静默降级、不用兜底默认值掩盖失败。
- 外部返回的成功标志不替代本方执行结果的确认，以本地事务状态或幂等记录为准；外部传入的标识与取值不直接用作授权、资金等敏感决策依据，先按本方规则校验归属与合法性。
- 调用外部系统显式设置连接与读取超时（基线连接 3 秒、读取 10 秒；LLM 流式一类长响应调用按特性放宽并显式声明），不依赖客户端隐式默认——隐式默认即未配置形态；超时、重试、熔断与降级收敛在出口门面（集成组件边界条款同源），不散落业务调用点，熔断适用条件按 mv-design-standards integration-patterns。重试决策机械划定——可重试=请求未送达（连接失败、连接超时）或下游 5xx/429 且操作幂等；读取超时=送达状态未知，带幂等保护（写操作携带 Idempotency-Key，同键重放返回原响应——幂等键条款同源）才可重试；不可重试=4xx 语义拒绝（载荷、参数、权限问题，重放无意义）；尝试上限=原调用加至多 2 次重试，退避为指数间隔带抖动。三方回调端点被第三方 at-least-once 重放：按外部事件 id 去重（以本方幂等记录为准，前条同源），回调业务只执行一次。解析容忍未知字段、不放过缺失必填字段，外部契约变更按「接口契约与文档交付」条款管理。

## 数据库与事务

- 查询按本次所需指定列，不取全列；分页大集合，限制最大 page size；避免 N+1 查询（关联加载显式化判据见 spring-guide「JPA 数据访问」）。JPQL 中可能为 null 的参数显式 `cast(:param as string)` 再参与 `is null` 判断与函数调用——Hibernate 7 对 PostgreSQL 把无类型 null 绑定为 `bytea`，`lower(:p)` 一类函数调用即报表不存在。
- 字典是只读引用数据，生命周期判据定建模：凡生命周期由用户（业务操作）驱动的数据就不是字典——走业务实体建模：单独建表（类型化列与约束）、各自 CRUD 载体与端点，不做成字典。禁止统一字典大表：不建 `dict_type`/`dict_code`/`dict_value` 一类键值对通用表装载多类字典——键值对把每类数据的天然结构压成字符串，类型约束与引用完整性全失；每类引用数据各自建模——结构化引用数据各自建表（字典项天然同构，`dict_item` 单表类型化列不属被禁形态），小而稳的枚举型走 Java 枚举（`@Enumerated STRING`）；字典项由初始化/迁移通道预置（与账号播种同器），不设字典管理写端点；值域与权限点集合出口唯一——树形/字典端点是唯一事实源端点，不另设码集或 ID 列表端点（与权限树重复事实源的码集端点不设立），码与展示名随集合端点下发。消费载体为固定通用结构：`Option`（`value`/`label`，一个选项，骨架已有）与 `Dict`（`type`/`label`/`items`，一类字典的分组整体）——record 定义、裸业务名不带功能语境前后缀（功能词为多功能并存区分而生，只读引用数据只有一种消费语境，与 `Result`/`PageResp` 同理）；实体仍不出 Service，存库字典的转换在 Service 出口完成。查询形态：按类型查选项返回 `Result<PageResp<Option>>`，全量分组拉取返回 `Result<PageResp<Dict>>`；机制侧枚举字典端点（`GET /dict/{name}`，骨架件 `DictService`）承载封闭值域，业务字典接口承载开放值域——消费判据见 frontend-guide「数据获取与服务层」。
- 代理主键 `BIGINT` 自增（`IDENTITY`），是业务实体的 REST 寻址标识——CRUD 五件套 `{id}` 与创建响应返回值即它；字典与值域行的对外标识不用自增 id、用业务 code（跨环境重建漂移，封闭值域标识条款同源）；存在并发写同一行（状态机实体一类）的表加整型 `version` 乐观锁列，JPA `@Version` 承载：业务预判的冲突在 Service 显式翻译为域内冲突码，未预判的 `OptimisticLockingFailureException` 由全局异常处理器映射 `COMMON_CONFLICT`（HTTP 409）。
- 精确小数纪律：金额与比率/费率一律精确类型——DB 列 `NUMERIC`（金额 `NUMERIC(19, 2)`，比率/费率默认 `NUMERIC(10, 6)`、scale 按业务语义显式声明可调），Java 一律 `BigDecimal`，实体与载体禁 `double`/`float`/`Double`/`Float`（PG `money` 类型 locale 依赖一并禁用——落构建期机检：迁移 SQL 浮点/money 列类型即拦（R12）、实体域浮点字段声明即拦（F12））；金额计算只在后端 BigDecimal——除法与 `setScale` 必须显式带 scale + `RoundingMode.HALF_UP`（无参 `divide` 遇除不尽抛 `ArithmeticException`），舍入模式全局统一 `HALF_UP`（银行家舍入的统计无偏增益在高频清算域，本团队域计费与展示以直觉一致优先），等值判断用 `compareTo` 不用 `equals`（equals 含 scale 语义，`2.0` 与 `2.00` 不等）；API 传输 JSON number（Jackson 默认直写 BigDecimal，openapi 生成 number 语义正确——精度风险的真实来源是前端参与运算），前端只格式化展示不做金额运算（判据见 frontend-guide「格式化与时区」）；币种单币种默认不设列，多币种是分化——业务触发时加 ISO 4217 币种列。
- 库层约束逐字段落位作为最后防线：必填列 `NOT NULL`，长度定类型上限并与后端校验同口径，取值域用 CHECK、字典表外键或受控枚举列，业务唯一性用 UNIQUE；迁移、脚本、并发与缺陷都可能绕过应用写入，不以「应用已校验」为由省略库层约束；确需免约束的列（如 JSON 内部结构、条件生效约束）在迁移说明记录理由。
- `spring.jpa.hibernate.ddl-auto` 固定 `none`——schema 真源唯一是 Flyway 迁移脚本，Hibernate 只承载映射、不参与建表改表；统一使用 Flyway（版本化迁移随应用启动执行），不引 Liquibase；默认不得随应用镜像回滚反向执行；schema 迁移与大表 DDL 执行策略见 [schema-migrations.md](schema-migrations.md)。
- schema 全量版本化：建表、索引、约束、种子/字典数据一律进版本化迁移脚本（账号行除外——账号播种经启动期初始化器，判据见「认证与会话」），与代码同仓库同版本发布，空库一键拉起，部署与回滚不做手工 SQL。
- 脚本一经任一环境应用不可修改、只追加新脚本，全环境共用一份，方言差异按方言目录（如 `db/migration/{vendor}`）承载；migrate 由流水线自动执行（开发/测试随应用启动，生产与应用启动解耦），人工只审批不执行。
- 结构演进走 expand–contract，应用对上一版 schema 兼容：新增列先可空/带默认，回填或双写后切读，旧列延迟删除；回填按主键游标分批限速，收紧 `NOT NULL`/`UNIQUE` 前先回填查重。
- 事务置于 Service 真实业务边界：不在长事务中执行远程 HTTP 或慢操作；分布式事务优先讨论 Outbox 等替代方案并与团队确认。事务代理、传播与自调用语义按所用框架理解（Spring 见 spring-guide.md）。
- 避免日志打印账户机密、令牌或用户私密资料；敏感字段标记/脱敏。
- 删除默认物理删（`DELETE` 即删行）；软删除是分化条件件——监管或审计要求数据保留才启用，启用形态固定：`deleted_at TIMESTAMPTZ` 列承载删除时刻（禁 `is_deleted` 布尔——删除时刻不可判、不可排序），唯一约束改部分索引（`CREATE UNIQUE INDEX ... WHERE deleted_at IS NULL`，软删行不占唯一命名空间、同名可重建），实体查询默认过滤（Hibernate `@SQLRestriction("deleted_at IS NULL")`，含软删行场景显式原生查询）。归档是另一分化条件件（历史数据迁档表），不与软删除混用。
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
- 发布版本遵循语义化版本 `vMAJOR.MINOR.PATCH`，产物含 commit 溯源信息；分支模型与主分支保护按 mv-git-publisher 团队 Git 基线执行：默认分支 `main`、日常开发在 `dev` 分支（开发提交不直接落 `main`）、线性提交历史、禁止 merge commit 与强制推送。
- 运行期行为必须明确并文档化：schema 策略（如 create-drop 仅限临时环境，生产禁止自动重建）、惰性依赖（应用可独立于缓存/MQ 启动，依赖宕机时的失败范围）、调度任务周期与数据保留策略、重启后恢复运行态资源。

## 构建期机检

机械判据条款一律落构建期机检，违例即构建失败，不靠评审兜底；语义判据条款（本体分族归属、方法名业务动词、协作对象变量功能对齐、外部零信任校验）靠评审与例词复核，不硬造机械规则误伤合法形态。机检清单按机制分组、随条款同批维护——新增机械判据条款同批落规则，废除条款同批摘除规则；机检规则随项目代码同审同回滚，规则判据与条款判据不一致按双真源漂移处理。

- 分层与命名（ArchUnit 规则单测）：载体动作词白名单（`Page`/`Get`/`Create`/`Update`/`Delete`/`Change`/`Register`/`Login`/`Logout`）、集合元素 `Item` 动作词起头限定与方向一致性（写动作条目族：`\*ReqItem` 仅 `\*Req` 容器声明、`\*RespItem` 仅 `\*Resp` 容器声明；分页条目族：`Page${Entity}Item` 精确形态、`Page${Entity\}RespItem` 一类带方向中缀的交叉形态即违例；检查域限 `request/`/`response/` 包，`entity/` 实体与 `-common` 固定结构不进集合元素检查）、公式载体转换形态（带公式后缀的类——`\*Req`/`\*Resp`/`\*ReqItem`/`\*RespItem`——构造器与静态工厂参数不得为公式后缀类型，`request/`/`response/` 包域内参数与返回值同为公式后缀类型的方法即拦：契约件不互为数据源，各自从实体投影、链式转手即拦（契约后缀类型局部变量的访问器作另一契约类构造实参——调用点扫判，转换直源实体）；深层业务命名 pojo 与实体参数豁免，Service 出口映射与 `-common` 固定件在包域外不受限）、载体包入包资格（`request/`/`response/`/`message/` 包内类须为公式后缀类或被公式后缀类声明为字段类型，两不沾即层间协作物落错包）、载体恒空字段（出口载体类字段在模块内无写点即违例，可选字段有条件赋值不误伤）、单字段直通包装（响应载体业务字段仅一枚且类型为同包载体即拦）、错误码枚举 `ErrorCodeEnum` 家族后缀、值域枚举 `Enum` 后缀、角色后缀词表、载体包位（`request/` 与 `response/` 分装；机制固定件载体落 `-common`，不适用业务载体包位）、实体 `XxxEntity` 落 `entity/` 且 `@Table` 显式声明表名、实体字段禁原生浮点类型（`double`/`float`/`Double`/`Float`——金额与比率一律 BigDecimal，精确小数条款执法）、异步消息体必带 `eventId` 与 `occurredAt` 包络字段、错误码枚举构造器只装 `(HttpStatus, int)` 两参、面控制器映射路径与面子包一致（`controller/admin/` → `/api/v1/admin`、`controller/external/` → `/api/v1/external`）、一资源一控制器（同一资源路径只挂一个控制器类，资源子动作并入；`UsersController`/`UserController` 单复数近名对即违例，落构建期机检）、业务模块一级包闭集（包根下一级子包名只在闭集内）、方法名退役词形（方法声明名含 `Response`/`Request` 全拼即拦——词彙单态化延伸方法名词轴）、Service 公有签名出参白名单（controller 与 `-common` 之外主代码 public 方法：载体/固定结构/标量与 `Optional`/`Void` 四族、实体禁出——返回类型形态词法判定）。
- 依赖与注入（ArchUnit 规则单测，主代码范围、测试夹具豁免）：`JsonMapper` bean 声明唯一落 `-common` `JacksonConfig`、主代码禁 `new ObjectMapper()`/`new JsonMapper()` 自建实例、`ServiceException` 构造器调用收口 `-common`（业务失败一律经 `Asserts`）、业务包内继承 `RuntimeException` 的类只有 `ServiceException`、`@Autowired`/`@Resource` 字段与 setter 注入禁令、`@Value` 禁令、`@Builder` 禁用、JPA 实体禁 `@Data`、枚举禁 `@Setter`、`@Enumerated` 限 `STRING`、Controller 方法返回类型只认 `Result` 形态且 Controller 不注入 Repository 与 `EntityManager`、`EntityManager` 止步 repository 实现包、`PageImpl`/`Pageable` 与 Spring `Page` 止步 Service、`JdbcTemplate` 与裸 JDBC 通道禁令、`@Transactional` 限 Service 层、`@Async` 必须显式 executor、`@Scheduled` 方法所在类名 `XxxJob`、`Executors` 工厂方法禁用、`SimpleDateFormat` 不作 static 字段、线格式件不出包（`integration/{系统}/` 内载体与包络类仅同包消费，包外只见本方命名类型）、集成出口门面（`{系统词}Client`）方法签名只认本方命名类型、LLM 通道类型（`ChatClient`/`ChatModel`）止步 `integration/` 门面内——业务代码经 `LlmClient` 门面消费模型能力、CORS 通配来源与凭据并用禁令（`allowedOrigins("*")`/`allowedOriginPatterns("*")` 与 `allowCredentials(true)` 同文件并存即拦——显式白名单来源，不放开 `*` 与凭据并用）、格式字段形态约束必配（request 包载体字段名含 phone/mobile/email/url 必带 `@Pattern`——选填不豁免、不降级长度校验）、校验注解键插值必配（request 包内凡约束注解必带 `message = "{validation...}"` 标准插值键——stock 注解原生承载；自定义约束可用声明默认键；约束注解两源机械可导——jakarta/hibernate validation 包导入与 `@Constraint` 元注解声明——零注解名单，jakarta 版本演进与项目自定义约束自动入域——无键插值即拦）、协作对象字段名重合校验（私有 final 引用字段名必须=类型名小驼峰——「可机械核对」本体；功能特化/多实例例外须经 `@Qualifier` 对应，不重合且无 `@Qualifier` 即拦——通用形态判据非枚举词表，零共享词形态同拦；集合类型字段豁免）。
- 语句级静态检查（Checkstyle 一类，以项目既有流水线为准）：代码零注释（行注释、块注释、Javadoc 全拦截）、禁通配符 import、未使用 import、代码正文全限定名（同名类并存消歧豁免）、单行语句花括号、switch fall-through、equals/hashCode 成对覆盖、`System.out` 禁令、日志参数字符串拼接拦截、日志文案中文字符正则拦截（日志文案一律英文）。
- 依赖闸（Maven Enforcer 一类）：禁引库经 bannedDependencies 钉死——fastjson、gson、Hutool、Liquibase、spring-cloud 全族（含 Feign 与注册发现组件；`spring-cloud-aws` 例外，对象存储 starter 见技术栈基线）、spring-ai-alibaba 与 provider 专属 SDK（ollama/dashscope 一类）、jedis（Redis 客户端默认 Lettuce）；五名同串机械断言（artifactId、目录名、`finalName` 前缀、`spring.application.name`）。
- 资源扫描单测：权限码溯源（判定字面串必须存在于权限树种子码集，前后端共用同一标识）与种子冒号链一致（父 code=子 code 去尾段）、错误码全集唯一性与同枚举高三位同段、精确数值列类型断言（迁移 SQL 浮点/money 列类型即拦——精确小数条款执法）、国际化键溯源与键末段属性词表（属性词族封闭，校验约束词同约束注解两源机械可导——零词表）、双语齐备、Flyway 脚本命名 `V{n}__动词_对象` 与索引/约束公式（`idx_{表}_{列}`/`uk_{表}_{列}`/`fk_{表}_{引用表}`/`ck_{表}_{语义}`）、配置断言（`spring.jpa.hibernate.ddl-auto=none`、`MessageSource` 不开 `useCodeAsDefaultMessage`、readiness/liveness 探针齐备、actuator exposure include 通配放开即拦——最小化放开（health 必开，每多开一个端点须写明消费方））、环境占位符与凭据字面断言（application/bootstrap 配置不预写 `${ENV}` 占位符定义环境变量——环境变量覆盖走宽松绑定唯一通道；`admin.*` 凭据键不进配置文件——初始管理员凭据只经 env 注入、文件侧不设默认值；凭据叶键（`password`/`passwd`/`secret`/`token`/`credential`/`api-key`/`passphrase`/`master-key`/`salt-key`/`private-key` 及连写变体——credentials 分级表典型字段族闭集，新键类型先修订本条款再入表）呈真实凭据形态（BCrypt 哈希/32 或 64 位 hex/sk- 前缀）即版本化泄漏）、校验消息矩阵断言（request 包注解 message 插值引用的键必须在每套语言资源中存在且合四段格式——引用侧闭环）、校验容量一致性断言（载体 @Size ≤ 实体 @Column length ≤ 迁移 VARCHAR——同名映射映射不到跳过）、骨架符合度（`-common` 类清单与固定件公共签名按骨架字面扫描断言）。
- 前端机检清单见 [frontend-guide.md](frontend-guide.md)「构建期机检」。

骨架内置机检脚本集 `scripts/backend-checks/`（mv-coding-standards 随 skill 分发，五模块：载体契约/包结构/注解与语句/资源与配置/依赖闸）：文本级近似、不依赖编译，项目初始化随骨架复制进项目、CI 构建期首步执行（`run_checks.py` 统一入口），存量项目对齐改造期直接对项目根执行；脚本判据与本条款同批维护，细则见脚本目录 README；文本级近似与 ArchUnit 规则单测（构建期编译级判据）双轨。

合并前 CI 检查点（编译、机检、单测、覆盖率、依赖安全扫描如 OWASP dependency-check）全绿后合并；静态分析用 SpotBugs/SonarQube、机检工具以项目既有流水线为准，不为规范而重建流水线。

## 交付自查清单

变更交付前按任务及其直接影响范围逐项确认；与项目实际基线冲突时以项目为准。清单不要求未修改的代码追溯达标，兼容性导致未应用的条款说明原因；历史问题与本次新增问题分别报告：

- [ ] 无魔法值，命名合规（角色后缀词表、查询动词分级），equals/hashCode 成对覆盖
- [ ] 本次变更按 [readability-refactoring.md](readability-refactoring.md) 修剪：结构信号逐条判定，修剪点与未修剪原因已记录
- [ ] 无未使用的 import、无本次新增的多余代码块/类、无注释、无注释掉的旧实现
- [ ] 删功能时同批清理配套——配置键、Properties 字段、专用 Repository 方法、前端 api 方法与 e2e 断言，不留死配置与死代码
- [ ] 集合与并发合规：toArray、Iterator 删除、entrySet、ThreadPoolExecutor 显式建池、ThreadLocal 用后 remove
- [ ] 异常未用于流程控制，finally 无 return，无空 catch；日志 SLF4J 占位符，无敏感信息与 System.out
- [ ] 分层单向依赖，无跨层调用与循环依赖；业务数据 POJO 化，无 Map/JsonNode 替代，无承载业务语义的内部类
- [ ] 枚举字段全链路枚举类型；错误码一场景一码，`code` 与枚举常量名没有派生关系（三元分离）、全集唯一且有扫描校验；用户可见文案走国际化资源
- [ ] 多用户系统实现管理面准入（管理账号独立表 admin_users + hasRole('ADMIN') 管理面防护，与用户面 users 表零交集）；需求明示时 RBAC 到位且只覆盖管理端（单管理员工具端与纯内部服务不建 RBAC）：功能权限点在入口层统一校验，Service 校验资源归属与数据范围；前后端共用权限点标识，权限点/菜单为种子数据、无运行时管理入口；账号播种走启动期初始化器，不设 setup 向导与一次性初始化端点
- [ ] 配置类型化绑定、kebab-case，配置项全部定义在配置文件（优先 YAML），默认值直写配置文件、环境变量覆盖按宽松绑定规范映射注入、默认值不进代码、无 `@Value`，敏感配置外置
- [ ] 审计字段、时间类型、分页、SQL 参数化符合项目基线；REST 动词/URL/载体校验/统一响应/响应载体脱敏合规
- [ ] 新增或改口径的字段：库层约束、后端校验、前端校验三处同口径落地，变换字段有映射记录，各层校验测试已补
- [ ] 可运行服务暴露 readiness/liveness 双探针：liveness 不聚合外部依赖，readiness 聚合关键依赖并作为部署门禁探活地址
- [ ] schema 全量版本化（空库一键拉起、脚本只追加、生产 migrate 与启动解耦），大表 DDL 走在线路径并设锁等待超时，应用与上一版 schema 兼容
- [ ] 按项目框架并读对应指南（Spring Boot、持久层）条款后自查
- [ ] 外部调用与外部数据：响应/回调/消息先校验再用，超时与重试幂等明确，未用外部成功标志替代本方确认
- [ ] 业务逻辑与行为改动有对应单元测试，覆盖正常/边界/异常路径，覆盖率达标，CI 全绿
- [ ] 运行期约束（schema 策略、惰性依赖、调度、启动恢复）已文档化
