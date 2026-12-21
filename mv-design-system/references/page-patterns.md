# 页面模式与交互状态

适用于 Admin 及业务页面的结构设计与 UI 评审。令牌键与组件视觉契约见 [component-contract.md](component-contract.md) 与 tokens 语义层；交互行为细则归 mv-interaction-design，编码实现归 mv-frontend-engineering。优先级：项目已确认页面规范 → 本文件 → 默认。

## Admin 页面模式

| 页面模式 | 结构要求 | 复用与禁止 |
| --- | --- | --- |
| 列表页 | 页头（标题/主操作）→ 筛选栏 → 表格 → 分页；筛选条件与页码可回退保持；主操作与权限点一致 | 使用 admin-kit 的 `PageHeader`、`SearchForm`、`ProTable`（底座 MUI X DataGrid）与 `EmptyState`/`ErrorState`/`LoadingState`；不重写基础表格与分页 |
| 详情页 | 页头（标题/状态徽章/返回）→ 关键信息分组 → 操作区；版本冲突时展示可操作反馈 | 使用 admin-kit 的 `PageHeader`、`StatusBadge`、`DetailSection`、`PageSection` 与 `ConfirmDialog`；操作按钮分组与危险动作确认按交互基线 |
| 新建/编辑表单 | 字段分组、必填标识、字段级错误与顶部摘要；提交中禁用重复提交；成功/失败反馈明确 | 字段使用 MUI 表单控件，弹窗容器使用 admin-kit `FormDialog`，提交按钮使用 `ActionButton`；表单状态与后端校验对齐 |
| 工作台/概览页 | 只读信息卡片与导航入口；不承载业务写操作 | 使用 admin-kit `PageHeader`、`StatCard`、`PageSection`、`EmptyState`、`LoadingState`、`ErrorState`；写操作落业务页面 |
| 确认与反馈 | 高危动作说明对象与后果，取消不执行，失败保留上下文 | 确认使用 admin-kit `ConfirmDialog`，轻提示使用 `ToastProvider`/`useToast`，错误使用 `ErrorState` 或 MUI Alert；不静默吞错 |

## 交互状态闭集（页面级）

每个数据页面至少显式处理以下状态，样式参数只消费令牌语义变量：

1. **加载（loading）**：保留页面结构或骨架，不显示空白闪烁；防重复提交期间禁用主操作并给出进度反馈。
2. **空态（empty）**：区分首次无数据与筛选无匹配；提供与权限匹配的下一步动作（新建/重置筛选），不伪造示例数据。
3. **错误（error）**：展示可理解的错误摘要与重试入口；不暴露堆栈或内部细节，错误包络映射遵循 mv-frontend-engineering。
4. **无权限（forbidden）**：说明缺少权限并隐藏无权限业务内容；不以隐藏按钮替代后端授权。
5. **冲突/过期（conflict）**：乐观锁或重复操作冲突给出刷新/重新加载方案；不静默覆盖。
6. **成功（success）**：给出操作结果与受影响对象；跳转或保持当前页与页面模式一致。
7. **部分成功（partial）**：批量操作或导入部分成功部分失败时，汇总成功、失败与可重试项并逐项定位；失败项可单独重试或修正后重试，不把部分成功当全部成功。

闭集是已立法状态的当前全集；新状态出现按 mv-interaction-design interaction-states-accessibility「状态承载统一与新状态准入」条款承载与入集，不在页面私造呈现形态。

## 评审判据

- 页面模式与状态齐备，禁止以「页面能打开」代替加载/空/错误/无权限验证；评审记录按 [ui-review-record-template.md](ui-review-record-template.md) 填写，缺项即阻断。
- 视觉参数引用 tokens 语义键，基础组件来自 MUI（`@mui/material`），表格/日期/树/图标来自 MUI X Community 四件，通用复合组件来自 `@xiaoshitou1997/admin-kit`，应用壳接线来自 `@xiaoshitou1997/app-shell`；精确版本按治理基线锁定；MUI 主题只经共享默认主题预设 `@xiaoshitou1997/mui-theme` 映射。
- 业务文案走 i18n 资源，不硬编码用户可见句子；交互细节与可访问性按 mv-interaction-design。

本文件只定义页面模式与页面级交互状态；组件五态闭集、令牌键与业务实现分别见组件契约、令牌参考与 mv-frontend-engineering。
