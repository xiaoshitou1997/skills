---
name: mv-design-system
description: 制定或应用企业设计体系时使用：自主设计令牌语义层与项目覆盖、组件视觉契约、页面模式与页面级交互状态、布局与断点、浏览器兼容矩阵、Profile 形态差异（Admin/Portal）、UI 交付评审、视觉回归基线、AI 生成页面的契约约束。用户说定设计令牌、定组件契约、定页面模式、出 UI 评审、建视觉回归基线、对齐设计体系、按 Admin/Portal 形态定界面约定、审查页面是否合规设计体系即触发。画页面示意图、线框图、信息层级与模块分区图等图件交付归 mv-diagram-authoring，不因出现页面、信息层级或模块分区等词触发本 skill；组件与页面的业务代码写法、交互体验细则归 mv-frontend-engineering，测试写法归 mv-testing-engineering；品牌主色等视觉风格的产品决策由用户终审承担，本 skill 不代替设计输入。
---

# 设计体系标准（自主 Website UI Engineering Standard）

面向 MV 团队两形态（运营管理后台 Admin、用户后台 Portal）的企业统一设计体系：设计令牌语义层、组件视觉契约、页面模式与交互状态、形态 Profile、UI 质量门禁。references 是判据与做法真源，正文流程条目内「按 [xx]」指针是执行路由——定令牌、定契约、做评审前按涉及主题读对应文件对应节作答，不以正文摘要替代全文，不一致以 reference 为准。

公共设计资产（`@xiaoshitou1997/design-tokens`、`@xiaoshitou1997/mui-theme`、`@xiaoshitou1997/admin-kit`）的版本坐标、候选/正式状态与消费渠道统一见 mv-engineering-governance 的 references/enterprise-assets.md；React Web 基础组件统一使用 MUI（`@mui/material`），表格/日期/树/图标扩展使用 MUI X Community 四件，Admin 通用复合组件使用 `@xiaoshitou1997/admin-kit`，精确版本按 mv-engineering-governance 技术栈基线锁定；主题统一经共享默认主题预设 `@xiaoshitou1997/mui-theme` 映射（契约见 [mui-theme-preset.md](references/mui-theme-preset.md)），项目不另写映射。本 Skill 不另维护版本表，未正式发行前标注本地候选。

## 职责定位与适用

- 适用：两形态（Admin / Portal）企业设计体系的令牌语义层与项目覆盖、组件视觉契约、页面模式与页面级交互状态、布局与断点、浏览器兼容矩阵、Profile 差异面、UI 交付评审、视觉回归基线与 AI 生成页面契约约束，作为自主 Website UI Engineering Standard 的判据真源。
- 非适用：组件与页面业务代码写法、交互体验细则（反馈、表单容错、异常页、可访问性写法、性能底线，真源 mv-interaction-design ux-interaction-guide）归 mv-frontend-engineering 的编码实现；测试写法归 mv-testing-engineering；品牌主色、设计输入与终审由用户承担；Web 基础组件由 MUI 实现，设计令牌发布包实现归`foundation/`。

## SKILL_ROOT 与设计消费检查

`SKILL_ROOT` 指向本 skill 目录，Agent 不保证自动提供，使用前显式赋值（如 `SKILL_ROOT="<本 skill 目录绝对路径>"`），从加载的 SKILL.md 定位；展开后的路径恒加引号；工作目录保持为用户项目，不切换到 skill 目录。前端项目消费公共设计资产前执行 `python3 "${SKILL_ROOT}/scripts/check_design_usage.py" <前端项目根>`：校验公共资产、MUI、MUI X Community 与 admin-kit 依赖声明、设计令牌/应用壳样式入口、裸颜色字面量禁用、原生基础控件与本地重实现基础/通用复合组件禁用；违例即非零退出，不靠评审自证对齐。

## 体系总览

- **一套设计语言**：Admin、Portal 消费同一体系——tokens 语义层、组件视觉契约、交互原则、参照应用基准四件共享；不存在「Portal 设计系统」。
- **Profile 不是设计系统**：profile-admin / profile-portal 只拥有三类权限——①在契约内选择变体（如密度档）②声明布局与信息架构范式③登记业务组件注册表。Profile 无权：新增色彩语义角色、新增间距/圆角阶梯、新建基础组件、偏离交互原则——越权即违例（tokens 校验与 ui-review 清单双通道承载）。
- **真源链**：design-visual 与 tokens 语义层 → 派生构建（Web CSS 变量）→ design-tokens 发布包 → 模板内建覆盖脚手架 → 项目覆盖文件（校验器把关）。令牌发布包与参照应用是`foundation/`的实现件，其内部结构不在专业 Skill 条款内重复立法；本 skill 立消费判据与体系条款。
- **版本状态**：设计语言 **V1.0 已签发**（2026-12-16 用户终审四单元全签发：键名结构、色彩语义、字体、间距圆角阴影动效；定版值见 [design-tokens](references/design-tokens.md) 六域表）。此后视觉变更按 expand–contract 演进（只增不删 + 映射表）。

## 输入契约

### 必需信息

- 目标形态 Profile（Admin / Portal）与页面/组件清单；每个页面的页面模式分类（列表页 / 详情页 / 新建或编辑表单 / 工作台概览页 / 确认与反馈）与目标交互状态。
- 需求或设计稿来源、设计令牌项目覆盖文件、组件契约清单与项目已确认基线。
- 公共设计资产消费状态：只读 mv-engineering-governance 的 references/enterprise-assets.md，记录 `@xiaoshitou1997/design-tokens`、`@xiaoshitou1997/mui-theme` 等候选/正式状态与项目基线锁；MUI 精确版本记录在项目技术基线锁并按治理基线锁定；不复制版本表。
- 视觉回归项目门槛声明（像素差比例、忽略区域、抗锯齿容差）与既有基线/豁免登记；未声明时记录「门槛未声明、按工具默认值执行」。
- 目标前端工程根与技术栈（React Web），用于执行设计消费检查。

### 前置条件

- 读对应真源：设计令牌语义层（见文末参考清单）、[component-contract.md](references/component-contract.md)、[page-patterns.md](references/page-patterns.md)、[layout-responsive.md](references/layout-responsive.md)、目标 Profile 与 [ui-review.md](references/ui-review.md)。
- 前端项目存在时先执行 `python3 "${SKILL_ROOT}/scripts/check_design_usage.py" <前端项目根>` 并记录显式退出码与结果标记行。
- 设计令牌版本状态以「体系总览」与设计令牌定版表为准；资产不可用时不虚构已发行状态。

### 缺失处理

- 设计稿、品牌主色或业务页面范围缺失时，向用户补问并标记待确认，不自行编造视觉输入或令牌值。
- 资产未正式发行时标注「本地候选」；MUI 或公共资产未声明、不可用或未确认过渡基线时，相关页面交付标记 BLOCKED，不以自定义基础组件或裸色值替代。
- 工具脚本缺失、Python 不可用或前端工程根不存在时，对应检查记 BLOCKED 并写明缺失项，不以人工自述替代机检结论。
- 输入冲突（设计稿与体系令牌或组件契约冲突、Profile 越权、资产版本与基线锁不一致）记录冲突项并停止依赖该输入的评审结论。

## 执行步骤

0. 输入核对：按输入契约确认 Profile、页面清单、页面模式分类、设计输入与公共资产状态；缺失按输入契约处理并记录待确认或 BLOCKED 项。
1. 定或改设计令牌：读 [设计令牌语义层](references/design-tokens.md)——键名结构公式、六域闭集、V1.0 定版值、覆盖机制与升级纪律。
2. 定组件视觉契约：读 [组件视觉契约](references/component-contract.md)——契约 schema、五态闭集、裸值禁令、新组件准入。
3. 落形态差异：读对应 [Admin Profile](references/profile-admin.md) / [Portal Profile](references/profile-portal.md)——白名单四差异面、密度档、越权判据。
4. 布局与断点：读 [布局与响应式](references/layout-responsive.md)——分形态断点闭集、密度档与最小宽度。
5. 兼容矩阵：读 [浏览器兼容](references/compatibility.md)——常青基线、降级矩阵申报、验收通道。
6. UI 交付评审：读 [UI 评审清单](references/ui-review.md)——还原度、体系一致性、页面模式与交互状态、触点接线四面逐项验收与记录形态。
7. 视觉回归：读 [视觉回归基线](references/visual-regression.md)——基线版本化、对比门槛、豁免登记。
8. AI 生成页面：读 [AI 页面契约](references/ai-contract.md)——交底形态与禁止清单。
9. 视觉原则与图标族：读 [设计视觉原则](references/design-visual.md)——色彩语义、字体、图标族、动效、主题原则。
10. 默认主题预设：读 [默认 MUI 主题预设](references/mui-theme-preset.md)——令牌到 MUI theme 映射、必配组件默认覆盖与消费判据，项目只消费共享预设。
11. 页面模式与交互状态：读 [页面模式与交互状态](references/page-patterns.md)——列表/详情/表单/工作台/确认反馈模式与加载/空/错误/无权限/冲突/成功状态闭集。
12. 页面模式与交互状态覆盖核验：对每个数据页面逐项核对页面模式与交互状态闭集，按 [references/ui-review-record-template.md](references/ui-review-record-template.md) 记录；缺失状态或无法验证即记偏差并阻断。
13. 评审阻断与归档：按「质量验收与阻断」判定；输出评审记录与 AI 页面交底，评审失败时阻断交付并登记修复项或豁免。

## 硬约束

- **三形态一套设计语言**：形态差异只允许 Profile 白名单内的四差异面（布局范式、信息架构范式、密度/视口档、触点接线）；白名单外任何视觉或交互差异即违例。
- **视觉参数只引用 tokens 键**：组件契约与项目样式禁裸色值、裸尺寸；tokens 覆盖只改语义层已有键的值，禁止新增体系外键。
- **派生产物是唯一色彩来源**：各形态消费 tokens 派生产物，禁平台侧私配色值；非派生通道出现的 tokens 字面值即违例。
- **Web 基础组件库统一为 MUI**：React Web（用户前台、中后台）的基础组件与图标统一使用 MUI；MUI 默认视觉只经共享默认主题预设 `@xiaoshitou1997/mui-theme` 收敛到设计令牌语义键（预设契约见 [mui-theme-preset.md](references/mui-theme-preset.md)），项目不得自建 MUI `components` 默认覆盖或第二套令牌映射；不进 tokens 键名与组件契约命名；除 MUI 外不引入其他第三方 UI 产品、组件库、模板文件与规范条款；研究参考单独登记于 profile-admin 附录并标「非规范性」。
- **基础组件与通用复合组件唯一实现通道**：基础组件（Button、Input、Table、Dialog 等）由 MUI 提供，表格/日期/树/图标由 MUI X Community 提供，Admin 通用复合组件（页面容器、页头、查询表单、ProTable、表单/确认弹窗、状态/权限按钮、空错加载态、骨架、上传、详情、指标卡、日期/树面板、ToastProvider 等）由 `@xiaoshitou1997/admin-kit` 提供，项目不重实现或旁路；领域组件在消费 MUI 基础组件、admin-kit 与 tokens 的前提下按准入规则封装。
- **设计语言变更走规范修订批**：tokens 语义层变更同批改定版表、覆盖判据、ui-review 清单与机检判据；破坏性变更 expand–contract（新增先行，旧键一个基线周期后移除并附映射表与迁移指引）。

## 输出契约

产物：

- 令牌项目覆盖文件（声明式覆盖键，经模板内建覆盖脚手架落位）。
- 组件视觉契约或组件规格（按 [references/component-spec-template.md](references/component-spec-template.md) 与 component-contract schema 填写）。
- Profile 落位记录与断点、密度声明。
- 页面模式与交互状态覆盖记录，以及 UI 评审记录（按 [references/ui-review-record-template.md](references/ui-review-record-template.md)，逐项引用契约条款或矩阵编号，写结论与豁免）。
- 视觉回归基线与豁免登记、AI 页面交底三件（令牌键清单、消费的组件契约名清单、偏离项清单）。
- 设计消费检查结果（命令、显式退出码、结果标记行、扫描根与范围）。
- 验证结果如实记录，未执行的检查明确写「未执行」，不写成「通过」。

## 质量验收与阻断

- 完成判定：`check_design_usage.py` 退出码 0 且结果标记行为通过（前端项目适用）；UI 评审四面（含页面模式与交互状态覆盖）全部通过或豁免已登记；令牌覆盖只含语义层已有键；Profile 无白名单外差异；基础组件唯一实现通道未被绕过；视觉回归无未处置意外差异且缺失基线处写「无基线、未回归」；AI 页面交底与评审记录一致。
- 失败判定：设计消费检查出现任一违例、评审存在未处置偏差、页面模式或交互状态缺项、令牌出现裸值或体系外键、Profile 越权、豁免未登记或过期未复评，均判评审失败并阻断交付，修复后复评；不以「页面能打开」或口头说明替代验证。
- 阻断（BLOCKED）：设计输入缺失、公共资产状态不可确认、检查脚本或工具缺失、评审所需参照矩阵或基线未接入且适用项无法核验时，标记 BLOCKED 并写明缺失项、影响范围与解除条件；警告、跳过与未执行不视为通过，未执行的检查明确写「未执行」。
- 评审失败阻断：UI 评审结论为失败或 BLOCKED 时不得进入交付完成态；未处置偏差与豁免按 [references/ui-review.md](references/ui-review.md)「评审失败阻断」登记处置责任人与复评条件后再复评。

## 协作边界

组件与页面业务代码写法、交互体验细则（反馈、表单容错、异常页、可访问性写法、性能底线，真源 ux-interaction-guide）归 mv-frontend-engineering，测试写法归 mv-testing-engineering；权限点模型与权限树判据归 mv-backend-engineering java-guide「角色与权限」；Web 基础组件实现归 MUI 上游，设计令牌发布包与参照应用归`foundation/`（建设期判据见本 skill，实现不在专业 Skill 条款内重复立法）；技术栈选型与依赖引入归 mv-engineering-governance；品牌主色、设计输入与 V1.0 终审由用户承担。公共设计资产坐标、版本与候选/正式状态唯一真源为 mv-engineering-governance references/enterprise-assets.md，本 skill 不保留第二份版本表。

## 参考

按需读取，不全文加载——参考文件是判据与做法的真源，正文条目内「按 [xx]」指针是执行路由，交付前按涉及主题读对应文件对应节作答，不以正文摘要替代：

- [references/design-tokens.md](references/design-tokens.md) — 令牌语义层键名结构、六域闭集、V1.0 定版值、覆盖机制与 expand–contract 升级纪律。
- [references/mui-theme-preset.md](references/mui-theme-preset.md) — 共享默认 MUI 主题预设：令牌到 MUI theme 映射、必配组件默认覆盖、消费与验收判据。
- [references/design-visual.md](references/design-visual.md) — 视觉原则：色彩语义角色、字体、图标族约定、动效与主题原则。
- [references/page-patterns.md](references/page-patterns.md) — 页面模式与页面级交互状态闭集、评审判据。
- [references/component-contract.md](references/component-contract.md) — 组件视觉契约 schema、五态闭集、裸值禁令与新组件准入。
- [references/layout-responsive.md](references/layout-responsive.md) — 分形态断点闭集、密度档与最小宽度判据。
- [references/compatibility.md](references/compatibility.md) — 常青浏览器基线、降级矩阵申报制与验收通道。
- [references/ui-review.md](references/ui-review.md) — UI 交付评审清单：还原度、一致性、触点接线与记录形态。
- [references/visual-regression.md](references/visual-regression.md) — 视觉回归基线管理、对比门槛与豁免登记。
- [references/ai-contract.md](references/ai-contract.md) — AI 生成页面的交底形态与禁止清单。
- [references/profile-admin.md](references/profile-admin.md) — 运营管理后台 Profile：白名单差异面与研究参考附录。
- [references/profile-portal.md](references/profile-portal.md) — 用户后台 Portal Profile：白名单差异面。
- [references/ui-review-record-template.md](references/ui-review-record-template.md) — UI 评审记录模板：页面模式与交互状态覆盖、还原度、体系一致性、触点接线、视觉回归、AI 页面交底与阻断结论。
- [references/component-spec-template.md](references/component-spec-template.md) — 组件视觉契约规格模板：组件身份、契约字段、视觉参数映射与准入记录。
