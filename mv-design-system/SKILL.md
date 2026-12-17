---
name: mv-design-system
description: 制定或应用企业设计体系时使用：设计令牌语义层与项目覆盖、组件视觉契约、布局与断点、浏览器兼容矩阵、Profile 形态差异（Admin/Portal/H5）、UI 交付评审、视觉回归基线、AI 生成页面的契约约束。用户说定设计令牌、定组件契约、出 UI 评审、建视觉回归基线、对齐设计体系、按 Admin/Portal/H5 形态定界面约定、审查页面是否合规设计体系即触发。组件与页面的业务代码写法、交互体验细则归 mv-frontend-engineering，测试写法归 mv-testing-engineering；品牌主色等视觉风格的产品决策由用户终审承担，本 skill 不代替设计输入。
---

# 设计体系标准

面向 MV 团队三形态（运营管理后台 Admin、用户后台 Portal、移动 H5）的企业统一设计体系：设计令牌语义层、组件视觉契约、形态 Profile、UI 质量门禁。references 是判据与做法真源，正文流程条目内「按 [xx]」指针是执行路由——定令牌、定契约、做评审前按涉及主题读对应文件对应节作答，不以正文摘要替代全文，不一致以 reference 为准。

## 体系总览

- **一套设计语言**：Admin、Portal、H5 消费同一体系——tokens 语义层、组件视觉契约、交互原则、参照应用基准四件共享；不存在「Portal 设计系统」「H5 设计系统」。
- **Profile 不是设计系统**：profile-admin / profile-portal / profile-h5 只拥有三类权限——①在契约内选择变体（如移动密度档）②声明布局与信息架构范式③登记业务组件注册表。Profile 无权：新增色彩语义角色、新增间距/圆角阶梯、新建基础组件、偏离交互原则——越权即违例（tokens 校验与 ui-review 清单双通道承载）。
- **真源链**：design-visual 与 tokens 语义层 → 派生构建（Web CSS 变量 / uni-app、Taro 主题映射产物）→ design-tokens 发布包 → 模板内建覆盖脚手架 → 项目覆盖文件（校验器把关）。令牌发布包与参照应用是资产仓 foundation 域的实现件，其内部结构不在本仓库立法；本 skill 立消费判据与体系条款。
- **版本状态**：设计语言 **V1.0 已签发**（2026-12-16 用户终审四单元全签发：键名结构、色彩语义、字体、间距圆角阴影动效；定版值见 [design-tokens](references/design-tokens.md) 六域表）。此后视觉变更按 expand–contract 演进（只增不删 + 映射表）。

## 工作流

1. 定或改设计令牌：读 [设计令牌语义层](references/design-tokens.md)——键名结构公式、六域闭集、V1.0 定版值、覆盖机制与升级纪律。
2. 定组件视觉契约：读 [组件视觉契约](references/component-contract.md)——契约 schema、五态闭集、裸值禁令、新组件准入。
3. 落形态差异：读对应 [Admin Profile](references/profile-admin.md) / [Portal Profile](references/profile-portal.md) / [H5 Profile](references/profile-h5.md)——白名单四差异面、密度档、越权判据。
4. 布局与断点：读 [布局与响应式](references/layout-responsive.md)——分形态断点闭集、密度档与最小宽度。
5. 兼容矩阵：读 [浏览器兼容](references/compatibility.md)——常青基线、降级矩阵申报、验收通道。
6. UI 交付评审：读 [UI 评审清单](references/ui-review.md)——还原度、一致性、触点接线逐项验收与记录形态。
7. 视觉回归：读 [视觉回归基线](references/visual-regression.md)——基线版本化、对比门槛、豁免登记。
8. AI 生成页面：读 [AI 页面契约](references/ai-contract.md)——交底形态与禁止清单。
9. 视觉原则与图标族：读 [设计视觉原则](references/design-visual.md)——色彩语义、字体、图标族、动效、主题原则。

## 硬约束

- **三形态一套设计语言**：形态差异只允许 Profile 白名单内的四差异面（布局范式、信息架构范式、密度/视口档、触点接线）；白名单外任何视觉或交互差异即违例。
- **视觉参数只引用 tokens 键**：组件契约与项目样式禁裸色值、裸尺寸；tokens 覆盖只改语义层已有键的值，禁止新增体系外键。
- **派生产物是唯一色彩来源**：各形态消费 tokens 派生产物，禁平台侧私配色值；非派生通道出现的 tokens 字面值即违例（条件编译白名单边界见 mv-frontend-engineering uni-app-guide）。
- **外部设计产品不进体系**：不进 tokens 键名、组件契约命名、包依赖、模板文件与规范条款；研究参考单独登记于 profile-admin 附录并标「非规范性」。
- **基础组件唯一实现通道**：基础组件按组件契约由设计体系发布包实现，项目不重实现；复合组件与业务组件在消费 tokens 与基础组件的前提下自由。
- **设计语言变更走规范修订批**：tokens 语义层变更同批改定版表、覆盖判据、ui-review 清单与机检判据；破坏性变更 expand–contract（新增先行，旧键一个基线周期后移除并附映射表与迁移指引）。

## 输出与边界

产物：tokens 项目覆盖文件、组件视觉契约、Profile 落位记录、ui-review 评审记录（逐项引用契约条款或矩阵编号，写结论与豁免）、视觉回归基线与豁免登记、AI 页面交底。验证结果如实记录，未执行的检查明确写「未执行」，不写成「通过」。

跨 skill 边界：组件与页面业务代码写法、交互体验细则（反馈、表单容错、异常页、可访问性写法、性能底线，真源 ux-interaction-guide）归 mv-frontend-engineering，测试写法归 mv-testing-engineering；权限点模型与权限树判据归 mv-backend-engineering java-guide「角色与权限」；基础组件实现、令牌发布包、参照应用归资产仓 foundation 域（建设期判据见本 skill，实现不在本仓库立法）；技术栈选型与依赖引入归 mv-engineering-governance；品牌主色、设计输入与 V1.0 终审由用户承担。

## 参考

按需读取，不全文加载——参考文件是判据与做法的真源，正文条目内「按 [xx]」指针是执行路由，交付前按涉及主题读对应文件对应节作答，不以正文摘要替代：

- [references/design-tokens.md](references/design-tokens.md) — 令牌语义层键名结构、六域闭集、V1.0 定版值、覆盖机制与 expand–contract 升级纪律。
- [references/design-visual.md](references/design-visual.md) — 视觉原则：色彩语义角色、字体、图标族约定、动效与主题原则。
- [references/component-contract.md](references/component-contract.md) — 组件视觉契约 schema、五态闭集、裸值禁令与新组件准入。
- [references/layout-responsive.md](references/layout-responsive.md) — 分形态断点闭集、密度档与最小宽度判据。
- [references/compatibility.md](references/compatibility.md) — 常青浏览器基线、降级矩阵申报制与验收通道。
- [references/ui-review.md](references/ui-review.md) — UI 交付评审清单：还原度、一致性、触点接线与记录形态。
- [references/visual-regression.md](references/visual-regression.md) — 视觉回归基线管理、对比门槛与豁免登记。
- [references/ai-contract.md](references/ai-contract.md) — AI 生成页面的交底形态与禁止清单。
- [references/profile-admin.md](references/profile-admin.md) — 运营管理后台 Profile：白名单差异面与研究参考附录。
- [references/profile-portal.md](references/profile-portal.md) — 用户后台 Portal Profile：白名单差异面。
- [references/profile-h5.md](references/profile-h5.md) — 移动 H5 Profile：白名单差异面与派生产物消费。
