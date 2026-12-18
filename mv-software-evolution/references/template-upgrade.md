# 模板升级与业务文件保护

适用范围：由薄模板生成的 Java/React/Admin 工程升级到新模板修订。优先级：项目已采纳规范/ADR → 本规范 → 模板工具默认。模板与公共资产坐标见 mv-engineering-governance 的 enterprise-assets.md；模板初始化参数与确定性语义见 mv-project-bootstrap。

## 生成清单与锁定文件

- `.mv-template.json` 由模板初始化工具生成，含 `schemaVersion`、`template`、`revision`、`project` 与 `files`（相对路径 → 生成时内容 SHA-256）。禁止手改清单欺骗冲突检测。
- `baseline.lock.json` 记录模板标识、修订、工具链与公共资产坐标；升级后须与新模板 manifest 对齐。
- 清单内文件 = 模板生成资产；清单外文件 = 项目业务文件或用户新增文件，默认受保护。

## 影响面分类（脚本判据）

`scripts/classify_upgrade.py <项目根>` 只读核对磁盘摘要与清单：

| 分类 | 判据 | 升级处置 |
| --- | --- | --- |
| generated-unmodified | 清单内有记录且当前 SHA-256 一致 | 可由新模板对应文件替换；替换前备份 |
| generated-modified | 清单内有记录但摘要不一致 | 业务已改动，禁止自动覆盖；进入人工合并清单 |
| generated-missing | 清单内有记录但文件不存在 | 人工确认是否属于有意删除；未确认不自动补回 |
| business-files | 不在清单内的文件（忽略依赖/构建目录） | 业务资产，升级禁止覆盖、移动、删除 |

脚本退出 0 表示分类完成，退出 2 表示缺少或非法 `.mv-template.json`，不得据此强行升级。

## 干跑与应用

1. 在临时目录或目标项目执行模板初始化工具干跑：`node <模板根>/bootstrap.mjs --template admin-fullstack --name <项目名> --group <groupId> --package <包名> --title <标题> --target <项目根> --dry-run`（模板根由项目或交付配置提供，禁止写死本机绝对路径；参数以实际模板 README 为准）。
2. 干跑输出 `write`（将写入/替换的未改动生成文件）、`skip`（内容一致）、`conflicts`（业务已改动或路径异常）；有冲突退出码 2。预期冲突是业务文件保护生效的证据，不得删除业务改动换取无冲突。
3. 去冲突后再正式应用：仅允许无冲突或冲突已人工合并完成；应用前按升级编号备份将被替换文件与清单。
4. 应用后重新运行分类脚本：原先需替换的文件应转为未改动生成文件，人工合并文件仍为 modified 属预期；业务文件数量与内容保持。
5. 禁止把 `node_modules`、`target`、构建产物和业务新增文件加入模板清单。

## 回退

- 恢复备份中的生成文件、`.mv-template.json` 与 `baseline.lock.json` 到升级前版本；人工合并文件按合并前副本恢复；业务文件全程未改动故无需恢复。
- 依赖锁文件按升级前备份恢复并重装；复跑升级验证矩阵中受影响项。
- 回退失败时保留现场与备份，不重复覆盖；登记阻塞并向项目负责人报告。

本文件只定义模板升级与业务文件保护机制；公共依赖兼容、数据库前向演进与回退判定见 compat-and-rollback.md。
