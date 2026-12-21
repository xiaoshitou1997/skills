# backend-checks 骨架内置机检脚本集

`mv-backend-engineering` 骨架内置的**后端机检脚本集**：判据与 `java-guide.md`「构建期机检」条款同源并同批维护，工具判据与条款判据不一致按双真源漂移处理。

**定位**：项目初始化随骨架整体复制进项目、CI 构建期首步执行（违例即非零退出，不靠评审兜底）；存量项目对齐改造期直接对仓内目录执行（`python3 run_checks.py <项目根>`）；条款词形唯一（`Req`/`Resp`/`ReqItem`/`RespItem`），全拼即 E1/E2 违例；与项目内 ArchUnit 规则单测（构建期编译级判据，样板见 `common-skeleton.md` 测试样板节）双轨——文本级近似覆盖形态与词形，编译级覆盖类型与依赖图。

**模块**（统一入口 `run_checks.py` 依次执行后端六模块、任一非零即整体非零；`check_frontend.py` 前端项目独立执行、不在 run_checks 序列）：

| 模块 | 判据组 |
|---|---|
| `check_contracts.py` | A 条目与方向 / B Page 族边界 / C 字段形态与转换源 / E 词形 |
| `check_structure.py` | F 一级包闭集 / 载体包位分装 / 实体落位与 @Table / 实体浮点字段禁令 / 枚举后缀 / 消息包络 / 面控制器路径 / 入包资格 / 错误码构造两参 / 一资源一控制器 / Service 公有签名出参白名单 |
| `check_annotations.py` | G 注入与配置绑定禁令 / Lombok 禁令 / 类型与事务通道 / 语句级近似（零注释/通配符 import/System.out/日志中文）/ LLM 门面止步 / CORS 通配与凭据并用 / 格式字段形态约束 / 校验注解 messageKey / 协作对象字段名复数脱节 / 导出第二份实现禁令 / 主代码 mock 词形禁令 / 跨边界打点唯一承载 |
| `check_resources.py` | R Flyway 命名与索引公式 / 精确数值列类型 / 配置断言（含 actuator exposure 通配）/ 环境占位符与凭据字面 / 权限码溯源 / i18n 双语齐备 / 校验消息矩阵完备 / 校验容量一致性 / 错误码唯一性 |
| `check_deps.py` | D 禁引库 / 五名同串 |
| `check_skeleton.py` | SK `-common` 固定件类清单封闭（骨架字面全集）/ 横切骨架件存在性 |
| `check_frontend.py` | FE 前端机检（TS any/危险 HTML/硬编码文案/直连数据获取/文案双语/浏览器存储凭据/环境变量引用/概览域写操作——前端项目独立执行） |

## 用法

```bash
python3 run_checks.py <项目根>          # 统一入口，后端六模块依次执行
python3 check_contracts.py <项目根>     # 单模块执行
```

扫描域自动发现（跳过 `target/`、`build/`、`dist/`、`out/`、`.git`、`.idea`、`node_modules`、`.mv`）；零依赖、标准库实现，Python 3.8+。

## 判据与条款映射

| 判据 | 检查内容 | 条款锚（java-guide.md） |
|---|---|---|
| A1 | 类名与文件名一致 | Java 语言规则 |
| A2 | 条目类三态检查：分页条目 `Page${Entity}Item` 合法（无方向中缀）；写动作条目 `${Action}${Entity}ReqItem/RespItem` 前缀须动作词起头；交叉形态（`Page${Entity}RespItem`，带方向中缀）与裸 `XxxItem` 违例 | 「构建期机检」载体动作词白名单与方向一致性；载体命名条款（条目双公式） |
| A3 | 方向一致性：`\*ReqItem` 仅 `\*Req` 容器声明、`\*RespItem` 仅 `\*Resp` 容器声明 | 「构建期机检」方向一致性；载体命名条款 |
| A4 | 嵌套从属结构中性命名：载体字段不得引用同包另一方向后缀载体（`\*Req`/`\*Resp` 双向） | 载体命名条款「公式域两层封顶」（深层业务物即名） |
| A5 | 单字段直通包装：响应载体唯一业务字段恰为同包载体即拦 | 「构建期机检」单字段直通包装；载体命名条款（直通包装禁令） |
| A6 | per-实体 `Page\*Resp` 容器退役（出网统一 `PageResp<E>`） | 「列表机制分层各归其位」条款 |
| A7 | integration 包 import 契约载体（request/response）即拦——集成层不消费本方 API 契约载体 | 集成出口门面条款（包外只见门面）+层间协作对象条款（落服务包 package-private 中性名） |
| B1 | `Result<Page<...>>` 出网禁（controller 域） | 「构建期机检」Page 族止步 Service；`Result<T>` 闭集三族 |
| B2 | 载体字段不声明 `Page`/`Pageable`/`PageRequest` | 「构建期机检」Page 族止步 Service |
| B3 | Controller 返回裸码列表 `Result<List<String>>` | `Result<T>` 闭集三族（JDK 集合一律不作 `T`） |
| B4 | `XxxService` 公有方法签名返回 Spring `Page` 族——Page 穿透 Service 边界 | 「构建期机检」Page 族止步 Service |
| C1 | 码列表字段须命名 `permissionCodes`（禁裸复数 `permissions`） | 载体命名条款「标量集合字段名带元素类型语义」 |
| C2 | 列表入参旧形态：`page`/`size` 字段（应 `pageNumber`/`pageSize`）、`sort` 字段（排序退役）；类名双态（存量 `List\*Req` 与终态 `Page\*Req`） | 「列表机制分层各归其位」条款（`PageReq` 基类、排序退役） |
| C3 | `@Schema` 自述恒空的死字段 | 「同一功能一个接口」条款（载体字段集=出口真实提供的字段集） |
| C5 | 契约件不互为数据源：公式后缀类的显式构造器、静态工厂（`of` 豁免）与 `@AllArgsConstructor` 生成构造器不得以公式后缀类型为源；链式转手（契约类型局部变量访问器作另一契约类构造实参即拦——调用点扫判） | 载体命名条款（契约件不互为数据源，各自从实体投影） |
| E1 | 载体全拼尾缀违例（`*Request`/`*Response`——现行词形 `*Req`/`*Resp`，输出改名目标词形；全拼无兼容态，结构判据均只认缩写） | 载体命名条款词形 |
| E2 | 条目全拼尾缀违例（`*RequestItem`/`*ResponseItem`——现行词形 `*ReqItem`/`*RespItem`） | 载体命名条款词形 |
| E3 | 旧容器名残留（`class Paging`/`class Paged`——现行固定件 `PageReq`/`PageResp`） | 列表条款（列表机制分层各归其位） |
| E4 | 方法声明名含 Response/Request 全拼即拦 | 载体命名条款词形（词彙单态化延伸方法名词轴） |
| F1 | 一级子包闭集外（含 `dto` 一类技术分类词包名——包名取职责域名词，`DTO` 已被载体命名条款逐出词表，零结构职责的分类嵌套层级不设） | 「代码与命名」包结构条款（一级子包闭集与包名词表判据） |
| F4 | 枚举声明类名须 `Enum` 尾缀（`ErrorCode` 接口实现须 `ErrorCodeEnum` 家族尾缀） | 「构建期机检」枚举后缀 |
| F9 | `Controller`/`Service`/`Repository` 类名与所在包角色对应 | 「构建期机检」角色后缀词表 |
| G21 | `JsonMapper` bean 声明唯一落 `-common` `JacksonConfig` | 「构建期机检」依赖与注入组 |
| G22 | 业务失败一律经 `Asserts`，禁直接 `new ServiceException` | 「构建期机检」依赖与注入组 |
| G28 | 线格式件被 `integration` 包外引用（包外只见 `{系统词}Client` 门面） | 「构建期机检」线格式件不出包 |
| R4 | `@PreAuthorize` 判定字面串必须存在于权限树种子码集；种子冒号链一致（父 code=子 code 去尾段——树是码的投影） | 资源扫描单测（权限码溯源） |
| R7 | i18n 键四段格式与末段词表（属性词族封闭：message/label/desc/hint + 校验约束词两源机械可导） | 资源扫描单测（键末段属性词表）；java-guide「枚举与类型安全」属性词表闭集 |
| D1 | 禁引库（fastjson/gson/hutool/liquibase/spring-cloud 全族/spring-ai-alibaba/ollama/dashscope/jedis；spring-cloud-aws 例外） | 「构建期机检」依赖闸；spring-guide「LLM 集成」「缓存与 Redis」 |
| R9 | 环境占位符与凭据字面（`${ENV}` 占位符定义环境变量即拦——宽松绑定唯一通道；`admin.*` 凭据键不进配置文件；凭据叶键真实凭据形态值即版本化泄漏） | spring-guide「配置绑定与多环境」占位符禁令；java-guide「认证与会话」env 注入；credentials 分级表 |
| R11 | 校验消息矩阵完备：message 插值键引用必须每语言资源齐备且合四段格式 | java-guide「API 与错误」校验消息矩阵完备句 |
| R13 | 校验容量一致性（载体 @Size ≤ 实体 @Column length ≤ 迁移 VARCHAR） | java-guide「API 与错误」容量一致性句 |
| R12 | 精确数值列类型（迁移 SQL DOUBLE/FLOAT/REAL/MONEY 列类型即拦） | java-guide「数据库与事务」精确小数条款 |
| SK1 | `-common` 固定件类清单按骨架字面全集封闭（缺失与多出即违例）；机制件真源二选一——声明 `mv-boot-starter` 依赖的薄模板形态 `-common` 缺席不违例（机制件在依赖侧），依赖与 `-common` 双无即拦 | 资源扫描单测（骨架符合度） |
| FE1-FE7 | 前端七判据（TS any/危险 HTML/硬编码文案/直连数据获取/双语齐备/浏览器存储凭据/环境变量引用） | frontend-guide「构建期机检」 |
| FE8 | 概览/仪表盘域服务层写动词 import 禁令（行动价值准入判据；locale/theme 偏好词根豁免锚同 G34 特化豁免款） | vite-spa-guide「后台基线」概览页判据；ux-interaction-guide「布局与信息层级」概览只读条款 |
| F10 | 一资源一控制器（同类级 @RequestMapping 路径多类即拦；单复数近名对即拦） | 「构建期机检」分层与命名组（同一功能一个接口条款） |
| F11 | Service 公有出参白名单（controller 与 -common 之外主代码 public 方法：载体/固定结构/标量与 Optional/Void 四族，实体禁出；Controller 注解/类名、@Entity/@Embeddable/@MappedSuperclass 与 entity 包、enum 与 ErrorCode 实现类豁免） | java-guide「Service 公有签名」条款 |
| F12 | 实体字段禁原生浮点类型（double/float/Double/Float） | java-guide「数据库与事务」精确小数条款 |
| G29 | ChatClient/ChatModel 在 integration 包外出现即拦 | spring-guide「LLM 集成」（消费止步 LlmClient 门面） |
| G30 | CORS 通配来源与 allowCredentials(true) 同文件并存即拦 | spring-guide「认证配置」（不放开 * 与凭据并用） |
| G31 | request 包格式词字段（phone/mobile/email/url）必带 @Pattern——选填不豁免 | java-guide「API 与错误」格式字段全形态；frontend-guide「表单与校验」双端同校验 |
| G32 | request 包凡约束注解（两源机械可导）无 message="{...}" 键插值即拦（自定义约束声明默认键承任） | java-guide「API 与错误」（message="{...}" 标准插值键） |
| G34 | 协作对象字段名重合校验：私有 final 引用字段名必须=类型小驼峰，特化例外须 @Qualifier 对应——通用形态判据非枚举（零共享词形态同拦）；集合类型字段、标量/包装类型字段与 enum 声明文件整体豁免 | 「协作对象变量」条款（可机械核对+@Qualifier 对应，本体落脚本） |
| G35 | 导出第二份实现禁令：业务模块直用 POI Workbook（XSSF/SXSSF/HSSF/WorkbookFactory）或手写 text/csv 媒体类型即拦——导出走 -common CsvExporter 机制件，Excel 分化在机制内扩展，-common 路径豁免 | java-guide「导出」统一机制件条款（本体落脚本） |
| G36 | 主代码 mock 词形禁令：src/main 出现 mock 词形（类名/字段名/方法名/字符串，case-insensitive，按文件单次）即拦——替身只存在于网络边界外（第三方桩服务）与测试代码，src/test 豁免 | backend-testing「外部依赖替身」mock 纪律条款（本体落脚本） |
| G37 | 跨边界打点唯一承载禁令：业务模块直用 Micrometer API（`io.micrometer` 全族 import/FQN 一处命中即拦，按文件单次）——打点只经 boundary 机制件 `BoundaryMetrics` 承载，`common/boundary` 包路径豁免（薄模板形态机制件在依赖侧不进扫描） | java-guide「外部调用与外部数据」跨边界监控两层计数条款（打点位置唯一句，本体落脚本） |
| R10 | actuator exposure include 通配放开即拦 | spring-guide「健康探测」（最小化放开） |
| CO8 | 存在 .env 文件而 .gitignore 无 .env 排除 | credentials「注入机制」（凭据类文件不入 Git） |
| CO1-CO8 | compose 编排八判据（healthcheck/探针基线/资源限额/日志轮转/restart/凭证明文/Tag 公式/.env 凭据文件不入 Git） | mv-delivery-engineering 资源限额与日志轮转等条款 |
| K1-K5 | k8s manifest 五判据（双探针/limits+requests/Never 域/凭证 secretKeyRef/Tag 公式） | mv-delivery-engineering k8s-mapping |

F/G/R/D/SK/FE 各组其余判据的逐条说明见各模块源码头部 docstring。

## 局限（如实声明）

- 文本级近似：Lombok 生成件的语义、方法体内行为、跨包继承形态超出文本判据，由项目内 ArchUnit 构建期机检兜底。
- `@AllArgsConstructor` 判据只在源码可见注解时触发；显式构造器判据只匹配单参数首参形态。
- 语义判据条款（本体分族归属、方法名业务动词等）不进本工具——不硬造机械规则误伤合法形态（`java-guide`「构建期机检」纪律）。
