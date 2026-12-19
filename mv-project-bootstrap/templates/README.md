# templates

项目模板与组合清单：从 `starter-java` / `react-kit` 派生的可实例化项目模板；组合清单声明各资产唯一版本线（单点版本真源）。不发版，随仓分支演进。

## 当前模板与实例化器

- `java-service/`：Java 服务薄模板（依赖 `mv-boot-starter`，仅装配契约与冒烟，不复制 starter 源码）。
- `react-admin/`：React + TypeScript Admin 薄模板（依赖 MUI、MUI X Community、`@xiaoshitou1997/design-tokens`、`mui-theme`、`admin-kit`、`core`、`app-shell`，不复制公共源码）。
- `admin-fullstack/`：Java + React 组合模板；生成时写入 `baseline.lock.json` 与 `.mv-template.json`。
- `bootstrap.mjs`：模板实例化 CLI（`--template java-service|react-admin|admin-fullstack`）。同名项目重复执行跳过未变更文件；模板生成文件被修改即冲突退出码 2 且不覆盖；业务新增文件不受影响。
