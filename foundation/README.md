# foundation

公共工程资产工作区：skills 仓库内的 Java Starter、React 公共组件包与参照验证应用源码（单仓多模块形态；owner `xiaoshitou1997`；公开仓库）。本目录不参与 Skill 安装；项目经版本化坐标消费这里的发布物。

## 目录

| 目录 | 内容 | 发布物 |
|------|------|--------|
| `starter-java/` | Java Starter（公共工程骨架与横切设施，Java 25 + Spring Boot 4） | Maven 包 `io.github.xiaoshitou1997:mv-boot-starter-*` → GitHub Packages |
| `react-kit/` | React 公共组件包 workspace（design-tokens、mui-theme、admin-kit、core、app-shell、test-support、ui） | npm 包 `@xiaoshitou1997/*` → GitHub Packages |
| `verification/` | 参照验证应用与验收入口 | 不发版，随仓分支演进 |

项目模板与实例化器（`java-service`、`react-admin`、`admin-fullstack`、`bootstrap.mjs`）在本仓库 `mv-project-bootstrap/templates/`，随 mv-project-bootstrap Skill 分发。

## 发布（CI）

仓库根 `.github/workflows/packages.yml`：仅对 `foundation/**` 与工作流自身的 main 推送或手动触发；Maven 发布前查询注册表同版本是否已存在——已存在只执行构建验证、不重复发布，npm 同版本跳过发布。**迁移期状态**：`@xiaoshitou1997/*` 与 `mv-parent` 等包名当前由原 mv-foundation 仓库的 GitHub Packages 持有，skills 仓库工作流暂无写权限——推送只做构建验证，发布经 `workflow_dispatch` 手动触发，待包访问授权或原包删除迁移后恢复推送自动发布。

- Maven 仓库：`https://maven.pkg.github.com/xiaoshitou1997/skills`
- npm 注册表：`https://npm.pkg.github.com`，scope `@xiaoshitou1997`
- 发布凭据：Actions 内置 `GITHUB_TOKEN`（`packages: write`），零 PAT 存储

## 版本与消费

- **版本不可变**：同版本重复发布被服务端拒绝（Maven 409 / npm publish-over），升级必须换版本号；npm 发历史版本必须显式 `--tag`（latest 单调性）。
- **消费凭据**：GitHub Packages 读取需凭据——classic PAT `read:packages`，经环境变量注入，凭据本体不进任何仓库文件：
  - npm：项目 `.npmrc` 两行——`@xiaoshitou1997:registry=https://npm.pkg.github.com` + `//npm.pkg.github.com/:_authToken=${NODE_AUTH_TOKEN}`
  - Maven：`settings.xml` `<server><id>github</id><username>xiaoshitou1997</username><password>${env.MV_PACKAGES_TOKEN}</password></server>`（id 与 pom 的 distributionManagement 一致）
- 轮换基准 90 天（classic PAT）。

## 与规范的关系

资产版本坐标与候选/正式状态登记在 mv-engineering-governance 的 references/enterprise-assets.md；项目模板消费流程归 mv-project-bootstrap；本目录只承载资产实现、参照验证与发布契约。契约一致性核对入口：`node tests/verify_candidate_consistency.mjs`（仓库根执行）。
