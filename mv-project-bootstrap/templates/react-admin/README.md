# react-admin 薄模板

Java + React Admin 最小工程的前端薄模板：只包含依赖声明、Vite/TypeScript 配置、应用壳接线、默认 MUI 主题预设消费、最小页面与冒烟测试；不复制公共运行时代码。

## 公共资产依赖（版本单点，对齐候选发行）

| 资产 | 版本 | 消费方式 |
|---|---|---|
| `@mui/material` | 9.6.0 | 基础组件（治理基线锁定） |
| `@mui/icons-material` | 9.6.0 | 图标集（MUI X Community 首发四件之一） |
| `@mui/x-data-grid` | 9.20.0 | 数据表格（MUI X Community，admin-kit ProTable 底座） |
| `@mui/x-date-pickers` | 9.20.0 | 日期选择（MUI X Community，admin-kit DateField 底座） |
| `@mui/x-tree-view` | 9.19.0 | 树形展示（MUI X Community，admin-kit TreePanel 底座） |
| `dayjs` | 1.11.23 | 日期适配器依赖（date-pickers 要求） |
| `@emotion/react` / `@emotion/styled` | 11.14.0 / 11.14.1 | MUI 样式引擎依赖 |
| `@xiaoshitou1997/design-tokens` | 1.1.0 | 依赖安装，导入 `tokens.css` |
| `@xiaoshitou1997/mui-theme` | 0.1.0 | 依赖安装，`createMvTheme` 注入 `ThemeProvider` |
| `@xiaoshitou1997/admin-kit` | 0.1.0 | 依赖安装，页面容器、页头、分区、状态标签与 ToastProvider |
| `@xiaoshitou1997/core` | 0.2.0 | 依赖安装，由 `app-shell` 使用 |
| `@xiaoshitou1997/app-shell` | 0.3.0 | 依赖安装，导入 `app-shell.css`；布局壳与多级菜单树 |
| `@xiaoshitou1997/test-support` | 0.2.0 | 测试开发依赖（`devDependencies`） |

候选版本通过隔离本地制品验证，未发布 GPR；正式发布前不得用本地制品替代正式渠道验收。

## 开发与验证

```bash
npm install
npm run build
npm test
```

模板内置亮/暗双主题（默认跟随系统、手动三态切换）、`zh-CN` / `en-US` 界面切换与 6 种主题色选择（默认 MUI 绿色），均按 localStorage 本机持久化并在首屏前读取初始偏好。页面结构与轻提示消费 `@xiaoshitou1997/admin-kit`，基础组件与表格/日期/树分别来自 MUI 与 MUI X Community。

开发代理 `/api` 到 `http://127.0.0.1:8080`（由 `vite.config.ts` 配置）。后端 `GET /api/v1/admin/sessions/current` 返回会话用户名与权限 authorities；模板以 `ROLE_ADMIN` 做路由权限守卫示例。

## 示例生成

由 `templates/bootstrap.mjs` 与 `java-service` 组合生成 Java + React Admin 工程，详见 `templates/admin-fullstack/README.md`。

## 边界

页面布局、设计令牌、默认 MUI 主题预设和基础组件来自公共包；模板只承载装配与原样空壳。业务页面、业务菜单与业务实体在生成后的项目中实现，不回写模板。
