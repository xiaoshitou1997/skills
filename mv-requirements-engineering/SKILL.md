---
name: mv-requirements-engineering
description: 需求与方案设计的需求子域：需求规格与需求分析、客户访谈材料梳理、业务流程与领域术语建模、业务规则与状态机定义、验收条件制定、需求评审与范围变更分析、存量项目上下文读取。用户说梳理业务、明确验收口径、整理需求、定验收标准、分析需求变更即触发。绘制业务流程图等图件归 mv-diagram-authoring，本 skill 只在梳理业务流程的规则、角色与状态时触发，不因出现业务流程或流程图字样触发；架构决策与形态判定归 mv-architecture-design；团队技术栈基线与依赖准入归 mv-engineering-governance；PRD/HLD/LLD/MOP 等文档结构归 mv-technical-documentation。
---


# 需求工程

面向 MV 团队自研系统的需求分析与变更评审：把业务约定落成可实现、可验证的需求与验收产物。行业规则以当前项目的来源与确认记录为准。references 是判据与做法真源，正文条目内「按 [xx]」指针是执行路由——交付前按涉及主题读对应文件对应节作答，不以正文摘要替代全文，不一致以 reference 为准。

## 职责定位

适用：需求规格与需求分析、客户访谈材料梳理、业务流程与领域术语建模、业务规则与状态机定义、验收条件制定、需求评审与范围变更分析、存量项目上下文读取；面向新系统、新功能、局部变更与存量接管。

不适用：架构决策与形态判定、团队技术栈基线与依赖准入、PRD/HLD/LLD/RFC/API/MOP 等文档结构、业务代码实现、测试执行、项目管理平台写入与业务审批。

## 触发契约

frontmatter 的 `description` 是路由唯一真源。触发场景：用户要求梳理业务、整理需求、明确验收口径或验收标准、定义业务规则/状态机、分析需求变更、读取存量项目上下文。仅需要正式文档排版与章节结构时归 mv-technical-documentation；需要架构形态、边界或一致性决策时归 mv-architecture-design；技术栈基线与依赖准入归 mv-engineering-governance；测试实现归 mv-testing-engineering。

## 作用与优先级

需求分析按变更规模裁剪：小变更补受影响的规则和验收即可，新系统或跨流程变更再建立完整上下文。优先级：用户明确需求和项目已确认约定 / ADR → 本规范 → 模板与生态默认；来源冲突显式列出，不将旧项目规则、通用行业经验或当前代码行为自动视为新需求。

## 输入契约

| 任务 | 必需输入 | 缺失处理 |
| --- | --- | --- |
| 新系统 / 跨流程变更 | 项目与范围、业务目标与问题、来源材料（访谈、工单、现状说明、既有文档）、约束与外部系统边界、确认角色 | 缺失或未确认内容标 `OPEN` 或 `ASSUMPTION`，列出来源与待确认角色；不编造规则、阈值或责任人 |
| 局部变更 | 变更需求、当前已确认需求/规则/状态/验收、受影响范围、变更原因 | 只分析受影响角色、旅程、状态与相邻交接；未覆盖范围显式记录 |
| 存量接管 | 项目入口说明、现有需求/契约/ADR/测试、可运行入口、数据模型与发布路径 | 文档、工单与代码冲突时分别标明「已确认要求」与「当前实现」并列差异；不按团队模板自动改造 |
| 需求变更评审 | 变更来源、原约定、新约定、业务原因、既有验收与交付范围 | 未确认新想法标为提议；范围、时间或成本影响未确认时如实记录，不承诺交付日期 |
| 背景数值与阈值 | 容量、性能、可用性、合规、保留期、SLA 的来源或确认记录 | 无来源数值列 `OPEN`，不套用其他项目或通用行业数值 |

前置：按 [项目上下文](references/project-context.md) 读取现有项目资料；现有代码只证明当前实现，不单独证明客户要求。

## 脚本与确定性工具

`SKILL_ROOT` 必须显式设为本次加载的 skill 目录，不能假设环境已提供；脚本路径恒加引号，工作目录保持为用户项目。

```bash
SKILL_ROOT="/实际绝对路径/mv-requirements-engineering"
python3 "$SKILL_ROOT/scripts/check_requirements_spec.py" docs/requirements-order.md
```

`scripts/check_requirements_spec.py` 零依赖只读，按 [需求规格与追溯模板](references/requirement-trace-template.md) 校验：必需章节、需求条目与验收条件列完整、无 `<...>` 占位残留、需求编号与验收编号唯一、每条需求有对应验收、需求与验收均出现在追溯映射、未决项类型为 `OPEN`/`ASSUMPTION`。退出码 0=PASS、1=存在违例、2=用法或读取错误（BLOCKED）。语义判定（规则正确性、冲突裁决、行业口径）仍由业务流程与评审承载。

## 需求分析

面向各项目的需求分析与变更评审，产出可实现、可验证的业务约定。行业规则以当前项目的来源与确认记录为准；正式文档结构见 mv-technical-documentation，技术架构与服务边界决策见 mv-architecture-design。

### 工作流程

1. 确定当前项目与任务范围：新建、存量接管、新功能或需求变更；按 [项目上下文](references/project-context.md) 读取现有项目资料，记录本次涉及的角色、系统、数据和约束。团队技术栈为默认方案，项目选型偏离按 mv-engineering-governance 技术栈基线处理。
2. 整理来源与状态：按 [业务规则](references/business-rules.md) 区分已确认、推断、假设与待确认，记录依据、影响及确认人或待确认角色。现有代码只能证明当前实现，不能单独证明客户要求。
3. 定义目标与范围：写清业务问题、可观察的成功判据、本期交付与排除项；列出业务方、使用方、验收方和外部系统责任边界。缺少具体人名时记待指定角色，不编造责任人。
4. 建立业务模型与状态机：按 [业务规则](references/business-rules.md) 从目标识别角色、旅程、能力、生命周期和业务用例，分析主流程、备选与异常路径并检查覆盖；状态表写明当前状态、事件、触发角色、守卫条件、下一状态、副作用与失败结果，初始/终态与非法迁移结果明确；候选角色与能力标明推断或待确认，不预设行业模型。可复制表结构见 [需求规格与追溯模板](references/requirement-trace-template.md)。
5. 定义验收条件并汇总需求规格：按 [验收与变更](references/acceptance-change.md) 将每条独立需求映射到输入、动作、可观察结果与证据；按 [需求规格](references/requirements-spec.md) 汇总范围、角色、业务规则、状态机、需求条目、验收条件、未决项与追溯映射；功能、安全、性能和恢复目标按实际风险补充。数值阈值需有来源或显式标为待确认。
6. 处理未决项：区分阻塞实现的业务决策与可继续的独立工作；金额计算、授权范围、状态终态等未决时先保留接口或草稿，不编造规则实现。非阻塞信息先标注并继续，不重复索取资料已有的答案。
7. 评审与交接：记录范围、规则、验收及未决项的确认状态；按影响转交架构、编码、安全与测试规范。需要正式 PRD 或评审稿时按 mv-technical-documentation 执行，流程图等配图按 mv-diagram-authoring 编排；只要求梳理需求时直接交付分析结果。
8. 交付前运行 `check_requirements_spec.py` 并处理 FAIL；按「输出契约」汇总产物、确认状态与未执行项。

## 输出契约

产出按任务规模裁剪：需求规格（适用时按 [requirements-spec](references/requirements-spec.md) 结构与 [requirement-trace-template.md](references/requirement-trace-template.md) 骨架）、业务概览、领域术语、能力与用例目录、旅程和生命周期、覆盖分析、需求条目、业务规则、状态机状态表、验收条件、来源与确认状态、假设与开放问题；变更任务追加影响范围和需要重新确认的验收项。沿用项目已有编号或工单标识，只为可独立交付或验收的需求新增标识，不另造平行台账。

| 任务 | 产物 | 最小必填内容 |
| --- | --- | --- |
| 新系统 / 跨流程 | 需求规格 + 业务建模 | 范围与目标、角色与术语、业务规则、流程与状态机、需求条目、验收条件、未决项与假设、追溯映射八节齐全；每项带来源与确认状态 |
| 局部变更 | 变更需求增量 | 受影响规则、状态、需求与验收的增量更新；受影响范围与未覆盖范围说明 |
| 需求变更 | 变更评审记录 | 来源、原约定、新约定、业务原因、影响角色/规则/状态/契约/存量数据、需重新确认验收、确认状态；未确认项标 OPEN |
| 确认与交接状态 | 交付说明 | 规则/验收/需求确认状态、阻塞与非阻塞未决项、转交架构/测试/设计的去向 |

## 质量验收

- 完成：需求规格按模板八节齐全；每条需求至少有一条可观察、可判定的验收条件并在追溯映射中同时出现需求与验收；状态机含初始/终态与非法迁移结果；业务规则与数值阈值有来源或标 OPEN；冲突已列出并由有权角色裁决或标 OPEN；`check_requirements_spec.py` 退出码 0 且输出 `PASS`。
- 失败：`check_requirements_spec.py` 退出码 1、需求无验收、无来源规则写成已确认、验收仅验证页面可打开/HTTP 200/容器健康、状态迁移不完整或占位符残留即失败；按违例清单修订后重跑，不把说明当修复。
- 阻断：缺少脚本、Python 解释器或关键来源材料导致规则/验收无法确认时，受影响条目记为 BLOCKED/`OPEN` 并写明缺失项与解除条件；阻塞实现的业务决策未决时只阻塞依赖该决策的分支，其余独立工作继续；未获确认前不得标为 CONFIRMED。
- 警告、SKIP、未执行检查与脚本未运行均不视为通过；验证结果如实记录。

## 硬约束

- **业务规则须能追溯到当前项目来源或明确确认；示例与假设不写成已确认需求。**
- **规则冲突列明来源、差异与影响，由有权确认需求的角色裁决，不静默选取其一。**
- 验收覆盖业务结果与关键失败路径；页面可打开、HTTP 200、容器健康均不能代替业务验收。
- 法规、资质、数据保留期、性能阈值与 SLA 先核对项目适用范围及依据，不给所有行业套用同一数值或宣称合规。
- 需求确认、测试通过与上线批准分别记录；产出文档不代表获得业务确认或发布授权。

## 边界

- 架构决策、形态判定、一致性与集成方案归 mv-architecture-design；团队技术栈基线、依赖引入与升级政策归 mv-engineering-governance。
- PRD/HLD/LLD/RFC/API 文档与 MOP 的结构、文风与质量门归 mv-technical-documentation；本域产出的需求事实是其输入，本 skill 不复制文档格式条款。
- 业务代码写法归 mv-backend-engineering 与 mv-frontend-engineering，测试写法归 mv-testing-engineering；跨专业业务开发的协同与任务证据归 mv-application-development；工程制图与配图归 mv-diagram-authoring。
- 本域确定需要验证的业务行为，不执行项目管理平台写入或代替业务方审批。
- 唯一真源：需求规格结构与质量判据在 `references/requirements-spec.md`，业务规则与状态建模在 `references/business-rules.md`，验收与变更在 `references/acceptance-change.md`，项目上下文在 `references/project-context.md`，可填写模板在 `references/requirement-trace-template.md`。不另立平行需求台账。

规则冲突优先级：用户明确需求 → 本规范 → 工具默认行为。

## 参考

按需读取，不全文加载——参考文件是判据与做法的真源，正文条目内「按 [xx]」指针是执行路由，交付前按涉及主题读对应文件对应节作答，不以正文摘要替代：

- [references/project-context.md](references/project-context.md) — 项目上下文、来源优先级与既有项目接管。
- [references/business-rules.md](references/business-rules.md) — 术语、业务规则、流程与状态建模。
- [references/acceptance-change.md](references/acceptance-change.md) — 验收条件、追溯关系与需求变更评审。
- [references/requirements-spec.md](references/requirements-spec.md) — 需求规格结构、必填字段、状态机与追溯质量判据。
- [references/requirement-trace-template.md](references/requirement-trace-template.md) — 需求规格、规则、状态、验收、未决项、追溯与变更影响的可填写模板。
- `scripts/check_requirements_spec.py` — 按模板校验章节、编号唯一性、需求→验收→追溯覆盖与占位残留的零依赖脚本。
