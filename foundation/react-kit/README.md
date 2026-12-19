# react-kit

企业前端资产 workspace（npm scope `@xiaoshitou1997`），由 packages.yml npm 通道构建并发布到 GitHub Packages。

| 包 | 版本 | 状态 | 内容 |
|---|---|---|---|
| [design-tokens](packages/design-tokens/) | 1.0.0 | 已实现并已发布 GPR | 令牌源 `tokens/semantic.json` + Web 派生产物（CSS 变量，亮暗双主题+密度双档）+ 校验器（键名闭集/双主题齐备/密度双档/WCAG 对比度） |
| [core](packages/core/) | 0.2.0 | 已发布 GPR（skills 仓库 packages 工作流） | 服务层机制：包络解析、超时与取消、幂等键、错误码映射与兜底、分页参数签名承载、竞态最后结果 |
| [mui-theme](packages/mui-theme/) | 0.1.0 | 已发布 GPR（skills 仓库 packages 工作流） | 共享默认 MUI 主题预设：令牌语义层映射 MUI theme 与组件默认覆盖；导出 `createMvTheme` |
| [admin-kit](packages/admin-kit/) | 0.1.0 | 已发布 GPR（skills 仓库 packages 工作流） | Admin 复合组件：页面容器/页头/查询表单/ProTable（MUI X DataGrid）/表单与确认弹窗/状态与权限按钮/空错加载态/骨架/上传/详情/指标卡/日期与树面板/ToastProvider；基础件仍取 MUI |
| ui（历史候选，模板不再消费） | 0.2.0 | 历史候选（保留不删除） | 旧自建基础组件包；活动模板与 app-shell 已切到 MUI，本包不再被引用 |
| [app-shell](packages/app-shell/) | 0.3.0 | 已发布 GPR（skills 仓库 packages 工作流） | Admin 应用壳：基于 MUI 的统一请求/CSRF/会话接线、AuthProvider、登录页、侧栏布局、多级菜单树（`children` 嵌套）、RequireAuth/RequirePermission 路由权限守卫；不含业务菜单与实体；传输层不自动生成幂等键 |
| [test-support](packages/test-support/) | 0.2.0 | 已发布 GPR（skills 仓库 packages 工作流） | 包络 mock fetch、SSR 渲染辅助、异步刷新测试工具 |

已发布的 0.1.0（core 等）与本次候选内容不同，按候选版本 0.2.0 独立坐标发布，不复用已发布版本号。判据真源：frontend-guide「数据获取与服务层」「企业前端资产消费」；令牌判据见 mv-design-system design-tokens V1.0。资产可用性二分判定（ADR-9）：注册表有可用版本 → 项目消费资产；未可用 → 过渡基线；不预先引占位依赖。

## 构建与测试

依赖由根 `package-lock.json` 锁定，干净环境用 `npm ci` 可复现安装：

```bash
npm ci
npm run build --workspaces --if-present
npm run test --workspaces --if-present
```

`app-shell`、`mui-theme` 与 `admin-kit` 以 `@mui/material`、`@emotion/react`、`@emotion/styled` 为 peer 依赖并锁定精确版本；`admin-kit` 另以 MUI X Community 四件（`@mui/icons-material` 9.6.0、`@mui/x-data-grid` 9.20.0、`@mui/x-date-pickers` 9.20.0、`@mui/x-tree-view` 9.19.0）与 `dayjs` 1.11.23 为 peer 依赖；`core`/`test-support` 只依赖 `react`/`react-dom` peer 与同 workspace 包；测试离线可跑。派生产物 `dist/` 不入库（见 `.gitignore`），发布前由 CI 构建步骤生成。`files` 字段显式列出运行期源码与类型声明，不把测试文件打入发布包。

## 本地测试制品

未发布新版本前，可在 `react-kit` 根执行 `npm pack --workspace <包名> --pack-destination <目录>` 生成带版本号的 tgz，项目以本地测试制品安装验证；该方式仅作本地验证，不等同于正式发布渠道验证。
