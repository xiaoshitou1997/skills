---
name: mv-interaction-design
description: 设计或评审界面交互行为时使用：信息架构与导航行为（入口层次、深链接、列表与详情保状态、返回与退出提醒）、动作范式（CRUD、批量、确认撤销、导入导出的默认交互模式）、组件行为（键盘焦点、加载防重、校验反馈、禁用原因）、系统反馈（加载、失败、空态、无权限、过期冲突）、微文案与可访问性判据、多分辨率适配基线。用户说定交互规则、评审交互、定表单行为、制定或评审键盘操作顺序/焦点可见性/读屏标签等无障碍验收清单即触发。用代码实现 React 页面/组件的交互（含三态交互、表单容错、具体页面键盘可达性与对比度验收落地）归 mv-frontend-engineering，不触发本 skill，即使用户提到 React、三态交互、表单容错或交互实现；本 skill 只定义或评审交互规则与验收判据，不写代码，也不因出现验收清单字样触发；把验收清单写成 Playwright 自动化用例归 mv-testing-engineering。视觉语言与组件视觉契约归 mv-design-system；业务状态与验收标准归 mv-requirements-engineering。
---


# 交互设计

一致的交互语言能力域：让用户在不同业务系统中以相同方式理解、操作和恢复任务——同类操作同行为、同类页面同结构；合法差异受 Profile 约束。references 是判据真源，交付前按涉及主题读对应文件作答，不以正文摘要替代全文。视觉令牌、组件视觉契约与页面视觉模式归 mv-design-system 唯一真源，本 skill 只定行为语义与验收判据，不复制视觉值。

## 适用与非适用

适用：页面与流程的交互规则设计、交互评审、导航与状态保持、动作范式（确认/撤销/批量/导入导出）、表单校验与容错、系统反馈状态、微文案一致性、键盘与可访问性验收、多分辨率适配行为。

不适用（归其他 skill）：

- 视觉语言、设计令牌、组件视觉契约、页面视觉模式与视觉回归归 mv-design-system；本 skill 的交互验收只判行为，视觉值引用其唯一真源。
- React/组件代码实现、样式与请求层实现归 mv-frontend-engineering；本 skill 定交互判据，不写实现。
- 业务对象状态、角色与允许动作归 mv-requirements-engineering；本 skill 定业务状态如何映射到可用操作、提示与错误恢复，不发明对象生命周期。
- 交互测试用例编写与执行归 mv-testing-engineering；键盘/读屏验收清单由本 skill 定义，自动化测试执行归其测试域。

规则冲突优先级：用户明确需求 → 本规范 → 工具默认行为。

## 输入契约

开始设计或评审前取得并记录：

- 页面/流程清单与目标形态：页面模式、用户角色、业务对象、业务状态与允许动作（来自 mv-requirements-engineering 当前确认结果）；未确认的状态流转与动作先标「待确认」，不在交互层发明。
- 权限与数据范围：角色权限点、字段级只读/脱敏规则（权限模型真源归 mv-backend-engineering 与 mv-security-engineering）。
- 契约输入：列表分页参数、错误码与错误包络、导入导出能力、幂等与结果未知时的状态查询入口（来自 mv-integration-engineering 与后端现有接口）。
- 设计体系引用：项目已采纳的 Profile、页面模式与组件契约（唯一真源在 mv-design-system references），本 skill 只引用其名称与约束，不抄写令牌值或组件参数。
- 视口与合规要求：项目声明的目标视口/分辨率、是否有更高可访问性合规要求（如 WCAG 2.1 AA）；验收工具与环境是否可用。

缺失处理：业务状态/允许动作未确认时阻断相关交互设计；缺少契约输入（分页、错误码、幂等状态查询）时记录缺口并向对应 skill 确认，不伪造后端能力；视觉取值问题转 mv-design-system，不在交互文档里定义色值或尺寸。

## 执行步骤

1. 读取 [references/ux-interaction-guide.md](references/ux-interaction-guide.md) 与 [references/interaction-states-accessibility.md](references/interaction-states-accessibility.md)；按页面清单确定涉及的页面模式、状态与验收范围。
2. 梳理页面与流程：信息层级、入口、深链接、列表与详情返回保持筛选/页码、未保存离开提醒；动作按业务状态映射到可用操作。
3. 设计动作范式：CRUD 与业务专名动作、破坏性操作确认（对象/影响/后果）、可恢复场景撤销、批量操作范围与部分成功汇总、导入导出模板与行级错误。
4. 落系统反馈与状态覆盖：按统一状态模型逐页列出加载、空态（首次/筛选）、错误、无权限、冲突/过期、成功与部分成功；控件覆盖禁用原因、加载防重、校验反馈、结果未知处理。
5. 定义文案与可访问性：同一概念全站一词、面向操作者的直接陈述；逐项落实键盘/焦点、标签/替代文本、错误关联与播报、状态不只靠颜色、视口适配；可访问性判据按 interaction-states-accessibility.md 验收。
6. 评审与走查：按 [references/interaction-review-template.md](references/interaction-review-template.md) 记录；走查主流程与适用状态、键盘操作、语义与视口；视觉资产消费如需机检，复用 `mv-design-system/scripts/check_design_usage.py`（命令按该 skill 说明），自动化无障碍工具可用时记录工具名/版本/结果。
7. 输出并交接：交互规则文档、评审记录与发现项；实现交接 mv-frontend-engineering，用例编写与自动化执行交接 mv-testing-engineering；未执行或缺失工具的检查写「未执行」或 BLOCKED。

## 质量验收与阻断

完成条件：每个适用页面具备状态覆盖矩阵与明确行为；关键动作具备反馈、防重、破坏性确认与撤销/不可恢复说明；表单校验、错误摘要与焦点导引完整；键盘/焦点与可访问性判据逐项有结果与证据；视口与性能底线记录验证结果；评审记录发现项状态清晰，无未关闭阻断项。

阻断项（任一命中即 BLOCKED 或退回修改，不得宣称通过）：

- 数据页面缺少加载/空态/错误/无权限中的适用状态；空态未区分首次无数据与筛选无结果。
- 业务状态或允许动作未由需求确认就写入交互规则。
- 破坏性操作无确认与后果说明；可恢复场景宣称撤销但后端未实现或未验证。
- 关键操作键盘不可达、焦点不可见、弹层焦点不返回或存在键盘陷阱；表单控件无 label、错误与字段无关联、状态仅靠颜色区分。
- 写操作结果未知时无状态查询或幂等重试路径；重复提交无防重。
- 依赖的自动化/工具检查缺失或未执行却声称通过；未执行项未标注「未执行」或 BLOCKED；设计消费机检失败未处理。
- 在交互文档中定义或复制视觉令牌/组件视觉参数，偏离 mv-design-system 唯一真源。

## 输出契约

- 交互规则产物：页面/流程的状态覆盖矩阵、动作与反馈表、文案术语与关键校验规则（格式可用项目文档承载，但须覆盖本 skill 判据字段；不写视觉值）。
- 评审记录：按 [references/interaction-review-template.md](references/interaction-review-template.md) 填写，含状态矩阵、操作行为、文案、可访问性/响应式、发现项与状态、未执行/BLOCKED 项。
- 验收证据：键盘走查记录、语义/自动化扫描结果（工具名、版本、页面）、视口检查、性能底线证据（工具或「未执行」）、设计消费检查命令与退出码（如执行）。
- 交接清单：待实现项给 mv-frontend-engineering，验收用例给 mv-testing-engineering，视觉缺口给 mv-design-system。

## 参考清单

- [references/ux-interaction-guide.md](references/ux-interaction-guide.md) — 交互与体验基线：布局层级、即时反馈、操作流程、表单容错、用词一致性、异常页面、多分辨率适配、可访问性与性能底线
- [references/interaction-states-accessibility.md](references/interaction-states-accessibility.md) — 统一交互状态模型（页面级/控件级/异步）与可访问性验收判据、验收方法与证据
- [references/interaction-review-template.md](references/interaction-review-template.md) — 交互评审记录模板（状态矩阵、操作行为、文案、可访问性、发现项）
- 视觉与设计体系真源：mv-design-system references（design-tokens、component-contract、page-patterns 与 Profile）；设计消费机检脚本 `mv-design-system/scripts/check_design_usage.py`（复用，不重复实现）。

## 边界

本 skill 只定义界面交互行为语义、状态覆盖与可访问性验收判据；视觉令牌、组件视觉契约、页面视觉模式与视觉回归归 mv-design-system，代码实现归 mv-frontend-engineering，业务状态与允许动作归 mv-requirements-engineering，测试执行与用例编写归 mv-testing-engineering，前端工程机检归 mv-frontend-engineering 与 mv-backend-engineering 的 `check_frontend.py`。
