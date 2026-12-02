# 仓库布局与基础设施拓扑

mv 团队项目仓库布局默认形态与共享契约约定；配合本 skill「新项目初始化」判据使用。既有项目以实际布局为准。

## 单仓多模块布局

默认目录形态（端按项目需要裁剪；目录名即模块名，后缀取闭集）：

```text
<project>/
├── pom.xml                  根父 POM：聚合后端模块，项目名 = 仓库根目录名
├── <project>-common/        公共设施：异常、常量、工具（不带端词）
├── <project>-service/       可运行入口：controller/ 平铺，端点按域资源组织
├── <project>-entity/        可选：第二个可运行消费者出现才拆，默认并入 service 分包
├── <project>-web/           用户端网页（含按需 Portal）与运营管理后台共用的前端工程
├── <project>-user-mp/       用户端 Taro H5/小程序（按需，一工程双编译目标）
├── docs/                    工程文档：PRD、HLD、LLD、ADR、API 文档等
├── deploy/                  项目级交付定义：compose.delivery.yml、交付 env
├── .env.example             环境变量样例（占位值）
└── .github/workflows/       CI 样例
```

- 目录名即模块名逐字相同（Maven artifactId、npm name 均取目录名），后缀闭集与切片词规则见 mv-coding-standards 模块命名条款。
- 前端工程不进后端聚合 pom；后端模块不引用前端目录。
- 多仓拆分判据见正文「仓库布局判据」；微服务间调用的 api 契约模块与 Feign 判据见 mv-coding-standards 附录 [appendix-microservices.md](appendix-microservices.md)；跨项目集成的暴露方拆 api 模块并发包共享，消费方仅引用该模块，不复制 DTO 源码。
- 每个仓库必建 `docs/` 与 `deploy/`：`docs/` 只放工程文档（PRD、HLD、LLD、ADR、API 文档等），代码、配置与交付物不入内；`deploy/` 只放项目级交付定义——`compose.delivery.yml` 与交付用 `.env.<env>`（本地准备、未跟踪），编排细则归 mv-delivery-standards。镜像定义不进 `deploy/`：各交付模块内 `Dockerfile.delivery` 按构建契约字面模板逐字照抄。

### C 端双端产品形态

后端按体量取两种形态之一：**单入口**（默认，`<project>-service` 一个可运行服务，controller/ 平铺、RBAC 权限点区分端，判据见 mv-coding-standards「三种布局」单入口）或**按域微服务**（每服务独占自己的数据库与实体，跨服务数据访问只经 `-api` 契约）。不存在共享数据访问模块的多入口形态——服务分离即各自管库，共享数据层的多部署单元是分布式单体反模式。前端多工程照旧：`<project>-user-web/`（公开网站与按需 Portal，选型按产品与用户确认）、`<project>-admin-web/`（material-kit-react 衍生）、`<project>-user-mp/`（按需），各工程独立构建部署，分别配置认证、授权、探针和发布回滚。仅有小程序时不创建用户端网页。

```text
<project>/
├── <project>-service/           单入口形态（默认）：用户端与管理端共用
│   …或按域微服务形态：
├── <project>-user-service/      用户域服务：独占用户数据与库
├── <project>-admin-service/     管理域服务：独占管理侧数据；跨域数据经 -api 契约访问
├── <project>-<域>-api/          被其他服务消费的域才建
├── <project>-user-web/          用户端网页（公开网站与按需 Portal）
├── <project>-admin-web/         运营管理后台界面
├── <project>-user-mp/           用户 H5/小程序（按需）
├── docs/                        工程文档（PRD、HLD、LLD、ADR、API 文档等）
└── deploy/                      项目级交付定义（compose.delivery.yml、交付 env）
```

每个服务独立构建和部署，分别配置认证、授权、探针和发布回滚；数据所有权随服务划定——谁拥有数据，谁提供契约，消费方只见契约不见表。分离入口不要求拆分域服务；仅有小程序时不创建用户端网页。现有 mv-delivery-standards 契约要求同项目一个 stack，且多服务 Compose 不能完成生产晋级；项目交付方案须明确这一限制和可用交付方式，不能声称当前脚本已支持该拓扑。

### 双端微服务完整形态（形态条款与 Feign 契约见 mv-coding-standards 附录 appendix-microservices.md）

用户端 + 管理端 + 多域微服务的完整形态（域按业务裁剪）：

```text
<project>/
├── <project>-user-service/      接入层：用户端入口，聚合各域服务
├── <project>-admin-service/     接入层：管理端入口
├── <project>-task-service/      定时任务与消息消费进程
├── <project>-order-service/     服务层：订单域微服务
├── <project>-member-service/    服务层：会员域微服务
├── <project>-product-service/   服务层：商品域微服务
├── <project>-order-entity/      仅跨服务共享实现的域才拆
├── <project>-common/  <project>-user-api/  <project>-admin-api/
├── <project>-user-web/          用户端网页（选型按产品与用户确认）
├── <project>-user-mp/           用户端小程序 + 移动端 H5（Taro 一工程双目标）
├── <project>-user-mobile/       用户端 App 壳（按需加载 Taro H5，原生能力按项目确认）
├── <project>-admin-web/         管理端（material-kit-react 衍生）
├── docs/                        工程文档（PRD、HLD、LLD、ADR、API 文档等）
├── deploy/                      项目级交付定义（compose.delivery.yml、交付 env）
└── .env.example  .github/workflows/
```

接入层（端词切片的入口）与域服务层（域词切片）是两个功能层级：端入口聚合域服务、对外提供 `/api/v1` 契约，域服务不对公网暴露；两者共存不构成「同一层级混用按端切与按域切」。归属单一端的模块带端词切片：网页走 `-user-web`，移动端 H5 与小程序是 `-user-mp` 的两个编译目标（一份代码两个部署物），App 壳按需使用 `-user-mobile` 并加载 Taro H5，壳与原生能力方案按项目确认；契约模块按端拆 `-user-api`/`-admin-api`；`-common` 为跨端公共设施，不带端词。

## 共享契约与类型同步

- 契约真源是后端：接口经 springdoc/OpenAPI 暴露（`springdoc-openapi` starter，`/v3/api-docs`），接口文档与契约同源生成，不手写第二份。OpenAPI 文档按面分组导出：web 面（`/api/v1/uc`、`/api/v1/admin`）与 external 面（`/api/v1/external`）各自成组——前者是前端类型真源，后者供外部系统；internal 面（`/api/v1/internal`）面向 Feign 消费方，不导出。
- 前端类型来源二选一并全项目一致：经 OpenAPI 生成器从 `/v3/api-docs` 生成 TS 类型，或依据后端接口契约集中映射（`types/api` 集中定义）；不散落各页面重复声明，也不强制创建 api 模块。
- 后端字段变更同步前端类型的责任在变更方：契约变更交付说明或 PR 描述列出受影响端，前端类型与映射层在同一变更内更新。

## 依赖部署与本地拓扑

基础设施依赖不跨项目共享：每个项目部署自身全部服务与依赖（一项目一 stack/ns），PostgreSQL、Redis、RabbitMQ、RustFS、SFTPGo 等随项目栈交付，任何环境不共享实例；编排文件 `compose.delivery.yml` 与交付用 `.env.<env>` 落仓库 `deploy/`，编排、healthcheck、凭据注入归 mv-delivery-standards 的 compose 条款。本地开发连接信息走项目 `.env`（保持未跟踪，`.env.example` 只含占位值）；真实凭据由用户配置到未跟踪的本地环境文件或进程环境，不进入对话、日志或仓库。本地业务进程在宿主前台直启，宿主不安装或运行 Docker。

## CI 样例

- 最小门禁：PR 触发「后端编译 + 单测」「各端 lint + typecheck + 单测」两条 job，样例用 GitHub Actions，只为已存在的后端或前端模块建立对应 job；跑不通的流水线不入主干。
- 交付类检查（镜像构建、部署）不在 CI 样例内，归 mv-delivery-standards 的交付流程。

本文只定仓库布局与本地拓扑；后端模块命名细则归 mv-coding-standards，交付编排与部署归 mv-delivery-standards。
