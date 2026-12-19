# @xiaoshitou1997/admin-kit

Admin 复合组件库（本地候选 0.1.0）。在 MUI 基础组件与 MUI X Community 之上提供页面级组合件，解决“不同项目后台长得一样、行为一样”的问题；不重实现基础控件，不包含业务实体、业务菜单或业务文案。

## 定位

- 基础组件唯一实现通道：`@mui/material` + Emotion；复合组件唯一实现通道：本包。
- 主题与令牌：消费 `@xiaoshitou1997/design-tokens` 与 `@xiaoshitou1997/mui-theme`，组件内不写裸颜色。
- MUI X Community 首发四件：`@mui/icons-material`、`@mui/x-data-grid`、`@mui/x-date-pickers`、`@mui/x-tree-view`（日期适配器为 `dayjs`）。
- 应用壳（登录、路由权限、侧栏菜单树、请求层）继续由 `@xiaoshitou1997/app-shell` 提供；本包不重复实现。

## 首批组件契约

| 组件 | 职责 | 关键约束 |
| --- | --- | --- |
| `PageContainer` | 页面内容宽度与留白 | 最大宽度 1440，响应式内边距，渲染 `main` 地标 |
| `PageHeader` | 页面标题、面包屑、副标题与主操作区 | 面包屑非末项可带 `href`，小屏纵向堆叠 |
| `SearchForm` | 列表页查询条件表单 | 统一查询/重置按钮、加载态禁用提交；查询条件由页面传入 |
| `ProTable` | 数据表格 | 基于 `@mui/x-data-grid` DataGrid；支持服务端分页/排序、行点击、工具栏、加载态与空态 |
| `FormDialog` | 新增/编辑表单弹窗 | 表单提交走 `onSubmit`，加载中禁止关闭，错误提示置于表单顶部 |
| `ConfirmDialog` | 二次确认弹窗 | 高危操作使用 `tone="danger"`；加载中禁止重复提交 |
| `StatusBadge` | 状态标签 | 只接受语义色调，不绑定具体业务枚举 |
| `PermissionButton` | 权限动作按钮 | 按 `permission` 与 `permissions` 判定；默认无权限不渲染，可切 `deniedMode="disable"` |
| `EmptyState` | 空态面板 | 标题/说明/动作三段；文案可中英切换 |
| `ErrorState` | 错误态面板 | 统一错误提示与重试动作 |
| `LoadingState` | 区块加载态 | 配 `useDelayedVisible(active, 200)` 使用，避免短请求闪烁 |
| `TableSkeleton` | 表格骨架屏 | 用于首屏加载占位 |
| `FileUploader` | 文件选择与列表 | 支持 `accept`/`multiple`/整包大小校验；文件传输由项目请求层完成 |
| `DetailSection` | 详情分区 | 标题、操作区与字段网格；值缺省显示 `—` |
| `StatCard` | 指标卡 | 标题、数值、同比变化与趋势语义色 |
| `PageSection` | 内容卡片分区 | 标题与附加操作区 |
| `DateField` | 日期选择 | 基于 `@mui/x-date-pickers` + `AdapterDayjs`，随语言切换 locale |
| `TreePanel` | 树形展示 | 基于 `@mui/x-tree-view` SimpleTreeView，支持目录嵌套 |
| `ActionButton` | 动作按钮 | 统一 primary/secondary/ghost/danger 与加载态 |
| `ToastProvider` / `useToast` | 全局轻提示 | 右上角堆叠最多 3 条；成功/信息 3s、警告 4s、错误 6s，均可手动关闭 |

## 语言与反馈

- `locale` 取 `zh-CN`（默认）或 `en-US`；内置按钮与空态/错误/加载文案随之切换，业务文案由项目 `i18n` 提供。
- 轻提示时长与上限由 `TOAST_DURATIONS` 与 `ToastProvider` 固定，业务项目不自定不同时长。
- 加载指示在请求超过 200ms 后展示（`useDelayedVisible`），骨架屏用于表格首屏。

## 消费方式

```tsx
import { ToastProvider, ProTable, PageContainer, PageHeader } from '@xiaoshitou1997/admin-kit';
```

本包与 MUI X 版本坐标见`mv-project-bootstrap/templates/admin-fullstack/manifest.json`；未发布前属于本地候选，不得描述为远端正式渠道可用。
