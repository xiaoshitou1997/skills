# java-service 薄模板

企业 Java 服务薄模板（J3 裁决的装配形态）：运行时一律以依赖获得（mv-boot-starter 聚合，GPR 版本化制品），模板只承载装配契约——依赖声明、接线、最小空壳、冒烟与 CI/gate 接线；不复制 starter 源码。骨架行为契约由七域等价测试（starter-java 各模块）钉死，实体↔DDL 一致性由冒烟启动（Flyway 首迁 + Hibernate 校验）在每次启动验证。

## 模板承载什么

| 件 | 内容 | 真源 |
| --- | --- | --- |
| 依赖声明 | 根聚合 POM + 服务模块 POM，`mv-boot-starter` 版本单点（`mv-starter.version`，对齐企业资产发行版） | mv-engineering-governance 技术栈基线 |
| 接线 | `application.yml`（配置原语形态 + JSONB FormatMapper 接线 + Flyway）；`Application` 显式扫描 starter 包（`scanBasePackages` 含 starter 根 + `@ConfigurationPropertiesScan`——starter 未挂自动装配注册件，admin.* 配置属性随扫描注册；业务包名替换时两处同步） | common-skeleton「application.yml（配置原语形态）」 |
| 最小空壳 | 应用壳 + 三个空双语 bundle（业务键位）+ `V1__init.sql`（机制表与访问控制表首迁，DDL 逐字取自骨架各节） | common-skeleton |
| 冒烟 | 上下文启动 + readiness/liveness 双探针 UP（CI 用 service container；本地直连 dev 库——宿主不装 Docker） | init-checklist 后端验收 |
| CI/gate 接线 | CI 工作流：backend-checks 机检步（脚本由 mv-project-bootstrap 按 init-checklist 第 3 条整体复制进 `app-service/scripts/backend-checks/`——单一分发源在 skill，模板不携带副本防漂移）+ `mvn verify` 冒烟；`Dockerfile.delivery` 逐字基线；`deploy/compose.delivery.yml` 单服务模板 + postgres 栈 | build-contract / compose-rules / resources-logging |

## 实例化（mv-project-bootstrap 第 2 步承载）

1. 复制本模板目录为项目仓库根，按下表改名（五名同串：目录名、artifactId、`spring.application.name`、compose 服务名与 APP 名一致）：

| 占位 | 改为 | 出现位置 |
| --- | --- | --- |
| `app` | `<project>`（项目名 = 仓库根目录名） | 根 pom artifactId、服务 pom parent 引用 |
| `app-service` | `<app>-service`（APP 名即部署身份） | 目录名、artifactId、name、`spring.application.name`、compose 服务名 |
| `com.example` | 项目 groupId | 两个 pom |
| 包 `app` | 项目业务包 | `src/main/java/app/`、`src/test/java/app/`、`Application` 的 scanBasePackages |
| `app-net`/`postgres-data` | 随栈名派生 | compose（栈名 = 产品名小写） |

2. 业务件按需落位（错误码枚举与双语键、业务实体与迁移 V10+、控制器/服务层），判据归 mv-backend-engineering 各条款，不回模板补写。
3. 机检脚本由 bootstrap 复制进位后，改名映射完成即机检自洽（`D2` 五名同串、`SK1` 走 starter 装配形态零违例）；实例化未完成前对模板树跑机检会命中占位名违例——机检是对实例化产物的门，不是对模板的门。
4. 前端工程按 init-checklist 各端条款另行初始化（react-kit 资产可用性按 ADR-9 二分判定，不在本模板范围）。

## 凭据与运行

- GPR 消费凭据：classic PAT（`read:packages`）——本地放 `~/.m2/settings.xml`（server id=`github`，密码用 `${env.MV_PACKAGES_TOKEN}` 形态引用环境变量，不写明文）；CI 仓配 secret `MV_PACKAGES_TOKEN`（工作流模板已接线）。
- 启动需要 `ADMIN_USERNAME` 与 `ADMIN_PASSWORD_HASH`（BCrypt，明文拒载）——种子管理员由 security starter 的初始化器幂等 upsert；无配置即拒启（fail-fast 安全语义）。哈希含 `$2a` 字样，不进未加引号的 `source`（`$2` 被位置参数展开吃掉后骨架拒载），经进程环境、`docker --env-file` 或按行切值脚本注入。
- 本地冒烟：`mvn verify`（数据源连 dev 库）；CI 冒烟由 workflow 的 postgres service 承载。

## 边界

本模板是装配起点，不承载立法：条款判据一律见对应 skill（路由按 mv-project-bootstrap SKILL 参考）；模板内容与真源条款冲突时以条款为真源并回改模板。React 薄模板见 `templates/react-admin/`；组合模板与实例化器见 `templates/admin-fullstack/` 与 `templates/bootstrap.mjs`。
