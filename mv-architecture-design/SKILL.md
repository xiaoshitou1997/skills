---
name: mv-architecture-design
description: 架构设计与架构决策落位时使用：模块边界与 HLD、固定格式 LLD、ADR 决策内容、架构决策与架构评审、单体/按端/按域/微服务形态判定、服务边界与一致性方案、多租户与数据隔离设计、架构反模式检查、同步异步与集成模式选型。用户说定架构、评审架构方案、定服务边界、定一致性方案、写架构决策即触发；新组件或依赖的引入评估与技术选型归 mv-engineering-governance，本 skill 只负责选型确定后的架构边界、集成模式与一致性方案。需求分析与验收建模归 mv-requirements-engineering；团队技术栈基线与依赖准入归 mv-engineering-governance；PRD/HLD/LLD 的文档结构与质量门归 mv-technical-documentation。
---


# 架构设计

面向自研系统的架构决策与评审：定系统边界、依赖方向、一致性与集成方式，并把决策落成可执行的 ADR 与评审记录。本 skill 不负责接口字段设计、编码实现与部署；安全政策、数据分级与供应链处置归 mv-security-engineering。references 是判据与做法真源，正文条目内「按 [xx]」指针是执行路由，交付前按涉及主题读对应文件对应节作答，不以正文摘要替代全文。

架构决策先于实现：涉及跨模块、跨服务、跨团队、数据隔离或不可逆迁移的决策先写 ADR 再开工，能在单模块内解决的不上升为系统级决策。既有项目技术差异不自动触发改造，升级是独立决策。

## 职责定位

适用：系统形态判定（单体/按端/按域/微服务）、模块边界与依赖方向、服务边界与一致性方案、多租户与数据隔离设计、同步异步与集成模式选型、HLD 与固定格式 LLD、ADR 决策内容、架构评审与反模式检查。

不适用：需求分析与业务规则建模、团队技术栈基线与依赖准入、接口字段与错误码契约、数据库表与迁移实现细节、编码实现、部署与升级执行、文档排版与质量门、工程制图。对应去向见「边界」。

## 触发契约

frontmatter 的 `description` 是路由唯一真源。触发场景：用户要求定系统架构、定服务边界、定一致性方案、写架构决策（ADR）、做形态判定、评审架构方案或架构整改。需求事实与验收口径归 mv-requirements-engineering；技术栈基线与依赖准入归 mv-engineering-governance；正式文档结构、文风与质量门归 mv-technical-documentation；接口/事件契约细节归 mv-integration-engineering；升级与迁移执行归 mv-software-evolution。

## 输入契约

### 开始前确认

开始前核对：业务目标与核心用例、预期规模（用户量、数据量、峰值）、可用性与恢复目标（RTO/RPO）、合规与数据敏感级别、团队规模与发布节奏、既有系统与外部集成边界。当前工作项的关键业务规则、验收或方案有歧义时列出来源和影响并询问有权确认的角色；仅暂停依赖该决策的设计与实现，继续不依赖它的工作。其他未知记录假设及验证方式，不默认微服务、多租户或消息队列。

| 任务 | 必需输入 | 缺失处理 |
| --- | --- | --- |
| 架构决策 / HLD | 已确认业务目标与核心用例、需求/验收编号、规模与峰值、RTO/RPO、合规与数据敏感级别、团队规模与发布节奏、既有系统与外部边界、技术基线 | 未知项写 `TBD` 或 `Open Question` 并标影响范围与待确认角色；阻塞决策的输入缺失时暂停依赖该决策的部分，其余设计继续 |
| 固定格式 LLD | 关联需求/验收编号、关联 HLD 模块、接口/数据库契约指针、既有代码/配置/测试 | 缺失输入标缺口与影响；与来源冲突时记录双方与来源，不自行裁决；未定接口契约指向 mv-integration-engineering，表与迁移指向 mv-database-engineering |
| ADR | 决策对象、背景与约束、备选方案、影响面、回退或演进方式、关联需求/HLD/LLD | 无真实备选时写明约束；未知影响标 `Open Question`，不编造取舍依据 |
| 架构评审 | 待评审 HLD/LLD/ADR 或方案、评审范围、已确认需求与约束、证据（容量、故障、安全评审输入） | 缺证据的检查项写「未执行」；安全与代码类检查分别归 mv-security-engineering 与 mv-code-review，不冒充已完成 |

## 专业规范

### 术语

用户后台（Portal，如个人中心、客户工作台）和运营管理后台均为人员操作的前端界面，分别属于用户端和管理端；后端是提供接口、执行业务规则及访问数据的服务。讨论架构与交付时写明「用户后台」「运营管理后台」「用户端后端」或「管理端后端」，不以「后台」代称后端。后台任务、后台作业指非前台运行的任务，不属于上述界面术语。

### 关键规则

1. **默认形态按产品选择**：多数同时有管理端和用户端的项目，默认单仓、共用 `<project>-service` 与 `<project>-web`；面向 C 端消费者且同时有两端的产品，默认用户端和管理端的前端工程、后端入口及部署单元分离。仅有一个端时只建实际需要的端。两种形态均使用团队技术栈。
2. **例外与进一步拆分**：其他项目出现独立团队、独立发布、伸缩、网络或数据合规边界时可按端拆分；C 端产品若两端实际共用发布与部署，且项目明确接受共用入口的影响，可记录理由后共用。按业务域拆服务还须评估数据所有权、分布式事务、网络故障与运维成本；端入口分离不等于必须拆分域服务。
3. **身份域按用户人群划分**：先判「管理员与用户是不是同一人群」。多用户系统用户认证默认本地密码账号；OIDC 联邦按项目需求加配，加配前确认承载 IdP（企业既有 IdP、团队统一 IdP 或项目自建 Keycloak 等），未确认不开建 OIDC 通道。管理端用户与用户端用户分属不同人群（C 端/异人群双端：如内部员工与外部消费者）时默认分域承载：管理端接企业既有 IdP 或独立 realm，用户端走独立消费者身份域，各端登录页只接本域入口，账号表与会话互不互认；同一人群（同人群团队工具：部署者与同事/成员）合一个身份域、单登录入口、单 `users` 表，管理员是域内权限更高的用户，管理能力与业务能力由域内角色/权限区分（最小档固定 `role` 枚举，多角色或细粒度权限矩阵升同域 RBAC，不建独立管理账号域）；单管理员工具端单账号无角色体系。OIDC client 按登录入口注册：单入口单服务一个 client，管理能力与业务能力由域内角色/权限区分（固定二元特权用 `role` 枚举，权限细分用 RBAC；如 MeterSphere 型测试平台）；按端分离的每个入口各自注册 client，按 scope 区分授权边界。客户端隔离与会话互不互认的实现条款见 mv-backend-engineering spring-guide「认证配置」，三种形态的账号、授权与种子条款见 mv-backend-engineering java-guide「角色与权限」。
4. **边界与数据所有权**：每个业务能力及数据有唯一所有者，用户端和管理端调用同一权威业务实现，不按端复制业务规则或各自维护同一份数据。独立域服务跨边界只经接口或事件，不直接读对方表；两个入口共用同一实体模块时由该模块统一管理数据访问。公共设施放 common，跨服务与跨项目契约放 api 模块。
5. **依赖方向单向**：接入层 → Service 层 → 基础设施；Service 层不反向依赖接入层，不依赖具体框架的 Web 组件；跨层调用与循环依赖视为架构缺陷。
6. **同步默认，异步按需**：请求-响应能表达且满足需求时延要求时用同步；出现解耦、削峰、跨团队异步或长流程四类诉求之一才引入消息队列。异步链路必须设计幂等、重试、死信与可观测性。
7. **一致性显式化**：单库本地事务优先；跨服务一致性用 Outbox、Saga 或对账，不默认引入分布式事务；写明业务可接受的延迟与失败补偿方式。
8. **外部集成走防腐层**：第三方 SDK、协议与数据模型不直接渗透到 Service 层；在边界处转换成本方模型，统一超时、重试、熔断、限流与验签。
9. **多租户默认关闭**：确有多个客户共享一套部署时，按合规与规模选择隔离模型（独立库、独立 schema、共享表 tenant_id）；所有查询强制租户过滤，唯一约束含租户，跨租户管理走单独授权。
10. **非功能约束进设计**：容量、可用性、恢复目标、可观测性、成本与数据保留在方案阶段明确；关键指标不能等到运维阶段补。
11. **演进可回退**：接口与数据结构按 expand–contract 演进，先兼容后收紧；大改拆分批次，每批可独立发布与回滚；不一次性大爆炸重构。
12. **决策留痕**：影响面跨模块、不可逆或存在多个可行备选的决策写 ADR；ADR 记录背景、决策、备选、影响与回滚，不记录讨论过程。
13. **评审看失败模式**：架构评审不只画组件图，逐项检查边界是否清楚、依赖是否单向、数据是否归属明确、失败与重试是否可收敛、权限与租户是否隔离、观测与回滚是否具备。
14. **值域形态按扩展驱动方定**：值域由谁驱动扩展决定存储形态——用户操作即可新增值（数据驱动）建真表加真外键；新增值必须发版（代码驱动）用枚举。判定三问：新增一个值需不需要改代码（新平台要写适配器即需要）；一行只插入、无代码配合能否干活（死行为不能，插入即生效为能）；行有没有自身属性要挂（只有 code 一个事实为没有）。前两问定性，第三问只决定封闭值域的升级时机，不改变定性。封闭值域落库形态：无运行时数据引用用枚举加 CHECK 约束；被运行时行真外键引用（权限点、菜单）用版本化种子表且运行时只管授予关系；属性膨胀后由枚举升级为表。枚举不能作外键目标，被运行时行引用的封闭集合不得用枚举承载。开放值域建真表加真外键供业务行引用，不建无引用的字典表；开放值域取值与展示名经该值域的列表或字典接口按请求 locale 返回，消费形态与实体 list 接口一致。代码承载形态见 mv-backend-engineering java-guide「枚举与类型安全」。

用户后台和运营管理后台是前端界面，后端是提供接口和业务能力的服务，术语与边界见本节「术语」。用户端公开网页与 Portal 可共用 Web 工程并区分布局、路由与权限；有独立发布或技术需求时可拆分工程，均按 Web 基线落位，工程初始化归 mv-project-bootstrap。

## 执行步骤

1. 确认任务模式（决策/HLD、固定格式 LLD、ADR、架构评审）与输入；按输入契约列出缺口、假设与冲突来源，阻塞决策的输入缺失时只暂停相关分支。
2. 应用「关键规则」与 `references/decision-guide.md` 做形态、同步/异步、一致性、多租户与数据边界判定；命中跨模块、不可逆或多备选决策时先写 ADR 再展开设计。
3. 按 `references/design-templates.md` 填写技术内容：HLD 写六项内容，LLD 按固定八节逐项填写并引用接口/数据库契约指针，ADR 记录背景、决策、备选、影响与回退；未确认项标 `TBD`/`Open Question`，缺失字段写「不适用：<依据>」。
4. 按 `references/review-checklist.md` 组织评审：逐项给出通过 / 有风险 / 不通过，记录风险（影响/概率/整改期限/责任人）、开放问题与需回填 HLD/LLD/ADR 的约束清单；未执行检查写「未执行」。
5. 运行 `scripts/check_design_artifacts.py` 校验产物结构并处理 FAIL；将接口契约细节交 mv-integration-engineering、数据库设计交 mv-database-engineering、安全评审交 mv-security-engineering、文档排版与质量门交 mv-technical-documentation、工程制图交 mv-diagram-authoring。
6. 按「输出契约」交付并写明未执行检查、阻塞项与交接去向。

## 脚本与确定性检查

`SKILL_ROOT` 必须显式设为本次加载的 skill 目录，不能假设环境已提供；脚本路径恒加引号，工作目录保持为用户项目。

```bash
SKILL_ROOT="/实际绝对路径/mv-architecture-design"
python3 "$SKILL_ROOT/scripts/check_design_artifacts.py" docs/hld-order.md
python3 "$SKILL_ROOT/scripts/check_design_artifacts.py" docs/lld-order.md
python3 "$SKILL_ROOT/scripts/check_design_artifacts.py" docs/adr-001-order-boundary.md
```

`scripts/check_design_artifacts.py` 零依赖只读：校验 HLD 六项内容、固定格式 LLD 八节与需求/验收关联、ADR 必填节、空章节、标题层级跳级、围栏与模板占位残留；退出码 0=PASS、1=存在违例、2=用法或读取错误（BLOCKED）。语义判据（边界正确性、取舍质量、失败模式覆盖）由评审清单与架构评审承载。

## 输出契约

架构方案产出：HLD、固定格式 LLD、简版 ADR（一项决策一份）、架构评审记录（结论、风险、开放问题、责任人）与需要回填到 HLD/LLD 的约束清单；内容结构与必填字段见 [设计产物](references/design-artifacts.md)，可直接填写的技术内容骨架见 [设计模板](references/design-templates.md)。HLD 写清模块边界、依赖方向、集成一致性、数据与安全、部署与演进；LLD 按固定章节表填写并引用接口/数据库契约；ADR 记录背景、决策、备选、影响与回退。文档排版与通用质量门归 mv-technical-documentation，工程制图归 mv-diagram-authoring；本 skill 负责架构内容与决策判据。未确认的规模、合规与集成细节标 `TBD` 或 `Open Question`，不编造取值。

| 产物 | 位置与命名 | 最小必填内容 |
| --- | --- | --- |
| HLD | 项目文档位置，命名按 mv-technical-documentation `hld-<系统>.md` | 目标与约束、模块与职责、依赖与边界、集成与一致性、数据与安全、部署与演进 |
| 固定格式 LLD | 项目文档位置，`lld-<模块>.md` | 固定八节与各自字段；接口/数据库契约指针；需求与验收映射；缺字段写「不适用：<依据>」；就绪状态与阻塞项一致 |
| ADR | 项目 `docs/`，`adr-<编号>-<主题>.md` | 背景与约束、决策、备选方案与比较、后果与影响、回退或演进方式、关联需求/HLD/LLD；不记录讨论过程 |
| 架构评审记录 | 评审记录或交付说明 | 结论、风险清单（影响/概率/整改期限/责任人）、开放问题、需回填条目、未执行检查 |
| 约束清单 | 交付说明或回填到 HLD/LLD | 需回填的约束、决策与待确认项，明确责任人/待指定 |

## 质量验收

- 完成：产物结构符合 `design-artifacts.md` 与 `design-templates.md`；`check_design_artifacts.py` 退出码 0 且输出 `PASS`；HLD 每个模块在 LLD 中有对应设计或被标记不由本批覆盖；每个 LLD 关联至少一条需求/验收；基于 `review-checklist.md` 完成评审并记录结论、风险与开放问题；未确认项标 `TBD`/`Open Question`；无模板占位残留。
- 失败：脚本退出码 1、固定章节缺失或为空、LLD 未关联需求/验收、存在「阻塞项未解决却标就绪」或未执行检查写成通过、未记录 ADR 却开工跨模块/不可逆决策即失败；修复后重跑，不把说明当修复。
- 阻断：缺少脚本、Python 解释器或关键决策输入（业务目标、规模、合规、集成边界等）时，受影响部分记为 BLOCKED 或 `TBD`/`Open Question` 并写明缺失项、影响与解除条件；安全或代码类前置检查未完成时不得声称已通过，交对应 skill。
- 警告、SKIP、未执行检查与评审清单未执行项均不视为通过；验证结果如实记录。

## 边界

- 需求分析、业务规则与验收建模归 mv-requirements-engineering；本 skill 消费其确认结果做结构与形态决策。
- 团队技术栈基线表、依赖引入与升级政策、版本号契约归 mv-engineering-governance；选型偏离按其流程产出简版 ADR，本 skill 只承载架构决策判据。
- PRD/HLD/LLD/RFC 的文档结构、文风与质量门归 mv-technical-documentation；工程制图与配图归 mv-diagram-authoring。
- 集成通信契约（包络、错误码公式、幂等键、消息体）归 mv-integration-engineering；本 skill 定集成模式与边界，不重定义契约。
- 跨专业业务开发协同与实现交付归 mv-application-development；代码实现与测试分别归 mv-backend-engineering / mv-frontend-engineering / mv-testing-engineering。
- 既有项目的模板/基线升级、兼容迁移与回退流程归 mv-software-evolution；架构决策记录其约束并在迁移方案中核对边界，不复制升级流程条款。
- 唯一真源：形态与一致性判定在 `references/decision-guide.md`，集成与失败模式在 `references/integration-patterns.md`，评审判据在 `references/review-checklist.md`，产物内容结构在 `references/design-artifacts.md`，可填写骨架在 `references/design-templates.md`。本 skill 不复制集成契约、数据库细节或文档格式条款。

规则冲突优先级：用户明确需求 → 本规范 → 工具默认行为。

## 参考

按需读取，不全文加载——参考文件是判据与做法的真源，交付前按涉及主题读对应文件对应节作答，不以正文摘要替代：

- [references/decision-guide.md](references/decision-guide.md) — 系统形态、同步/异步、一致性、多租户与数据边界的判定表。
- [references/integration-patterns.md](references/integration-patterns.md) — 防腐层、Outbox、Saga、幂等、超时重试熔断限流的适用条件。
- [references/review-checklist.md](references/review-checklist.md) — 架构评审清单与常见失败模式。
- [references/design-artifacts.md](references/design-artifacts.md) — HLD、固定格式 LLD 与 ADR 的内容结构与必填字段。
- [references/design-templates.md](references/design-templates.md) — HLD 六项、固定格式 LLD 八节、ADR 技术内容与评审记录的可填写模板。
- `scripts/check_design_artifacts.py` — 校验 HLD/LLD/ADR 章节、空章节、占位残留与追溯的零依赖脚本。
