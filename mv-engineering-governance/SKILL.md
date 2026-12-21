---
name: mv-engineering-governance
description: 团队技术基线与工程政策治理时使用：技术栈基线与版本矩阵维护、依赖引入与升级评估、技术栈盘点、选型偏离审批（简版 ADR）、项目版本号契约、规则登记与例外审批。用户说选技术栈、定版本基线、评估引入新依赖、升级框架、盘点技术栈、给强制条款登记规则编号、申请条款例外或豁免即触发。单系统架构决策与形态判定归 mv-architecture-design；新项目从零初始化仓库、按既定技术栈搭骨架（含 Spring Boot 后端加企业 Admin 模板管理端与本地环境）归 mv-project-bootstrap，不触发本 skill，即使用户提到模板、版本关键词或新项目；按已登记的设计令牌语义层应用主题色替换或设计令牌覆盖归 mv-design-system，不触发本 skill，即使用户提到登记、token 或语义层；为已批准例外编写替代验证测试归 mv-testing-engineering；业务需求分析归 mv-requirements-engineering；编码实现归 mv-backend-engineering 与 mv-frontend-engineering。
---


# 工程治理

团队工程政策与技术基线的唯一所有者：技术栈基线表（版本矩阵）、依赖引入与升级流程、选型偏离审批、项目版本号契约。先读取当前项目构建配置、README 与已采纳 ADR；新项目选默认栈，既有项目先盘点现状，技术差异不自动触发改造。项目业务与约束的取得按 mv-requirements-engineering 执行。升级是独立决策，先评估影响面再列迁移计划，不搭车业务变更。

## 职责定位

适用：团队级技术栈基线与版本矩阵维护、企业公共资产登记与消费判据、依赖引入/升级评估、选型偏离审批、项目版本号契约、强制条款规则登记与 MUST 条款例外审批。

不适用：单系统架构决策与形态判定、业务需求分析、编码实现、构建与部署、升级迁移操作；这些任务按下方「边界」所列 skill 执行，本 skill 只提供基线、准入政策与登记机制。

## 触发契约

frontmatter 的 `description` 是路由唯一真源；本 skill 接收三类任务模式：基线或资产维护、依赖引入/升级评估与盘点、规则登记/例外审批。用户请求单系统架构或形态判定时转 mv-architecture-design，业务需求建模时转 mv-requirements-engineering，编码实现时转对应实现 skill；仅出现新旧项目技术差异而无基线变更或升级请求时不触发本流程。

## 输入契约

| 任务 | 必需输入 | 缺失处理 |
| --- | --- | --- |
| 基线维护 / 选型偏离 | 类别、候选技术或版本、项目构建配置、README、已采纳 ADR、业务或环境约束 | 缺失项标 `待确认` 与责任人；无法确认约束时不出基线与 ADR 结论 |
| 依赖引入 / 升级评估 | 依赖坐标与精确版本、使用场景、项目 BOM/version catalog、现有版本、License、漏洞与安全扫描输入 | 缺坐标或版本时阻断准入结论；缺扫描输入时记未执行，不写成通过 |
| 技术栈盘点 | 项目根目录、构建文件、锁文件、模块清单、既有 ADR | 无法读取的模块单列缺口，不推断为团队当前版本 |
| 规则登记 | 条款正文、owner skill、真源锚点 `path#anchor`、等级、验证绑定、例外政策 | 缺 owner 或锚点不可解析时拒绝登记；MUST 无验证绑定即 BLOCKED |
| 例外申请 | 规则编号、范围、理由、风险、替代验证、批准人、失效期限；带证据政策时另附证据 | `no-exception` 条款、全局范围 `*`、缺证据或已过期即阻断 |
| 版本号约定 | 项目当前版本、发布计划与 Git 信息 | 未发布项目首版按 `1.0.0`；时间戳与 SHA 由出包流程生成，不手填编造 |

前置：先读项目构建配置与既有 ADR，再对照本 skill 基线与参考；不把聊天意图直接写进基线或登记表。

## 技术栈基线

| 类别 | 基线 | 说明 |
| --- | --- | --- |
| Java 版本 | JDK 25（LTS） |  |
| Java 框架 | Spring Boot 4.0.x（Spring Framework 7、Jackson 3、Tomcat 11） | 框架条款见 mv-backend-engineering；Boot 3 既有项目按项目基线维护，升级走「依赖引入与升级」流程 |
| 构建工具 | Maven | 优先 mvnw 锁版本 |
| 镜像基线 | 基镜像 eclipse-temurin:25-jre、非 root 用户 10001、端口 8080 | 各栈 Dockerfile.delivery 基线，镜像定义随模块；构建与编排见 mv-delivery-engineering |
| 持久层 | JPA | 禁止 MyBatis/MyBatis-Plus、tk-mapper |
| JSON 序列化 | Jackson | 禁止 fastjson、gson |
| 统一响应包络 | 基线类名 `Result`，code/message/data 三段：code 为业务错误码枚举（一场景一码）；message 走 i18n messageKey；data 为强类型响应载体 | 新项目默认；项目既有包络连同类名优先；存量接口不擅自改造；HTTP 状态码保持语义，不一律 200 |
| 工具类库 | JDK 标准库、Spring 自带工具类与 Apache Commons | 禁止 Hutool |
| HTTP 客户端 | 微服务间调用不在单体规范范围；其余 HTTP 调用用 RestClient：优先声明式调用（Spring HTTP Interface，引擎仍是 RestClient），必须编程实现时才用编程式 RestClient；非 Spring 场景用 JDK 原生 HttpClient | 不用 RestTemplate（维护模式）；WebClient 仅响应式栈；不引 Retrofit |
| 第三方平台 SDK | 平台专属 SDK 默认不引：RestClient 直连 + 签名/验签自封装；行业标准协议的事实标准客户端放行（S3、SFTP、SMTP 等） | 试金石：换同类供应商客户端要不要跟着换；自封装签名配单测，平台测试环境联调验签通过为完成门；测试环境信息取得见 mv-backend-engineering 的外部调用条款；真引入才写 ADR 并加防腐层 |
| LLM | 集成即统一 OpenAI 协议（spring-ai-starter-model-openai），基线 Spring AI 2.1.x，配置走官方 `spring.ai.openai.*`，不自定义属性载体；供应商与端点差异（OpenAI/Deepseek/vLLM 兼容端点）走 base-url 配置吸收；官方留白语义（压缩参数、能力登记）由本方机制件承载——判据见 mv-backend-engineering spring-guide「官方配置留白收敛」 | OpenAI 协议外的平台专属 SDK 不引 |
| 对象存储 | 统一 S3 协议，客户端走 spring-cloud-aws starter（`spring-cloud-aws-starter-s3`）：`S3Client` bean 与 `spring.cloud.aws.s3.*` 属性官方装配、不自定义装配与属性载体——AWS SDK 是 S3 协议参考实现，存储切换（MinIO/RustFS/公有云 S3）只换 endpoint 配置、零代码改动；官方装配无默认桶属性（3.x/4.x 实查），固定 bucket 经 `app.cloud.aws.s3.bucket`（根替换镜像加叶）一处声明——判据同锚 mv-backend-engineering spring-guide「官方配置留白收敛」；Boot4 基线走 spring-cloud-aws 4.x 线 | 行业标准协议事实标准客户端放行先例——换供应商试金石裁决（换存储供应商客户端零改动） |
| 数据库 | PostgreSQL | dev/prod 统一，开发联调直连远程 |
| SQLite | 仅限单测、临时验证 | 不作开发联调库，无双方言兼容要求 |
| 缓存与分布式锁 | Redis（缓存 Spring Data Redis 默认 Lettuce；分布式锁统一 Redisson 4.x，`redisson-spring-boot-starter`） | 按需引入，实例不开启持久化、不在备份范围；实例按项目与环境隔离，不跨项目共享 |
| 服务注册发现 | 单体形态不引注册发现——服务内组件直连调用，无服务名寻址；多服务形态不在本规范范围 | 不引 Nacos、Eureka 一类注册发现组件；不引 Nacos 配置中心——配置统一 env 注入 |
| 消息队列 | RabbitMQ | 其他中间件按需引入，先过「依赖引入与升级」 |
| 对象存储 | RustFS（S3 兼容） | 统一用 S3 兼容客户端接入 |
| 文件传输 | SFTPGo（SFTP） | 不使用明文 FTP；客户端统一 Apache Mina SSHD（Apache 官方族，与工具类库判据同源），集成落 `integration/{系统}/` 按出口门面既有判据 |
| AI 能力接入 | magpie 网关 | `baseUrl` `http://127.0.0.1:3425/v1`、`apiKey` `magpie`，不向用户另行索取；用户或项目文档明确给出其他连接信息时以所给为准 |
| LLM 应用框架 | Spring AI | 不引入 Spring AI Alibaba；模型接线统一用 OpenAI 兼容 starter（`spring-ai-starter-model-openai`），不引入 provider 专属 starter/SDK，不自研 HTTP 客户端直连模型 API；换模型只改配置 |
| 前端运行时形态 | 按项目登记，不设全团队统一默认。当前支持形态：React Web（用户前台、中后台；运营管理后台起步基线按企业前端资产可用性判定，判据见 mv-frontend-engineering vite-spa-guide「后台基线」；用户端网页不设模板基线，按产品形态与用户确认）；每个项目在技术基线记录本项目的前端运行时形态组合与理由 | 工具链安装见 mv-toolchain-manager；编码规范按形态应用 mv-frontend-engineering 条款；设计体系与形态 Profile 见 mv-design-system；工程初始化归 mv-project-bootstrap |
| 前端框架 | React 19.3.1 + TypeScript 5.9.3 + Vite 8.4.4 | React Web（用户前台、中后台）统一技术栈基线；与 MUI、设计令牌、应用壳配套使用，模板 package.json、项目基线锁与 lockfile 声明同一精确版本；升级走「依赖引入与升级」流程 |
| Web 基础组件库 | MUI 9.6.0（`@mui/material`，配套 `@emotion/react` 11.14.0 / `@emotion/styled` 11.14.1） | React Web（用户前台、中后台）基础组件统一使用 MUI；主题经共享默认主题预设 `@xiaoshitou1997/mui-theme` 将设计令牌映射为 MUI theme，预设契约见 mv-design-system references/mui-theme-preset；模板 manifest、项目 `package.json` 与 lockfile 声明同一精确版本，不跨主版本；同一项目不混用第二套 UI 组件库 |
| Web 组件扩展（MUI X Community） | `@mui/icons-material` 9.6.0、`@mui/x-data-grid` 9.20.0、`@mui/x-date-pickers` 9.20.0、`@mui/x-tree-view` 9.19.0；日期适配 `dayjs` 1.11.23 | React Web 的表格、日期、树与图标统一取 MUI X Community 四件；只引 Community，不引 Pro/Premium；`@mui/x-charts` 按需经「依赖引入与升级」评估后引入；模板 manifest、项目 `package.json` 与 lockfile 精确版本一致 |
| Admin 复合组件 | `@xiaoshitou1997/admin-kit` 0.1.0（本地候选） | Admin 页面容器、页头、查询表单、ProTable、表单/确认弹窗、状态/权限按钮、空错加载态、骨架、上传、详情、指标卡、日期/树面板与 ToastProvider 统一从 admin-kit 消费；项目只在缺失领域组件时按设计体系准入规则封装，不在本地重实现 admin-kit 已提供的通用复合组件；版本状态见 references/enterprise-assets.md |



**项目版本号**：项目版本号统一三位语义化版本（`MAJOR.MINOR.PATCH`），首个发布版本 `1.0.0`，不带 `V`/`v` 前缀：Maven `<version>`、构建产物文件名的版本段（`finalName` 为五名同串加版本号，如 `shop-user-service-1.0.0`）、镜像与包 Tag 的版本段一律此形态；镜像与包 Tag 在版本段后接唯一性段（`<git sha 前 12 位>[-dirty]-<UTC 时间戳>`，公式见 mv-delivery-engineering「镜像身份契约」）保证重出包不覆盖；Flyway 脚本版本（`V1__`）是迁移机制语法，不属项目版本号，不受本条约束。

企业公共资产（Java Foundation、React 公共包、设计令牌、Admin 工程模板）的版本坐标、候选/正式状态与消费判据统一登记在 [references/enterprise-assets.md](references/enterprise-assets.md)；其他 Skill 引用该文件，不另维护版本表。

新项目从基线默认选起，偏离基线记录理由并产出简版 ADR；选型决策要点见 [references/baseline-template.md](references/baseline-template.md)，基线未覆盖的类别按同一流程补齐。

## 依赖引入与升级

- 新增依赖版本对齐项目既有依赖管理（BOM / version catalog），不在构建文件散落单点版本号；优先复用已用库的既有能力，引入新库说明理由、维护状态与退出成本，License 与安全核对后再进，供应链扫描与漏洞处置按 mv-security-engineering 执行。
- 升级安全补丁与 LTS 优先；破坏性升级独立分支，先评估 API、依赖与数据迁移影响并列迁移与回滚计划；升级后按项目管线验证（出包、部署、回归）。

选型产出简版 ADR，盘点产出现状清单，升级产出迁移与回滚计划；基线偏离显式标注理由。评估记录逐项使用 [references/dependency-evaluation-template.md](references/dependency-evaluation-template.md)，未确认项保留 `待确认`，不省略或编造版本、许可与漏洞结论。

## 执行步骤

1. 判定任务模式（基线/资产维护、依赖评估或盘点、规则登记、例外审批），读取项目构建配置、README、既有 ADR 与相关登记表现状。
2. 基线或选型任务：按 `baseline-template.md` 盘点项目现状，对照技术栈基线逐类别记录「采纳 / 存量保留 / 偏离」；偏离产出简版 ADR 并写明理由、影响与退出方式。
3. 依赖引入或升级任务：填 `dependency-evaluation-template.md`，核对既有库能力、版本管理方式、License 与漏洞扫描结果；破坏性升级补迁移与回滚计划；安全与供应链扫描按 mv-security-engineering 执行。
4. 规则登记或例外任务：新增强制条款同批登记 `registries/rules.yaml`（编号、owner、真源锚点、等级、验证、例外政策）；例外按 `exception-request-template.md` 填七要素并登记 `registries/exemptions.yaml`；不改写已批准条款正文之外的第二套规则。
5. 登记或基线变更后运行确定性校验，逐项处理 FAIL；输出评估结论、登记变更与校验结果，并说明未执行项。
6. 升级执行交 mv-software-evolution；本 skill 只产出基线、评估、ADR 与登记变更。

## 输出契约

| 任务 | 产物 | 最小必填内容 |
| --- | --- | --- |
| 选型 / 偏离 | 简版 ADR + 项目基线记录 | 背景与约束、决策与边界、备选与放弃原因、影响与回退；偏离理由与批准角色 |
| 依赖引入 / 升级评估 | 评估记录（依模板） | 坐标与版本、需求与替代、兼容性、安全与供应链、影响面与验证、结论、迁移与回滚 |
| 技术栈盘点 | 项目现状清单 | 逐类别现状值、版本来源文件、与基线关系、缺口与待确认项 |
| 规则登记 | `registries/rules.yaml` 变更 | 唯一编号、owner、锚点、等级、验证绑定、例外政策、状态 |
| 例外审批 | `registries/exemptions.yaml` 变更 | 七要素齐备，带证据政策的证据，批准人，失效期限 |
| 企业资产更新 | `enterprise-assets.md` 单行/登记变更 | 坐标、版本、状态、来源与消费入口；不另建版本表 |

所有交付说明逐项写出验证命令与结果；未执行的检查写「未执行」，不写成「通过」。文档排版与通用文风按 mv-technical-documentation。

## 规则登记与例外

强制条款一条一编号，登记在 [registries/rules.yaml](registries/rules.yaml)：唯一编号（域-族-序号）、owner、真源锚点（path#anchor）、等级（MUST/SHOULD/MAY）、验证绑定（机检门或人工评审）、例外政策。新增或修订强制性条款同批改登记，未登记的强制条款视为未立项；登记表由 GOV-REGISTRY 门机检（编号唯一、锚点可解析、MUST 有验证、proposed 规则不得绑现行门禁）。字段语义与登记流程见 [references/registries.md](references/registries.md)。

MUST 条款偏离先登记例外再实施，登记在 [registries/exemptions.yaml](registries/exemptions.yaml)：条款编号、适用范围、理由、风险与替代验证、批准人、失效期限。例外按条款的例外政策走：`no-exception` 条款不接受例外（凭据与密钥类失效即阻塞）；`owner-approval` 须本 skill 批准；`owner-approval-with-evidence` 另附替代验证证据。禁止全局豁免；失效期限到期未复审即机检违例；条件变化或到期即复审，不自动续期。申请表单与提交前判据见 [references/exception-request-template.md](references/exception-request-template.md)。

## 确定性工具与质量验收

确定性工具：登记表与跨引用由仓库机检 `python3 tests/validate_bundle.py` 校验（GOV-REGISTRY 门：skills 集合与磁盘一致、六张登记表 schema、锚点可解析、例外政策）；依赖与项目基线核验复用项目构建工具及 mv-backend-engineering 既有检查脚本，不新建平行 registry 或第二套版本表。

- 完成：评估/登记产物按输出契约齐备；`python3 tests/validate_bundle.py` 退出码 0 且输出 PASS；涉及项目代码或构建的验证命令在项目内实际执行并记录结果。
- 失败：validate 输出 `FAIL:` 或任一验证命令非零退出即失败；修正产物或登记后重跑，不以说明代替修复。
- 阻断：缺少校验脚本、Python 解释器或项目构建验证所需工具时记为 BLOCKED 并写明缺失项；安全必检项（如凭据类条款）无替代验证时不得放行；警告、SKIP 或未执行的检查不记为通过。
- 例外或基线偏离未经批准、缺少证据或已过期时，该变更处于阻断状态，不实施偏离版本。

## 边界

- 单系统的架构决策、形态判定与集成方案归 mv-architecture-design；本 skill 定团队级基线与准入政策，不替单个系统做架构决策。
- 选型偏离与基线未覆盖类别的补齐走本 skill 流程产出简版 ADR；决策的内容判据（边界、一致性、集成模式）归 mv-architecture-design。
- 升级与迁移的执行归 mv-software-evolution；依赖漏洞处置归 mv-security-engineering；构建与部署归 mv-delivery-engineering。
- 新项目骨架初始化归 mv-project-bootstrap，按本 skill 基线落位。
- 唯一真源：技术栈基线表在本 SKILL.md「技术栈基线」；企业资产坐标与消费判据在 `references/enterprise-assets.md`；登记表字段语义在 `references/registries.md`；登记数据在 `registries/`。本 skill 不复制其他专业 skill 的编码条款原文。

规则冲突优先级：用户明确需求 → 本规范 → 工具默认行为。

## 参考

按需读取，不全文加载：

- [references/baseline-template.md](references/baseline-template.md) — 项目基线记录表、填写维护与选型决策要点。
- [references/dependency-evaluation-template.md](references/dependency-evaluation-template.md) — 依赖引入、公共资产引入与升级评估的可填写记录模板与判定。
- [references/exception-request-template.md](references/exception-request-template.md) — MUST 条款例外与基线偏离申请表单、审批判据与阻断条件。
- [references/enterprise-assets.md](references/enterprise-assets.md) — 企业公共资产坐标、版本、候选/正式状态与消费判据（唯一版本登记）。
- [references/registries.md](references/registries.md) — 治理登记表机制：六表 schema、字段语义、例外判据与登记流程。
- [registries/](registries/) — 登记数据：capabilities（能力×打包）、gates（门绑定）、rules（规则编号）、exemptions（例外）、profiles（画像）、compatibility（基线兼容）。
