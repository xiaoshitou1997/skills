---
name: mv-backend-engineering
description: 编写、修改、重构或审查 Java 后端业务代码时使用，团队基线 Spring Boot + JDK 25（Spring Framework 7、JPA、PostgreSQL），覆盖分层命名、载体与 API 实现形态、入口校验与异常、日志、事务与数据访问、认证与权限（RBAC）、枚举与国际化、配置、集合并发、公共骨架（-common 固定件）与构建期机检脚本集。用户说写或审 Java 代码、定分层、接公共机制件即触发。前端与跨端写法归 mv-frontend-engineering；测试策略与写法归 mv-testing-engineering；架构与选型应用归 mv-architecture-design，技术栈基线归 mv-engineering-governance。
---


# 后端 Java 工程规范

这是**规范型 Skill**，面向 mv 团队全部项目的 Java 后端编码实现与审查，在 Agent 编码、审查期间引用；条款细则按文末参考清单下沉 references——references 是条款真源，本文件正文各条是其速查快照：回答条款问题、编码或审查涉及某主题时，经正文「判据见『某节』」指针或文末参考清单路由读对应 reference 的对应节作答，不以快照条目替代条款全文，快照与真源不一致时以 reference 为准并同批修快照。前端与跨端写法归 mv-frontend-engineering，测试策略与写法归 mv-testing-engineering，数据库 schema 与迁移归 mv-database-engineering，集成契约归 mv-integration-engineering。不负责编排 Spec/Plan/Tasks，不直接启动、Commit 或部署，不负责构建出包与镜像，不负责搭建 CI 流水线，不写部署验证。

优先级：用户明确需求和项目已正式采纳的规范 / ADR → 本规范 → 框架默认约定。团队 Java 后端基线为 Spring Boot（见 mv-engineering-governance）：后端通用条款为 Java 通用工程条款，Spring Boot 与 JPA 专属条款按基线栈应用；项目偏离基线时项目规范优先并记录理由。本规范只管编码实现层条款：系统边界、集成与一致性决策归 mv-architecture-design；安全政策、数据分级与威胁建模归 mv-security-engineering。

## 开始前确认

- 后端：确认本次业务范围、需求来源、版本及优先级，不默认原型、旧文档或现有代码永远权威。代码用于说明当前实现；与已确认需求不一致时记录差距，不反向改写需求。涉及表或接口设计先核对当前 DDL、迁移与契约基线，保留必要语义增量，避免并行修改覆盖彼此决策。业务规则、验收口径与业务术语按 mv-requirements-engineering 读取或补齐，类与方法命名复用已确认业务术语，不另造同义词；规模、网络、部署等约束只在影响本次实现决策且尚未确认时补充确认，不阻塞无关的独立工作。

## SKILL_ROOT 与质量检查脚本

`SKILL_ROOT` 指向本 skill 目录，Agent 不保证自动提供，使用前显式赋值（如 `SKILL_ROOT="<本 skill 目录绝对路径>"`），从加载的 SKILL.md 定位；展开后的路径恒加引号；工作目录保持为用户项目，不切换到 skill 目录。项目级质量检查脚本用法：交付前执行 `"${SKILL_ROOT}/scripts/quality-check.sh" quick`，深入验证用 `full`。该脚本按项目类型执行项目级检查（package.json 走探测到的包管理器与既有脚本，pom.xml、build.gradle 走对应构建命令）；项目已有等价检查时优先项目检查并说明；需要模块或测试范围验证时直接使用项目已有命令，并报告验证范围与既有失败，不因脚本缺少范围参数扩大整改。静态规范和自动检查不能互相替代。骨架内置机检脚本集 `scripts/backend-checks/`（载体契约/包结构/注解与语句/资源与配置/依赖闸/骨架符合度六模块）：项目初始化随骨架复制进项目、CI 构建期首步执行 `python3 run_checks.py <项目根>`，存量项目对齐改造期直接对仓内目录执行；判据与 [references/java-guide.md](references/java-guide.md)「构建期机检」条款同源，细则见 scripts/backend-checks/README.md。

## 后端 Java（Spring Boot 基线）

### 分层与命名

1. `Controller` 处理路由、校验、协议映射，不编写核心业务逻辑，不直接操作数据访问层。
2. `Service` 处理业务/事务；`Repository` 处理数据库持久化。
3. 分层以项目实际边界为准，不形式化地给所有简单逻辑强加接口与实现类。
4. 命名语义明确：类与方法 camelCase/PascalCase，数据库字段 snake_case。
5. 命名按英文习惯表达语义，不做中文直译：布尔判断用 `isNormal` 一类 is/has/can 命名，不写 `judgeIfNormal`。

### API 契约与错误

契约判据（统一包络形态、HTTP 状态映射、错误码唯一映射与编号公式、通用错误域、RESTful 端点形态、写接口幂等键）真源在 mv-integration-engineering 的 api-contract，回答契约问题读其对应节作答。本节只承载实现侧快照：

6. 请求/响应载体与 API Contract 不直接泄露持久层 Entity。
7. 按项目既有 API 响应契约返回数据，不擅自把所有接口改为新的 `ApiResponse`。
8. 结构化业务数据用强类型 POJO 承载，不用 Map/JsonNode 替代。
9. 项目已有错误码/文案体系优先。

### 输入校验、异常与外部数据

12. 所有外部输入均不可信：即使前端已限制，后端仍须独立校验并授权；HTTP 入口使用 Bean Validation 与业务校验，失败返回明确错误码且不暴露内部异常，具体做法见 spring-guide「Web 与校验」。
13. 捕获异常必须有实际处理意图，不吞异常，不用 `printStackTrace()`。
14. 异步任务、批处理和后台作业必须正确传播或记录失败状态，不把「请求已接受」或「没有异常抛出」当成执行成功。
15. 外部接口响应、MQ 消息、第三方回调与导入数据先校验结构、取值与来源再使用。
16. 校验不过按业务失败处理并记日志，不静默降级。
17. 外部返回的成功标志不替代本方执行结果的确认。
18. 外部传入的标识与取值不直接用作授权、资金等敏感决策依据。

### 日志

19. 日志采用 SLF4J 参数化占位符，不使用 System.out。
20. 不重复记录同一 stacktrace，不泄露 Token/密码/PII 或全量请求体。

### 数据访问与事务

21. 禁止无界全表列表：查询型真实增长数据的 HTTP 列表端点一律真分页，数量上限通道仅限枚举、下拉、归属小集合；Top-N 有界查询（`findTop200` 一类）是截断丢失不是分页替代，只许内部消费（如 LLM 上下文构建），禁作对外列表端点。
22. 消除循环单行查询（N+1），改用批量取数或关联查询。
23. SQL 使用参数绑定，不拼接 SQL 字符串。
24. 查询字段按需选取，不在生产代码里使用 `SELECT *` 作为默认查询模式。
25. 新增或修改查询时核对索引、事务、幂等与并发安全。
26. 事务置于真实业务边界，理解所用框架的事务代理与自调用行为。
27. 事务内不做网络 IO 或长时间等待。
28. 业务方法抛 checked 异常且要求回滚事务时指定 `rollbackFor`（Spring 默认仅回滚 RuntimeException 与 Error），不模板式声明。
29. 枚举持久化用 `@Enumerated(EnumType.STRING)` 保证存储值可读；同一项目不混用映射方案；映射变更涉及历史数据与兼容性，作为独立迁移评估。
30. 查询按需取字段：列表与报表场景用投影（DTO projection）替代实体全字段查询，即 `SELECT *` 的同等约束。
31. 关联加载显式化：需要关联数据时用 fetch join 或 `@EntityGraph` 明确获取路径，默认保持懒加载，避免在事务外触发懒加载异常；此为默认行为，可按项目既有取数风格覆盖。

### 认证与权限（RBAC）

32. 管理面准入与 RBAC 按服务形态适用：多用户系统实现管理面准入（管理账号独立表 `admin_users`，与用户面 `users` 表零交集），RBAC 权限模型完全看用户要求（需求明示才建，只服务管理端）；单管理员工具端与纯内部服务不建 RBAC（判据见 [references/java-guide.md](references/java-guide.md)「角色与权限」）。
33. RBAC（需求明示的分化档）的功能权限点在入口层经 `@PreAuthorize` + `hasAuthority` 统一校验（权限标识即 authority）；资源归属、数据范围和状态相关授权在 Service 业务边界校验，不以入口权限替代对象级授权。
34. 权限点按业务操作定义且前后端共用同一权限标识：前端列表页面与后端列表接口是同一个权限，前端删除按钮与后端删除接口是同一个权限，不拆开设计。
35. 权限点与菜单等结构定义是版本化种子数据，不设运行时管理入口，运行时只管理角色及其授予关系。

### 枚举与国际化

36. 状态、类型、角色等枚举型字段用 Java 枚举全链路承载（存储、入参、返回值、判断），不以 String 中转；值域形态判定与封闭值域承载判据见 [references/java-guide.md](references/java-guide.md)「枚举与类型安全」。
37. 枚举落库映射按项目持久层框架确立，同一项目不混用。
38. 用户可见文案走国际化资源，不在业务代码硬编码。
39. 国际化最低支持双语 `zh-CN`（默认）与 `en-US`，从首个接口起落地，不接受「先中文后补英文」。
40. 系统生成的描述性文案（原因、备注、通知、导出内容）由后端在生成时按目标 locale 输出译文，不以 messageKey 交前端二次翻译，载体与判据见 spring-guide「国际化」。

### 配置

41. 配置与 Secret 分离：敏感信息经运行时环境变量或 Secret Store 注入，不硬编码密钥。
42. `.env.prod` 等生产配置不提交 Git。
43. 配置支持按 profile 环境差异化。
44. 每个新增配置项必须先在配置文件定义（格式优先 YAML，如 `application.yml`），不在代码中定义默认值。
45. 环境变量覆盖默认走宽松绑定：点换下划线、去连字符、转大写（`app.mail.host` → `APP_MAIL_HOST`）。
46. 环境变量覆盖按宽松绑定规范映射注入：环境变量名由 key 机械可导——点与连字符都转下划线、转大写（`spring.ai.openai.api-key` → `SPRING_AI_OPENAI_API_KEY`）；配置文件只写默认值原语，不预写占位符定义环境变量名。
47. 注入用 `@ConfigurationProperties` 类型化绑定，禁止 `@Value` 注入。

### 集合与并发

48. 线程池用 `ThreadPoolExecutor` 显式建池。
49. `ThreadLocal` 用后 remove。
50. foreach 中不增删元素。
51. 遍历 Map 用 entrySet。
52. 返回集合不返回 null。
53. 判空统一走标准工具类。

### 集成组件边界

54. 集成组件封装鉴权、协议包络、超时等技术机制，业务侧保留业务接口与决策。
55. 优先使用现有客户端的声明能力，不为复用另造通用路径调用门面或代理栈。
56. 只实现组件的任务，不自动扩展成服务接线与业务编排。

### 变更纪律与测试衔接

57. 改动现有系统时保持最小必要变更，优先遵从项目已有模块、依赖版本与兼容性约束。
58. 不引入未使用的 import，新产生的多余 import、代码块与类一律删除。
59. 涉及契约、数据库、升级或不兼容 API 时更新对应文档和迁移建议。
60. 业务逻辑与行为改动必须写单元测试，涉及金额计算、授权、状态机或并发的逻辑另加集成测试；测试分层与覆盖率口径按 mv-testing-engineering 执行。
61. 测试覆盖正常路径、边界条件、异常和并发/事务场景；测试代码写法与替身规则见 mv-testing-engineering 的 backend-testing。
62. 使用项目现有 JUnit/Mockito/Testcontainers 等工具，不为规范而更换框架。
63. 机械判据条款落构建期机检，违例即构建失败、不靠评审兜底：新增或修订机械判据条款时同批落机检规则，废除时同批摘除，清单与机制分组见 [references/java-guide.md](references/java-guide.md)「构建期机检」（前端机检见 mv-frontend-engineering frontend-guide「构建期机检」）。

后端参考：条款真源为 [references/java-guide.md](references/java-guide.md)（框架中立主体，卷首目录即主题路由）与 [references/spring-guide.md](references/spring-guide.md)（Spring Boot 专属，含 JPA 数据访问条款），schema 迁移与大表 DDL 执行策略见 mv-database-engineering。本文件「后端 Java」各条是其速查快照，正文条目里「判据见『某节』」指针是读文路由不是出处装饰——写或审后端代码、回答后端条款问题前，按本次涉及主题经指针或卷首目录读对应节作答，不以快照条目作答，不整卷通读也必须读相关节。编写或审查设计、接口文档时读取 java-guide 中的文档条款。这些文件仅为工程规则，不是独立 Reviewer/Quality Gate Skill。安全政策与安全评审清单见 mv-security-engineering，系统架构与集成决策见 mv-architecture-design。规范中的举例和阈值（如覆盖率门槛、主键策略）不应覆盖项目实际库版本、性能特征或已确立基线。

## 硬约束

- **所有外部输入均不可信：即使前端已限制，后端仍须独立校验并授权；前端校验只改善交互，不替代后端校验。**
- **捕获异常必须有实际处理意图，不吞异常，不用 `printStackTrace()`。**
- **禁止无界全表列表，列表查询必须有分页或数量上限；SQL 使用参数绑定，不拼接 SQL 字符串。**
- **敏感信息经运行时环境变量或 Secret Store 注入，不硬编码密钥；`.env.prod` 等生产配置不提交 Git。**
- **外部接口响应、MQ 消息、第三方回调与导入数据先校验结构、取值与来源再使用；校验不过按业务失败处理并记日志，不静默降级。**
- **外部返回的成功标志不替代本方执行结果的确认；外部传入的标识与取值不直接用作授权、资金等敏感决策依据。**
- **请求/响应载体与 API Contract 不直接泄露持久层 Entity。**

## 输出

- 后端交付前按 java-guide「交付自查清单」逐项核对本次变更直接影响范围；未修改代码不追溯达标，兼容性未应用条款与历史问题分别如实报告。
- 交付前对本次变更范围执行 [references/readability-refactoring.md](references/readability-refactoring.md) 的可读性修剪：结构信号逐条判定，记录修剪点与未修剪原因；修剪保持行为等价并复跑受影响检查。
- 交付说明列出关键规范决策、针对本次变更的遵循/偏离原因、实际应用的框架条款与执行的验证结果；未执行的检查明确写「未执行」，不虚构通过。
- 验证与门禁命令以退出码为成败判据：执行后显式取退出码（`cmd > log 2>&1; code=$?` 形态或 `set -o pipefail`），不以 `cmd | tail`、`cmd && echo` 一类管道或链式形态下「通过」结论——管道退出码取末段命令、`&&` 后续命令无条件执行，失败被伪装成通过（实测：24 个 lint 违例时 `npm run lint | tail` 照常打印通过标记）；声称通过时同时出示退出码与结果标记行（`BUILD SUCCESS`、`Tests run`、零 problems 一类命令自身判定），输出与退出码不一致时以失败侧为准。

## 边界

本规范是项目规范的补充，供编码、自检与审查时引用；静态规范和自动检查不能互相替代。项目已有约定与本规范冲突时项目优先，偏离记录进交付说明。

- 技术栈选型与版本基线归 mv-engineering-governance，需求与验收归 mv-requirements-engineering，系统架构与集成决策归 mv-architecture-design，工程文档与图件归 mv-technical-documentation；出包与镜像构建、部署归 mv-delivery-engineering；安全政策与安全评审归 mv-security-engineering。
- 前端与跨端写法归 mv-frontend-engineering；测试的分层口径、写法与证据归 mv-testing-engineering；schema、迁移与 DDL 工程归 mv-database-engineering；通信契约（包络、错误码公式、幂等键、消息体）归 mv-integration-engineering。
- 测试的构建期执行通道（CI 步骤、流水线）由项目承担，本规范只定实现内容与底线。

## 参考清单

- [references/java-guide.md](references/java-guide.md) — Java 后端通用工程条款：模块分层与命名、集合并发、API 错误码、RBAC、认证会话、验证码机制、限流与失败锁定、审计机制、外部调用、导出机制、枚举与值域建模、数据库事务、构建期机检清单与交付自查清单
- [references/spring-guide.md](references/spring-guide.md) — Spring Boot 专属条款：事务、Web 校验、认证配置、国际化、配置绑定、JPA 数据访问、健康探测、LLM 集成
- [references/readability-refactoring.md](references/readability-refactoring.md) — 交付前可读性修剪：结构信号判定标准、修剪流程与反目标
