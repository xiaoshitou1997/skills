# MCP 工具面契约

MCP（Model Context Protocol）server 是开放能力面向 AI Agent 的协议面：**MCP 工具面契约**由本文件单一持有。工具调用与开放 API 共享同一 Service 层、凭据域、限流与审计，不建第二套业务逻辑——协议层只做映射。传输与部署形态、认证通道选型（凭据复用与 OAuth 演进的取舍）未立法，出现真实部署形态时按 mv-engineering-governance 依赖引入与升级评估、mv-security-engineering 凭据政策补充立法。优先级：用户明确需求与项目已采纳契约 → 本文件 → 工具默认。

## 工具粒度

工具按 Agent 侧自然任务建模，不按内部结构投影——数据表、Service 方法、REST 端点都不自动成为工具。四判据逐工具判定：

| # | 判据 | 判定 |
|---|---|---|
| 1 | 命中：对话里会被一句话点名的业务动作才有工具 | 无自然请求点名的字段级或存储级工具（`get_order_email`、`user_table_crud` 一类）不立 |
| 2 | 互斥：每个任务恰好一个工具命中 | 两个工具命中同一任务即重叠，合并或按权限点与读写性质划界 |
| 3 | 下界：一个工具独立返回可判定的业务结果 | 调用方须拼装中间态才能得出答案的过细工具，合并 |
| 4 | 上界：入参 schema 出现描述「做什么」的动作枚举即拆 | 一个工具一套入参 schema、一套失败语义、一个权限点（`order_manage(action: "ship"|"cancel")` 一类即违例） |

工具面是开放 API 的任务子集，不全量镜像 REST 端点全集；按已确认消费场景筛选，无场景支撑的工具不预留。

## 命名与权限

- 工具名 `域_动作` snake_case 稳定词形，专名优先（`order_ship`、`order_cancel`），不用 `update_status` 加状态枚举；工具改名按契约变更处理。
- 工具与权限点一一对应：不同权限点的动作不共用工具；工具调用以凭据身份过既有权限判定与数据范围过滤，MCP 层不放大权限。
- 写类工具调用按既有审计机制件落审计，操作人记录凭据主体与工具名。

## 契约形态

- description 写给模型：前置条件、参数语义、失败语义；不含凭据与敏感数据。
- inputSchema 与开放 API 的 Req 载体同源同约束（必填、长度、值域、校验口径），不第二套定义。
- 错误映射：Service 层 `Result.code` 非成功即工具结果 `isError`，message 为渲染后可读文案，不输出裸 messageKey；错误码语义按 api-contract「错误码语义」判定。
- 查询类工具强制分页参数（`pageNumber`/`pageSize` 带上限），禁无界全表；写类工具幂等按 api-contract「写接口幂等键」承载（Agent 重试是常态）。
- 不可逆副作用与越出单条数据影响面的动作（删除、批量、导出一类）独立成工具，权限判定与人工确认按工具粒度承载。
- 工具清单变更（新增/改名/弃用）按 [contract-change.md](contract-change.md) 判定兼容性并登记消费方影响，弃用留过渡窗口。

## 边界

本文件只持有 MCP 工具面契约判据；工具的 Java 实现形态归 mv-backend-engineering，凭据与鉴权政策归 mv-security-engineering，同步/异步与集成模式选型归 mv-architecture-design，测试执行归 mv-testing-engineering。工具粒度四判据与 description 语义质量靠评审承载，机检不落（任务建模语义域，无骨架实现形态）。
