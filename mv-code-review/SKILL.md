---
name: mv-code-review
description: 审查代码变更、提交、分支差异或 PR 时使用：独立只读审查，按对应专业规范核对正确性、契约、数据库迁移、安全、测试与可维护性，按 BLOCKER/MAJOR/MINOR/NIT 分级，给出阻断判定、证据与修复复验要求。用户说审查代码、review 这批改动、看看有没有阻断问题、复审修复结果、检查是否可合并即触发；用户要求直接修复代码、补测试以完成修复时归 mv-application-development 或原开发专业 Skill，不因提及审查触发本 skill。纯测试用例编写归 mv-testing-engineering，安全威胁建模与安全评审归 mv-security-engineering，架构方案评审归 mv-architecture-design；实现修复归原开发专业 Skill。
---

# 代码审查

面向代码变更的独立只读审查：确定审查范围与适用专业规范，检查变更及其上下文、测试与执行证据，按固定严重级别给出问题、阻断判定与复验要求。本 Skill 不修改代码、不提交、不推送、不发布、不部署，也不重新定义编码、设计、安全或测试专业标准；标准真源归对应专业 Skill。

优先级：用户明确审查范围与项目已确认规范 / ADR → 对应专业规范真源 → 本审查流程。审查结论以代码、差异、命令输出和可复现证据为依据，不以作者说明或期望代替事实。

## 职责与适用

适用：提交前自查、PR 评审、分支对比、修复复验、合并前阻断判定与交付前独立审查。

不适用：代码修改与修复（归原开发专业 Skill 或 mv-application-development）；测试用例编写与证据账本设计（归 mv-testing-engineering）；威胁建模、数据分级与整体安全评审（归 mv-security-engineering）；架构方案评审（归 mv-architecture-design）；触发与发布执行（归 mv-git-publisher、mv-delivery-engineering）。

## SKILL_ROOT 与报告机检

`SKILL_ROOT` 指向本 skill 目录，Agent 不保证自动提供，使用前显式赋值（如 `SKILL_ROOT="<本 skill 目录绝对路径>"`），从加载的 SKILL.md 定位；展开后的路径恒加引号；工作目录保持为被审项目，不切换到 skill 目录。

审查报告落盘后执行：

```bash
python3 "${SKILL_ROOT}/scripts/check_review_report.py" <报告路径>
```

退出码：0 = 报告结构与阻断判定一致；1 = 存在违例（逐条输出 `[RRn]` 违例到 stdout，修正报告后重跑）；2 = 用法错误、报告缺失或不可读（错误输出到 stderr）。缺 Python 或脚本不可用时标 BLOCKED 并如实报告，不以人工通读宣称机检通过；机检只证明报告字段与判定一致，不替代专业判据。

## 输入契约

必需要素：

1. 审查对象与基线：目标分支、基线提交 SHA、变更文件列表、工作区未提交状态、PR/工单上下文；复审时附原报告编号与本次修复范围。
2. 适用专业面：后端、前端、设计、数据库迁移、接口契约、测试、交付配置、安全面，按实际变更列出。
3. 既有执行证据：构建、单测、API/集成、业务 E2E、机检命令、退出码与结果标记行或报告位置。
4. 约束与授权：项目已确认规范 / ADR、只读命令执行边界、不可触碰的生产或外部系统。

缺失处理：审查基线或范围缺失时停止并向用户确认，不以最近改动猜测；业务背景不完整时按代码与差异继续并把业务影响列为待确认；已有执行证据缺失时列为待补验证，不假定通过；必需工具或环境缺失时在报告末节标 BLOCKED，不把未执行写成通过。

## 执行步骤

1. **只读收集**：读取差异、相关完整文件、调用方、配置与迁移；核对变更是否夹带无关文件、临时实现、硬编码凭据、未经授权的生成物或公共代码副本；范围外问题单列「既有问题」，不混入本次阻断项。
2. **确认专业范围与真源**：按变更面加载对应专业参考：后端按 mv-backend-engineering（含公共依赖消费与数据库/接口契约实现）、前端按 mv-frontend-engineering（含组件、应用壳、请求层与幂等键生命周期）、设计按 mv-design-system、契约按 mv-integration-engineering、数据库按 mv-database-engineering、测试按 mv-testing-engineering、交付配置按 mv-delivery-engineering、安全底线按 mv-security-engineering。按需阅读真源，不在报告中复制整段规范。
3. **核对与复现**：只读运行或核对已有静态机检、编译/测试命令及其退出码；需要修改代码才能验证的假设标为待验证并给出验证步骤，不臆断为缺陷。安全与凭据观察项按 [安全与凭据检查](references/security-credential-checks.md) 逐项过；安全政策、威胁建模与漏洞处置引用 mv-security-engineering 真源。文档与实现一致性按 mv-technical-documentation quality-rules「与实现双向同步」核对：现状句失效未消除、目标句冒充已实现、已批准目标变更未实施且未登记缺口，按严重级别与阻断门定级。
4. **分级与阻断判定**：按 [严重级别与阻断门](references/severity-and-gates.md) 编号、定级、附证据（文件路径与行号/差异片段/命令输出）；存在 BLOCKER 或未关闭 MAJOR 即判阻断，不因其他项通过抵消。
5. **输出并机检报告**：按 [审查报告模板](references/report-template.md) 落盘结论、问题清单、已验证检查、复验记录、未执行/阻塞项；运行 `check_review_report.py` 取得退出码 0；违例逐条修正报告后重跑。
6. **复验**：收到修复后按原问题编号复核修复内容与受影响验证，记录复验命令、退出码与结果标记；新引入问题按同一流程重新编号分级并重跑报告机检；未复跑项保持未关闭。

## 硬约束

- **只读审查**：不修改项目文件、不写暂存区、不提交、不推送、不创建 PR、不发布或部署；需要修复时交由原开发专业 Skill 或用户执行。
- **专业标准单一真源**：问题判据引用对应专业 Skill 的真源条款与位置；不在本 Skill 另立编码、设计、安全或测试条款。
- **证据化结论**：每个问题附可定位证据、影响与触发场景；无法复现或缺少证据的观察标为待验证，不冒充阻断。
- **严重级别固定**：使用 BLOCKER / MAJOR / MINOR / NIT 四级，阻断判定与复验条件按严重级别参考执行，不自行降低级别规避阻断；BLOCKER/MAJOR 不允许标记不修复。
- **外部动作与凭据**：不读取、打印或提交秘密；不执行未授权的外部网络、发布、部署、数据库或生产操作；命令可能写入构建产物或数据库时引用已有证据或请求授权。
- **警告不算通过**：必需检查存在警告、未执行、跳过或工具缺失时不记为通过；缺失工具标 BLOCKED 并写明影响范围。

## 输出契约

交付审查报告一份（Markdown，按 [审查报告模板](references/report-template.md)）与报告机检退出码/结果标记：审查范围与基线、结论（通过 / 阻断 / 需复验）、分级问题清单（编号、级别、位置、问题与影响、证据/复现、专业真源、状态）、已验证命令与结果、未执行项与阻塞原因、复验记录与结论。未执行的检查写「未执行」，无法验证项写「待验证」，存在未关闭 BLOCKER/MAJOR 不写通过。

## 质量验收

完成条件：报告章节与必填字段机检退出码 0；每个问题有位置、证据与专业真源；结论与问题级别/状态一致；所有已关闭问题有复验记录且复验结论为已关闭；已验证检查记录命令、显式退出码与结果标记行。

失败条件：存在未关闭 BLOCKER/MAJOR 却写通过；问题缺证据或真源；复验记录引用不存在或未关闭的问题；必需验证未执行却写通过。存在上述任一即按失败交付并列为阻断项。

阻断条件：缺审查基线或范围、必需工具缺失导致报告无法机检、必需验证无法执行且属于阻断门时标 BLOCKED，不宣称通过；严重级别不得因时间压力降级。

## 协作边界

跨 skill 边界：编码与实现规范归 mv-backend-engineering、mv-frontend-engineering、mv-design-system、mv-database-engineering、mv-integration-engineering 与 mv-testing-engineering；安全政策、威胁建模与漏洞处置归 mv-security-engineering，本 Skill 仅引用其真源并执行审查观察清单；架构方案评审归 mv-architecture-design；交付与发布契约归 mv-delivery-engineering；修复执行归原开发专业 Skill 或 mv-application-development；本 Skill 只做独立审查、判定与报告。

## 参考

按需读取，不全文加载：

- [references/review-protocol.md](references/review-protocol.md) — 只读审查输入契约、顺序、证据要求与边界。
- [references/severity-and-gates.md](references/severity-and-gates.md) — 问题严重级别定义、阻断判定与复验门。
- [references/security-credential-checks.md](references/security-credential-checks.md) — 凭据、权限、幂等/会话、模板边界与 fail-closed 审查观察项。
- [references/report-template.md](references/report-template.md) — 与机检字段一致的审查报告与复验记录模板。
