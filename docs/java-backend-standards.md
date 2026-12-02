# Java 后端通用规范

本规范汇总 mv 团队 Java 后端编码条款，是独立的通用规范文档，自包含、不依赖仓库其他文件即可对照使用；适用于任何 Agent 或开发者在 mv 团队项目中编写、修改、重构或审查 Java 后端代码。本文按 mv-coding-standards skill 当前基线生成，skill 原文是唯一全文源；本快照用于仓外对照阅读，skill 基线演进后按同口径重新生成。

优先级：用户明确需求和项目已正式采纳的规范 / ADR → 本规范 → 框架默认约定。项目偏离基线时项目规范优先并记录理由。本规范只管编码实现层条款：需求、架构与选型决策、工程文档属设计阶段；镜像构建与部署属交付阶段；交付后稳态运维属运维阶段，均不在本规范范围内。

## 技术栈基线

| 类别 | 基线 | 禁止 |
| --- | --- | --- |
| Java 版本 | JDK 21（LTS） | |
| 框架 | Spring Boot 4.0.x（Spring Framework 7、Jackson 3、Tomcat 11） | Boot 3 既有项目按项目基线维护 |
| 构建工具 | Maven（优先 mvnw 锁版本） | |
| 持久层 | JPA | MyBatis/MyBatis-Plus、tk-mapper |
| JSON 序列化 | Jackson | fastjson、gson |
| 工具类库 | JDK 标准库、Spring 自带工具类、Apache Commons | Hutool |
| HTTP 客户端 | 微服务间调用用 OpenFeign（契约接口共享）；其余 HTTP 调用用 RestClient（优先声明式 Spring HTTP Interface）；非 Spring 场景用 JDK HttpClient | RestTemplate、Retrofit；WebClient 仅响应式栈 |
| 数据库 | PostgreSQL（dev/prod 统一） | SQLite 仅限单测与临时验证 |
| 缓存与分布式锁 | Redis（按需引入，实例不持久化） | |
| 消息队列 | RabbitMQ | |
| LLM 应用框架 | Spring AI（OpenAI 兼容 starter） | Spring AI Alibaba、provider 专属 starter/SDK |

## 模块与分层

### 模块命名

模块名 = `<项目>-[切片词]-<后缀>`，后缀取固定闭集：

| 后缀 | 语义 | 形态与拆分判据 |
|---|---|---|
| `-common` | 公共异常、常量、工具 | 库；必建——统一包络、错误码契约（`ErrorCode`、`ServiceException`、`CommonErrorCodeEnum`）等横切骨架落点，全部后端模块依赖，不并入 service |
| `-api` | 跨项目契约：服务接口 + DTO | 库；有外部集成方才拆 |
| `-sdk` | 客户端封装（重试、鉴权、序列化） | 库；对外发布才拆 |
| `-spring-boot-starter` | 技术组件自动装配 | 库；按 Spring 官方惯例命名 |
| `-api` | 跨服务契约：`InternalXxxApi` 接口与 `Internal` 载体 | 库；被其他服务消费才建 |
| `-service` | 可运行后端入口，唯一含 main | 应用 |
| `-web` / `-mp` / `-mobile` | 浏览器前端 / 小程序 / App | 前端工程，不进后端聚合 pom |

切片词 = 端词或域词。端词固定占用 `user`（用户端）、`admin`（管理端）；域词按业务划定（`order`、`member`、`product` 等），不得与端词重合（账号/会员域用 `member`，`user` 留给用户端）。同一层级不混用按端切与按域切；接入层端入口与域服务属两个功能层级，微服务双端项目可同时存在，端入口聚合域服务对外。

依赖方向单向且全库可查：`-common` 不依赖任何业务模块；`-api` 只依赖 `-common`；`-service` 可依赖 `-common` 与其消费的 `-api`；反向依赖禁止；`-service` 各入口之间互不依赖，跨服务协作走接口或事件。实体与仓储是拥有该数据的服务的私有件；`-orm`、`-core`、`-entity`、`-repo`、`-mapper` 一类跨服务共享数据访问模块不存在。类型词汇表（依赖倒置总则）：业务代码的数据结构与方法签名只用 JDK 类型与本方命名类型，第三方类型只出现在机制层、防腐层与本方门面内、离开即转本方类型（分则：动态容器禁令、JsonUtils 门面、防腐层转换、Repository 接口依赖；基线平台句柄与注解不属第三方库）。

**五名同串**：服务名、Maven 模块名、目录名、构建产物包文件名前缀（`finalName` 去版本号）、`spring.application.name` 五者同一字符串，逐字取目录名；Maven `artifactId`、Gradle project 名、npm `name` 都直接取目录名。Java 包名按包根条款映射，不在此列。

### 三种布局

任意后端聚合 POM 最少两个模块：一个 `-common`（必建）加至少一个可运行 `-service`；其余按拆分判据增拆。包内细分判据：细分评估不看类数——类数是结果不是判据：载体包（`request/`/`response/`/`message/`）随实体与动作线性增长，同质无互斥子域，百类也保持平铺；业务包聚了互斥子域，类数再少也拆。同包类聚成两个以上互斥子域（每组 ≥3 类）时按子域建子包（`request/order/`、`service/refund/`，包名即子域名词），角色目录不变、子包挂角色目录之下；不按技术类型拆（`util/string/` 一类）、不按单类拆（一类一包）；归位正确但无互斥子域的大包不拆；子域之间职责发散到需要独立部署或独立契约时按布局判据拆模块，不以拆子包替代拆模块。

- **单入口**（多数项目默认）：两端共用 `shop-service` 与 `shop-web`，端以 RBAC 权限点区分、不用路径分端；`controller/` 平铺，端点统一 `/api/v1/{资源}`，同一资源同一操作一个端点按角色授权。所有暴露面统一 `/api/v1` 根：web 面 `/api/v1/{资源}`；external 面（`ExternalXxxController`，落 `controller/external/`）端点为 `/api/v1/external/{资源}` 形态（资源段规则同 web 面），面级匹配（安全配置等）用 `/api/v1/external/**`；internal 面（`InternalXxxApi` 契约 + `InternalXxxController`）端点为 `/api/v1/internal/{资源}` 形态（资源段规则同 web 面），面级匹配用 `/api/v1/internal/**`，判据见 mv-coding-standards 服务间调用契约。
- **按端切**（面向 C 端且同时有两端的产品默认；或有独立伸缩、网络边界、发布节奏需求）：`shop-user-service`、`shop-admin-service`、`shop-task-service`（定时任务与消息消费）加共享 `shop-entity`、`shop-common`；两个入口可调用同一实体模块，由该模块统一负责业务规则与数据写入。
- **按域切**（微服务化）：每域一个可运行服务（`shop-order-service`、`shop-member-service`…），各服务独占自己的数据库与实体；跨项目契约拆 `shop-order-api`。

`-common` 包结构固定：`web/`（`Result`、`Page`、`PageQuery`、`GlobalExceptionHandler` 与脱敏注解 `@Sensitive`）、`error/`（错误码契约三件 `ErrorCode`、`CommonErrorCodeEnum`、`ServiceException` 与业务断言工具 `Asserts`）、`i18n/`（locale 解析、MessageSource 装配 `I18nConfig` 与枚举展示契约 `Localizable`）、`config/`（`XxxProperties` 类型化配置骨架）、`util/`（Jackson 静态封装等纯工具，首个纯工具类出现时建，无工具类不建空目录）。包根映射：`-common` 为 `{项目根包}.common`；其余模块包根 = `{项目根包}.{模块语义名}`，模块语义名 = 模块名去项目前缀、余段去连字符小写拼接（`shop-order-service` → `shop.orderservice`）。单模块常见目录（`controller/`、`service/`、`request/` 等）作为子包挂各自模块包根之下。启动类置于 `{项目根包}`，默认组件扫描覆盖全部模块组件，不另配扫描路径。骨架类（`-common` 五包全部基类与载体/任务范式）的字面定义（逐字 Java）见 mv-coding-standards 仓库 `references/common-skeleton.md`。

### 类分层

1. `Controller` 处理路由、校验、协议映射，不编写核心业务逻辑，不直接操作数据访问层；Controller 薄：方法体一行委托 Service，业务 if 出现在 Controller 即分层违规。
2. `Service` 处理业务/事务；`Repository` 处理数据库持久化。
3. 分层以项目实际边界为准，不形式化地给所有简单逻辑强加接口与实现两件套。

## 代码与命名

### 载体与签名

- 载体命名 `${Action}${Entity}Request`/`${Action}${Entity}Response`，按端点成对出现（`CreateUserRequest`/`CreateUserResponse`、`ListUserRequest`/`ListUserResponse`）；裸 `UserRequest`/`UserResponse` 禁止——名字须能回答「服务于哪个行为」。Model/DTO/VO/View 一律不作载体后缀，裸 `XxxRow`（实体名 + Row、不带动作）同样禁止；不用 `UpdatingXxx`/`UpdatedXxx` 时态对命名。异步消息体同族：`${Entity}${Event}Message`（`OrderCreatedMessage` 一类），落 `message/` 目录；消息体用 `@Data` 类，公共信封字段 `eventId`（UUID 字符串，消费幂等键）与 `occurredAt`（`Instant`）必带，业务字段跟随其后，消费端以 `eventId` 幂等去重。
- Controller 入参出参只认载体对象形态。出参为 `Result<${Action}${Entity}Response>` 或 `Result<Void>`——包络 `data` 要么 `Void` 要么强类型载体对象，不作裸标量与裸 List/Map（创建返回 id 也包进 `CreateUserResponse` 的 `id` 字段返回 `Result<CreateUserResponse>`，不直接返回 `String`/`Long`）；入参为「`@PathVariable` 标识（可带）+ `${Action}${Entity}Request`（可带）」四种组合——标识与载体（`PUT /users/{id}` + `UpdateUserRequest`）、纯载体（`POST /users` + `CreateUserRequest`）、仅标识（`GET /users/{id}`、`DELETE /users/{id}`，RESTful 资源寻址是入参唯一的非对象形态）、全 Void（无入参端点）；单对象响应用字段承载（`GetUserResponse` 内 `user` 字段），批量入参以字段承载（`DeleteUsersRequest` 内 `ids` 字段）；列表端点响应载体为固定分页结构 `Page<...Row>`；形态相同的端点可复用同一载体类。
- 分页：入参在各 `ListXxxRequest` 内平铺声明并实现固定接口 `PageQuery`（落 `-common` `web/` 包，`getPage()`/`getSize()`/`getSort()` 三个访问器由接口钉死，字段名漂移即编译失败；不用基类继承，不嵌套分页对象）；默认 `page=1`、`size=20`，缺省值在载体显式同签名构造器归一，`size` 上限按项目契约以约束注解声明，`sort` 为 `字段,方向` 格式字符串（如 `createdAt,desc`），方向仅 `asc`/`desc`（大小写不敏感），排序字段必须在查询声明的可排序字段白名单内，白名单外字段或非法方向即 `COMMON_PARAM_INVALID`——白名单同时封住 order by 注入与未知列异常；列表查询必须有稳定默认排序（兜底 `created_at,id`）。`Pageable`/`Page<T>` 止步 Service 内部，`PageImpl` 不出 Service。列表端点响应载体用固定分页结构 `Page<T>`（与 `Result` 同级，落 `-common` `web/` 包，字段固定 `rows`/`total`，行元素 `${Action}${Entity}Row`）；列表端点不另造 `ListXxxResponse`。
- 方法参数默认以 POJO 参数对象传递，散装形参上限三个——第四个起必须封装参数对象；仅一至三个互不相关的简单标量可直接传参。调用点实参与形参逐位核对，实参用具名语义变量或具名常量，不以裸字面量或含糊变量（`data`、`flag`、`temp`、`str`）传参。
- 协作对象变量——注入字段、方法形参、局部变量、测试替身字段——按该协作者在所在上下文承担的实际功能命名，名字回答「这个协作者在这里做什么」：功能即类型整体语义时名字与类型名重合（`UserRepository userRepository`、`PasswordEncoder passwordEncoder`，多数场景的自然形态，可机械核对）；功能特化或同类型多实例时名字跟功能走，注入字段并经 `@Qualifier` 对应（两个 `Clock` 注入 `orderDeadlineClock`/`paymentTimeoutClock`）；违例判据是名字与实际功能脱节，不是与类型名不等——集合复数（`accounts`，那是集合与分页变量的语义）与描述不存在机制的别称（`accountMapper`、`userDao`）均因脱节而违例；数据变量不在本条域内，名字跟值的语义走（集合与分页可复数），归「词性位格」条款管辖；注入按类型解析，字段名不作候选区分依据。
- 结构确定（编译期写得出字段与类型清单）的业务数据一律命名类型承载：载体（可变 `@Data`、不可变 `record`）、实体、专用参数对象。动态容器闭集禁用——Jackson 系 `JsonNode`/`ObjectNode`/`ArrayNode`/`TreeNode`、fastjson/org.json 系 `JSONObject`/`JSONArray`；裸 `Map`/`List` 不作业务数据形态（`List<Map<String, Object>>` 行集不裸出现在方法签名与契约 `data`）；万能型 `Object` 与无界通配符 `?` 不作方法参数、返回值、集合元素与字段类型（PECS 有界通配符 `? extends`/`? super` 按 JDK 惯例不受限）；`Pair`/`Tuple`/`Object[]` 匿名组装改命名 `record`；多值字段用集合类型，不用分隔符拼接字符串承载；二进制内容（文件、摘要、加密结果）不是结构化业务数据，`byte[]` 合法；真正的键值索引（code → 名称查找表、分组聚合）用明确泛型并命名用途，不作业务对象形态。序列化与转换机制层（Jackson 封装、Converter、Serializer/Deserializer）内部处理动态结构豁免、即转即离；三方协议载荷在防腐层内转换为命名类型，离开防腐层即为本方类型。
- 变体配置按值类型分治：类型切换、字段异构的配置（通知渠道、支付渠道、存储渠道一类）不是结构不确定——每个变体的字段清单编译期写得出，按命名类型承载：`sealed interface` 变族 + 每变体一个 `@Data` 类，统一载体装 `(type, 变族接口)` 字段；`Map` 只允许出现在解析与存储的直通瞬间（多态反序列化工厂、`jsonb` 列透传），即转即离，不进契约与业务层；新增变体 = 新 `@Data` 类 + 工厂分支。键集运行期定义、值类型统一的开放键值集（短信模板占位符、标签、元数据一类）允许显式泛型 `Map<K, V>` 装命名载体字段（如 `SmsNotification.params` 的 `Map<String, String>`）；判据是值类型必须统一——值类型异构的 `Map<String, Object>` 是匿名结构体冒充类型，违例，按变体配置建模。Request/Response 与 Entity 转换优先显式代码或项目既有 MapStruct，避免未受控反射拷贝。
- 具备独立业务语义的类定义为顶层类，不以嵌套类形式存在；一次性匿名实现不受限。

### 命名与风格

- 命名语义明确：类与方法 camelCase/PascalCase，数据库字段 snake_case；按英文习惯表达语义，不做中文直译——布尔判断用 is/has/can + 形容词（`isNormal`），不写 `judgeIfNormal`。词性位格：包名、类型、变量用名词（能力接口形容词名是既定例外），动作方法用动词性、动宾优先（布尔 `isXxx` 谓词形、事件回调 `onXxx`、静态工厂词表是既定例外；访问器全线 `get`/`set`/`is`），位格错装即改名——判据与例外清单见 java-guide「代码与命名」词性位格条款。语义完备两判据——语义主体：名字自含业务对象，方向/关系词（`Outcome`/`Output`/`Data`/`Info`/`Payload` 一类，例词为复核清单非禁用清单，领域业务物组合合格如 `executeTask`/`AIAssistant`）不作语义主体，骨架结构角色名（`Result`/`Page`）豁免；对象补全：动作名补全对象、命名不设长度上限（`RecentSend` → `RecentSendMessage`）。判据见 java-guide「代码与命名」语义主体与对象补全条款。万能词双向词表与复核清单判据见 java-guide「代码与命名」万能词条款。
- 万能词不作方法名（`deal`、`handleData`、`processData`、`manage`）：看名字与所在类说不出它处理什么、产出什么即换业务动词；非行业通用缩写不用。
- 访问器全线 JavaBeans 契约：读 `getXxx`、布尔 `isXxx`、写 `setXxx`（`getStatus()`、`getCode()`、`getPage()`），接口、类、枚举同一套，手写或 Lombok 生成皆此形；键基座访问器 `getLocaleKey()`（locale 渲染域），不预支属性段；属性全键方法 `getMessage()`（`message` 属性的完整键）。
- 查询动词分级编码返回契约，同一接口对同一数据只用其一：`getXxx` 必得，缺失抛业务异常；`findXxx` 可空；`resolveXxx` 经策略规范化输入；`loadXxx` 装载可缓存状态；`obtainXxx` 内部获取必然就绪的实例。
- 成对操作动词对称且全库唯一（register/remove、before/after、pre/post）；近邻概念用复合名词写全作用对象消歧。
- 角色后缀取固定词表：`Resolver` 策略式转换、`Handler` 输入处置、`Processor` 流水线钩子、`Adapter` 接口桥接、`Registry` 可注册容器、`Holder` 对象载体、`Template` 操作模板、`Configurer` 配置定制装配、`Listener` 事件监听、`Interceptor` 拦截横切、`Properties` 类型化配置载体、`Utils` 纯静态工具类（配 private 构造器）。表外职责词先给出仓外既定用法证据再使用。
- 接口实现类以策略命名，不用 `Impl` 后缀（`JpaOrderRepository`、`DefaultUserService`）；策略不分化时不造形式化接口+实现两件套。`Manager` 仅限拥有某资源族生命周期的所有者角色。
- 对外方法薄封装，真实逻辑下沉 `do` 前缀内部方法；静态工厂按语义选词：聚合 `of`、转换 `from`/`valueOf`、定位 `for`、解析 `parse`、无实例 `empty`/`none`、构建器入口 `builder()`；事件回调用 `on` + 事件名；组件生命周期收口到框架注解或接口。
- 接口小而单一，接口名即能力名；常量定义在所属类上，不建 `XxxConstants` 收容类。
- 禁止通配符导入与代码正文全限定名；不引入未使用的 import，新产生的多余 import、代码块与类一律删除；存量冗余按最小变更原则不扩散。
- 项目无格式化配置时缩进 4 空格；避免注释掉的旧实现。
- 不散落魔法值，字面量收敛为具名常量并按功能归类；可变状态取值优先用枚举承载；`long` 赋值用大写 `L`。
- if/for/while/switch 即使单行也加花括号；switch case 一律以 break/return 结束，不允许 fall-through；嵌套超过 3 层用卫语句、策略或状态模式重构；覆盖 `equals` 必须同时覆盖 `hashCode`；浮点等值判断用 `BigDecimal` 或精度阈值。
- **代码零注释**：命名、方法提炼与类型承担全部可读性——需要靠注释才能看懂的代码按「先改名、再提炼方法」重写，不写注释补位；Javadoc、行内注释、`//` 与 `/* */` 一律不出现，类签名、枚举元素与参数的含义全部由名字表达；注释掉的旧实现删除，历史追溯交给版本管理。
- Lombok 与 record 按可变性分治：需 setter 的可变 POJO（请求载体、消息体、`@ConfigurationProperties`、变体）用 `@Data`——无参构造 + setter 绑定是 Jackson 反序列化通道，归一字段手写归一版 setter，敏感字段加 `@ToString.Exclude`；不可变载体（响应、包络、只读值对象）用 `record`——组件名即属性名、规范构造器即 creator，Jackson 零配置，归一写 compact constructor；禁 `@Builder`；JPA 实体禁 `@Data`（懒加载代理灾难），用 `@Getter`、`@Setter`；枚举字段访问器用 `@Getter`、禁 `@Setter`；Service/组件手写构造注入，无 Lombok。
- 依赖一律构造器注入：协作 bean 声明为 `private final` 字段、经构造器装配（手写构造器），不使用 `@Autowired` 字段注入与 setter 注入。
- 字符串、对象、集合判空用标准工具类（StringUtils/ObjectUtils/CollectionUtils），不手写空值判断；返回集合返回空集合，不返回 null。
- JSON 序列化统一 Jackson：`-common` 必建 `JsonUtils`，业务代码唯一 JSON 入口——内部自建定制 `JsonMapper`（ISO-8601 UTC、未知字段容忍集中声明，不依赖 `spring.jackson.*`），mapper 只供内部使用、与 Spring 容器互不相干（HTTP 层 mapper 归 Boot 自动装配）；业务代码禁止 new/注入/直调 mapper（两侧都不许碰），一律 `JsonUtils.toJson()/fromJson()`；`JsonNode` 族仅 `JsonUtils` 与机制层内部即转即离。
- 工具方法优先 JDK 标准库、Spring 自带工具类与 Apache Commons。

## API 与错误

### REST 契约

- RESTful 动词语义清晰：查询 GET、新增 POST、更新 PUT、删除 DELETE。URL 小写名词复数、不含动词，可带版本前缀（`/api/v1/users`）。CRUD 五件套端点形态固定（`GET /users`、`GET /users/{id}`、`POST /users`、`PUT /users/{id}`、`DELETE /users/{id}`），Controller 方法名即该动词（`list`/`get`/`create`/`update`/`delete`）；非 CRUD 动作用 POST 加动词子路径（`POST /users/{id}/reset-password`）。存量路由不批量改写，新端点按本条执行。
- 路由用绑定具体 HTTP 方法的注解（`@GetMapping` 等），不用未指定方法的 `@RequestMapping`。
- 响应按统一包络返回（基线类名 `Result`，`code`/`message`/`data`）：成功路径 Controller 方法签名显式返回 `Result<XxxResponse>`（或 `Result<Void>`），以静态工厂 `Result.ok(data)` 装配，HTTP 状态固定 200，不手工构造 `ResponseEntity`；禁止 `ResponseBodyAdvice` 一类自动包络装配机制——接口签名必须与真实响应结构一致，自动包装让 Controller 签名说谎，误导调用方、文档与联调；确需自定义响应头或流式输出的特殊场景按「用户明确需求 → 本规范」偏离链记录理由。`Result` 定型：泛型 `Result<T>`（`record`），`code` 为 Integer——成功 `code` 固定 `100000`（通用域 100 的 000 号，成功也走六位错误码空间不留例外）、成功 `message` 固定 `"OK"`（无文案场景，不参与 i18n），静态工厂 `Result.ok(data)` 供 Controller 显式调用、`Result.fail(ErrorCode, String message)`（message 由全局异常处理器按 locale 渲染后传入）仅全局异常处理器调用。
- 请求/响应载体与 API Contract 不直接泄露持久层 Entity。
- 区分 HTTP 状态、平台包络码和内层业务码；HTTP 200 不保证业务成功。业务状态冲突（库存不足、状态机不允许、重复提交命中唯一约束）统一 `409 Conflict`；`422` 不使用，请求体语义错误并入 `400`。
- API 改动考虑兼容老客户端、分页约定、幂等请求、限流与鉴权权限边界。
- 接口契约与文档：团队基线经 springdoc/OpenAPI 暴露机器可读契约（`springdoc-openapi` starter，`/v3/api-docs`），接口文档与代码同源生成；每个端点方法标 `@Operation(summary = 中文一句话说明)`，载体类与字段标 `@Schema` 描述用途与约束，注解缺失的端点按未完成处理；手工文档与生成契约不一致时先核实代码现状再改。接口文档明确方法、路径、字段类型、必填条件、枚举值与成功/失败示例；密钥、密码等凭据不作普通业务接口响应字段返回；外部尚未确认的字段、参数或行为显式标为待确认，不写成已验证事实。

### 错误码

- 每个独立业务失败场景对应唯一错误码枚举常量，一个 code 唯一映射一个业务语义；不复用既有错误码扩展语义。常量名落到具体失败场景（`ORDER_NOT_FOUND`、`INSUFFICIENT_STOCK`），`OPERATION_FAILED` 一类笼统常量禁止；系统级兜底由 `-common` 的 `CommonErrorCodeEnum` 承担，业务枚举内不自造同类兜底。前端按 code 分支，前后端语义严格对齐。
- **三元分离，一词一职**：`enumName` 是代码侧标识——以模块语义前缀开头（`ORDER_NOT_FOUND`、`USER_NOT_FOUND`），供代码引用与可读性；`code` 是数字契约——客户端与监控消费的唯一数字编号，`int` 类型，6 位数字、高三位业务域标识、低三位域内错误码标识；`getMessage()` 是文案键——完整资源键由接口派生（见下）。三者互不派生、互不混用：`code` 与枚举常量名没有任何派生关系，域号由域分配表人工维护、每业务域一号（100 为通用错误域），域分配表是 `code` 唯一事实源；序号 000 全表仅成功码 `100000` 占用，业务错误从所在域 `001` 起；全集唯一性（域号不越表、域内序号不重复）由单元测试扫描全部错误码枚举校验。
- 错误码载体定型：每模块一个错误码枚举，类名 `XxxErrorCodeEnum`（模块语义名），统一实现公共 `ErrorCode` 接口；接口继承 `Localizable` 获得 `getLocaleKey()` 键基座，自声明三个成员——`HttpStatus getStatus()`、`int getCode()`、`String getMessage()`（默认方法组合 `getLocaleKey()` + `.message` 为完整错误文案键，不参与构造函数），是 `ServiceException`、全局异常处理器与文案解析共同依赖的唯一类型，处理器与框架接线不耦合具体模块枚举。枚举构造函数只装 `status` 与 `code` 两个值，message 族一律不参与构造——键与文案是派生物不是字段。
- 通用错误域全域定死，域 `100` 由 `-common` 的 `CommonErrorCodeEnum` 承载——通用码是系统级具体场景（有明确 HTTP 语义与触发机制），不受笼统常量禁令限制，但业务代码不得复用通用域语义、也不得在业务域内另造同类兜底；新增通用码评审后接续序号进目录：

| 常量 | code | HTTP | 场景 |
|---|---|---|---|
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

- `getLocaleKey` 不作为枚举存储字段，由继承的 `Localizable` 按固定公式派生：`error.{枚举语义名}.{取值}`——枚举语义名去 `ErrorCodeEnum` 家族后缀转 kebab-case（`OrderErrorCodeEnum.ORDER_NOT_FOUND` → `error.order.not-found`），与值域的 `dict.` 公式同构、仅类别前缀不同；`getMessage()` 默认方法组合基座 + `.message` 为完整错误文案资源键；将来扩展 `hint`、`suggestion` 一类属性即加属性段与 properties 条目，枚举与接口不动；派生规则一处实现。
- 业务失败统一抛 `ServiceException`（`RuntimeException` 子类，落 `-common`）：构造只接受 `ErrorCode` 与占位符 args，args 只装数据值；不提供裸文案构造——文案在输出时刻按 locale 渲染，异常携带成品文案即绕过国际化。项目自定义异常有且只有 `ServiceException` 一个：业务代码不自建异常继承树、不定义第二个异常类，框架与第三方库异常原样抛出、由全局异常处理器兜底。业务失败断言经 `Asserts` 表达，不手写 `throw new ServiceException(...)`：`isTrue(condition, errorCode, args...)` 业务条件断言，`notNull(obj, errorCode, args...)` 与 `notEmpty(collection, errorCode, args...)` 存在性断言且返回原值供直接赋值（`User user = Asserts.notNull(repository.findById(id).orElse(null), UserErrorCodeEnum.USER_NOT_FOUND, id)`）；不提供字符串基础校验断言——必填、格式属入口 Bean Validation，Service 不重复；新增断言方法按同一签名规约扩展（条件在前、`ErrorCode` 与 args 在后，失败即抛 `ServiceException(errorCode, args)`），不适用断言形态的复杂失败才直接 `throw`。
- 全局异常处理器（类名 `GlobalExceptionHandler`，`@RestControllerAdvice`，落 `-common` `web/` 包）统一映射 `ServiceException`：HTTP 状态取 `getStatus()`，包络 `code` 取 `getCode()`，`message` 按 `getMessage()` 键经 `MessageSource` 以请求 locale 渲染、占位符参数取异常携带的 args；路由级异常显式映射——`NoResourceFoundException` 映射 `COMMON_NOT_FOUND`、`HttpRequestMethodNotSupportedException` 映射 `COMMON_METHOD_NOT_ALLOWED`、`HttpMediaTypeNotSupportedException` 映射 `COMMON_UNSUPPORTED_MEDIA_TYPE`、`OptimisticLockingFailureException`（未预判并发修改）映射 `COMMON_CONFLICT`；未捕获异常兜底映射 `COMMON_INTERNAL_ERROR`，响应不带堆栈。Bean Validation 失败统一映射 `COMMON_PARAM_INVALID`，字段级明细以列表放包络 `data`（每项含字段名与按请求 locale 渲染的提示），明细提示即约束 messageKey 的渲染结果，不在处理器逐字段拼成品句；校验失败必有字段明细，包络 message 与明细成对出现。
- HTTP 状态取值一律用标准定义（`HttpStatus` 枚举常量、servlet 层 `SC_*` 常量），不自定义状态数值。
- 生产错误仅返回错误码、message 与 requestId，不返回堆栈；错误经全局异常处理器统一记录，不制造日志风暴。
- 用户可见文案不在业务代码硬编码，统一走国际化资源（见「国际化」）；命令式渲染统一经 `MessageSourceAccessor`（locale 内部解析，不手取），合法调用点仅机制层——全局异常处理器、字典端点渲染、通知与导出文案组装。

### 输入校验

- **所有外部输入均不可信：即使前端已限制，后端仍须独立校验并授权。** 浏览器、App、脚本、内部调用方、回调、消息和导入文件的输入均不可信；可信签名或认证只证明来源，不证明数据合法或已获业务授权。
- 基础校验（必填、类型、长度、范围、格式、集合数量及允许值）一律以 Bean Validation 约束注解声明，不手写等价判断；每个注解必须声明 `message`（messageKey 格式 `validation.{entity}.{field}.{constraint}`，如 `validation.user.username.notBlank`，实体、字段、约束三段缺一不可，`param.invalid` 一类笼统键禁止），Validator 经 `LocalValidatorFactoryBean` 接入 MessageSource 按请求 locale 解析；Controller `@RequestBody` 参数加 `@Valid`，嵌套对象与容器元素带约束注解时加 `@Valid`。MQ 消费与内部方法调用经 `@Validated` 方法级约束或 `Validator` 显式执行——DTO 注解不会自动保护非 HTTP 入口。
- Service 层在真实事务边界检查跨字段关系、业务状态、资源归属及操作权限，不重复基础校验；从已认证安全上下文取主体，以服务端记录确定价格、权限、状态等敏感事实，不以客户端提交值作最终依据。涉及并发的余额、库存、唯一性等不变量用数据库约束、条件更新或锁保证，不只依赖先查后写。
- 同一字段的必填、长度、取值域、唯一性在数据库约束、后端校验、前端校验三处对应落地且口径一致，后端契约为权威口径；后端做拆分、加密、派生等字段变换时在契约记录映射。变更字段口径时三层约束与对应测试同变更提交。
- 校验失败按业务失败处理并记日志，不静默降级；不进入业务写入、不泄露堆栈或敏感输入。
- 文件内容校验不能只依赖扩展名或客户端声明的 MIME。

### 日志

- SLF4J 参数化占位符，不使用 System.out；日志文案一律英文，无敏感信息——不打印账户机密、令牌、密码或全量请求体。
- 级别判据：`ERROR` 需要人介入的失败（带堆栈与关键上下文）、`WARN` 可自动恢复或降级的异常路径、`INFO` 业务关键动作与外部调用出入、`DEBUG` 诊断细节（生产默认关闭）。
- `traceId` 与 `requestId` 经 MDC 写入并在日志格式统一输出；入口（HTTP 过滤器、MQ 消费、定时任务）负责写入、异步子任务复制上下文，日志行不手工拼接这两键。
- 不重复记录同一 stacktrace。

## 国际化

- 国际化是系统基本要求：最低双语 `zh-CN`（默认）与 `en-US`，从第一个对外接口起落地，不接受「先中文后补英文」。
- 工程文案不参与 i18n：日志文案一律英文，不按请求 locale 渲染；业务代码零注释（判据见「代码与命名」）；i18n 对象是「出系统边界给人看」的文案（接口响应、页面、通知、导出）。
- 请求语言解析：按 `Accept-Language`（或项目既定 locale 载体）解析，用户手动切换以项目定义的覆盖载体优先，解析失败回落 `zh-CN`；locale 一经解析，本次请求全部用户可见输出同语言，不混排。
- 生成方判据：谁生成语义，谁负责翻译。系统生成并在响应或载荷中输出的描述性文案（原因、备注、通知、导出内容）由后端在生成时刻按目标 locale 输出译文，不以 messageKey 交前端二次翻译。
- 持久化形态：可能入库的系统生成文案落库存语义结构——`messageKey` + args，不以任何语种成品文案入库；args 只装数据值与枚举型子原因，用户自由输入原文属数据，原样直存。系统生成文案的 messageKey 一律挂枚举常量派生（见「枚举与类型安全」），不以裸字符串键入库。
- 渲染时机：库内存 key，出库必渲染——接口默认按请求 locale 渲染返回，导出、邮件、第三方推送在后端渲染成目标语言；项目声明客户端即时切换语言时接口改返 `{key, args}`。
- key 生命周期：key 只增不改语义，废弃 key 译文长期保留；仅审计强需求场景额外增加生成时快照字段并标注其 locale。
- **后端需要国际化的文案按承载机制三分，代码定义语义的用户可见文案一律枚举承载**：`dict.` 前缀即 `Localizable` 家族——值域展示名（字典端点渲染）与系统生成文案枚举（审计原因、通知、导出表头一类）都落此家族；`error.` 前缀即 `ErrorCode` 家族——错误文案；`validation.` 前缀即 Bean Validation 注解家族——结构化字面量 `{entity}.{field}.{constraint}`，由实体、字段、约束推导，无枚举承载点，是唯一非枚举派生家族。键的全集即枚举常量全集（validation 除外），裸字符串键与散落 key 常量禁止，properties 每个键必须能溯源到枚举常量派生并由单测扫描校验。两类边界除外：运营维护与开放值域的文案属数据，走数据字典表多语言列与内容管理；国家、币种、时区、语言一类平台展示名走 JDK/ICU 真源（`getDisplayName(locale)` 一类），不自建枚举重复维护。
- 键语法全域四段 `{类别前缀}.{语义名}.{取值}.{属性}`，类别前缀与机制一一对应——前缀的唯一职能是把键路由到机制，同机制的第二前缀路由结果完全重合、纯冗余；现有三个：`dict.` 对应 `Localizable` 家族（值域展示名与文案枚举）、`error.` 对应 `ErrorCode` 家族（错误文案）、`validation.` 对应 Bean Validation 注解家族（校验文案，结构 `{entity}.{field}.{constraint}`），新前缀仅当出现新机制（新承载接口或新渲染路径）；末段必为属性段且无隐式默认——错误与系统文案默认属性 `message`、值域展示名 `label`、附加槽位 `desc`/`hint` 一类按需扩展，属性取全域统一属性词表；前三段是枚举派生的键基座（validation 除外）；模块信息全 key 只出现一次，不随文件拆分分家。
- 载体：语言资源一律 `messages_zh_CN.properties` / `messages_en_US.properties`，与代码同源同审同回滚，不用数据库表存语言资源；由可运行 `-service` 模块持有（单入口一对，按域切每服务一对），库模块不携带 properties 文件——跨 jar 同名 basename 只有一个生效、另一个静默丢失；公共骨架键（`COMMON_*` 一类）的文案随各服务文件维护，齐备性逐服务核对。
- 枚举展示名是语言资源，走 key 化 properties（如 `dict.order-status.pending.label`，基座加属性段派生，判据见「枚举与类型安全」）；数据字典表中运营维护的业务配置值属数据，名称列需要多语言时用多语言列或关联语言资源。
- 格式化与时区：日期、数字、货币按目标 locale 格式化（`DateTimeFormatter`/`NumberFormat` with locale），不硬编码格式模板；时间戳存储一律 UTC 或带时区，展示按目标受众 locale 换算；复数用 `MessageFormat`/ICU 机制，不靠拼接句子。
- 完整性：新增 messageKey 必须双语文件同批补齐；错误码枚举关联的 messageKey 双语齐备纳入项目检查。运行期缺键不掩盖——`MessageSource` 不开启 `useCodeAsDefaultMessage`，缺键即抛异常由全局异常处理器兜底；构建期双语齐备检查是主防线，运行期 fail-fast 防漏网键带病进生产。

## 枚举与类型安全

- 状态、类型、角色、协议等枚举型字段用 Java 枚举全链路承载（存储、入参、返回值、查询条件、业务判断），不以 String 中转。
- 数据库存储的枚举值必须用可读语义字面量（`STARTING`/`STOPPED`/`PAUSED`），禁止数字状态值；落库映射遵循所选持久层框架（JPA 用 `@Enumerated(EnumType.STRING)`），同一项目不混用；映射变更作为独立迁移评估。
- 值域形态按扩展驱动方定：用户操作即可新增值（数据驱动）建真表加真外键；新增值必须发版（代码驱动）用枚举。封闭值域列带 CHECK 约束兜住封闭性，新增值随发版走 CHECK 迁移；封闭值域全链路标识用 code 不用自增 id——出入参、存储值、日志与对接报文一律携带 code，id 是存储实现细节不进契约与日志。种子表以 code 作唯一键，暴露给运行时行真外键引用。
- 枚举承载完整类型：数据属性挂构造字段（枚举引用、数字、标识一类），需要国际化的属性一律不参与构造——实现为 `getLocaleKey() + "." + 属性名` 派生完整资源键（`getMessage()` → `error.order.not-found.message`），不硬编码文案也不存键；行为挂枚举方法或常量级覆写；按值分支的 switch/if 散落在多个 Service 是行为未归位信号，分支收敛到枚举本体。
- 值域枚举统一实现公共展示接口 `Localizable`（能力接口用真实形容词命名，`getLocaleKey()` 访问器——键基座，落 `-common` 的 `i18n/` 包）。`getLocaleKey()` 是派生不是存储：由接口按固定公式 `dict.{枚举语义名}.{取值}` 派生——枚举语义名去 `Enum` 后缀转 kebab-case、与字典端点 URL 段同源，取值小写、下划线转连字符（`OrderStatusEnum.PENDING` → `dict.order-status.pending`），派生规则一处实现；枚举自身不存键、不存翻译值。资源键 = `getLocaleKey()` 基座 + `.` + 属性段，属性词表全域统一维护（`message`/`label`/`desc`/`hint` 起步，新词登记后使用）：值域展示名默认属性 `label`（字典端点渲染），错误与系统文案默认属性 `message`；枚举需要更多 i18n 字段时不再新增访问器——加属性段与对应 properties 条目即可；属性词一词一义，展示名就是 `label`，不设 `name`/`title` 同义属性；字段本身是取值域时建模独立枚举、构造装枚举引用（如 `DataTypeEnum` 展示名走 `label`，分类 `kind` 建模独立枚举，展示名各自派生）。
- 复杂流程策略化：行为需要依赖注入或流程超出枚举方法承载时，升级为策略接口加每值一个 Handler/Adapter bean；枚举拿不到容器 bean，索引由 Spring 注入全部策略实现按 code 组装，枚举只作 key，不在枚举内持有 bean 或静态单例。新增封闭值 = 新枚举常量 + 新策略（如有）+ CHECK 迁移，一次发版完成。
- 开放值域取值与展示名经该值域的列表或字典接口按请求 locale 返回；前端需要取值全集的场景（筛选、下拉）提供枚举字典端点，URL 形态固定 `GET /api/v1/dicts/{枚举名}`（如 `/api/v1/dicts/order-status`），响应 `[{value, label}]` 且 label 已按请求 locale 渲染；取值全集以该端点为唯一来源。

## 角色与权限（RBAC）

- RBAC 按服务形态适用，不是所有服务的默认件：多用户系统（存在用户表、多人按角色分管操作）采用 RBAC 模型——用户经角色关联权限，授权判定只认权限点，不做用户与权限的直接绑定；单管理员工具端不建 RBAC——无用户表、无权限点与角色种子，入口防护按「认证与会话」单管理员工具端形态（env 哈希 + 内存用户）；纯服务间调用的内部服务（MQ 消费者、task-service 一类无人类入口）同样不建 RBAC，入口防护走服务间认证与网络边界；引入判据（毕业条款）：出现第二个真实操作者或权限需要分化，即接 IdP 迁正式用户管理与 RBAC 授予。
- 功能权限点在入口层经 `@PreAuthorize("hasAuthority('权限标识')")` 统一校验，不散落手写 `if (!hasPerm(...))`，自定义权限注解与集中拦截器不并用；资源归属、数据范围和状态相关授权在 Service 真实业务边界校验，使用当前可信主体与服务端数据，不以入口权限替代对象级授权。
- 权限点按业务操作定义且前后端共用同一权限标识：前端列表页面与后端列表接口是同一个权限，前端删除按钮与后端删除接口是同一个权限；权限标识是稳定契约，纳入接口文档交付，变更按契约变更管理。
- 权限粒度判据：写操作一接口一点（`order:create` 与 `order:export` 分开）；读操作一页面一点，导出与敏感字段查看单独成点；页面受控入口必须绑定权限标识。层级基线三级：域/目录、页面、操作，页面内出现操作分组时到四级。评审试金石：撤销一个权限点只影响一个操作、新增接口只需种子新增一个叶子，两条同时成立即粒度合适。
- 权限点组织为一棵树（节点即权限点，根为域/目录）；菜单不另立一棵树——菜单节点即权限树中的目录与页面节点。授权判定 exact-match 功能权限标识、不递归祖先节点；数据权限不入树，「能操作哪些数据」走 Service 对象级授权。
- 权限点、菜单等结构定义是版本化种子数据，不设运行时管理入口，随代码发布（迁移脚本幂等 upsert）；运行时只管理角色、角色-权限授予与用户-角色关系。

## 认证与会话

- 多用户系统用户认证只走 OIDC 联邦登录，不建本地密码账号体系，对接项目已确认的 IdP；IdP 选型是设计前置，未确认不开建用户认证。单管理员工具端（无用户表）不受此限。
- OIDC 接入必须完整形态，四项缺一按未完成处理：授权码登录并校验 ID Token（签名、`iss`、`aud`、`exp`、`nonce`）；RP 发起登出跳 IdP `end_session_endpoint` 并同步失效本地会话；令牌生命周期闭环（过期刷新或重新授权，失效与过期令牌按未认证处理）；身份映射衔接（claims 映射本地用户与角色，审计操作人从 OIDC 主体解析）。不交付只含登录的半截接入。
- Spring 承载：`spring-boot-starter-oauth2-client` 对接 IdP，登录走授权码流程（`oauth2Login()`）；ID Token 校验由框架完成，不自研解析；登出配 `OidcClientInitiatedLogoutSuccessHandler`；身份经 `OAuth2UserService` 映射本地用户与角色。
- 认证与授权分离：入口层校验令牌并建立可信主体，按 RBAC 统一校验功能权限点；Service 从安全上下文取主体，检查对象级授权，不自行解析令牌。
- Spring Security 按认证形态配置过滤器链，不按端分段；多用户 OIDC 用服务端 session，纯 API 服务 STATELESS；CSRF 按 API 形态显式决策并记录理由。浏览器 session cookie 保护的写入与登出端点须实施 CSRF 防护并核对 Origin 与 SameSite；仅手工设置 Authorization 头的 API 可评估关闭对应 CSRF 检查并记录适用范围，不因 STATELESS 全局关闭。
- admin 端与 user 端会话相互独立：两端在 IdP 注册独立客户端，本地服务端会话各自建立互不互认。
- 认证授权异常统一映射公共错误码：未认证 `COMMON_UNAUTHORIZED`、过期 `COMMON_SESSION_EXPIRED`、入口功能授权失败 `COMMON_FORBIDDEN`；登录端点失败统一 `COMMON_LOGIN_FAILED`，不区分「用户不存在」与「密码错误」，防账号枚举；Service 层资源归属失败按业务语义走业务错误码，不统一吞成 `COMMON_FORBIDDEN`。
- 管理员口令哈希用 BCrypt/Argon2 自适应慢散列，经环境变量注入哈希值（`*_ADMIN_USERNAME`、`*_ADMIN_PASSWORD_HASH`）。单管理员工具端用自定义 `InMemoryUserDetailsManager` bean + 内存用户认证，不建用户表；有后台项目由启动期初始化器（`ApplicationRunner`，Flyway 迁移完成后）按 env 幂等 upsert 管理员账号及角色授予，该账户不提供 UI 改密入口，改密 = 改 env 重启；账号缺失且 env 未配置时拒绝启动并明确报错，日志记 created/updated/skipped 不记凭据值。种子脚本只含权限点、菜单、字典与内置角色定义，不含任何账号行。
- 密码编码器用 BCrypt（团队基线）；CORS 显式白名单来源，不放开 `*` 与凭据并用的组合；开发期跨域经前端 dev proxy 承担，不为此放宽生产 CORS。
- 会话过期返回 `COMMON_SESSION_EXPIRED`，前端据此引导重新认证。

## 外部调用与外部数据

- **外部接口响应、MQ 消息、第三方回调与导入数据先校验结构、取值与来源（验签、来源标识）再使用；反序列化与校验失败按业务失败处理并记日志，不静默降级、不用兜底默认值掩盖失败。**
- **外部返回的成功标志不替代本方执行结果的确认**，以本地事务状态或幂等记录为准；**外部传入的标识与取值不直接用作授权、资金等敏感决策依据**，先按本方规则校验归属与合法性。
- 调用外部系统显式设置连接与读取超时，超时值小于上游请求预算；失败路径明确：重试只用于瞬时故障，指数退避 + 抖动 + 次数上限，非幂等、参数错误、鉴权失败不重试；熔断按失败率与慢调用比例触发，降级返回明确业务语义，不静默吞错。
- Spring 应用统一用 RestClient，复用项目 Jackson 转换器与既有拦截器；外部 HTTP 调用优先声明式（Spring HTTP Interface，`@HttpExchange` 系注解 + `HttpServiceProxyFactory` + `RestClientAdapter`）；仅动态 URL 等固定接口签名覆盖不了的场景用编程式 RestClient；非 Spring 场景用 JDK 原生 HttpClient。微服务间调用不走 RestClient，统一 OpenFeign 共享契约接口：提供方声明 `-api` 模块（包根直落 `InternalXxxApi` 契约接口 + `request/`、`response/` 两个子包装 `Internal` 载体），`controller/internal/` 包 `InternalXxxController` 实现，端点为 `/api/v1/internal/{资源}` 形态，面级匹配用 `/api/v1/internal/**`；springdoc 按 web 与 external 分组导出契约文档，internal 面不导出。
- 对接第三方平台按平台一接口；签名、公共头、错误码归一等公共逻辑放 RestClient 拦截器，不写进业务方法。第三方平台 SDK 默认不引：RestClient 直连 + 签名/验签自封装；自封装签名配单测，平台测试环境联调验签通过为完成门。
- 第三方平台联调先采用用户提供的测试环境信息，再查项目集成文档和已有测试配置；缺项向用户询问，不在对话中索取密钥。凭据从项目密钥管理或未跟踪配置注入，不输出到日志；测试环境或凭据不可用时记录未验证的接口和阻塞项，不将单测冒充真实验签通过。
- 防腐层：第三方 SDK、协议与数据模型在边界处转换成本方业务模型，不让外部类型渗透到 Service 层；防腐层负责鉴权签名、协议包络、超时、重试、错误码映射、字段校验与脱敏；换供应商时只改防腐层。
- 解析容忍未知字段、不放过缺失必填字段；外部契约变更按「接口契约与文档」条款管理。
- 分布式事务优先讨论 Outbox 等替代方案并与团队确认；Outbox 模式要点：业务表与 outbox 表同一本地事务写入，PostgreSQL 用状态扫描 + `SELECT ... FOR UPDATE SKIP LOCKED` 租约领取，事务提交后投递、收到持久化确认后按事件 ID 与租约令牌条件更新为已发送；投递至少一次语义，消费端以事件 ID 去重并与业务副作用同一事务；Saga 编排式优先，每步写明成功/失败/补偿动作、超时与人工介入条件；幂等写接口按业务唯一键或客户端请求 ID 去重，数据库唯一约束是最后防线。

## 异步任务与后台作业

- 检查调度器、任务基类、异步执行器和异常处理器是否会捕获异常并误报成功；按框架机制明确返回失败、标记失败状态或传播异常，**日志不是失败状态的替代品**；异步任务、批处理和后台作业必须正确传播或记录失败状态，不把「请求已接受」当成执行成功。
- 定时任务基线：触发用 Spring `@Scheduled`，不引 Quartz/xxl-job——多实例防重由「状态扫描 + SKIP LOCKED 租约」方案（PostgreSQL）承载；任务类命名 `XxxJob`，公共基类 `AbstractJob` 统一异常处理与失败标记（`run()` 写 MDC、异常记日志并调 `markFailure`，子类实现 `doRun()` 与 `markFailure`）；触发 cron 值定义在配置文件（如 `app.jobs.order-timeout.cron`），不进代码默认值。
- 异步消息资源命名公式：exchange `{项目}.{域}.{事件}`（topic 型，如 `shop.order.created`）、routing key 即点分事件名（`order.created`）、queue `{消费服务}.{事件}`（如 `shop-task-service.order.created`），死信队列加 `.dead` 后缀；资源命名与消息体类一一对应，不另造第二套事件名。
- `@Async` 方法必须显式指定专用 executor（如 `@Async("orderImportExecutor")`），不落框架默认执行器——默认执行器不隔离，慢任务拖垮全局异步；每个异步域一个命名线程池（`ThreadPoolExecutor` 显式参数建池，如有界队列 + `CallerRunsPolicy`），池内任务复制 MDC 上下文。
- 区分已接收、执行中、成功、失败，确保调用方或运维能关联任务标识并查询最终结果。重试考虑幂等、部分成功、次数上限及耗尽后的处理，避免只重跑整批造成重复副作用。

## 集合与并发

- 线程池用 `ThreadPoolExecutor` 显式声明参数，不用 Executors 工厂直接创建，规避无界队列 OOM 与线程数失控。
- `ThreadLocal` 用后 remove；`SimpleDateFormat` 不定义为 static 共享，用 `DateTimeFormatter` 或 ThreadLocal（用后 remove）。
- 不在 foreach 中 remove/add，删除用 Iterator；遍历 Map 用 entrySet，不 keySet 后逐个 get。
- 集合转数组用 `toArray(T[] array)` 传同类型空数组；`Arrays.asList` 与 `subList` 结果不可强转 ArrayList；集合初始化指定预期容量；`ConcurrentHashMap` 键值均不支持 null。
- volatile 不保证原子性，计数累加用原子类；加锁顺序一致、锁范围仅覆盖临界区；并发修改同一条记录用行级锁、乐观锁或分布式锁。

## 数据库与事务

### 事务

- 事务置于 Service 真实业务边界；事务内不做网络 IO 或长时间等待。
- `@Transactional` 明确事务的传播、隔离与 checked exception 回滚语义；业务方法抛 checked 异常且要求回滚事务时指定 `rollbackFor`（Spring 默认仅回滚 RuntimeException 与 Error），不模板式声明。查询型方法（list/get/export 一类只读场景）标 `@Transactional(readOnly = true)`——驱动层优化并防护误写；写方法不标 readOnly。
- 理解 Spring 代理与自调用问题：同类内部调用不经代理，事务等注解不生效。

### 数据访问

- **禁止无界全表列表，列表查询必须有分页或数量上限；SQL 使用参数绑定，不拼接 SQL 字符串。**
- 查询按需取字段，不在生产代码用 `SELECT *` 作为默认查询模式；列表与报表场景用投影（DTO projection）替代实体全字段查询。
- 消除循环单行查询（N+1），改用批量取数或关联查询；分页大集合，限制最大 page size。
- Repository 方法名用 Spring Data 派生动词（`findBy`/`existsBy`/`countBy`/`deleteBy`），两个以内条件用派生查询；条件更多、需投影或联表的查询改 `@Query` JPQL，`nativeQuery = true` 仅 JPQL 表达不了时使用并在交付说明记录理由；单行返回用 `Optional<T>`。
- 关联加载显式化：需要关联数据时用 fetch join 或 `@EntityGraph` 明确获取路径，默认保持懒加载，避免在事务外触发懒加载异常；可按项目既有取数风格覆盖。
- 数据访问只经 Repository 接口承载：禁用 `JdbcTemplate` 与裸 JDBC 通道，SQL 与查询声明收口在 Repository，Service 只消费接口方法；`EntityManager` 不出现在 Service 与 Controller。
- 新增或修改查询时核对索引、事务、幂等与并发安全。

### schema 与迁移

- 库层约束逐字段落位作为最后防线：必填列 `NOT NULL`，长度定类型上限并与后端校验同口径，取值域用 CHECK、字典表外键或受控枚举列，业务唯一性用 UNIQUE；不以「应用已校验」为由省略库层约束；确需免约束的列在迁移说明记录理由。
- 主键策略：代理主键 `BIGINT` 自增（`IDENTITY`），是业务实体的 REST 寻址标识——CRUD 五件套 `{id}` 与创建响应返回值即它；字典与值域行的对外标识不用自增 id、用业务 code（跨环境重建漂移，封闭值域标识条款同源）；存在并发写同一行（状态机实体一类）的表加整型 `version` 乐观锁列，JPA `@Version` 承载：业务预判的冲突在 Service 显式翻译为域内冲突码，未预判的 `OptimisticLockingFailureException` 由全局异常处理器映射 `COMMON_CONFLICT`（HTTP 409）。项目已有既定主键方案（如雪花 ID）时不混用其他方案。
- schema 全量版本化：建表、索引、约束、种子/字典数据一律进版本化迁移脚本（Flyway/Liquibase），与代码同仓库同版本发布，空库一键拉起，部署与回滚不做手工 SQL。
- 脚本纪律：版本号用全局单调递增整数（`V1__`、`V2__`…），不用日期时间戳式；脚本一经任一环境应用不可修改、只追加新脚本；全环境共用一份，方言差异按方言目录（`db/migration/{vendor}`）承载；Flyway 脚本描述段用 `动词_对象` 英文 snake_case（`V23__add_order_status_index.sql`）。
- 执行通道：migrate 由流水线自动执行，人工只审批不执行——开发/测试随应用启动，生产仅 validate、migrate 走发布流水线步骤或 init job；发布窗口不承担长 DDL。
- 大表 DDL（千万行级或预计超分钟级）：先判定执行路径——能走秒级/在线算法的显式声明算法，不兼容时快速失败；执行前排查长事务、设小锁等待超时（PG `lock_timeout`），锁等待超时即失败重试；预检只证明算法不证明锁队列状态，锁等待超时设置不可省。在线写法参考：PostgreSQL 秒级加列（常量默认值）、`CREATE INDEX CONCURRENTLY`（迁移须关闭事务）、收紧约束 `NOT VALID` + `VALIDATE` 两步、重建类用 pg_repack/reshape；MySQL 8 用 `ALGORITHM=INSTANT`、`ALGORITHM=INPLACE, LOCK=NONE`、gh-ost/pt-osc。
- 结构演进走 expand–contract，应用对上一版 schema 兼容：新增列先可空/带默认，回填或双写后切读，旧列延迟删除；回填按主键游标分批限速，收紧 `NOT NULL`/`UNIQUE` 前先回填查重；schema 不依赖反向 DDL 回滚。

### 实体与字段

- 业务表统一审计字段 `created_at`、`updated_at`、`created_by`、`updated_by` 并实现自动填充；同一组审计字段只在公共基类声明一次（`@MappedSuperclass` 基类 `BaseEntity` + `@EntityListeners(AuditingEntityListener.class)` + `@EnableJpaAuditing`，基类落实体所在模块），业务类继承取得，不重复声明；`created_by`/`updated_by` 存本地用户 id（`AuditorAware` 从认证主体解析），不存 username 或 OIDC subject。
- 删除即物理删除（`DELETE`），不设逻辑删除列；需要回收站语义由业务状态承载。
- 时间按语义选型：绝对时刻用 `Instant`/`OffsetDateTime`（PostgreSQL `timestamptz`），业务日期用 `LocalDate`（`date`），不带时区的业务本地时间才用 `LocalDateTime` 并明确所属业务时区；`timestamptz` 不保留原始时区标识，需要重现用户原始时区时另存 zone ID 列；不混用 `Date`。
- 数据库列名一律 snake_case，Java camelCase 字段经 `@Column` 显式映射，禁止依赖隐式命名策略。
- 数据库对象命名公式：索引 `idx_{表}_{列}`、唯一约束 `uk_{表}_{列}`、外键 `fk_{表}_{引用表}`、检查约束 `ck_{表}_{语义}`。

## 缓存与 Redis

- **任意 Redis key 写入必须带过期时间**：字符串写入带 EX/PX，集合与结构类写入后补 expire 约定 TTL；清理一律靠过期，不做人工清理任务；分布式锁持有租约 TTL 与续期机制显式设计，不出现永不过期的 key；确需长期驻留的键先确认属可再生成数据并记录理由。
- Redis key 命名格式 `{模块}:{对象}:{标识}` 冒号分段（`user:profile:123`），模块段保证全库唯一；禁止无分段裸 key，禁止跨模块复用同前缀。
- Redis 是可丢弃的缓存与临时状态承载，不是数据真相：业务真相在 PostgreSQL，缓存不可用或缺失时回源数据库即恢复正确；需要持久保存的数据落库。
- Redis 实例不开启持久化（RDB/AOF 均关闭），代码不得依赖重启后仍存在的数据。
- 业务不强依赖 Redis：应用可独立于 Redis 启动（惰性连接）；运行中 Redis 不可用时，缓存类功能降级回源继续服务，借 Redis 表达的互斥、幂等等语义按安全侧失败（拒绝执行或显式排队，不放行并发）；降级路径与受影响功能在设计阶段写明。调度防重等强协调优先用 PostgreSQL 或任务框架自带机制。
- Spring Data Redis 接入：客户端用默认 Lettuce，写入即带过期，不出现无 TTL 写入路径；`@Cacheable` 的 TTL 统一在 `RedisCacheManager` 按 cacheName 配置，不在调用点散落硬编码时间。

## 配置

- **配置与 Secret 分离：敏感信息（密钥、令牌、连接串）经运行时环境变量或 Secret Store 注入，不硬编码；`.env.prod` 等生产配置不提交 Git。**
- 多环境差异用框架 profile 机制管理；配置文件优先 YAML（`application.yml`、`application-{profile}.yml`）。
- 每个新增配置项必须先在配置文件定义，不在代码中定义默认值（字段初始化、构造器默认参均不允许）。
- 环境变量覆盖默认走宽松绑定：点换下划线、去连字符、转大写（`app.mail.host` → `APP_MAIL_HOST`）；不含连字符的 key 无需单独定义环境变量。
- 含连字符的 key 转换后丢失词界（`expire-minutes` → `EXPIREMINUTES`），此类配置项须在配置文件用属性占位符显式声明环境变量与默认值（`cache-expire-minutes: ${CACHE_EXPIRE_MINUTES:30}`）。
- 注入用 `@ConfigurationProperties` 类型化绑定并按业务域拆分，属性载体用 Lombok `@Data`（无参构造 + setter 绑定），启用经 `@ConfigurationPropertiesScan`；禁止 `@Value` 注入；key 用 kebab-case。

## 健康探测与运行期约束

- 可运行服务暴露 readiness 与 liveness 双探针：`application.yml` 显式设置 `management.endpoint.health.probes.enabled: true`（Compose 等非 k8s 环境必须显式开启），端点为 `/actuator/health/readiness` 与 `/actuator/health/liveness`；`management.endpoints.web.exposure.include` 最小化放开（health 必开，每多开一个端点须写明消费方）。
- 两个端点检查内容分离：liveness 只反映进程内状态（死锁、关键线程停摆），不聚合任何外部依赖——基础设施抖动进入 liveness 会放大成容器重启风暴；readiness 聚合关键依赖（连接池等）检查，失败时摘除流量、恢复后自动回归，不重启进程；可降级的非强依赖（缓存 Redis 等）不进 readiness 聚合，经运行指标与告警观测。readiness 端点同时是交付门禁探活地址。
- 自定义 `HealthIndicator` 只做组件可用性判定，不在健康检查里跑慢查询或重逻辑。
- 指标暴露：Spring Boot 应用暴露 Micrometer 指标（`/actuator/prometheus`），最小指标集为 JVM 内存与 GC、HTTP 请求量与耗时分布、数据库连接池活跃数、消息队列积压；暴露端点不公网开放。
- 运行期行为必须明确并文档化：schema 策略（`create-drop` 仅限临时环境，生产禁止自动重建）、惰性依赖（应用可独立于缓存/MQ 启动，依赖宕机时的失败范围）、调度任务周期与数据保留策略、重启后恢复运行态资源。
- CI 合并前检查点（编译、lint、单测、覆盖率、依赖安全扫描）全绿后合并；静态分析以项目既有流水线为准，不为规范而重建流水线。
- 发布版本遵循语义化版本 `vMAJOR.MINOR.PATCH`，产物含 commit 溯源信息；团队 Git 基线：默认分支 `main`、日常开发在 `dev` 分支、线性提交历史、禁止 merge commit 与强制推送。

## LLM 集成

- LLM 集成统一使用 Spring AI：对话补全、流式输出、结构化输出、Function/Tool Calling、RAG 等一切模型调用都从 `ChatClient` 起步，不自研 HTTP 客户端直连模型 API；多步编排优先用 Spring AI 自身能力实现，不引入平行编排栈。
- 模型接线统一用 OpenAI 兼容 starter（`spring-ai-starter-model-openai`）指向网关或各家 OpenAI 兼容端点；换模型只改配置（base-url、model、api-key），不改代码。
- 连接信息按「配置」条款经配置文件注入，不硬编码；模型响应按外部系统对待：结构校验不过按业务失败处理并记日志，不静默降级。

## 集成组件边界

- 集成组件封装鉴权、协议包络、超时等技术机制，业务侧保留业务接口与决策。
- 优先使用现有客户端的声明能力，不为复用另造通用路径调用门面或代理栈。
- 只实现组件的任务，不自动扩展成服务接线与业务编排。
- 修改拦截器、结果转换、重试器或自动配置时，检查当前依赖版本的实际执行链；用最小运行时集成覆盖真实客户端、序列化、Spring 注册与配置绑定，不 mock 掉待验证的框架扩展点。重试必须有明确上限、计数递增和终止路径，只有可安全重放的操作才重试；token 失效重试时确认刷新后的凭据已写入实际重放请求。保持模块依赖无环，技术装配与核心逻辑耦合时经端口接口隔离。

## 测试

定「哪层测什么、测到什么程度」与后端测试代码写法。

### 分层与口径

- 分层默认口径：**单测覆盖纯逻辑（工具、计算、状态转换、边界条件），集成测试覆盖持久化与事务（真实隔离数据库），业务 E2E 按业务风险覆盖完整用户旅程**；不用全量 E2E 追求覆盖率。
- 后端每个新增或修改的 Service 公有方法至少有一条失败路径用例；Controller 层不重复测 Service 已覆盖逻辑，经 Web 层切片测试只测参数校验、错误码映射与鉴权。
- 测试覆盖正常路径、边界条件、异常和并发/事务场景；业务逻辑与行为改动必须写单元测试，涉及金额计算、授权、状态机或并发的逻辑另加集成测试。
- 覆盖率基线：后端核心包行覆盖 ≥70%、分支 ≥50%（项目可上调，下调须项目 ADR 记录）；统计范围排除生成代码与纯载体类（Request/Response/Row）。项目未配置覆盖率门槛时不擅自引入，先与团队确立。
- 缺陷修复先补一条复现该缺陷的失败用例再修复，修复后该用例转绿；不补用例的修复在交付说明说明原因。
- 测试代码与产品代码同一分层纪律：一个测试类对应一个被测单元，命名 `<被测单元>Test`；测试随产品代码同一变更提交。

### 写法要点

- 测试框架用项目既有栈（基线 JUnit 5 + Mockito + AssertJ），不为规范而更换框架；断言用 AssertJ 链式断言，异常路径用 `assertThatThrownBy` 断言异常类型与业务语义；参数化场景用 `@ParameterizedTest`，不在一个测试方法里循环多组断言。
- 只测被测单元的对外行为，不锁内部实现细节（私有方法调用次数一类）；mock 只用于被测单元的直接协作者；Service 纯逻辑单测可替身 Repository，查询、事务与数据约束仍须由真实数据库集成测试验证。
- Controller 用 `@WebMvcTest` 切片：绕过前端直接构造 HTTP 请求，覆盖缺失、null、空白、长度及上下界、非法枚举、嵌套对象和集合上限；断言错误码和字段、无敏感信息泄露，且非法输入未触发业务写入；响应断言落到包络结构（`code`/`message`/`data`）与错误码枚举值，不只断言 HTTP 200。Bean 注入替身用 `@MockitoBean`（Spring Boot 3.4+），不用已移除的 `@MockBean`。
- 持久层与事务链路用真实数据库验证：受控容器运行时的 CI 或测试服务器可用 Testcontainers 起 PostgreSQL，宿主不安装或操作 Docker；schema 经版本化迁移脚本建立，集成测试不手工建表、不用 `ddl-auto` 生成生产 schema；跨层业务回环用 `@SpringBootTest` + 随机端口经真实 HTTP 客户端验证。
- 用例内自建自清数据，用例间不依赖执行顺序，不共享可变夹具实例；涉及认证上下文的集成测试设置真实主体对象，不用静态 mock 替代认证链路；覆盖登出后会话重放被拒、未认证请求访问受保护资源被拒、越权资源 ID 不可读取或修改。
- **验证查询、映射、约束、事务与并发语义时必须用真实隔离数据库，不以 mock 结果代替。** 关键库层约束在集成测试抽验真实生效：绕过应用直连数据库写入违反约束的数据，断言写入被拒且存量数据不变。
- 外部依赖替身：HTTP 外部依赖用 WireMock 一类 HTTP 桩（按契约模拟响应结构与超时、失败路径），不 mock 项目内部的 HTTP 客户端封装类；时间敏感逻辑注入 `Clock`，不在测试内 sleep 等待；测试专属配置经测试 profile 注入。
- 验证 Redis 过期、原子操作与锁、RabbitMQ 投递、SFTP 传输时使用真实服务与隔离实例；记录位置、隔离方式及结果。
- 异步任务验证最终状态、失败记录与重试行为：覆盖处理器抛异常、部分完成场景，不只断言任务被接受。
- **真实业务 E2E 必须连接测试环境中的实际后端服务，验证业务结果及适用的跨系统状态与副作用；全 Mock 不算真实 E2E。** 测试环境或依赖缺失时继续不依赖该环境的工作，记录真实联调和 E2E 未执行、阻塞原因及待补验证，不以替身结果冒充。
- API 测试直接调用 HTTP/API，按接口适用性验证请求参数、响应契约、状态码、业务规则、认证授权、边界、错误处理和数据影响；可使用受控依赖，不能将其结果当作真实业务 E2E。
- 性能与负载测试按项目风险安排：有明确吞吐/延迟目标、高并发场景时，先定负载模型与阈值，再选工具与场景；压测结论写明环境、数据量、并发与瓶颈，不以一次压测代替容量规划。
- **未实际运行的检查与测试明确写「未执行」，不虚构通过。**

## 可读性修剪

规范合规是交付前置；本清单处理「合规但不优雅」的部分，交付前对本次变更直接影响范围执行一遍。优先级：用户明确需求与项目既有约定 → 本清单 → 个人风格偏好。

### 结构信号

- 单一抽象层次：一个方法内全部语句处于同一粒度——要么全是业务步骤，要么全是技术细节，不混层；技术细节块提炼为命名表意的方法。
- 复杂度预算：单方法 ≤30 行，分支总数 ≤10；嵌套深度按 3 层卫语句条款判定。超预算且提炼无法降到预算内时，在交付说明说明原因。
- 万能词命名：类与方法名删掉后仅凭所在类与调用上下文说不出职责即判为万能词，换业务动词与业务名词；例词与既定词表动词豁免清单见 java-guide「代码与命名」万能词条款。
- 重复三遍才抽象：同一段逻辑第二次重复先容忍，第三次出现时提炼；新抽象必须有至少两个现役使用点或已确认的第二个变更方向。
- 注释补位判定：需要注释解释「这段在做什么」或「为什么这样写」时，先改名或提炼方法，直到读者不需要注释——重构后注释一律不保留。
- 模型对齐：类、方法、字段与状态名使用需求分析确认的业务术语，代码不另造同义词。

### 修剪流程与反目标

1. 先过交付自查清单，合规项不重复修剪。
2. 对本次新增或实质修改的方法逐条判定结构信号；存量代码按最小变更原则不追溯，仅本次触碰的方法不达标时顺带修剪。
3. 删除未用 import、注释掉的旧实现。
4. 复跑编译与受影响测试——修剪是行为等价变换，行为有变的不是修剪，按测试条款补测试后另行提交。
5. 交付说明列出修剪点、对应信号、未修剪项及原因。

反目标：不为「将来可能」提前抽象；不为优雅而重写——判据是新人可读、改动落点单一，不是行数更少或技巧更炫；修剪保持行为等价是硬边界。

## 交付自查清单

变更交付前按任务及其直接影响范围逐项确认；与项目实际基线冲突时以项目为准。清单不要求未修改的代码追溯达标，兼容性导致未应用的条款说明原因；历史问题与本次新增问题分别报告：

- [ ] 无魔法值，命名合规（角色后缀词表、查询动词分级），equals/hashCode 成对覆盖
- [ ] 本次变更按可读性修剪清单执行：结构信号逐条判定，修剪点与未修剪原因已记录
- [ ] 无未使用的 import、无本次新增的多余代码块/类、无注释、无注释掉的旧实现
- [ ] 集合与并发合规：toArray、Iterator 删除、entrySet、ThreadPoolExecutor 显式建池、ThreadLocal 用后 remove
- [ ] 异常未用于流程控制，finally 无 return，无空 catch；日志 SLF4J 占位符，无敏感信息与 System.out
- [ ] 分层单向依赖，无跨层调用与循环依赖；业务数据 POJO 化，无 Map/JsonNode 替代，无承载业务语义的内部类
- [ ] 枚举字段全链路枚举类型；错误码一场景一码，三元分离（enumName/code/message），六位 code 域号不越表、域内序号不重复且有扫描校验；用户可见文案走国际化资源且 key 可溯源到枚举派生
- [ ] 载体按可变性分治（请求/消息/变体/配置属性 `@Data`，响应/包络 `record`）；Controller 显式返回 `Result`，无自动包络装配；消息体带 `eventId`/`occurredAt` 信封
- [ ] 多用户系统角色权限走 RBAC（单管理员工具端与纯内部服务不建 RBAC）：功能权限点在入口层统一校验，Service 校验资源归属与数据范围；前后端共用权限点标识，权限点/菜单为种子数据、无运行时管理入口
- [ ] 配置类型化绑定、kebab-case，配置项全部定义在配置文件（优先 YAML），含连字符 key 的环境变量用属性占位符显式声明、默认值不进代码、无 Spring `@Value` 注入，敏感配置外置
- [ ] 审计字段、时间类型、分页（sort 白名单）、SQL 参数化符合基线；REST 动词/URL/载体校验/统一响应/响应载体脱敏合规
- [ ] 新增或改口径的字段：库层约束、后端校验、前端校验三处同口径落地，变换字段有映射记录，各层校验测试已补
- [ ] 可运行服务暴露 readiness/liveness 双探针：liveness 不聚合外部依赖，readiness 聚合关键依赖并作为部署门禁探活地址
- [ ] schema 全量版本化（空库一键拉起、脚本只追加、生产 migrate 与启动解耦），大表 DDL 走在线路径并设锁等待超时，应用与上一版 schema 兼容
- [ ] 外部调用与外部数据：响应/回调/消息先校验再用，超时与重试幂等明确，未用外部成功标志替代本方确认
- [ ] 业务逻辑与行为改动有对应单元测试，覆盖正常/边界/异常路径，覆盖率达标，CI 全绿
- [ ] 运行期约束（schema 策略、惰性依赖、调度、启动恢复）已文档化

## 硬约束

- **所有外部输入均不可信：即使前端已限制，后端仍须独立校验并授权。**
- **捕获异常必须有实际处理意图，不吞异常，不用 `printStackTrace()`。**
- **禁止无界全表列表，列表查询必须有分页或数量上限；SQL 使用参数绑定，不拼接 SQL 字符串。**
- **敏感信息经运行时环境变量或 Secret Store 注入，不硬编码密钥；`.env.prod` 等生产配置不提交 Git。**
- **外部接口响应、MQ 消息、第三方回调与导入数据先校验结构、取值与来源再使用；校验不过按业务失败处理并记日志，不静默降级。**
- **外部返回的成功标志不替代本方执行结果的确认；外部传入的标识与取值不直接用作授权、资金等敏感决策依据。**
- **请求/响应载体与 API Contract 不直接泄露持久层 Entity。**
- **Controller 方法签名显式返回 `Result<XxxResponse>`/`Result<Void>`，禁止 `ResponseBodyAdvice` 一类自动包络装配。**
- **验证查询、映射、约束、事务与并发语义时必须用真实隔离数据库，不以 mock 结果代替。**
- **真实业务 E2E 必须连接测试环境中的实际后端服务，全 Mock 不算真实 E2E；不以替身结果冒充执行结果。**
- **未实际运行的检查与测试明确写「未执行」，不虚构通过。**
