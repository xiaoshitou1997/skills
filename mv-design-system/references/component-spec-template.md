# 组件视觉契约规格模板

适用范围：新增或修订基础组件、复合组件视觉契约时的直接填写模板；契约 schema、状态集与裸值禁令真源为 [component-contract.md](component-contract.md)，令牌键名以 design-tokens 参考（SKILL.md 参考清单）为准。优先级：用户任务约定 → 本模板 → 默认。占位符按组件实际替换；未使用态不申报，申报的态须实现与评审齐备。边界：本模板只承载契约填写形态；组件实现、发布与契约一致性测试归资产仓 foundation 域，业务行为写法归 mv-frontend-engineering。

## 1. 组件身份
- 组件名（PascalCase）：
- 类型：基础组件 / 复合组件
- 适用范围与形态（Admin / Portal）：

## 2. 契约字段

| 字段 | 填写内容 | 判据 |
| --- | --- | --- |
| `component` | | 全形态同名组件同名契约 |
| `states` | default / hover / active / disabled / loading 的适用子集 | 五态闭集，不私造态名 |
| `formStates` | error / success / warning 的适用子集（仅表单类组件） | 表单校验态闭集 |
| `props` | 属性名、类型、必填、默认值 | camelCase，与类型契约一致 |
| `behavior` | 触发条件与可观察结果 | 可判定一句话 |

## 3. 视觉参数映射（visual）
| 状态或子态 | 视觉参数（必须为语义层令牌键引用） | 令牌键 | 说明 |
| --- | --- | --- | --- |
| default | | | |
| hover | | | |
| active | | | |
| disabled | | | |
| loading | | | |
| error（表单） | | | |
| success（表单） | | | |
| warning（表单） | | | |

- 裸色值、像素值、时长字面量一律不填；未覆盖表达（插画、营销图）不进 visual。

## 4. 准入与发布
- 领域组件准入路径：MUI 无对应的领域组件按复合组件处理，立契约 → 基于 MUI 基础组件与令牌封装实现 → 参照应用出图 → 评审签发（三步未走完不进项目公共依赖）。
- 契约变更同批更新 ui-review 清单引用与组件契约位置：
- 评审记录链接：

边界：本模板只承载组件视觉契约填写形态；组件实现与发布归资产仓 foundation 域，评审判据见 [ui-review.md](ui-review.md)。
