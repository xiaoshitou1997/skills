# admin-fullstack 组合模板

Java + Spring Boot + React + TypeScript Admin 的最小可运行工程组合，由 `templates/bootstrap.mjs` 组合 `java-service` 与 `react-admin` 实例化。

## 组成

- 后端：复用 `templates/java-service`（`mv-boot-starter` 版本化依赖、Flyway、探针、安全接线、最小空壳与冒烟）；
- 前端：复用 `templates/react-admin`（MUI、MUI X Community、`@xiaoshitou1997/design-tokens`、`mui-theme`、`admin-kit`、`core`、`app-shell`、`test-support` 版本化依赖、Vite/TypeScript、默认 MUI 主题预设、多级菜单树与复合组件冒烟）；
- 生成器：`templates/bootstrap.mjs` 负责改名映射、覆盖保护、幂等重复执行，写入 `baseline.lock.json` 与 `.mv-template.json`；拒绝符号链接穿越与越界路径，`--title` 经校验并按 JSX/HTML 上下文转义；
- 不复制任何公共运行时代码；业务菜单、业务实体与业务页面由实例化后的项目实现。

## 候选资产版本

`manifest.json` 为模板组合的资产版本真源：`mv-boot-starter 0.2.0`（无 SNAPSHOT）、`@mui/material 9.6.0`、`@mui/icons-material 9.6.0`、`@mui/x-data-grid 9.20.0`、`@mui/x-date-pickers 9.20.0`、`@mui/x-tree-view 9.19.0`、`@emotion/react 11.14.0`、`@emotion/styled 11.14.1`、`dayjs 1.11.23`、`@xiaoshitou1997/core 0.2.0`、`app-shell 0.3.0`、`mui-theme 0.1.0`、`admin-kit 0.1.0`、`test-support 0.2.0`、`design-tokens 1.0.0`。生成项目的 `package.json`、`pom.xml`（`mv-starter.version`）与 `baseline.lock.json` 必须与之一致。

## 实例化

在仓库根执行：

```bash
node "${SKILL_ROOT}/templates/bootstrap.mjs" --template admin-fullstack \
  --name asset-management \
  --title "资产管理" \
  --group com.example \
  --package com.example.assetmanagement \
  --target verification/asset-management
```

重复执行同一命令应跳过已生成的相同文件；若目标文件被用户修改且未在 `.mv-template.json` 的生成哈希中，生成器停止并报告冲突，不覆盖任何文件。`--dry-run` 只输出计划且同样报告冲突。

## 资产来源

默认 `package.json` 与 `pom.xml` 声明确切版本坐标（见 `manifest.json`）；本地验证阶段可将 `react-kit` 各包用 `npm pack` 打成带版本号的本地测试制品并在生成项目安装，Java 侧用隔离本地 Maven 仓库安装 `mv-parent` 与各模块 `0.2.0` 制品；正式使用须从批准制品渠道安装同版本依赖。本地测试制品不等同于正式发布渠道验证。

## 验收

1. 后端 `mvn -o test-compile` / 配置数据库后 `mvn verify`；
2. 前端 `npm install && npm run build && npm test`；
3. 生成项目实际引用 `mv-boot-starter` 与 `@xiaoshitou1997/*` 包，不在项目内复制公共运行时代码；
4. 重复执行 bootstrap 后业务文件内容不变。
