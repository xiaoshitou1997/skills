---
name: mv-project-bootstrap
description: 新项目从零初始化可运行骨架时使用：仓库布局与模块划分、真实版本化公共资产与薄模板确定性实例化、Spring Boot 后端骨架、运营管理后台工程（首发标准 Admin 工程模板；既有项目过渡形态按兼容条款）、用户端网页工程、用户端 H5/小程序/uni-app 工程、数据库首迁与种子数据、环境配置与 .env 样例、CI 样例、本地验证收尾；既有项目新增端或新增模块的落位。用户说初始化项目、开新仓库、搭骨架、新增一个端（含 uni-app 端）即触发。系统形态判定归 mv-architecture-design，技术栈基线归 mv-engineering-governance（按其判定与基线落位，不重复判定）；骨架代码写法归 mv-backend-engineering（后端）与 mv-frontend-engineering（前端）；设计体系与形态 Profile 归 mv-design-system；镜像构建与交付编排归 mv-delivery-engineering。
---

# 新项目初始化

面向新项目的从零到可运行骨架：仓库布局、所需应用初始化、交付与环境配置一次落位。技术栈定版之后的业务编码、既有项目的常规功能开发不归本 skill。初始化产出的骨架按域持续遵守 mv-backend-engineering、mv-frontend-engineering、mv-database-engineering、mv-integration-engineering 与 mv-testing-engineering，不重复其条款；优先级：用户明确需求和项目已采纳的规范 / ADR → mv-engineering-governance 技术栈基线与公共资产登记 → 生态默认。公共资产坐标、版本与候选/正式状态只读 mv-engineering-governance 的 references/enterprise-assets.md；模板与实例化工具真源在资产仓 mv-foundation 的 templates/ 与 manifest.json，不在本 skill 手工维护版本表。

## 职责定位与适用

- 适用：新项目从零初始化可运行骨架（仓库布局、所需应用初始化、环境配置、CI 样例与本地验证收尾），以及既有项目新增端或新增模块的落位；触发词以 description 为准。
- 非适用：系统形态判定归 mv-architecture-design，技术栈选型与基线维护归 mv-engineering-governance，常规业务功能开发归 mv-application-development，骨架业务代码写法归 mv-backend-engineering（后端）与 mv-frontend-engineering（前端），测试写法归 mv-testing-engineering，镜像构建、交付编排与部署归 mv-delivery-engineering。

## 输入契约（开始前确认）

先按 mv-requirements-engineering「需求分析」的项目上下文条款读取已有项目上下文，复用已确认的范围与业务约定；初始化不重新定义业务模型。

### 必需信息

- 项目名与应用名（APP 名，部署侧同用）。
- 需要的后端、角色端（管理端、用户端）与用户端载体（网页、H5、小程序、uni-app 等）。
- 仓库形态（单仓多模块或多仓）。
- 基础设施范围：是否需要 PostgreSQL、Redis、RabbitMQ、RustFS、SFTPGo 等。
- 公共资产可用性：只读 mv-engineering-governance 的 references/enterprise-assets.md 与资产仓 mv-foundation 的 templates/ 与 manifest.json，记录可实例化模板与候选/正式状态。

### 前置条件

- 系统形态已由 mv-architecture-design 形态判定条款确定；技术栈基线以 mv-engineering-governance 已登记形态为准。
- 初始化不自动授权提交；首次提交须用户明确要求或取得项目已确认的提交授权（按 mv-git-publisher「新仓库首次提交与推送」执行）。
- 工具链就绪：Git、Node（模板实例化）、JDK/Maven（后端）或 Node 包管理器（前端）；缺失时交 mv-toolchain-manager 准备或标记对应端 BLOCKED。

### 缺失处理

- 只对会影响本次初始化且资料中缺失的决策补充确认，不默认全量端全量设施。
- 纯前端、无数据库或已有后端的任务只初始化所需部分，不附带新增 Spring Boot、数据库或认证系统。
- 形态判定结论、技术栈基线或公共资产状态缺失且无法确认时，相关端标记 BLOCKED 并写明缺失项与解除条件，继续不依赖该项的初始化。
- 输入冲突（用户需求与项目已采纳规范 / ADR 或资产状态不一致）记录冲突项，停止依赖该输入的落位并向用户确认。

## 仓库布局判据

系统形态（单体共用、按端分离、按域拆分、微服务）已由 mv-architecture-design 形态判定条款确定，本节不重复判定，只把已定形态落成目录与模块；用户后台与运营管理后台指前端界面，用户端后端与管理端后端指服务，术语同该节。

1. 单仓多模块为默认载体形态：多数双端项目共用 `<project>-service` 和 `<project>-web`，内部按路由、布局及权限区分两端；形态判定为按端分离的 C 端双端产品，落 `-user-service`、`-admin-service` 与实际需要的前端工程，分别部署；形态例外与理由记录在 mv-architecture-design 的形态判定条款，本节只落位。单端项目只建需要的端。
2. 出现独立团队、独立发布节奏或独立访问控制的模块才拆多仓，不为「看起来干净」拆仓。
3. 模块与目录命名按 mv-backend-engineering 模块命名闭集执行：目录名即模块名，端词固定占用 `admin`（管理端）、`user`（用户端），不与域词混用。
4. 后端接口契约是类型真源；被外部项目消费即拆 api 模块；前端类型从契约生成或集中映射，不在页面重复手写后端字段。

## 执行步骤

只执行已确认范围对应的步骤；后端、各前端、数据库与基础设施均按实际需要落位，不把完整示例当作每个项目的必建清单。

0. 输入核对：按输入契约确认范围与前置条件，读取项目上下文、形态判定结论、技术栈基线与公共资产状态；缺失或冲突按输入契约处理并记录 BLOCKED 范围，不自行补全决策。
1. 建仓库：执行 `git init`，默认分支 `main`，开发分支 `dev`。初始化不自动授权提交；用户未明确要求提交且项目未确认提交授权时继续搭建骨架，保留工作区与暂存区。用户明确要求首次提交或项目已确认首次提交授权时，首个提交为空提交并在 `main` 先行推送，命令与固定提交消息按 mv-git-publisher「新仓库首次提交与推送」执行；推送后创建并切换 `dev` 分支，README、骨架代码等内容提交在 `dev` 进入。
2. 后端骨架：Spring Boot 4 + JPA + PostgreSQL + Flyway 首迁（V1 建表与种子数据）、统一包络、readiness/liveness 双探针、错误码枚举与双语资源骨架、`.dockerignore` 与 `Dockerfile.delivery`（按 mv-delivery-engineering 构建契约字面模板：eclipse-temurin:25-jre、非 root 10001、端口 8080）；模块划分按「仓库布局判据」。公共 Java 资产可用时从薄模板确定性实例化：在资产仓 mv-foundation 检出执行 `node templates/bootstrap.mjs --template admin-fullstack --name <project> --title <标题> --group <groupId> --package <package> --target <目标目录>`（仅后端用 `--template java-service`，仅前端用 `--template react-admin`）；`--dry-run` 预览，重复执行幂等跳过未变文件，模板生成文件被修改即冲突退出码 2 且不覆盖，拒绝路径越界与符号链接穿越。装配件不重写：依赖声明、接线、应用壳、首迁机制表、冒烟与 CI 接线是模板承载件，重写即第二真源；业务件与模板未覆盖件按本清单后续步骤落位；资产不可用时标记阻塞或按项目确认的手工装配范围落位，不复制公共运行时代码。
3. 运营管理后台界面：共用 Web 时在同一工程内初始化管理路由与布局；独立时初始化管理端工程。首发标准工程从企业 Admin 模板实例化（模板根 admin-fullstack 的 `app-web` 或 `--template react-admin`），消费版本化 `@xiaoshitou1997/*` 公共包（组件、应用壳、请求层、测试支持与设计令牌，版本与候选状态见 mv-engineering-governance references/enterprise-assets.md）；仅既有项目或资产未可用且经项目确认时按 mv-frontend-engineering vite-spa-guide「后台基线」的过渡基线处理。未经批准不得用第三方后台模板替代首发标准工程；模板产出按项目实际功能裁剪，对接后端包络、CSRF/会话与 RBAC 权限点（触发 RBAC 权限点的形态；单管理员工具端与未建权限点体系的形态不做权限化入口）。
4. 用户端网页（按需）：确认公开网站与用户后台（Portal）的范围；共用 Web 时在同一工程内初始化相应路由、布局和权限，独立时初始化用户端网页工程。用户端网页不设模板基线，技术选型按产品形态与用户确认；网站和 Portal 可共用工程或按独立发布、技术需求分开。
5. 用户端 H5/小程序（按需）：运行时形态按 mv-engineering-governance 技术栈基线前端运行时形态登记落位——移动端按运行形态三问选型（需要 App 壳或内嵌 H5 → uni-app，需要小程序 → Taro，纯移动浏览器页 → React H5），以项目技术基线已登记的形态为准，不设默认；已选 Taro 的工程条款见 mv-frontend-engineering 的 Taro 条款，已选 uni-app 的一致性条款见 mv-frontend-engineering uni-app-guide（工程细节待实仓抽提，抽提前按项目实仓现状落位并在交付说明记录）；App 使用 H5 时按项目确定原生壳与平台能力并逐项验证。
6. 环境配置：基础设施依赖不跨项目共享，PostgreSQL、Redis、RabbitMQ、RustFS、SFTPGo 按项目需要纳入项目部署栈（一项目一 stack/ns，编排、healthcheck、凭据注入按 mv-delivery-engineering 的 compose 条款）；本地开发连接信息走项目 `.env`。`.env.example` 只记录配置键与占位值并纳入版本控制，真实 env 文件保持未跟踪。`.gitignore` 忽略 `.env*` 并以 `!.env.example` 放行样例。
7. 首次迁移与种子数据：需要数据库的项目建立 V1；已确认的 RBAC 权限点、菜单及字典按实际范围加入种子数据（幂等 upsert），与代码同版本发布。种子脚本不含任何账号凭据：初始管理员由启动期初始化器按环境变量注入并幂等 upsert（单管理员工具端与异人群双端管理面落 `admin_users`，同人群团队工具落 `users` 并授予域内角色，同一套种子机制，见 mv-security-engineering「认证」）。不预置订单、会员、支付等未确认业务表，也不为无管理端的项目创建演示菜单。
8. CI 样例：PR 触发「编译 + lint + 单测」工作流样例（GitHub Actions），作为项目最小门禁起点按项目演进调整；口径与样例正文见 [repo-layout](references/repo-layout.md) 的 CI 样例条款。
9. 本地验证：宿主前台直启跑通每个后端入口与前端工程（前台可见窗口运行、Ctrl-C 可停），逐入口验证配置、探针和对应端联调，记录「编译/启动/首屏」证据；把 mv-backend-engineering 的 `scripts/backend-checks/` 复制进项目 `scripts/backend-checks/` 并按 CI 首步执行，前端执行 `python3 <项目根>/scripts/backend-checks/check_frontend.py <前端工程根>`，设计消费执行 `python3 <mv-design-system>/scripts/check_design_usage.py <前端工程根>`，记录命令、退出码与结果标记行后收尾。本地验证收尾清单同时覆盖：示例验收脚本（资产仓 acceptance.mjs）、外部 PostgreSQL 冒烟（连接与管理账号经环境变量注入，不在仓库写凭据）与业务 E2E（前置后端/前端服务、测试账号与浏览器路径经环境变量注入，证据目录置于项目外临时目录）；模板与验收脚本入口仅作验证参考，不把凭据或证据提交入库。未执行或缺失工具标记未执行/BLOCKED，不写成通过。

## 硬约束

- **初始化不连生产**：全流程只接触本地与开发环境。
- **提交须由用户明确要求或取得项目已确认的提交授权**；首次提交为空提交并先行推送，不夹带文件。
- **环境变量样例不含真实密钥**，占位值即可；真实凭据经运行时注入，不进仓库；数据分级与凭据要求按 mv-security-engineering 落位。
- **版本与依赖一律取自 mv-engineering-governance 技术栈基线**，不引入基线外依赖；确需偏离先走选型流程产出简版 ADR。
- **公共资产版本化**：版本坐标、候选/正式状态只引用 mv-engineering-governance 的 references/enterprise-assets.md 与项目基线锁；未正式发行前标注「本地候选」，不宣称已从远端正式渠道可用；不复制公共运行时代码，不在多个 Skill 手工维护重复版本表。
- **模板确定性**：实例化使用资产仓模板根下的 bootstrap.mjs 可重复入口；冲突即停手并保留业务文件，不以覆盖方式强行重刷。
- 初始化只执行已确认范围，不默认全量端全量设施。

## 输出契约

初始化产物（按已确认范围）：

- 可运行骨架仓库：仓库布局与模块划分、所需后端/前端工程、环境配置样例（`.env.example`）、`docs/` 与 `deploy/`、CI 样例；需要数据库时产出 Flyway 首次迁移与种子数据。
- 各端本地验证证据：逐入口记录实际命令、显式退出码、结果标记行与证据路径（首屏、readiness、Flyway 日志等）。
- 交付说明：按 [references/bootstrap-output-template.md](references/bootstrap-output-template.md) 填写——布局形态与理由、依赖栈组成与隔离方式、公共资产版本与候选/正式状态引用（指向 mv-engineering-governance references/enterprise-assets.md，不复制版本表）、模板实例化命令与结果、偏离基线项及对应 ADR、逐端验证证据与未执行/阻塞项、未初始化的端及原因。
- 验证结果如实记录，未执行的检查明确写「未执行」，不写成「通过」。

## 质量验收与阻断

- 完成判定：已确认范围的每个端均完成执行步骤；本地验证逐入口前台启动成功并记录命令、显式退出码与结果标记行；适用机检全部退出码 0 且结果标记行为通过；模板实例化重复执行幂等、无冲突未处置；交付说明模板必填项齐全。
- 失败判定：任一适用构建、启动、探针、迁移、机检或验收脚本退出码非零或输出违例即失败，按失败修复并复跑；模板实例化冲突退出码 2 即停止并保留业务文件，报告冲突路径与处置，不以覆盖方式强行重刷。
- 阻断（BLOCKED）：必需工具链、参考文档、公共资产状态或输入决策缺失导致检查未执行时，标记 BLOCKED 并写明缺失项、影响范围与解除条件；警告、跳过与「未发现」均不视为通过，未执行的检查明确写「未执行」，不写成「通过」。
- 验收命令与证据：后端执行 `python3 <项目根>/scripts/backend-checks/run_checks.py <项目根>`（随骨架复制的 mv-backend-engineering `scripts/backend-checks/`），前端执行 `python3 <项目根>/scripts/backend-checks/check_frontend.py <前端工程根>`，设计资产消费执行 `python3 <mv-design-system>/scripts/check_design_usage.py <前端工程根>`；命令结果记录显式退出码与结果标记行，输出与退出码不一致时以失败侧为准。

## 协作边界

系统形态判定归 mv-architecture-design，技术栈选型与基线维护归 mv-engineering-governance，本 skill 按其结论落位；骨架业务代码写法归 mv-backend-engineering 与 mv-frontend-engineering（按端），测试写法归 mv-testing-engineering；设计体系落位、令牌覆盖脚手架与形态 Profile 归 mv-design-system；镜像构建、compose 编排与交付管线归 mv-delivery-engineering；认证与凭据安全判据归 mv-security-engineering；提交与推送按 mv-git-publisher 且需授权；本机工具链准备归 mv-toolchain-manager。公共资产坐标、版本与候选/正式状态唯一真源为 mv-engineering-governance references/enterprise-assets.md，模板与实例化工具唯一真源为资产仓 mv-foundation；完成初始化后的业务开发协同归 mv-application-development，独立代码审查归 mv-code-review。

## 参考

按需读取，不全文加载——参考文件是判据与做法的真源，正文条目内「按 [xx]」指针是执行路由：

- [references/repo-layout.md](references/repo-layout.md) — 单仓多模块布局、目录树样例、共享契约与类型同步、依赖部署与本地拓扑、CI 样例。
- [references/init-checklist.md](references/init-checklist.md) — 各端初始化步骤详单与逐端验收清单。
- [references/bootstrap-output-template.md](references/bootstrap-output-template.md) — 初始化交付说明模板：布局、依赖栈、公共资产状态、模板实例化记录、偏离项、逐端验证证据与阻塞项。
