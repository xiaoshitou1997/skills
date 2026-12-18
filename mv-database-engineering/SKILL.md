---
name: mv-database-engineering
description: 设计数据库 schema、编写迁移脚本、定枚举落库与值域封闭形态、大表在线 DDL 与 expand–contract 迁移时使用：字段命名、索引与约束判据、迁移版本顺序与幂等回填、迁移执行通道与大表在线变更。用户说设计订单表字段和索引、按业务规则设计表结构与索引、建表、写迁移、定字段、加索引、定值域落库形态即触发。慢 SQL 瓶颈定位与性能测量方案归 mv-performance-engineering，本 skill 只在需要 schema、索引、约束或迁移设计变更时触发；Java 侧数据访问实现（N+1、事务、投影、JPA 写法）归 mv-backend-engineering；领域建模归 mv-requirements-engineering，值域形态判定归 mv-architecture-design「关键规则」；备份与恢复演练归 mv-reliability-engineering。
---


# 数据库工程

schema、迁移与数据工程能力域：表与字段命名、schema 建模、索引与约束判据、迁移脚本纪律、大表在线 DDL、expand–contract 兼容迁移、枚举落库与值域封闭承载、SQL 审查。references 是条款真源，正文按参考清单路由读取对应文件作答，不以正文摘要替代全文。

## 适用与非适用

适用：新表与字段设计、字段类型与约束落位、索引设计、值域落库承载（CHECK / 种子表 / 真表外键）、迁移脚本编写与审查、幂等回填与分批限速、大表在线 DDL、expand–contract 迁移节奏、迁移失败处理与迁移计划记录。

不适用（归其他 skill）：

- Java 侧数据访问实现（查询、事务、锁、投影、JPA 写法、N+1）判据真源在 mv-backend-engineering java-guide「数据库与事务」与 spring-guide「JPA 数据访问」；本域管 schema 与迁移工程，不管应用内取数写法。
- 实体关系、领域建模与值域形态判定（封闭/开放、扩展驱动方）归 mv-architecture-design；本域承接其结论的落库承载（CHECK、种子表、真表外键）与迁移。
- 备份、恢复演练与留存执行归 mv-reliability-engineering；慢查询瓶颈定位与性能测量归 mv-performance-engineering。
- 迁移的部署执行与顺序编排归 mv-delivery-engineering 部署契约；本域定脚本纪律与执行通道判据。

规则冲突优先级：用户明确需求 → 本规范 → 工具默认行为。

## 输入契约

开始设计或编写迁移前取得并记录以下信息；缺项先问用户或上游 skill，不按字段名猜测：

- 业务实体、字段语义、必填性、唯一性与业务状态：来自已确认需求或领域模型（mv-requirements-engineering）与架构设计结论；未确认字段语义标「待确认」。
- 值域形态结论与扩展驱动方（封闭枚举 / 种子表 / 开放真表）：来自 mv-architecture-design 值域条款；未判定先回该域确认，本域不自行定性。
- 数据库类型与版本：团队基线 PostgreSQL，既有项目按项目技术基线；已执行迁移版本清单与校验和状态、现有 schema/数据字典、项目迁移目录与执行通道。
- 数据规模与增长：涉及表当前行数、日增量、热点查询与写入并发、数据保留要求；未提供时只能输出设计草案并标「待确认」，不生成可执行的大表在线方案。
- 变更窗口与环境：可用的测试库/代表性数据量环境、在线变更窗口与审批通道；生产执行权限与窗口由 mv-delivery-engineering 安排，本域不假设。

缺失处理：缺少已执行迁移清单时先只读盘点迁移目录与版本表，不修改；无法取得任何环境执行记录时迁移计划标 BLOCKED，不声称版本安全。

## 执行步骤

1. 读取 [references/schema-design.md](references/schema-design.md) 与 [references/schema-migrations.md](references/schema-migrations.md)，确认本次变更类型（新表 / 加列 / 改约束 / 索引 / 回填 / 种子数据 / 大表 DDL / 收缩删除）。
2. 按 schema-design 建模：表粒度、主键与业务唯一键、字段类型与可空性、库层约束、外键删除动作、值域落库形态、索引查询模式；命名公式与实体映射引用 mv-backend-engineering java-guide「数据库与事务」，本域不重复应用层条款。
3. 按 schema-migrations 判定迁移路径：版本号顺延、expand–contract 阶段、在线 DDL 算法与锁等待超时、长事务排查、回填游标与限速、失败后前向修复；填写 [references/migration-plan-template.md](references/migration-plan-template.md)。
4. 编写迁移脚本：全环境一份，方言差异按 `db/migration/{vendor}` 分目录；已执行迁移不重编号、不改写；脚本含清晰注释与关联变更编号。
5. 执行机检（复用已有骨架检查，不自造第二套）：在项目内执行 `python3 <项目根>/scripts/backend-checks/run_checks.py <项目根>`；项目未携带脚本时使用仓库真源 mv-backend-engineering/scripts/backend-checks/run_checks.py 对项目根只读执行。核对 R1 Flyway 命名、R2 索引/约束命名、R12 精确数值列类型、R13 容量一致性、F12 实体浮点字段禁令与实体 `@Table` 显式表名，显式取退出码并记录结果标记行。
6. 执行 SQL 与迁移审查：按 [references/schema-review-template.md](references/schema-review-template.md) 逐项核对 SQL 审查判据、锁风险、回填可重入、expand–contract 兼容、破坏性操作与种子幂等；在代表性数据量测试库迁移干跑或执行 `EXPLAIN` 并记录证据。
7. 输出交付物；未执行的检查写「未执行」，缺失工具或环境写 BLOCKED，不写成通过。

## 质量验收与阻断

完成条件：schema 设计逐项有依据（值域结论、数据规模、查询模式）；迁移脚本满足版本与重编号纪律；迁移计划与审查模板字段齐备；机检显式退出码为 0 且结果标记行为通过；验证证据（测试库干跑 / 计划分析 / 回填校验）与未执行项均登记。

阻断项（任一命中即 BLOCKED 或退回修改，不得交付为通过）：

- 已执行迁移被改写、重命名、重编号、删除或复用版本号。
- 大表 DDL 未判定在线路径、未设置锁等待超时、未排查长事务；并发建索引在事务内执行或失败后未处理 invalid 索引。
- 收紧 `NOT NULL` / `UNIQUE` / CHECK 前未回填、查重或非空校验；回填不可重入、无游标或未限速。
- 破坏性操作跳过 expand–contract 阶段；旧版本应用仍依赖的列被删除。
- 值域形态或字段语义未确认仍写入可执行迁移；种子数据非幂等或覆盖业务行。
- 骨架机检失败未修复，或机检脚本缺失/未执行却声称通过；测试库干跑或计划分析缺失且未标「未执行」/BLOCKED。
- 迁移脚本含明文凭据或敏感数据。

## 输出契约

- 设计说明与审查记录：按 [references/schema-review-template.md](references/schema-review-template.md) 填写，含 schema 核对、索引审查、迁移脚本审查、机检证据与发现项状态。
- 迁移脚本：`V{n}__动词_对象.sql`（方言目录按项目），以及按 [references/migration-plan-template.md](references/migration-plan-template.md) 填写的迁移计划（含 expand–contract 阶段、回填计划、大表判定、执行通道、验证证据、阻断与未执行项）。
- 验证证据：机检命令、退出码与结果标记行；测试库迁移干跑或 EXPLAIN 结果；回填行数与抽样记录；未执行与 BLOCKED 清单。
- schema/数据字典变更说明（文档格式归 mv-technical-documentation）。

## 协作边界

- Java 侧数据访问实现（查询、事务、锁、投影、JPA 写法）判据真源在 mv-backend-engineering 的 java-guide「数据库与事务」与 spring-guide「JPA 数据访问」；本域管 schema 与迁移工程，不管应用内取数写法。
- 实体关系、领域建模与值域形态判定（封闭/开放、扩展驱动方）归 mv-architecture-design；本域承接其结论的落库承载（CHECK、种子表、真表外键）与迁移。
- 备份、恢复演练与留存执行归 mv-reliability-engineering；慢查询瓶颈定位与性能测量归 mv-performance-engineering。
- 迁移的部署执行与顺序编排归 mv-delivery-engineering 部署契约；本域定脚本纪律与执行通道判据。
- 统一错误码、API 契约与幂等语义归 mv-integration-engineering；安全数据分级与凭据保护归 mv-security-engineering。

## 参考清单

- [references/schema-design.md](references/schema-design.md) — 表与键建模、字段类型与约束、值域落库承载、索引设计、SQL 审查判据
- [references/schema-migrations.md](references/schema-migrations.md) — 迁移执行通道、版本与重编号纪律、大表在线 DDL 方言、expand–contract、回填、失败处理
- [references/migration-plan-template.md](references/migration-plan-template.md) — 迁移计划模板（基本信息、阶段表、回填与在线判定、执行通道、验证证据、脚本骨架）
- [references/schema-review-template.md](references/schema-review-template.md) — schema 与迁移审查模板（设计核对、索引审查、脚本审查、机检映射、发现项）
- 机检复用：mv-backend-engineering `scripts/backend-checks/`（`check_resources.py` R1/R2/R12/R13、`check_structure.py` 实体 @Table 与 F12、`run_checks.py` 统一入口）；机检映射与局限见其 README。
