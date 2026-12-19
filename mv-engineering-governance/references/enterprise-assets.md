# 企业公共资产基线（enterprise assets）

适用于所有消费 Java Foundation、React 公共包、设计令牌与 Admin 工程模板的 Skill 与项目。本文件是 Skills 仓库内公共资产版本坐标、来源与可用性状态的唯一登记，其他 Skill 只引用本文件，不重复维护版本表。优先级：用户明确授权与项目技术基线 → 本文件 → 仓库发行记录。

## 资产坐标与状态

| 资产 | 版本 | 状态 | 来源与消费入口 |
| --- | --- | --- | --- |
| Java Foundation（`io.github.xiaoshitou1997:mv-parent`、`mv-boot-starter` 聚合与各模块） | 0.2.0 | 已发布 GitHub Packages（原 mv-foundation 仓库通道；skills 仓库发布待包名授权迁移） | 仓库 `foundation/starter-java/`；候选制品摘要见候选发行清单；项目以版本化 Maven 依赖消费 |
| React `@xiaoshitou1997/core` / `test-support` | 0.2.0 | 已发布 GitHub Packages（原 mv-foundation 仓库通道；skills 仓库发布待包名授权迁移） | 仓库 `foundation/react-kit/packages/*`；候选制品摘要见候选发行清单；项目以精确版本依赖消费 |
| React `@xiaoshitou1997/app-shell` | 0.3.0 | 已发布 GitHub Packages（原 mv-foundation 仓库通道；skills 仓库发布待包名授权迁移） | 仓库 `foundation/react-kit/packages/app-shell`；应用壳基于 MUI 与默认主题预设消费，菜单树支持目录/页面嵌套，外壳支持 `zh-CN`/`en-US` 与外观切换控件；项目以精确版本依赖消费 |
| React `@xiaoshitou1997/mui-theme` | 0.1.0 | 已发布 GitHub Packages（原 mv-foundation 仓库通道；skills 仓库发布待包名授权迁移） | 仓库 `foundation/react-kit/packages/mui-theme`；共享默认 MUI 主题预设，导出 `createMvTheme`、6 种主题色预设 `MV_THEME_COLORS` 与 `resolveThemeColor`；项目以精确版本依赖消费 |
| React `@xiaoshitou1997/admin-kit` | 0.1.0 | 已发布 GitHub Packages（原 mv-foundation 仓库通道；skills 仓库发布待包名授权迁移） | 仓库 `foundation/react-kit/packages/admin-kit`；Admin 复合组件：PageContainer、PageHeader、SearchForm、ProTable（MUI X DataGrid）、FormDialog、ConfirmDialog、StatusBadge、PermissionButton、EmptyState、ErrorState、LoadingState、TableSkeleton、FileUploader、DetailSection、StatCard、PageSection、ActionButton、DateField、TreePanel、ToastProvider/useToast；基于 MUI、MUI X Community 与默认主题预设，不重实现基础组件；项目以精确版本依赖消费 |
| `@xiaoshitou1997/design-tokens` | 1.0.0 | 已定版已发布 GPR（历史已发布坐标保留） | 仓库 `foundation/react-kit/packages/design-tokens`；项目导入 `tokens.css` 并消费语义键 |
| Admin 工程模板（`admin-fullstack`、`java-service`、`react-admin`、`bootstrap.mjs`） | revision 0.4.0 | 随仓分支演进，不发版 | `mv-project-bootstrap/templates/`；用 `bootstrap.mjs` 以 `--template admin-fullstack` 在目标目录实例化；前端消费 MUI、MUI X Community、默认主题预设、admin-kit 复合组件与多级菜单树 |
| 验证参照应用（`verification/asset-management`） | 对应模板 0.4.0 | 本地验证样本，非发布资产 | 仓库 `foundation/verification/asset-management/`；用于公共资产与模板验收证据 |

Web 端基础组件库为 MUI（`@mui/material`），表格/日期/树/图标扩展为 MUI X Community 四件（`@mui/icons-material`、`@mui/x-data-grid`、`@mui/x-date-pickers`、`@mui/x-tree-view`，日期适配 `dayjs`），精确版本按 mv-engineering-governance 技术栈基线锁定（当前版本见基线行），不在本表另登记；模板 `manifest.json`、项目 `package.json` 与 lockfile 保持一致。共享默认 MUI 主题预设 `@xiaoshitou1997/mui-theme` 与 Admin 复合组件 `@xiaoshitou1997/admin-kit` 在表中登记，项目不得自建 MUI 令牌映射或在本地重实现 admin-kit 已提供的通用复合组件。公共资产目录：`https://github.com/xiaoshitou1997/skills/tree/main/foundation`。模板版本真源是 `mv-project-bootstrap/templates/admin-fullstack/manifest.json`；候选发行的制品 SHA256、依赖版本与源码身份以候选发行清单（`candidate-release-manifest.json` / `SHA256SUMS.txt`）为准，不在本表手抄摘要。

## 消费判据

1. **候选与正式渠道区分**：未获负责人授权发布前，Java/React 候选资产（0.2.0 core/test-support、0.3.0 app-shell、0.1.0 mui-theme/admin-kit 等）与 Admin 模板 revision 0.4.0 一律标注「本地候选」，不得写成已从远端正式渠道可用；发布后在仓库与候选清单更新状态，再同步本表单行。
2. **精确版本、无 SNAPSHOT**：项目声明公共资产精确版本（如坐标版本），不使用 `SNAPSHOT` 或范围版本；`pom.xml` 的 starter 版本属性、前端 `package.json`、`baseline.lock.json` 与模板 `manifest.json` 保持一致。
3. **项目不复制公共运行时代码**：模板是薄模板；包络、错误码、机制件、安全双链、探针、应用壳、请求层从版本化依赖获得，基础组件从 MUI 依赖获得，表格/日期/树/图标从 MUI X Community 依赖获得，Admin 通用复合组件从 admin-kit 依赖获得；项目不重写副本，模板不携带公共运行时副本。
4. **定位方式**：Skill 文档与脚本不写本机绝对路径；模板实例化用已安装 mv-project-bootstrap 的 `${SKILL_ROOT}/templates/bootstrap.mjs` 执行，公共资产源码维护在仓库 `foundation/`，由用户从 `xiaoshitou1997/skills` 获取同版本资产；本地候选安装只作为验证通道，不替代正式渠道验收。
5. **升级与偏离**：资产版本升级走 mv-software-evolution 的升级预览、应用、验证与回退流程；偏离走 mv-engineering-governance「依赖引入与升级」并记 ADR。
6. **凭据**：GPR 读取凭据只经环境变量（`MV_PACKAGES_TOKEN` / `NODE_AUTH_TOKEN`）或宿主凭据存储注入，不写入 Skill、模板、项目配置或日志。

本文件只登记公共资产坐标与消费判据；发行流程与内部结构归仓库 `foundation/` 与 packages 工作流，专业消费条款归各专业 Skill。
