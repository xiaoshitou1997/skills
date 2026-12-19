---
name: mv-application-development
description: 收到完整业务功能需求并需要完成代码、测试与可审查结果时使用：从自然语言业务需求自动识别涉及的专业范围，按需协同需求与架构规范、Java 后端、React 前端、数据库与接口契约、设计体系、测试与代码审查，完成最小必要代码修改与本地验证。用户说开发这个功能、实现这个需求、端到端做完这个业务、给现有系统加一个模块即触发。纯需求分析归 mv-requirements-engineering，纯架构设计归 mv-architecture-design，纯后端实现归 mv-backend-engineering，纯前端实现归 mv-frontend-engineering，独立只读代码审查归 mv-code-review；只写单一专业面的代码（如只写仓储层与事务代码、不改前端和其他专业内容）归对应专业 Skill，不触发本 skill，即使用户提到业务功能或实现；本 skill 只在跨多个专业面的端到端业务功能开发时触发。外部推送、发布、部署需独立授权。
---

# 跨专业应用开发协同

面向完整业务开发任务：从业务需求出发，确定本次必须遵守的专业规范与需要改动的工程范围，按需调用对应专业 Skill 与版本化公共资产，完成实现、测试、审查与本地验证证据。本 Skill 只负责跨专业业务开发的范围识别、任务协同与交付证据，不重新定义需求、架构、后端、前端、设计、数据库、接口、测试或审查专业标准，不建设流程调度器、会话管理器或运行时编排平台。

优先级：用户明确需求与项目已确认规范 / ADR → 本次涉及的专业规范与项目基线 → 框架默认惯例。专业标准冲突按各自 Skill 的优先级与真源处理，不在本 Skill 内另立或复制第二套标准。

## 职责与适用

适用：同时跨越两个及以上专业面的业务开发任务（如需求补充 + 后端 + 前端 + 契约 + 测试 + 审查），由本 Skill 识别最小专业集合、组织顺序、汇总任务级证据与停点。

不适用：单一专业面任务直接由对应专业 Skill 承担，本 Skill 不抢占、不包装、不强制串联；外部提交/推送/发布/部署执行归 mv-git-publisher 与 mv-delivery-engineering，本 Skill 只识别需独立授权的动作并在未授权时停止；既有项目升级迁移归 mv-software-evolution。

## 输入契约

开工前确认必需要素，记录到 [任务输入与拆分模板](references/task-intake-template.md)：

1. 项目根、当前分支、基线提交与工作区未提交改动；存量项目按 mv-requirements-engineering 的 project-context 读取现状，不把现有代码行为自动当作新需求。
2. 业务目标、可观察结果、范围边界与验收口径；缺少关键业务规则或验收时，按 mv-requirements-engineering 补齐或列出待确认项，暂停依赖该口径的实现。
3. 项目技术基线、构建与测试入口、可用验证环境与依赖；需要文档化拓扑或环境信息时向用户确认。
4. 公共资产与模板来源：按 mv-engineering-governance 的 references/enterprise-assets.md 核对资产坐标、版本与候选/正式状态，不手抄版本表、不复制公共运行时代码。
5. 是否涉及架构边界、数据模型、接口契约、权限或安全敏感面；涉及多个模块、不可逆迁移或数据隔离时先按 mv-architecture-design 决策。
6. 操作授权边界：本地修改与本地验证的允许范围；提交、推送、制品发布、部署、远端变更与删除等外部操作须独立授权。

缺失处理：关键业务目标、范围、验收口径或项目根缺失时停止并列出待确认问题，不编造需求或路径；单个非阻塞信息缺失时记录假设与待确认角色并继续不依赖它的部分；纯专业任务按 [任务输入与拆分模板](references/task-intake-template.md) 的判定直接转交对应专业 Skill，不在本 Skill 内串联多余专业面；必需环境/工具缺失时把受影响验证标 BLOCKED 并继续不依赖该环境的工作。

## 最小实施路径与探测停止

1. **探测一次定论**：开工读取项目根、构建/测试入口与现有文件；对每种构建工具最多运行一次基线编译或依赖检查并记录退出码。基线结果明确后停止扫描系统缓存、不切换 WSL 或其他壳、不下载 JDK/Maven/依赖或公共资产；环境缺口交 mv-toolchain-manager 或标 BLOCKED，继续不依赖该环境的代码、迁移、测试与文档工作。
2. **先调用专业 Skill 再实施**：按最小专业集合逐项通过 Skill 工具加载对应专业 Skill，不能以阅读若干 references 代替专业协作；每个涉及专业面的产物直接落入项目：需求/验收记录、架构边界或 ADR、数据库迁移、后端代码与配置、前端页面/服务/文案、测试代码、审查报告与交付说明。
3. **最小垂直切片先落盘**：先完成一条可验证业务路径（请求入口→服务/事务→数据迁移→前端交互→测试）并写入项目，再补充外围分支；不得只做环境探测、规划或读规范而不产生项目文件变更。
4. **交付完成条件**：结束前必须落盘变更文件、测试代码、`docs/delivery-report.md`（含专业 Skill 调用记录、实际命令/退出码/未执行与 BLOCKED 项、审查结论）；阻塞项如实标注，不以环境受限为由省略可完成的代码与文档，临近回合上限优先完成最小切片与交付说明。

## 工作流程

1. **识别最小专业集合**：把任务拆成需求规则、架构边界、后端实现、前端实现、设计/交互、数据库/迁移、接口契约、安全、测试与审查等专业面，只加载本次实际涉及的专业 Skill 与参考文件；不机械调用全部 Skill。识别依据、未涉及项与转交记录写入任务证据，参考 [协作矩阵](references/collaboration-matrix.md)。
2. **建立任务基线**：按 [开发工作流](references/development-workflow.md) 记录输入、影响文件范围、公共资产引用、验证入口与停止条件；范围外的既有问题单独记录，不顺手改造无关文件。
3. **需求与架构前置**：业务规则、状态机与验收条件由 mv-requirements-engineering 负责；模块边界、HLD/LLD、ADR 与一致性方案由 mv-architecture-design 负责。两项在本任务构成前置决策时先取得结论，不把未确认决策写成代码事实。
4. **按端实现**：后端实现遵守 mv-backend-engineering（包括公共依赖消费、数据库与接口契约实现）；前端实现遵守 mv-frontend-engineering（包括公开组件、应用壳、请求层与幂等键生命周期）；页面与组件视觉按 mv-design-system；数据库迁移按 mv-database-engineering；接口包络/错误码/幂等/REST 契约按 mv-integration-engineering；安全底线按 mv-security-engineering。专业 Skill 的条款正文不由本 Skill 重述。
5. **测试与本地验证**：按 mv-testing-engineering 选择适用测试层级，运行单元、API 与实际业务 E2E 中适用的部分；记录命令、退出码、结果标记行与未执行原因，不以构建成功或健康检查代替业务验收。
6. **审查与复验**：完成实现后按 mv-code-review 进行独立只读审查（或由同一任务按审查清单执行并保留报告），报告按审查模板落盘并通过报告机检；阻断问题修复后重新运行受影响验证，未修复或未执行项如实列出。
7. **交付与停止点**：输出变更文件、公共资产引用证据、实现/测试/审查证据、未决事项与后续处理项。提交、推送、制品发布、部署及其他外部操作须按 mv-git-publisher、mv-delivery-engineering 与用户单独授权执行，本 Skill 不自行发起。

## 按需消费边界

- 纯需求分析、纯架构设计、纯后端实现、纯前端实现、纯测试或独立代码审查由用户直接触发对应专业 Skill，本 Skill 不抢占触发，也不要求用户手动加载其他 Skill 才能使用某个专业 Skill。
- 跨专业任务中，专业 Skill 可以独立调用，也可由本 Skill 自动协同调用；专业规范有歧义时回读该专业真源，不以本 Skill 摘要替代。
- 不增加独立调度器、会话管理器或运行时编排平台；协同通过任务步骤与专业 Skill 的既有入口完成。

## 硬约束

- **单一规范真源**：不复制、摘要替代或改写需求、架构、编码、设计、数据库、接口、测试与审查专业条款；只引用对应 Skill 与参考文件。
- **按任务最小范围消费**：仅加载实际涉及的专业规范与文件，不要求每个任务调用全部 Skill。
- **公共资产版本化**：公共资产坐标、版本与候选/正式状态只取自 mv-engineering-governance 的 references/enterprise-assets.md 与仓库 `foundation/` 真源；未正式发行前标注「本地候选」，不在业务项目复制公共运行时源码。
- **最小必要修改**：只修改完成本次需求所需的文件；无关重构、格式化与依赖升级不随任务夹带。
- **真实证据**：测试与检查以真实命令退出码和结果标记行为准；未执行、被阻塞或环境缺失必须如实记录，不伪造通过；警告与跳过不算通过，缺失必需工具标 BLOCKED。
- **外部动作独立授权**：提交、推送、制品发布、部署、远端变更与删除等外部操作未获明确授权不得执行。

## 确定性工具

本 Skill 不另建独立检查器或任务运行器；确定性验证复用项目既有入口与对应专业 Skill 脚本：后端 `mv-backend-engineering/scripts/backend-checks/run_checks.py <项目根>`、前端 `mv-backend-engineering/scripts/backend-checks/check_frontend.py <前端根>`、设计消费 `mv-design-system/scripts/check_design_usage.py <前端根>`、交付编排 `mv-delivery-engineering/scripts/check_compose.py <编排文件>`、审查报告 `mv-code-review/scripts/check_review_report.py <报告>`；测试命令取项目构建文件与测试配置声明的入口。任一必需工具缺失或无执行环境时在证据中标 BLOCKED，写明缺失项与影响范围，不以人工说明替代退出码。

## 输出契约

交付任务证据一份，至少包含：任务范围与涉及的专业 Skill 列表（含未涉及领域依据与纯专业转交记录）、变更文件清单与改动目的、公共资产引用（只引用版本真源）、逐项验证证据（命令、工作目录、退出码、结果标记行/报告位置、状态）、审查报告位置与复验结果、未决事项与需独立授权的外部动作清单。状态取值只用 通过 / 失败 / 跳过 / 未执行 / BLOCKED；未执行项标「未执行」，被阻塞项标「BLOCKED」，不写成通过。格式按 [任务证据](references/task-evidence.md)。

## 质量验收与停止条件

完成条件：需求/验收来源已记录且未确认项显式列出；涉及模块均在对应专业真源下完成实现与验证；最小必要修改且无无关夹带；测试与检查以显式退出码和结果标记判定通过；审查报告机检退出码 0 且无未关闭 BLOCKER/MAJOR；公共资产引用与版本真源一致；未决事项与外部授权清单完整。

失败条件：存在失败测试或未通过检查；审查存在未关闭 BLOCKER/MAJOR；公共资产源码被复制或版本来源不明；超出范围改动夹带；将未执行/警告/跳过写成通过。任一命中即按未完成交付并列出待修复项。

阻断条件：缺少项目根、关键业务目标、验收口径或必需授权；必需测试/检查工具、环境或数据库缺失；业务决策未确认阻塞实现。命中时标 BLOCKED 并停止依赖该条件的工作，继续不依赖该条件的独立工作，不宣称任务完成。

## 工件模板

- [任务输入与拆分模板](references/task-intake-template.md) — 任务输入表、纯专业任务判定、拆分与改动范围、交接记录。
- [任务证据](references/task-evidence.md) — 交付证据结构、状态取值与停点规则。
- [开发工作流](references/development-workflow.md) — 跨专业任务的组织顺序、范围判定与停点。
- [协作矩阵](references/collaboration-matrix.md) — 任务类型与专业 Skill 的按需协同关系。

## 协作边界

跨 skill 边界：需求规则与验收归 mv-requirements-engineering；架构与 ADR 归 mv-architecture-design；后端编码归 mv-backend-engineering；前端编码归 mv-frontend-engineering；设计体系归 mv-design-system；数据库 schema 与迁移归 mv-database-engineering；接口与消息契约归 mv-integration-engineering；测试与证据口径归 mv-testing-engineering；独立代码审查归 mv-code-review；安全评审归 mv-security-engineering；构建交付归 mv-delivery-engineering；升级迁移归 mv-software-evolution。本 Skill 只做跨专业范围识别、按需协同与任务级证据汇总，不复制任何专业条款。

## 参考

按需读取，不全文加载：

- [references/task-intake-template.md](references/task-intake-template.md) — 任务输入、纯专业判定、拆分与交接模板。
- [references/development-workflow.md](references/development-workflow.md) — 业务功能开发工作流：范围识别、前置决策、实现、验证、审查与停点。
- [references/collaboration-matrix.md](references/collaboration-matrix.md) — 业务任务类型与专业 Skill 的按需协同矩阵、入口产物与边界。
- [references/task-evidence.md](references/task-evidence.md) — 应用开发任务证据格式与交付清单。
