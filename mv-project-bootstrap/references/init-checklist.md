# 各端初始化详单

本 skill 初始化步骤的逐端展开；执行顺序按正文编号步骤。只执行当前项目已确认端与组件的条目；无后端或数据库时跳过对应章节。每端收尾以「本地可启动 + 关键验收项通过」为准。

## 后端

0. 公共 Java 资产可用性判定先行：先读 mv-engineering-governance references/enterprise-assets.md 确认 Java Foundation 与模板的版本、候选/正式状态；可用时用 `node "${SKILL_ROOT}/templates/bootstrap.mjs" --template admin-fullstack ... --target <目标目录>`（仅后端用 `java-service`）确定性实例化，`--dry-run` 预览，重复执行幂等跳过，模板生成文件被修改即冲突退出码 2 且不覆盖，拒绝符号链接穿越。模板已承载的装配件——横切骨架固定件（包络/列表容器/全局异常处理/机制件/安全双链，运行时以 `mv-boot-starter` 版本化依赖获得）、探针接线、JSONB FormatMapper、幂等重放元数据迁移、首迁机制表与访问控制表、CI 守卫接线——不重写，第二真源即漂移；业务件与机检脚本（第 3 条）按清单落位。资产不可用时记录阻塞，按项目确认的手工装配范围落位，不复制公共运行时代码。
1. 聚合 POM：Maven + mvnw，模块按布局判据划分，版本对齐基线（Spring Boot 4.0.x、JDK 25）。
2. 依赖纳栈：基础设施依赖不跨项目共享，按项目范围把 PostgreSQL、Redis、RabbitMQ、RustFS 或 SFTPGo 纳入项目部署栈（一项目一 stack/ns，编排、healthcheck、凭据注入按 mv-delivery-engineering 的 compose 条款）；数据库使用 Flyway（`V1__init.sql`）。
3. 横切骨架：统一包络类 `Result`（code/message/data）与统一列表容器 `PageResp<E>`（pageNumber/pageSize/total/items，分页全字段、非分页单页全集）、列表入参基类 `PageReq`（pageNumber/pageSize + 常量与归一 setter）、全局异常处理器（`GlobalExceptionHandler`）、错误码枚举包、双语资源文件（`messages_zh_CN`/`messages_en_US`）、SLF4J 日志配置、`@ConfigurationProperties` 配置类骨架、机检脚本集（mv-backend-engineering `scripts/backend-checks/` 整体复制进项目 CI，构建期首步 `run_checks.py`）。
4. 安全骨架按服务形态三选一（身份域与权限判据见 mv-backend-engineering java-guide「角色与权限」）：**单管理员工具端** `admin_users` 表种子一个管理员账号（env 哈希注入，无权限点与权限种子，形态见 mv-backend-engineering spring-guide「认证配置」）；**同人群团队工具** 单身份域、单登录入口、单 `users` 表，管理能力以域内角色/权限区分（固定二元特权用 `role` 枚举，多角色或细粒度权限升同域 RBAC，不建 `admin_users` 域）——两种形态均不建权限表（升档时按需求建 `@PreAuthorize` + `hasAuthority` 权限点模型）；**异人群双端** 必须实现管理面准入——管理面账号独立表 `admin_users`（与用户面 `users` 表零交集，默认一行=env 种子管理员）+ `hasRole('ADMIN')` 管理面入口防护，用户需求明示按角色区分授权时只在管理端建 RBAC 权限点模型。认证方案按项目确认：多用户系统默认本地密码账号，OIDC 联邦按项目需求加配（IdP 选型是设计前置，完整形态判据见 mv-backend-engineering）。
5. 健康探测：`management.endpoint.health.probes.enabled: true`，readiness/liveness 双探针。
6. 交付文件：每个后端入口各自定义构建目标、配置、端口、探针，`Dockerfile.delivery` 按构建契约字面模板逐字照抄（eclipse-temurin:25-jre、非 root 10001、EXPOSE 8080）；`.dockerignore` 排除 `.git`、`.env*`。
7. 验收：逐入口以前台命令启动成功；各自 readiness 返回 UP；Flyway V1 应用成功；对应端的包络与探针冒烟请求通过，记录命令与结果。

## 运营管理后台

1. 首发标准工程从企业 Admin 薄模板实例化（`admin-fullstack` 的 `app-web` 或 `react-admin`），按 mv-engineering-governance references/enterprise-assets.md 消费版本化 `@xiaoshitou1997/design-tokens`、`mui-theme`、`admin-kit`、`core`、`app-shell`、`test-support`（未正式发行标注本地候选），基础组件统一使用 MUI（`@mui/material`），表格/日期/树/图标使用 MUI X Community 四件，Admin 通用复合组件使用 `@xiaoshitou1997/admin-kit`（精确版本按治理基线锁定），主题只消费共享默认主题预设 `@xiaoshitou1997/mui-theme`；不接受未经批准的第三方后台模板替代首发标准工程。既有项目或资产未可用且经项目确认时，按 mv-frontend-engineering vite-spa-guide「后台基线」的过渡基线（Vite + React SPA + TypeScript strict + MUI 基础组件 + 共享默认主题预设 + 类型化路由，栈细节以项目确认的过渡基线模板为准）处理。
2. 路由前缀：管理端页面路由统一 `/admin/{页面}` 前缀，布局、导航与守卫按前缀收敛，对接后端管理端点 `/api/v1/admin/{资源}`。
3. 衍生裁剪：仅对过渡基线模板执行——与当前项目无关的元素删干净（模板演示数据、示例页面、无关菜单项与按钮全部移除，侧栏导航裁剪到只剩当前项目菜单，删除不用的示例路由并清理路由树）；认证布局壳保留、模板自带第三方认证示例随裁剪移除，认证层替换为项目认证。企业 Admin 模板只保留与实际功能对应的页面与菜单，按公共包消费条款接线。
4. 接入骨架：服务层统一使用公共 `@xiaoshitou1997/core`（包络解析、超时与取消、幂等键工具）与 `@xiaoshitou1997/app-shell`（应用壳、会话、CSRF、请求层接线与多级菜单树，含显式幂等键生命周期）；基础组件统一使用 MUI（`@mui/material`），表格/日期/树/图标使用 MUI X Community 四件，页面与通用复合组件消费 `@xiaoshitou1997/admin-kit`，主题只消费共享默认主题预设 `@xiaoshitou1997/mui-theme`（项目只传语义色彩覆盖）；侧栏使用菜单树：一级目录取业务域名词并与需求域模型及权限树目录/权限码域段对齐，页面挂目录下，多页面至少两级、单页面不强制造目录，不设立不承载业务域的泛化分组名（产品本身确有该业务域时可直接用该域名词），不生成一级平铺菜单；模板须提供亮/暗双主题（默认跟随系统、可手动三态切换）、`zh-CN` / `en-US` 双语切换与 6 种主题色预设切换（默认绿色），三者本地持久化并在首屏渲染前同步读取防闪烁；企业 Admin 模板已承载这些装配，不重新实现；双语文案骨架、错误码映射、RBAC 权限标识消费（触发 RBAC 权限点的形态）按 mv-frontend-engineering 落位。
5. 验收：dev server 启动；已确认认证范围时验证对接后端的真实登录，已确认真实列表及权限范围时验证列表包络与权限点。未确认的认证或列表不构造业务功能；记录对应验收未执行及原因，不声称通过。

## 用户端网页

1. 确认公开网站与用户后台（Portal）范围；用户端网页不设模板基线，技术选型按产品形态与用户确认，共用工程时建立用户路由与布局，独立时新建工程，界面按用户任务设计，基础组件统一使用 MUI（`@mui/material`）并与中后台共用设计令牌与共享默认主题预设 `@xiaoshitou1997/mui-theme`。
2. 公开网站与 Portal 可共用工程或根据独立发布、技术需求拆分；分别按访问范围设置路由、布局和权限。
3. 服务层与类型接入按 repo-layout「共享契约与类型同步」条款。
4. 验收：dev server 启动；核心页面三态渲染正常。

## 环境与交付配置

1. 依赖连接说明与 `.env.example`：连接信息走项目 `.env`（未跟踪）；env 样例只含占位值。
2. `docs/` 与 `deploy/`：两目录必建并以 `.gitkeep` 占位入库；`docs/` 此后只放工程文档（PRD、HLD、LLD、ADR、API 文档等），`deploy/` 落 `compose.delivery.yml` 与交付用 `.env.<env>`（本地准备、未跟踪），编排编写按 mv-delivery-engineering 的 compose 条款执行。
3. `.gitignore` 忽略 `.env*`、`node_modules`、构建产物目录，并以 `!.env.example` 放行不含真实密钥的样例；确认各模块样例可被 Git 跟踪、真实 env 文件仍被忽略。
4. CI 样例入仓（见 repo-layout CI 条款）。
5. 全端收尾：宿主前台直启逐端验证并记录证据；本地验证收尾按项目类型复用 foundation 验收入口（`foundation/verification/asset-management/scripts/acceptance.mjs`）、外部 PostgreSQL 冒烟（连接信息经环境变量注入）与业务 E2E（测试账号、浏览器路径经环境变量注入），证据目录放项目外临时目录，不提交凭据或证据。

## 项目 README

1. 触发时机：各端与环境配置收尾后、初始化交付前生成 `README.md`；章节与顺序固定如下，内容全部取自已确认的选型、配置与布局产物，不虚构未确认信息。
2. 八个固定章节（顺序即文档顺序）：`# {项目名}` 加一句话业务定位；`## 仓库布局`——模块清单表（模块名、包根、职责，按五名同串与布局判据产物）；`## 技术栈`——版本基线与 PostgreSQL/Redis/RabbitMQ 中间件清单（技术栈盘点结论）；`## 本地运行`——工具链版本、依赖栈启动命令、逐模块启动命令、readiness 探针 URL、Flyway 与初始管理员环境变量名（不含值）；`## 配置`——profile 清单、环境变量映射表（kebab-case → 大写转换，含连字符 key 的属性占位符特例）、Secret 注入来源指针；`## 测试`——测试命令与覆盖率基线；`## 文档索引`——`docs/` 文档清单表；`## 交付概要`——指向 mv-delivery-engineering deployment-contract 的引用，不复制内容。
3. 写作判据：只写当前有效用法，不写决策历史；配置与 `application.yml` 同源，不复制第二套；凭据只写变量名与注入来源，不写值；命令必须逐条实际执行过，如实记录结果或标「未执行」。
4. 排除项：联调信息（前端 base URL、代理目标等）不进 README——已由 mv-frontend-engineering 联调信息固定入口承载，README 只留指针；部署细节不进 README——deployment-contract 是唯一全文源。

本文是初始化期的操作展开；初始化完成后的持续开发规范按域归 mv-backend-engineering、mv-frontend-engineering、mv-database-engineering、mv-integration-engineering 与 mv-testing-engineering。
