# module-sample（后端 CRUD 垂直切片样板）

以 `Sample` 为占位实体的完整业务域样板：实体、仓储、服务、管理端控制器、载体、错误码枚举。按本表改名后复制进项目对应包，业务字段照 `name` 的形态添加；机制一律来自 `mv-boot-starter`，不在样板外重写。

## 改名映射

| 占位 | 改为 | 说明 |
| --- | --- | --- |
| `Sample` | `<Entity>`（如 `GuestMessage`） | 类名前缀，各文件同步 |
| `sample` | `<entity>` kebab | 包外路径片段：路由 `/api/v1/admin/samples`、校验键 `validation.sample.*` |
| `app` | 项目业务包根（模板实例化时由 bootstrap 改名映射处理） | |
| `190001/190002` | 从错误码域分配表取本域号 | 域内顺编号 |

## 落位步骤

1. 复制 `entity/ repository/ service/ controller-admin/ request/ response/ error/` 到项目 `src/main/java/<业务包>/` 对应子包。
2. 错误码并入本域枚举（或新建 `<Entity>ErrorCodeEnum`，形态照 `error/SampleErrorCodeEnum.java`）；双语键补 `error.<域>.<语义>.message` 与 `validation.sample.name.notblank` / `validation.sample.name.size` 两类键（messages_zh_CN / messages_en_US 各一份）。
3. 迁移追加：`CREATE TABLE <table> (...)`（列形态照实体，含 `version` 与审计四列，表名复数）。
4. 唯一性判重、删除前引用检查（照样板的 existsByName / existsByNameAndIdNot 形态，按业务引用关系补）。
5. 复制后跑 `run_checks.py` 与 `mvn verify`，零违例即落位完成。
6. 实体新增枚举字段必须标 `@Enumerated(EnumType.STRING)`（缺省按序号落库，DB CHECK 拒行报通用 409）。
7. 新增公开（未认证）端点必须同步在项目 PublicSecurityConfig 放行——securityMatcher 与 GET permitAll 两处都加，漏加即 401。

## 边界

本样板是复制源不是运行时依赖；项目落位后即业务代码，按业务自由扩展字段与规则。机制问题回 starter，不在样板里改。
