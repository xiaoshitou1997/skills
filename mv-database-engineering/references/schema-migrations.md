# Schema 迁移与大表 DDL

适用于 Java 后端项目的 SQL 迁移管理与 schema 变更执行策略（统一 Flyway），与 mv-backend-engineering java-guide「数据库与事务」配套使用。优先级：用户明确需求与项目已采纳迁移流程 → 本文件 → 工具默认。执行通道与工具按项目实际设施选择，项目已采纳的流程优先；schema 设计、字段/索引判据与 SQL 审查见 [schema-design.md](schema-design.md)。

## 执行通道

migrate 由流水线自动执行，人工只参与审批，不手工逐库执行 SQL；发布窗口不承担长 DDL。

| 环境 | migrate 执行方式 | 应用启动行为 |
|---|---|---|
| 开发/测试 | 随应用启动自动执行 | 正常启动 |
| 生产 | 发布流水线步骤或 init job 执行 | 仅 validate，不 migrate |
| 工单治理团队 | 变更平台（Bytebase/Archery 等）审批通过后自动执行 | 仅 validate |

## 脚本管理纪律

- 版本号用全局单调递增整数（`V1__`、`V2__`…），不用日期时间戳式；同一版本脚本全环境只提交一份。脚本描述段用 `动词_对象` 英文 snake_case，命名由机检 R1 校验。
- **已执行迁移不重编号**：任一环境（含开发、测试、预发、生产）应用过的脚本，其版本号、文件名与内容不可改写、不可重命名、不可删除或回收复用；修正只能追加新版本脚本。改动已应用脚本会因校验和不一致使 validate 失败。
- 并行分支版本号冲突：合并前对照主干与各环境已执行版本清单；冲突时保留已执行版本原编号，新脚本顺延取下一个递增版本号，不重排已执行脚本，不用修改校验和、`flyway repair` 或手工改历史表绕过。
- 仅本地未提交且尚未在任何环境执行的脚本可在合并前调整版本号，调整记录写入迁移计划；脚本进入任一环境后按上一条处理。
- 多库项目迁移按方言分目录（如 `db/migration/{vendor}`），方言专属 SQL 不进公共目录；种子/字典数据同样版本化，不以手工导入 dump 作为初始化手段。
- 脚本失败时保留失败记录与数据库状态，先判定失败点与残留对象（如并发索引 invalid 状态），修复后用新脚本或经批准的重试步骤前向修复；不把失败脚本改字后复用原版本号。

## 大表 DDL 判定

千万行级或预计执行超分钟级，先判定执行路径，再决定能否直接进迁移脚本：

1. 能走秒级/在线算法的显式声明算法，不兼容时快速失败，防静默降级成阻塞重建。
2. 执行前排查长事务，设小锁等待超时（MySQL `lock_wait_timeout`、PG `lock_timeout`），锁等待超时即失败重试，防止锁请求排队阻塞全表。
3. 预检（`EXPLAIN ALTER TABLE`、squawk 等 lint）只证明算法，不证明执行瞬间锁队列状态，第 2 步不可省。

### 方言等价写法

团队基线为 PostgreSQL（首列）；其余方言服务既有项目与工单治理场景，不作为新项目选型依据。

| 操作 | PostgreSQL | MySQL 8 | Oracle | SQL Server |
|---|---|---|---|---|
| 秒级加列 | 常量默认值即秒级（11+） | `ALGORITHM=INSTANT` | 天然元数据级 | 天然元数据级（2014+） |
| 在线建索引 | `CREATE INDEX CONCURRENTLY`（迁移须关闭事务） | `ALGORITHM=INPLACE, LOCK=NONE` | `CREATE INDEX ... ONLINE` | `WITH (ONLINE = ON)`（仅企业版） |
| 收紧约束 | `NOT VALID` + `VALIDATE` 两步 | 先回填再变更 | `NOVALIDATE` + `VALIDATE` | 新列+回填+切换 |
| 重建类兜底 | pg_repack / reshape | gh-ost / pt-osc | `DBMS_REDEFINITION` | expand–contract |

TiDB/OceanBase 原生在线 DDL，无需此类声明；MariaDB 兼容 `ALGORITHM` 语法但支持矩阵与 MySQL 有差异、且无 `EXPLAIN ALTER`，不照抄。

## 重建类变更

按数据库版本、表规模与具体 DDL 分别评估锁、扫描及数据重写，不能把改类型、加约束和删列统一判为重建。PostgreSQL 唯一约束可先 `CREATE UNIQUE INDEX CONCURRENTLY`，再以 `ADD CONSTRAINT ... UNIQUE USING INDEX` 关联（核对索引适用条件）；CHECK / 外键按支持范围用 `NOT VALID` + `VALIDATE`，不把该写法套到 UNIQUE。并发建索引须在事务外执行，失败后检查并处理无效索引；耗时重写采用 expand–contract 或已验证的在线工具。gh-ost / pt-osc 仅用于支持的 MySQL 场景。确需外部工具时，migration 记录实际执行与验证结果；无在线条件时安排维护窗口，不在业务高峰直接执行。

## 回填与 expand–contract

- 回填按主键游标分批限速，不放单条大 UPDATE；每批条件可重入（按游标推进并限定仍需更新的行），记录最大已处理主键与批次结果，失败后从断点续跑；加 `NOT NULL`/`UNIQUE` 前先回填并核实无冲突（查重 SQL 与抽样记录写入迁移计划）。
- 种子/字典数据插入幂等：显式冲突目标 `ON CONFLICT (...) DO NOTHING`，不覆盖既有业务行；新增枚举值随版本化迁移更新 CHECK 约束，大表用 `NOT VALID` + `VALIDATE`。
- expand–contract：新增列先可空/带默认（与在用版本兼容），回填或双写后切读，旧列延迟到后续版本删除；每步可与在用版本共存，schema 不依赖反向 DDL 回滚。默认值只对常量安全——易变函数默认值会触发表重写，按大表在线判定处理。
- 列类型变更先判定是否重写：拓宽长度/精度与兼容转换可单步；缩窄、改语义或重写类变更走“新增新列 → 回填 → 切读 → 收缩旧列”。

## 迁移失败与回退

- schema 回退以前向修复脚本为默认：新增补救迁移兼容旧结构，不编辑已执行脚本、不回滚 Flyway 版本表编号制造历史分叉。
- 并发索引失败后先查 `pg_index.indisvalid`，对无效索引执行 `DROP INDEX CONCURRENTLY` 并在新迁移或运维记录中留痕，再重建。
- 迁移半途失败时先确认数据库对象状态与事务能力（支持事务 DDL 的方言回滚当前事务，隐式提交方言逐段核对已生效对象），将现状、残留对象与恢复动作写入迁移计划；无恢复验证不声称已回退。
- 破坏性 contract 阶段前确认旧应用版本已下线、旧列无引用且有数据备份/恢复验证；删除动作在迁移计划中列出影响与验证证据。

## 迁移计划与记录

- 每次 schema 变更使用 [migration-plan-template.md](migration-plan-template.md) 记录基本信息、expand–contract 阶段、回填计划、大表在线判定、执行通道与验证证据；评审使用 [schema-review-template.md](schema-review-template.md)，阻断项清零后方可提交。
- 机检复用 mv-backend-engineering `scripts/backend-checks/`：`check_resources.py` 校验 R1 Flyway 命名、R2 索引/约束命名、R12 精确数值列类型与 R13 容量一致性；`check_structure.py` 校验实体 `@Table` 显式表名与 F12 浮点字段禁令；统一入口 `run_checks.py <项目根>`。机检失败或缺失按阻断项处理（缺失记 BLOCKED），不以人工目检代替。
- 迁移执行结果记录版本号、执行环境、开始与结束时间、退出码与结果标记行、受影响对象与验证证据；未执行的检查明确写「未执行」。

本页为迁移执行策略参考，不替代项目既有变更流程与工单规范；schema 设计与 SQL 审查判据见 [schema-design.md](schema-design.md)，工具选型（gh-ost/pt-osc/变更平台）以团队实际设施为准。
