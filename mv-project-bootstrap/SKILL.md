---
name: mv-project-bootstrap
description: 新项目从零初始化可运行骨架时使用：仓库布局与模块划分、Spring Boot 后端骨架、运营管理后台工程（企业资产后台或 shadcn-admin 二开，按基线判定落位）、用户端网页工程、用户端 H5/小程序/uni-app 工程、数据库首迁与种子数据、环境配置与 .env 样例、CI 样例、本地验证收尾；既有项目新增端或新增模块的落位。用户说初始化项目、开新仓库、搭骨架、新增一个端（含 uni-app 端）即触发。系统形态判定归 mv-architecture-design，技术栈基线归 mv-engineering-governance（按其判定与基线落位，不重复判定）；骨架代码写法归 mv-backend-engineering（后端）与 mv-frontend-engineering（前端）；设计体系与形态 Profile 归 mv-design-system；镜像构建与交付编排归 mv-delivery-engineering。
---

# 新项目初始化

面向新项目的从零到可运行骨架：仓库布局、所需应用初始化、交付与环境配置一次落位。技术栈定版之后的业务编码、既有项目的常规功能开发不归本 skill。初始化产出的骨架按域持续遵守 mv-backend-engineering、mv-frontend-engineering、mv-database-engineering、mv-integration-engineering 与 mv-testing-engineering，不重复其条款；优先级：用户明确需求和项目已采纳的规范 / ADR → mv-engineering-governance 技术栈基线 → 生态默认。

## 开始前确认

先按 mv-requirements-engineering「需求分析」的项目上下文条款读取已有项目上下文，复用已确认的范围与业务约定；初始化不重新定义业务模型。开始前确认：项目名与应用名（APP 名，部署侧同用）、需要的后端、角色端（管理端、用户端）与用户端载体（网页、H5、小程序等）、仓库形态（单仓多模块或多仓）、基础设施范围（是否需要 PostgreSQL、Redis、RabbitMQ、RustFS）。只对会影响本次初始化且资料中缺失的决策补充确认，不默认全量端全量设施。纯前端、无数据库或已有后端的任务只初始化所需部分，不附带新增 Spring Boot、数据库或认证系统。

## 仓库布局判据

系统形态（单体共用、按端分离、按域拆分、微服务）已由 mv-architecture-design 形态判定条款确定，本节不重复判定，只把已定形态落成目录与模块；用户后台与运营管理后台指前端界面，用户端后端与管理端后端指服务，术语同该节。

1. 单仓多模块为默认载体形态：多数双端项目共用 `<project>-service` 和 `<project>-web`，内部按路由、布局及权限区分两端；形态判定为按端分离的 C 端双端产品，落 `-user-service`、`-admin-service` 与实际需要的前端工程，分别部署；形态例外与理由记录在 mv-architecture-design 的形态判定条款，本节只落位。单端项目只建需要的端。
2. 出现独立团队、独立发布节奏或独立访问控制的模块才拆多仓，不为「看起来干净」拆仓。
3. 模块与目录命名按 mv-backend-engineering 模块命名闭集执行：目录名即模块名，端词固定占用 `admin`（管理端）、`user`（用户端），不与域词混用。
4. 后端接口契约是类型真源；被外部项目消费即拆 api 模块；前端类型从契约生成或集中映射，不在页面重复手写后端字段。

## 初始化步骤

只执行已确认范围对应的步骤；后端、各前端、数据库与基础设施均按实际需要落位，不把完整示例当作每个项目的必建清单。

1. 建仓库：执行 `git init`，默认分支 `main`，开发分支 `dev`。初始化不自动授权提交；用户未明确要求提交且项目未确认提交授权时继续搭建骨架，保留工作区与暂存区。用户明确要求首次提交或项目已确认首次提交授权时，首个提交为空提交并在 `main` 先行推送，命令与固定提交消息按 mv-git-publisher「新仓库首次提交与推送」执行；推送后创建并切换 `dev` 分支，README、骨架代码等内容提交在 `dev` 进入。
2. 后端骨架：Spring Boot 4 + JPA + PostgreSQL + Flyway 首迁（V1 建表与种子数据）、统一包络、readiness/liveness 双探针、错误码枚举与双语资源骨架、`.dockerignore` 与 `Dockerfile.delivery`（按 mv-delivery-engineering 构建契约字面模板：eclipse-temurin:25-jre、非 root 10001、端口 8080）；模块划分按「仓库布局判据」。企业 Java 资产可用时从薄模板起步——资产仓 mv-foundation 的 java-service 薄模板有可用版本即复制实例化（改名映射见模板 README），装配件不重写：依赖声明、接线、应用壳、首迁机制表、冒烟与 CI 接线是模板承载件，重写即第二真源；业务件与模板未覆盖件按本清单后续步骤落位；资产不可用期按本条既有形态手工装配。
3. 运营管理后台界面：共用 Web 时在同一工程内初始化管理路由与布局；独立时初始化管理端工程。起步基线按 mv-frontend-engineering vite-spa-guide「后台基线」判定落位：企业前端资产可用时从企业资产起步（消费判据见 frontend-guide「企业前端资产消费」）；资产未可用期间以 shadcn-admin（github.com/satnaing/shadcn-admin）直接二开起步，按项目实际功能适配裁剪（与当前项目无关的演示页面、菜单项、按钮、演示数据全部删除，侧栏导航裁剪到只剩当前项目菜单），细则按 mv-frontend-engineering 的 Vite SPA 条款执行；对接后端包络与 RBAC 权限点（多用户系统；单管理员工具端无权限点）。
4. 用户端网页（按需）：确认公开网站与用户后台（Portal）的范围；共用 Web 时在同一工程内初始化相应路由、布局和权限，独立时初始化用户端网页工程。用户端网页不设模板基线，技术选型按产品形态与用户确认；网站和 Portal 可共用工程或按独立发布、技术需求分开。
5. 用户端 H5/小程序（按需）：运行时形态按 mv-engineering-governance 技术栈基线前端运行时形态登记落位——移动端按运行形态三问选型（需要 App 壳或内嵌 H5 → uni-app，需要小程序 → Taro，纯移动浏览器页 → React H5），以项目技术基线已登记的形态为准，不设默认；已选 Taro 的工程条款见 mv-frontend-engineering 的 Taro 条款，已选 uni-app 的一致性条款见 mv-frontend-engineering uni-app-guide（工程细节待实仓抽提，抽提前按项目实仓现状落位并在交付说明记录）；App 使用 H5 时按项目确定原生壳与平台能力并逐项验证。
6. 环境配置：基础设施依赖不跨项目共享，PostgreSQL、Redis、RabbitMQ、RustFS、SFTPGo 按项目需要纳入项目部署栈（一项目一 stack/ns，编排、healthcheck、凭据注入按 mv-delivery-engineering 的 compose 条款）；本地开发连接信息走项目 `.env`。`.env.example` 只记录配置键与占位值并纳入版本控制，真实 env 文件保持未跟踪。`.gitignore` 忽略 `.env*` 并以 `!.env.example` 放行样例。
7. 首次迁移与种子数据：需要数据库的项目建立 V1；已确认的 RBAC 权限点、菜单及字典按实际范围加入种子数据（幂等 upsert），与代码同版本发布。种子脚本不含任何账号凭据：初始管理员由启动期初始化器按环境变量注入并幂等 upsert（单管理员工具端与多用户后端同一套种子机制，见 mv-security-engineering「认证」）。不预置订单、会员、支付等未确认业务表，也不为无管理端的项目创建演示菜单。
8. CI 样例：PR 触发「编译 + lint + 单测」工作流样例（GitHub Actions），作为项目最小门禁起点按项目演进调整；口径与样例正文见 [repo-layout](references/repo-layout.md) 的 CI 样例条款。
9. 本地验证：宿主前台直启跑通每个后端入口与前端工程（前台可见窗口运行、Ctrl-C 可停），逐入口验证配置、探针和对应端联调，记录「编译/启动/首屏」证据后收尾。

初始化产出可运行的骨架仓库（端按需）、env 样例与 CI 样例；需要数据库时产出首次迁移。交付说明记录布局形态与理由、依赖栈组成与隔离方式、偏离基线项及对应 ADR、各端本地验证证据、未初始化的端与原因。

## 硬约束

- **初始化不连生产**：全流程只接触本地与开发环境。
- **提交须由用户明确要求或取得项目已确认的提交授权**；首次提交为空提交并先行推送，不夹带文件。
- **环境变量样例不含真实密钥**，占位值即可；真实凭据经运行时注入，不进仓库；数据分级与凭据要求按 mv-security-engineering 落位。
- **版本与依赖一律取自 mv-engineering-governance 技术栈基线**，不引入基线外依赖；确需偏离先走选型流程产出简版 ADR。
- 初始化只执行已确认范围，不默认全量端全量设施。

## 输出与边界

初始化产物与交付说明在其小节内写明；验证结果如实记录，未执行的检查明确写「未执行」，不写成「通过」。

跨 skill 边界：系统形态判定归 mv-architecture-design，技术栈选型与基线维护归 mv-engineering-governance，本 skill 按其结论落位；骨架代码写法归 mv-backend-engineering 与 mv-frontend-engineering（按端），测试写法归 mv-testing-engineering；设计体系落位、令牌覆盖脚手架与形态 Profile 归 mv-design-system；镜像构建、compose 编排与交付管线归 mv-delivery-engineering；认证与凭据安全判据归 mv-security-engineering；提交与推送按 mv-git-publisher 且需授权；本机工具链准备归 mv-toolchain-manager。

## 参考

按需读取，不全文加载——参考文件是判据与做法的真源，正文条目内「按 [xx]」指针是执行路由：

- [references/repo-layout.md](references/repo-layout.md) — 单仓多模块布局、目录树样例、共享契约与类型同步、依赖部署与本地拓扑、CI 样例。
- [references/init-checklist.md](references/init-checklist.md) — 各端初始化步骤详单与逐端验收清单。
