# MV 软件研发 Skills

MV Skills 是面向 AI 原生研发的组织级工程判据体系：以可判定的团队规则、形态标准答案与机械执法脚本，为所有业务系统提供统一的技术基线、架构约束、设计语言与质量门禁，并经升级机制持续演进——使人和 Agent 只写业务，不重新回答团队已经回答过的问题。

MV 以一组 Skills 提供软件研发生命周期的流程与工程标准；按任务触发，凡随项目而变的业务模型、法规与资质、客户约束和环境配置由各项目维护。

面向团队需求与设计、编码与测试、设计体系、构建交付、稳态运维、性能与容量、软件演进、平台环境、Git 发布、工具链管理、应用安全的可独立安装 skills。每个目录包含自己的脚本与参考资料，通过 [skills CLI](https://github.com/vercel-labs/skills) 分发。

这是团队工程实践合集，不代表任何 Agent、框架或端点安全厂商的官方产品或认证。

## Skills 职责

| Skill | 阶段 | 生命周期 | 范围 |
| --- | --- | --- | --- |
| `mv-engineering-governance` | 横切 | 兼容保留 | 工程治理：技术栈基线与版本矩阵、依赖引入与升级评估、技术栈盘点、选型偏离审批、版本号契约、规则登记与例外审批、企业公共资产基线登记 |
| `mv-requirements-engineering` | design | 首发 | 需求工程：需求规格、需求分析、业务流程与领域术语、业务规则与状态机、验收条件、需求变更评审、存量项目上下文读取 |
| `mv-architecture-design` | design | 首发 | 架构设计：模块边界、形态判定、服务边界与一致性、HLD、固定格式 LLD、ADR、架构评审与集成模式选型 |
| `mv-application-development` | impl | 首发 | 跨专业业务开发协同：完整业务需求下自动识别涉及专业并按需调用对应规范，不复制专业规范；纯专业任务直接使用对应 Skill |
| `mv-technical-documentation` | design | 兼容保留 | 工程文档：PRD/HLD/LLD/RFC/API/MOP 结构与章节、ADR 模板、文档质量规则与最终质量门、评审分级 |
| `mv-diagram-authoring` | design | 兼容保留 | 工程制图与配图：架构图、组网图、时序图等图源与本地渲染，Markdown/Word/PPT 插图换图与图文核验 |
| `mv-project-bootstrap` | design | 首发 | 新项目从零初始化：仓库布局、真实版本化公共资产、薄模板与确定性实例化、首迁与种子、env 与 CI 样例、本地验证；既有项目新增端或模块 |
| `mv-backend-engineering` | impl | 首发 | 后端 Java 工程规范：Spring Boot + JDK 25 基线、公共依赖消费、分层命名、载体与数据库及接口契约实现、错误处理、事务与数据访问、RBAC、i18n、机检脚本集 |
| `mv-frontend-engineering` | impl | 首发 | 前端工程规范：React/TypeScript 与 Vite SPA、MUI 基础组件与设计令牌/应用壳/请求层消费、幂等键生命周期、类型契约、服务层、品牌触点与交互实现 |
| `mv-database-engineering` | impl | 兼容保留 | 数据库工程：schema 设计判据、迁移与大表在线 DDL、expand–contract、枚举落库与值域封闭 |
| `mv-integration-engineering` | impl | 兼容保留 | 集成契约：包络与错误码公式、幂等键与重放语义、RESTful 端点形态、消息体契约、第三方防腐层与超时重试 |
| `mv-testing-engineering` | impl | 首发 | 测试工程：单测/组件/API/集成/业务 E2E 分层与覆盖率、各端测试写法、真实执行证据与缺陷复现纪律 |
| `mv-design-system` | impl | 首发 | 设计体系标准：自主设计令牌语义层与覆盖、组件规范/视觉契约、页面模式、交互状态、Admin/Portal Profile、布局断点、UI 评审与视觉回归 |
| `mv-interaction-design` | design | 兼容保留 | 交互设计规范：用户流程、信息架构、可用性与可访问性基线、组件交互行为、界面文案与错误反馈体验 |
| `mv-code-review` | impl | 首发 | 独立只读代码审查：按专业规范审查变更、问题分级（BLOCKER/MAJOR/MINOR/NIT）、阻断判定、证据化审查报告与修复复验 |
| `mv-delivery-engineering` | delivery | 首发 | 构建与容器交付：构建、制品版本与来源证据、镜像身份核对、Compose 编排、探针与凭据分级；部署入口当前关闭 |
| `mv-git-publisher` | 横切 | 兼容保留 | 按逻辑变更提交并推送、创建与检查 GitHub PR；纯起草/评审 commit 与 PR 短文本时只输出文稿 |
| `mv-reliability-engineering` | operate | 兼容保留 | 交付后稳态运维：日志轮转、Actuator/Micrometer 指标、告警判据、数据库备份与恢复演练、镜像老化重扫、例行巡检与事故响应 |
| `mv-security-engineering` | 横切 | 兼容保留 | 应用安全与数据保护基线：威胁建模、认证授权原则、数据分级与脱敏、凭据与供应链、安全评审与测试、漏洞响应 |
| `mv-toolchain-manager` | 横切 | 兼容保留 | JDK、Node.js、Python、Maven、Gradle、npm、pnpm、yarn、uv 的项目检测与便携准备，优先 wrapper 和项目内分发 |
| `mv-performance-engineering` | 横切 | 兼容保留 | 性能与容量工程：性能预算、负载模型与压测方案、容量评估、瓶颈定位与优化评审 |
| `mv-software-evolution` | 横切 | 首发 | 软件演进：升级预览/影响面、升级应用、验证、回退与业务文件保护；基线/依赖升级、API 兼容迁移、重构计划、技术债、遗留接入与退役 |
| `mv-platform-engineering` | 横切 | 兼容保留 | 平台工程：环境分层与资源边界、服务器初始化、容器平台、共享服务设施、基础设施即代码 |

命名规范：统一采用 `mv-` + 对象 + 职责词——`mv-` 是本仓库的来源前缀（与 Maven 无关）；SDLC 阶段归属由受控词表承载（design 需求与方案设计、impl 编码实现、build 构建、delivery 交付部署、operate 交付后稳态运维、横切不限单一阶段），体现在上表阶段列与校验注册，不进名字。生命周期列区分首发（`first-release`，首批 11 个）与兼容保留（`compatibility`，既有其余 12 个）；23 个工程能力域作为规范归属地图登记在 [capabilities.yaml](mv-engineering-governance/registries/capabilities.yaml)，不与 Skill 数量强绑定。具体规则见 [skills 编写与立法规则](docs/authoring-rules.md)。

本仓库同时承载工程规范与公共工程资产：`mv-*/` 目录是可独立安装的 Skill；`foundation/` 是公共资产工作区——Java Starter、React 公共包与参照验证应用随仓库维护，由 packages 工作流构建发布到 GitHub Packages，项目经 Maven/npm 坐标消费，不参与 Skill 安装；项目模板与实例化器随 `mv-project-bootstrap/templates/` 分发，一致性核对入口为 `tests/verify_candidate_consistency.mjs`。

## 组合场景

skills 按 description 触发，按任务需要协作加载，不为流程完整强行加载全部 skill；普通问答不启动研发流程。

| 场景 | 加载顺序 |
| --- | --- |
| 新项目从零 | `mv-engineering-governance`（技术栈选型）/ `mv-architecture-design`（形态判定）→ `mv-project-bootstrap`（骨架）→ `mv-backend-engineering` / `mv-frontend-engineering`（按端编码）→ `mv-delivery-engineering`（构建）→ `mv-reliability-engineering` |
| 新功能或变更 | `mv-application-development`（完整业务开发协同，按需调用下列专业 Skill；纯专业任务直接走对应 Skill）→ `mv-requirements-engineering`（业务规则变更时）/ `mv-architecture-design`（架构或选型时）→ `mv-security-engineering`（新入口、数据流、第三方集成、多租户或高敏数据变更时先行）→ `mv-backend-engineering` / `mv-frontend-engineering`（编码）→ `mv-testing-engineering`（测试）→ `mv-design-system`（新增或改版页面、定令牌或组件契约、UI 评审与视觉回归时）→ `mv-code-review`（独立只读审查）→ `mv-git-publisher`（仅按授权） |
| 独立代码审查 | `mv-code-review`（只读审查结论与阻断判定）按需引用专业规范；纯实现自检归 `mv-application-development` |
| 既有项目接管 | `mv-requirements-engineering`（项目上下文与现状评估）→ `mv-security-engineering`（安全评审）→ `mv-backend-engineering` / `mv-frontend-engineering` → `mv-git-publisher` |
| 自托管第三方栈 | `mv-delivery-engineering`（Compose 编排）→ `mv-reliability-engineering` |
| 生产事故 | `mv-reliability-engineering`（事故响应）→ `mv-delivery-engineering`（回滚契约，脚本当前关闭）→ `mv-technical-documentation`（复盘文档） |
| 文档与图件 | `mv-technical-documentation`（写作）→ `mv-diagram-authoring`（制图、插图编排） |

把 skills 安装到本机为可选项：需要时执行 `bash scripts/sync-installed.sh`（加 `--remote` 改从 GitHub 源安装），脚本按含 `SKILL.md` 的一级目录自动发现并安装全部 skills（含首发与兼容保留），同时清理合并前旧版本避免重复触发；是否安装由使用者决定。

Skills 以内置团队基线为默认，适用于不同项目；用户明确要求优先，项目偏离基线须显式确认并记录，已有项目不因偏离默认而擅自改造。项目业务细节留在各项目中；团队 Git 规则中 commit 与 push 是可分开执行的两个动作，各自先 pull --rebase 并解决冲突，全程一颗 worktree（树脏导致同步失败时停止，不通过本地提交绕过同步），保持线性历史、禁止 merge commit。

## 规则归属

| 层次 | 内容 | 维护位置 |
| --- | --- | --- |
| 团队共用 | 技术基线、编码规范、测试方法、构建交付纪律与安全要求 | 对应 skill 的 SKILL.md 与 references |
| 项目约定 | 行业术语、业务规则、验收、客户约束、技术偏离与 ADR | 当前项目的需求、README、契约与 ADR |
| 环境配置 | 连接目标、资源配额、部署参数与凭据引用 | 当前项目环境说明与配置；真实凭据不进 Git |

项目已有约定和用户明确需求优先于团队默认；冲突显式记录，不能把历史项目的业务或环境配置推广为团队要求。团队默认仍是新项目起点，不因项目业务不同而取消既有技术底座。读取与核对项目上下文的方法见 mv-requirements-engineering 的 references/project-context.md。

每个 skill 只维护自己的判据：需求定义要实现和验收什么，设计确定方案与文档，编码规范约束实现与测试，构建/交付负责产物与交付动作，运维负责持续运行；按任务触发，不把完整链路当作每次改动的固定手续。

## 维护原则

- 从实际经验提炼团队可复用的方法、规范和验证标准；团队规则可直接写入 skill，不因其他团队可能不同而弱化为可选项。不复制项目业务口径、固定路径或凭据。
- 主文件保留当前有效工作流，环境/框架细节按需放入 references；更新流程时同步描述、示例、执行入口与引用，避免旧操作指令残留。
- 编译、单测、mock 联调和真实系统联调分别记录证据；静态检查不能替代行为验证。反复出现的机械错误优先增加范围明确的机器检查，而非堆叠提醒。

## 安装

从本仓库安装：

```bash
npx skills@latest add xiaoshitou1997/skills --list
npx skills@latest add xiaoshitou1997/skills
npx skills@latest add xiaoshitou1997/skills --skill mv-git-publisher -g -a claude-code
# 本地仓库：只列出 skills，不安装
npx skills@latest add . --list
```

CLI 支持多个 agent，使用 `-a` 选择目标；技能加载方式取决于目标 agent。CLI 需要 Node.js；Python 脚本需要 Python 3，按环境使用 `python3`、`python` 或 `py -3`。Shell 脚本需要 Bash 及对应工具。

## 使用脚本

通过本次加载的 `SKILL.md` 定位实际安装目录。下文 `SKILL_ROOT` 需要明确赋值，不保证 agent 自动设置。项目命令应从用户应用仓库执行：

```bash
SKILL_ROOT="/实际绝对路径/mv-toolchain-manager"
python3 "$SKILL_ROOT/scripts/doctor.py" --project .

SKILL_ROOT="/实际绝对路径/mv-git-publisher"
python3 "$SKILL_ROOT/scripts/stage_audit.py"
bash "$SKILL_ROOT/scripts/pr.sh" view
```

提交信息统一用中文 Conventional Commits 格式，用户明确指定语言或格式时按用户执行。已有暂存内容先识别、审查，不擅自清空。

## 容器构建与部署

当前 mv-delivery-engineering 的 deploy.sh 与 target-runner.sh 的 dev/prod 部署、回滚和状态查询，以及 target-runner 的 plan 均在参数校验后拒绝；不连接目标机、不写目标文件、不产生收据。共享配置覆盖和回滚历史的安全问题修复并验证前，不得使用这些入口交付。

宿主出包并经 SSH 上传至构建点，镜像在服务器构建，由构建侧交接镜像引用与 Image ID；部署职责及限制见 mv-delivery-engineering 的 references/deployment-contract.md。构建入口不受部署入口限制。

`deploy-preflight.sh` 可独立检查配置和 SSH 连通性，该检查会连接目标机，不代表部署入口可用。应用回滚不恢复数据库迁移或外部副作用。

Gitleaks/Trivy 为可选集成；缺少工具应报告未执行，不能声称扫描通过。`FF_REQUIRE_SECURITY_SCAN=1` 要求对应扫描器。本仓库分发不自动安装命令 Hook。团队控制由 agent 权限、项目 Hook、仓库分支保护和 CI 落实，skill 指令本身不是强制执行机制。

## 验证

分发前运行 `python3 tests/validate_bundle.py`，检查已注册的 skill 集合、仓库支持的 frontmatter 标量子集、元数据长度与目录一致性、正文 ≤500 行（不含 frontmatter）、所有 Markdown 的显式本地链接目标（不验证锚点）、脚本/模板路径、复制脚本一致性及 Python/Bash 语法。使用脚本时按目标项目运行针对性验证。

description 路由用 `python3 tests/run_trigger_evals.py [skill]` 在临时 HOME/配置与仅含候选工作区 skills 的隔离环境评测，记录候选内容 SHA-256；不加载用户已安装 skills、Hook、MCP，仅允许 Skill 工具。合理的多 skill 协作按职责与用例判定，不因多个 skill 同时触发而告警。CLI 或隔离所需凭据缺失时明确 SKIP，人工核对不等于真实路由通过；详见 [触发契约评测](docs/authoring-rules.md#触发契约评测)。技能发现与静态检查通过不代表部署成功或所有 agent 均已实测兼容。
