---
name: mv-integration-engineering
description: 定义模块间、前后端与系统间通信契约时使用：统一包络与 HTTP 状态映射、错误码公式与域分配、幂等键与重放语义、RESTful 端点形态、分页契约、消息体契约、第三方集成防腐层与超时重试契约、MCP 工具面契约（工具粒度与工具清单契约纪律）。用户说定接口契约、定错误码规则、定幂等方案、对接第三方、定消息格式、定 MCP 工具面、工具粒度或评审 MCP 工具清单即触发。服务端实现归 mv-backend-engineering；编写 Controller、Service 等接口实现代码或按分层实现业务接口不触发本 skill，即使用户提到接口、Controller 或 Service，本 skill 只定义契约、不写实现代码；MCP 工具的服务端实现与 @Tool 注解接线同理归 mv-backend-engineering，用户提到 MCP 工具实现、工具落位或 @Tool 方法不触发本 skill；同步还是消息的架构决策归 mv-architecture-design；开放 API 凭据与鉴权归 mv-security-engineering。
---


# 集成契约

系统内外通信与集成契约能力域：契约层判据（包络三段、HTTP 状态映射、错误码公式与域分配、幂等键与重放三分语义、RESTful 端点形态、分页契约、限流响应 429/Retry-After、消息体 `eventId`/`occurredAt` 幂等、第三方集成防腐层与超时重试契约面、MCP 工具面契约、契约变更流程）由本域单一持有，前端与后端实现侧只消费。references 是条款真源，正文按参考清单路由读取对应文件作答。

## 适用与非适用

适用：定义或评审 HTTP API 契约、错误码与编码公式、RESTful 端点/分页/幂等契约、限流响应、异步消息体公共包络与 Webhook 最小契约、第三方集成契约面、MCP 工具面契约、API 契约变更分类与变更记录、契约评审。

不适用（归其他 skill）：

- 服务端实现（Controller/Service/载体实现、校验注解、异常断言、机制件接线、防腐层代码写法）归 mv-backend-engineering；前端消费实现归 mv-frontend-engineering。
- 同步调用还是消息队列、服务拆分与一致性方案归 mv-architecture-design 架构域；本域承接其结论的契约形态立法。
- 开放 API 凭据生成、鉴权与轮换归 mv-security-engineering；本域定契约形态，不管凭据安全政策。
- 跨版本退役、消费方迁移排期与升级执行归 mv-software-evolution；测试执行与证据记录归 mv-testing-engineering。

规则冲突优先级：用户明确需求 → 本规范 → 工具默认行为。

## 输入契约

开始定义或变更契约前取得并记录：

- 业务场景与用例：调用方与被调用方、业务动作与资源词、业务失败场景清单（来自已确认需求与领域模型）；字段含义未确认先标「待确认」，不按字段名猜测。
- 交互方式与消费者：HTTP/消息/Webhook/第三方集成类型；已知消费方（前端、外部对接方、其他模块）与确认状态；跨系统同步或异步结论归 mv-architecture-design。
- 既有契约基线：项目现行 API 文档/OpenAPI/IDL、错误码域分配表、幂等与分页现状、已发布版本与弃用窗口。
- 第三方与异步真实场景：第三方接口文档、测试环境与联调方式、回调重放语义、签名材料引用位置（不写凭据值）；消息 broker/渠道与生产消费边界。
- 验证条件：项目骨架机检脚本是否已复制、测试环境与契约测试入口、权限与授权范围。

缺失处理：缺少消费方清单或业务失败场景时只输出草案并标待确认；缺少第三方文档或测试环境时不虚构对方行为，相关项标 BLOCKED；凭据值不入契约文档与评审记录。

## 执行步骤

1. 读取 [references/api-contract.md](references/api-contract.md) 契约形态真源；涉及变更时读 [references/contract-change.md](references/contract-change.md)，记录格式用 [references/contract-review-template.md](references/contract-review-template.md) 与 [references/api-change-template.md](references/api-change-template.md)。
2. 判定任务类型：新契约设计 / 契约评审 / 契约变更（兼容新增、行为变更、破坏性、弃用）/ 异步消息或 Webhook / 第三方集成 / MCP 工具面；变更按 contract-change.md 判定兼容性等级并列出消费方影响。
3. 定义 HTTP 契约：包络与响应结构、HTTP 状态映射、错误码唯一语义与六位编号公式、域分配表登记、RESTful 端点与动作命名、分页与默认排序、写接口 `Idempotency-Key` 与重放三分语义、限流 `429` + `Retry-After`。
4. 处理异步与第三方最小场景：消息体必带 `eventId`/`occurredAt` 包络（F5 机检）与消费端同事务去重；Webhook 验签与外部事件 id 去重；第三方逐项登记超时预算、重试分类与上限、429/5xx 处理、错误码映射、降级与日志脱敏，默认数值引用 mv-backend-engineering java-guide「外部调用与外部数据」不另立第二套。
5. 若为契约变更：填写 [references/api-change-template.md](references/api-change-template.md)，写明兼容性分级、消费方确认、expand–contract 或版本化阶段与验证证据；跨版本弃用退役交接 mv-software-evolution。
6. 验证：运行项目骨架机检 `python3 <项目根>/scripts/backend-checks/run_checks.py <项目根>`（单模块 `check_contracts.py <项目根>`；项目未复制脚本时以仓库真源 mv-backend-engineering/scripts/backend-checks/ 对项目根只读执行），核对载体形态、错误码与消息包络；按 [references/contract-review-template.md](references/contract-review-template.md) 完成人工评审与契约测试/联调证据，显式取退出码并记录结果标记行。
7. 输出并交接：更新契约文档与错误码域分配表；未执行的检查写「未执行」，缺失工具/环境写 BLOCKED；测试用例与执行交接 mv-testing-engineering，实现交接 mv-backend-engineering 与 mv-frontend-engineering。

## 质量验收与阻断

完成条件：契约文档/变更单/评审记录字段齐备；每个业务失败场景有唯一错误码且域分配表已更新；写接口幂等与重放语义已定义；兼容性分级与消费方影响已登记；异步消息/Webhook/第三方集成按对应最小场景清单逐项登记；机检退出码为 0 且结果标记行通过；契约测试与人工评审结论、未执行项均登记。

阻断项（任一命中即 BLOCKED 或退回修改，不得交付为通过）：

- 错误码重复、跨域段、复用旧码扩展语义或使用笼统常量（`OPERATION_FAILED` 一类）；HTTP 状态与包络码映射冲突。
- 创建类 POST 或动作子路径缺少 `Idempotency-Key` 契约，或重放三分语义、TTL 未定义；第二份幂等实现未经评审。
- 破坏性变更未给消费方清单与 expand–contract / 版本化路径；未确认消费方仍宣称兼容。
- 异步消息缺少 `eventId` 或 `occurredAt`；消费端无同事务去重；Webhook 无验签或外部事件去重。
- 第三方集成未登记超时预算、重试分类、错误映射、降级或回调幂等；凭据明文进入文档或记录。
- 机检失败未修复，或脚本缺失/未执行却声称通过；契约测试/联调缺失且未标「未执行」/BLOCKED。

## 输出契约

- 契约定义：项目 API 契约文档/OpenAPI/IDL 与错误码域分配表更新；消息体与第三方集成契约面登记；不复制后端实现代码。
- 变更记录：按 [references/api-change-template.md](references/api-change-template.md) 填写变更单（差异、分级、消费方、分阶段发布、证据、回退/前向修复、未决项）。
- 评审记录：按 [references/contract-review-template.md](references/contract-review-template.md) 填写评审结论、发现项状态与未执行/BLOCKED 项。
- 验证证据：机检命令、退出码与结果标记行；契约测试/消费方确认结果与证据位置。

## 参考清单

- [references/api-contract.md](references/api-contract.md) — 契约层唯一真源：包络、状态映射、错误码、RESTful、分页、幂等、限流、异步消息与 Webhook 最小契约、第三方集成契约面、机检与人工判据映射
- [references/mcp-tool-contract.md](references/mcp-tool-contract.md) — MCP 工具面契约：工具粒度四判据、命名与权限对应、契约形态映射、边界与人工评审判据
- [references/contract-change.md](references/contract-change.md) — API 契约变更分类、兼容性判定、expand–contract 流程与兼容性检查清单
- [references/api-change-template.md](references/api-change-template.md) — API 变更记录模板（差异、分级、消费方、阶段计划、验证证据、风险）
- [references/contract-review-template.md](references/contract-review-template.md) — 契约评审记录模板（端点/错误码/幂等/限流/异步/第三方/机检/发现项）
- 机检复用与关系：mv-backend-engineering `scripts/backend-checks/`。`check_contracts.py` 是文本级载体契约检查（A/B/C/E 组：载体命名、条目方向、单字段包装、Page 族边界、集成层导入、字段与投影词形），不检查运行期行为、幂等实现与错误码业务语义；错误码唯一性与消息包络分别由 `check_resources.py` R6 与 `check_structure.py` F5 覆盖；统一入口 `run_checks.py <项目根>`。条款与机检同源，映射见该目录 README。

## 边界

本 skill 只持有契约层判据与变更/评审流程；服务端实现与防腐层代码归 mv-backend-engineering，前端消费归 mv-frontend-engineering，同步/异步与集成模式选型归 mv-architecture-design，凭据与鉴权政策归 mv-security-engineering，测试执行与证据归 mv-testing-engineering，跨版本退役与迁移执行归 mv-software-evolution。
