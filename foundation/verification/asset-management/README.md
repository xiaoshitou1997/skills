# 资产管理

Java + React Admin 最小工程，由 `templates/admin-fullstack@0.4.0` 生成。

## 结构

- 后端：`pom.xml`、`asset-management-service/`（依赖 `io.github.xiaoshitou1997:mv-boot-starter`）
- 前端：`app-web/`（依赖 MUI、MUI X Community、`@xiaoshitou1997/design-tokens`、`mui-theme`、`admin-kit`、`core`、`app-shell`、`test-support`）
- 基线：`baseline.lock.json`；生成清单：`.mv-template.json`（勿手改）

## 外观与语言基线

- 亮/暗双主题默认跟随系统，支持手动三态切换（跟随系统/亮/暗）；6 种主题色预设（默认绿色）；`zh-CN` / `en-US` 双语切换；三者写入 localStorage 并在 `index.html` 首屏前同步读取初始主题与语言防闪烁。
- 页面壳、通用复合组件、Toast 与指标/表格消费 `@xiaoshitou1997/app-shell`、`@xiaoshitou1997/admin-kit` 与 MUI X Community；状态变更成功反馈走统一 ToastProvider。

## 本地验证

后端：配置 PostgreSQL 连接与管理员环境变量后执行 `mvn verify`（仅编译可执行 `mvn test-compile`）。
前端：进入 `app-web/` 执行 `npm install && npm run build && npm test`。
开发联调：后端监听 8080，前端 `npm run dev` 通过 Vite 代理 `/api` 到后端。

## 边界

业务菜单、业务实体、业务页面与业务迁移写在生成项目内；公共运行时只通过版本化依赖获得，不复制源码。
