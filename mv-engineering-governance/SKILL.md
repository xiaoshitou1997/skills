---
name: mv-engineering-governance
description: 团队技术基线与工程政策治理时使用：技术栈基线与版本矩阵维护、依赖引入与升级评估、技术栈盘点、选型偏离审批（简版 ADR）、项目版本号契约、规则登记与例外审批。用户说选技术栈、定版本基线、评估引入新依赖、升级框架、盘点技术栈、给强制条款登记规则编号、申请条款例外或豁免即触发。单系统架构决策与形态判定归 mv-architecture-design；业务需求分析归 mv-requirements-engineering；编码实现归 mv-backend-engineering 与 mv-frontend-engineering。
---


# 工程治理

团队工程政策与技术基线的唯一所有者：技术栈基线表（版本矩阵）、依赖引入与升级流程、选型偏离审批、项目版本号契约。先读取当前项目构建配置、README 与已采纳 ADR；新项目选默认栈，既有项目先盘点现状，技术差异不自动触发改造。项目业务与约束的取得按 mv-requirements-engineering 执行。升级是独立决策，先评估影响面再列迁移计划，不搭车业务变更。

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
| LLM | 集成即统一 OpenAI 协议（spring-ai-starter），配置走官方 `spring.ai.openai.*`，不自定义属性载体；供应商与端点差异（OpenAI/Deepseek/vLLM 兼容端点）走 base-url 配置吸收 | OpenAI 协议外的平台专属 SDK 不引 |
| 对象存储 | 统一 S3 协议，客户端走 spring-cloud-aws starter（`spring-cloud-aws-starter-s3`）：`S3Client` bean 与 `spring.cloud.aws.s3.*` 属性官方装配、不自定义装配与属性载体——AWS SDK 是 S3 协议参考实现，存储切换（MinIO/RustFS/公有云 S3）只换 endpoint 配置、零代码改动 | 行业标准协议事实标准客户端放行先例——换供应商试金石裁决（换存储供应商客户端零改动） |
| 数据库 | PostgreSQL | dev/prod 统一，开发联调直连远程 |
| SQLite | 仅限单测、临时验证 | 不作开发联调库，无双方言兼容要求 |
| 缓存与分布式锁 | Redis | 按需引入，实例不开启持久化、不在备份范围；实例按项目与环境隔离，不跨项目共享 |
| 服务注册发现 | 单体形态不引注册发现——服务内组件直连调用，无服务名寻址；多服务形态不在本规范范围 | 不引 Nacos、Eureka 一类注册发现组件；不引 Nacos 配置中心——配置统一 env 注入 |
| 消息队列 | RabbitMQ | 其他中间件按需引入，先过「依赖引入与升级」 |
| 对象存储 | RustFS（S3 兼容） | 统一用 S3 兼容客户端接入 |
| 文件传输 | SFTPGo（SFTP） | 不使用明文 FTP；客户端统一 Apache Mina SSHD（Apache 官方族，与工具类库判据同源），集成落 `integration/{系统}/` 按出口门面既有判据 |
| AI 能力接入 | magpie 网关 | `baseUrl` `http://127.0.0.1:3425/v1`、`apiKey` `magpie`，不向用户另行索取；用户或项目文档明确给出其他连接信息时以所给为准 |
| LLM 应用框架 | Spring AI | 不引入 Spring AI Alibaba；模型接线统一用 OpenAI 兼容 starter（`spring-ai-starter-model-openai`），不引入 provider 专属 starter/SDK，不自研 HTTP 客户端直连模型 API；换模型只改配置 |
| 前端运行时形态 | 按项目登记，不设全团队统一默认。可选形态四类：React Web（运营管理后台起步基线按企业前端资产可用性判定，判据见 mv-frontend-engineering vite-spa-guide「后台基线」；用户端网页不设模板基线，按产品形态与用户确认）、React H5、uni-app（App/内嵌 H5）、Taro（小程序/H5）；新移动端项目按**运行形态三问**选型——需要 App 壳或内嵌 H5 → uni-app，需要小程序 → Taro，纯移动浏览器页 → React H5；每个项目在技术基线记录本项目的运行时形态组合与理由 | 工具链安装见 mv-toolchain-manager；编码规范按形态应用 mv-frontend-engineering 条款（React Web、Taro、uni-app 一致性条款已立，uni-app 工程细节待实仓抽提，React H5 复用 Web 条款）；设计体系与形态 Profile 见 mv-design-system；工程初始化归 mv-project-bootstrap |

Taro 使用 React 语法开发跨端应用，按目标平台构建小程序与 H5；H5 是网页，不自动生成原生 App。uni-app 是另一条在用的 App/内嵌 H5 形态线：一致性条款（双产物同源、条件编译白名单、样式同源、导航交互对等、契约共享）已立法于 mv-frontend-engineering uni-app-guide，工程细节（构建链、目录结构、请求层封装实现、真机走查清单）待实仓抽提补全。需要上架或使用推送、支付、相机等能力时，先确认目标平台支持情况、壳与原生桥接方案，并在目标设备验证。


**项目版本号**：项目版本号统一三位语义化版本（`MAJOR.MINOR.PATCH`），首个发布版本 `1.0.0`，不带 `V`/`v` 前缀：Maven `<version>`、构建产物文件名的版本段（`finalName` 为五名同串加版本号，如 `shop-user-service-1.0.0`）、镜像与包 Tag 的版本段一律此形态；镜像与包 Tag 在版本段后接唯一性段（`<git sha 前 12 位>[-dirty]-<UTC 时间戳>`，公式见 mv-delivery-engineering「镜像身份契约」）保证重出包不覆盖；Flyway 脚本版本（`V1__`）是迁移机制语法，不属项目版本号，不受本条约束。

新项目从基线默认选起，偏离基线记录理由并产出简版 ADR；选型决策要点见 [references/baseline-template.md](references/baseline-template.md)，基线未覆盖的类别按同一流程补齐。

## 依赖引入与升级

- 新增依赖版本对齐项目既有依赖管理（BOM / version catalog），不在构建文件散落单点版本号；优先复用已用库的既有能力，引入新库说明理由、维护状态与退出成本，License 与安全核对后再进，供应链扫描与漏洞处置按 mv-security-engineering 执行。
- 升级安全补丁与 LTS 优先；破坏性升级独立分支，先评估 API、依赖与数据迁移影响并列迁移与回滚计划；升级后按项目管线验证（出包、部署、回归）。

选型产出简版 ADR，盘点产出现状清单，升级产出迁移与回滚计划；基线偏离显式标注理由。

## 规则登记与例外

强制条款一条一编号，登记在 [registries/rules.yaml](registries/rules.yaml)：唯一编号（域-族-序号）、owner、真源锚点（path#anchor）、等级（MUST/SHOULD/MAY）、验证绑定（机检门或人工评审）、例外政策。新增或修订强制性条款同批改登记，未登记的强制条款视为未立项；登记表由 GOV-REGISTRY 门机检（编号唯一、锚点可解析、MUST 有验证、proposed 规则不得绑现行门禁）。字段语义与登记流程见 [references/registries.md](references/registries.md)。

MUST 条款偏离先登记例外再实施，登记在 [registries/exemptions.yaml](registries/exemptions.yaml)：条款编号、适用范围、理由、风险与替代验证、批准人、失效期限。例外按条款的例外政策走：`no-exception` 条款不接受例外（凭据与密钥类失效即阻塞）；`owner-approval` 须本 skill 批准；`owner-approval-with-evidence` 另附替代验证证据。禁止全局豁免；失效期限到期未复审即机检违例；条件变化或到期即复审，不自动续期。

## 边界

- 单系统的架构决策、形态判定与集成方案归 mv-architecture-design；本 skill 定团队级基线与准入政策，不替单个系统做架构决策。
- 选型偏离与基线未覆盖类别的补齐走本 skill 流程产出简版 ADR；决策的内容判据（边界、一致性、集成模式）归 mv-architecture-design。
- 升级与迁移的执行归 mv-software-evolution；依赖漏洞处置归 mv-security-engineering；构建与部署归 mv-delivery-engineering。
- 新项目骨架初始化归 mv-project-bootstrap，按本 skill 基线落位。

规则冲突优先级：用户明确需求 → 本规范 → 工具默认行为。

## 参考

按需读取，不全文加载：

- [references/baseline-template.md](references/baseline-template.md) — 项目基线记录表、填写维护与选型决策要点。
- [references/registries.md](references/registries.md) — 治理登记表机制：六表 schema、字段语义、例外判据与登记流程。
- [registries/](registries/) — 登记数据：capabilities（能力×打包）、gates（门绑定）、rules（规则编号）、exemptions（例外）、profiles（画像）、compatibility（基线兼容）。
