# 组件视觉契约（component contract）

适用范围：基础组件与复合组件的视觉契约立法——契约 schema、状态集闭集、视觉参数引用判据与新组件准入。契约框架无关：同一契约由各形态实现载体分别实现（React Web 形态基础组件实现载体为 MUI（`@mui/material`），表格/日期/树/图标为 MUI X Community 四件，Admin 通用复合组件为 `@xiaoshitou1997/admin-kit`；视觉经共享默认主题预设 `@xiaoshitou1997/mui-theme` 映射到令牌语义，预设契约见 [mui-theme-preset.md](mui-theme-preset.md)）。边界：组件行为写法与测试写法归 mv-frontend-engineering；令牌键名见 [design-tokens.md](design-tokens.md)。

## 契约 schema

组件视觉契约是机器可读结构化产物，字段闭集如下；实现与契约不一致经契约一致性测试拦截（测试随`foundation/` foundation CI 落地，落地前评审承载）。

| 字段 | 形态 | 判据 |
| --- | --- | --- |
| `component` | PascalCase 组件名 | 全形态同名组件同名契约 |
| `states` | 五态闭集子集 | 取「状态集」表所列，不私造态名 |
| `formStates` | 表单校验态子集 | 仅表单类组件声明：`error` / `success` / `warning` |
| `props` | 属性名、类型、必填、默认值 | 属性名 camelCase；类型契约与用法判据见组件契约条目 |
| `visual` | 状态到视觉参数的映射 | 每项值必须是令牌键引用（见「裸值禁令」） |
| `behavior` | 行为判据一句话 | 可判定：触发条件与可观察结果 |

## 状态集

- 五态闭集：`default` / `hover` / `active` / `disabled` / `loading`。可交互组件按实际语义取子集声明，取不到的态不申报；申报了就须在实现与评审两侧齐备。
- 表单类组件另声明校验三态：`error` / `success` / `warning`，视觉分别消费 `color.state.danger` / `color.state.success` / `color.state.warning`。
- 焦点态不是第五态的替代：键盘聚焦（`:focus-visible` 一类机制）走 `color.focus` 聚焦环，与悬停态并存；聚焦形态判据随可访问性条款归 ux-interaction-guide。

## 裸值禁令

- `visual` 映射中每项值必须是语义层令牌键引用（如 `color.surface`、`spacing.16`、`radius.md`、`motion.duration.base`）；出现色号、像素值、时长字面量即违例（机检判据，令牌校验器与 FE 扩展落地前评审逐项核对）。
- 组件实现内同样禁裸值：样式经令牌派生产物或共享默认主题预设的 MUI 主题通道取值；MUI 默认视觉须经预设覆盖收敛到语义键，不整包裸用，项目不另写本地 MUI `components` 默认覆盖。
- 令牌覆盖不了的表达（如插画、营销图）不属视觉参数，不进契约 `visual`；其色彩不伪装成令牌键。

## 新组件准入

- 基础组件（Button、Input、Table、Dialog 一类跨业务复用件）：React Web 的唯一实现通道是 MUI 基础组件；项目重实现基础组件即设计错误（复用优先判据，禁止清单见 [ai-contract.md](ai-contract.md)）。
- 复合组件（页面容器、页头、查询表单、ProTable、表单/确认弹窗、状态/权限按钮、空错加载态、骨架、上传、详情、指标卡、日期/树面板、ToastProvider 一类）：admin-kit 已提供的通用复合组件从 `@xiaoshitou1997/admin-kit` 消费，不在项目内重实现；业务领域特有的组合件（如业务筛选区、业务导入导出区）基于 MUI 基础组件、admin-kit 与令牌组装，不自建第二套基础件。
- 领域组件准入路径：MUI 无对应的领域组件按复合组件处理，先立契约（本文 schema）→ 基于 MUI 基础组件与令牌封装实现（项目内或`foundation/`）→ 参照应用出图 → 评审签发；三步未走完不进项目公共依赖。契约新增与变更同批更新 ui-review 清单引用。

本文只立组件视觉契约判据；设计令牌发布包、默认 MUI 主题预设实现、admin-kit 复合组件实现、契约一致性测试与参照应用归`foundation/`；主题预设契约归本 skill [mui-theme-preset.md](mui-theme-preset.md)，业务页面实现归 mv-frontend-engineering，测试断言归 mv-testing-engineering。
