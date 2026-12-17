---
name: mv-database-engineering
description: 设计数据库 schema、编写迁移脚本、定枚举落库与值域封闭形态、大表在线 DDL 与 expand–contract 迁移时使用：字段命名、索引与约束判据、迁移版本顺序与幂等回填、迁移执行通道与大表在线变更。用户说建表、写迁移、定字段、加索引、定值域落库形态即触发。Java 侧数据访问实现（N+1、事务、投影、JPA 写法）归 mv-backend-engineering；领域建模归 mv-requirements-engineering，值域形态判定归 mv-architecture-design「关键规则」；备份与恢复演练归 mv-reliability-engineering。
---


# 数据库工程

schema、迁移与数据工程能力域：表与字段命名、索引与约束判据、迁移脚本纪律、大表在线 DDL、expand–contract 兼容迁移、枚举落库与值域封闭承载。references 是条款真源，正文按参考清单路由读取对应文件作答。

## 边界

- Java 侧数据访问实现（查询、事务、锁、投影、JPA 写法）判据真源在 mv-backend-engineering java-guide「数据库与事务」与 spring-guide「JPA 数据访问」；本域管 schema 与迁移工程，不管应用内取数写法。
- 实体关系、领域建模与值域形态判定（封闭/开放、扩展驱动方）归 mv-architecture-design；本域承接其结论的落库承载（CHECK、种子表、真表外键）与迁移。
- 备份、恢复演练与留存执行归 mv-reliability-engineering；慢查询瓶颈定位与性能测量归 mv-performance-engineering。
- 迁移的部署执行与顺序编排归 mv-delivery-engineering 部署契约；本域定脚本纪律与执行通道判据。

规则冲突优先级：用户明确需求 → 本规范 → 工具默认行为。

## 参考清单

- [references/schema-migrations.md](references/schema-migrations.md) — schema 迁移与大表 DDL：执行通道、脚本纪律、在线 DDL 方言写法、expand–contract
