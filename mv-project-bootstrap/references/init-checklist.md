# 各端初始化详单

本 skill 初始化步骤的逐端展开；执行顺序按正文编号步骤。只执行当前项目已确认端与组件的条目；无后端或数据库时跳过对应章节。每端收尾以「本地可启动 + 关键验收项通过」为准。

## 后端

0. 企业 Java 资产可用性判定先行：资产仓 mv-foundation 的 java-service 薄模板有可用版本时，后端骨架从模板实例化起步（复制 + 改名映射，见模板 README；模板自带 CI 工作流与机检步，机检脚本由第 3 条装位）；模板已承载的装配件——横切骨架固定件（包络/列表容器/全局异常处理/机制件/安全双链，运行时以 `mv-boot-starter` 依赖获得）、探针接线、JSONB FormatMapper、首迁机制表与访问控制表——不重写，第二真源即漂移。资产不可用期跳过本条，按 1-8 手工装配。
1. 聚合 POM：Maven + mvnw，模块按布局判据划分，版本对齐基线（Spring Boot 4.0.x、JDK 25）。
2. 依赖纳栈：基础设施依赖不跨项目共享，按项目范围把 PostgreSQL、Redis、RabbitMQ、RustFS 或 SFTPGo 纳入项目部署栈（一项目一 stack/ns，编排、healthcheck、凭据注入按 mv-delivery-engineering 的 compose 条款）；数据库使用 Flyway（`V1__init.sql`）。
3. 横切骨架：统一包络类 `Result`（code/message/data）与统一列表容器 `PageResp<E>`（pageNumber/pageSize/total/items，分页全字段、非分页单页全集）、列表入参基类 `PageReq`（pageNumber/pageSize + 常量与归一 setter）、全局异常处理器（`GlobalExceptionHandler`）、错误码枚举包、双语资源文件（`messages_zh_CN`/`messages_en_US`）、SLF4J 日志配置、`@ConfigurationProperties` 配置类骨架、机检脚本集（mv-backend-engineering `scripts/backend-checks/` 整体复制进项目 CI，构建期首步 `run_checks.py`）。
4. 安全骨架按认证形态：多用户系统默认实现管理面准入——管理面账号独立表 `admin_users`（与用户面 `users` 表零交集，默认一行=env 种子管理员）+ `hasRole('ADMIN')` 管理面入口防护，不建权限表；用户需求明示按角色区分授权时才建 RBAC 权限点模型（`@PreAuthorize` + `hasAuthority`，判据见 mv-backend-engineering java-guide「角色与权限」）；认证方案按项目确认：多用户系统走 OIDC 联邦（IdP 选型是设计前置，完整形态判据见 mv-backend-engineering），单管理员工具端 `admin_users` 表种子一个管理员账号（env 哈希注入，无权限点与权限种子，形态见 mv-backend-engineering spring-guide「认证配置」）。
5. 健康探测：`management.endpoint.health.probes.enabled: true`，readiness/liveness 双探针。
6. 交付文件：每个后端入口各自定义构建目标、配置、端口、探针，`Dockerfile.delivery` 按构建契约字面模板逐字照抄（eclipse-temurin:25-jre、非 root 10001、EXPOSE 8080）；`.dockerignore` 排除 `.git`、`.env*`。
7. 验收：逐入口以前台命令启动成功；各自 readiness 返回 UP；Flyway V1 应用成功；对应端的包络与探针冒烟请求通过，记录命令与结果。

## 运营管理后台

1. 起步基线按 mv-frontend-engineering vite-spa-guide「后台基线」判定落位：企业前端资产可用时从企业资产起步；资产未可用期间以 shadcn-admin（github.com/satnaing/shadcn-admin）直接二开为基准起步：Vite + React SPA + TypeScript strict + shadcn-ui（TailwindCSS + RadixUI）+ TanStack Router（栈细节以 shadcn-admin 为权威）。
2. 衍生裁剪：与当前项目无关的元素删干净——模板演示数据、示例页面（tasks/users/charts 一类模板自带页面）、无关菜单项与按钮全部移除，侧栏导航数据裁剪到只剩当前项目菜单，删除不用的示例路由并清理路由树；认证布局壳保留、模板自带第三方认证示例随裁剪移除，认证层替换为项目认证。
3. 接入骨架：服务层封装（统一 base URL、包络解析、超时与取消）、双语文案骨架、错误码映射、RBAC 权限标识消费（多用户系统）。
4. 验收：dev server 启动；已确认认证范围时验证对接后端的真实登录，已确认真实列表及权限范围时验证列表包络与权限点。未确认的认证或列表不构造业务功能；记录对应验收未执行及原因，不声称通过。

## 用户端网页

1. 确认公开网站与用户后台（Portal）范围；用户端网页不设模板基线，技术选型按产品形态与用户确认，共用工程时建立用户路由与布局，独立时新建工程，界面按用户任务设计。
2. 公开网站与 Portal 可共用工程或根据独立发布、技术需求拆分；分别按访问范围设置路由、布局和权限。
3. 服务层与类型接入按 repo-layout「共享契约与类型同步」条款。
4. 验收：dev server 启动；核心页面三态渲染正常。

## 用户端 H5/小程序

1. 运行时形态按 mv-engineering-governance 技术栈基线前端运行时形态登记落位——移动端按运行形态三问选型（需要 App 壳或内嵌 H5 → uni-app，需要小程序 → Taro，纯移动浏览器页 → React H5），以项目技术基线已登记的形态为准，不设默认；本节以已立条款的 Taro 形态展开：`taro init`（React 语法 + TypeScript），编译目标 weapp + h5。
2. 工程条款按 mv-frontend-engineering 的 Taro 条款：路由与 tabbar、样式 rpx 基准、平台差异 API 走适配层。
3. 请求层复用判断：与用户端网页接口一致时共享服务层封装（抽共享包或初始化时复制并声明同步责任），不一致时独立封装并保持包络一致。
4. 验收：`npm run dev:h5` 启动；`dev:weapp` 构建产物可在微信开发者工具打开。
5. uni-app 形态：写法规范待从实仓抽提立法，本版不预设条款；初始化按项目实仓现状落位，并在交付说明记录所用工程形态与偏离。

## 环境与交付配置

1. 依赖连接说明与 `.env.example`：连接信息走项目 `.env`（未跟踪）；env 样例只含占位值。
2. `docs/` 与 `deploy/`：两目录必建并以 `.gitkeep` 占位入库；`docs/` 此后只放工程文档（PRD、HLD、LLD、ADR、API 文档等），`deploy/` 落 `compose.delivery.yml` 与交付用 `.env.<env>`（本地准备、未跟踪），编排编写按 mv-delivery-engineering 的 compose 条款执行。
3. `.gitignore` 忽略 `.env*`、`node_modules`、构建产物目录，并以 `!.env.example` 放行不含真实密钥的样例；确认各模块样例可被 Git 跟踪、真实 env 文件仍被忽略。
4. CI 样例入仓（见 repo-layout CI 条款）。
5. 全端收尾：宿主前台直启逐端验证并记录证据。

## 项目 README

1. 触发时机：各端与环境配置收尾后、初始化交付前生成 `README.md`；章节与顺序固定如下，内容全部取自已确认的选型、配置与布局产物，不虚构未确认信息。
2. 八个固定章节（顺序即文档顺序）：`# {项目名}` 加一句话业务定位；`## 仓库布局`——模块清单表（模块名、包根、职责，按五名同串与布局判据产物）；`## 技术栈`——版本基线与 PostgreSQL/Redis/RabbitMQ 中间件清单（技术栈盘点结论）；`## 本地运行`——工具链版本、依赖栈启动命令、逐模块启动命令、readiness 探针 URL、Flyway 与初始管理员环境变量名（不含值）；`## 配置`——profile 清单、环境变量映射表（kebab-case → 大写转换，含连字符 key 的属性占位符特例）、Secret 注入来源指针；`## 测试`——测试命令与覆盖率基线；`## 文档索引`——`docs/` 文档清单表；`## 交付概要`——指向 mv-delivery-engineering deployment-contract 的引用，不复制内容。
3. 写作判据：只写当前有效用法，不写决策历史；配置与 `application.yml` 同源，不复制第二套；凭据只写变量名与注入来源，不写值；命令必须逐条实际执行过，如实记录结果或标「未执行」。
4. 排除项：联调信息（前端 base URL、代理目标等）不进 README——已由 mv-frontend-engineering 联调信息固定入口承载，README 只留指针；部署细节不进 README——deployment-contract 是唯一全文源。

本文是初始化期的操作展开；初始化完成后的持续开发规范按域归 mv-backend-engineering、mv-frontend-engineering、mv-database-engineering、mv-integration-engineering 与 mv-testing-engineering。
