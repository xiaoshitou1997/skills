---
name: mv-integration-engineering
description: 定义模块间、前后端与系统间通信契约时使用：统一包络与 HTTP 状态映射、错误码公式与域分配、幂等键与重放语义、RESTful 端点形态、分页契约、消息体契约、第三方集成防腐层与超时重试契约。用户说定接口契约、定错误码规则、定幂等方案、对接第三方、定消息格式即触发。服务端实现归 mv-backend-engineering；同步还是消息的架构决策归 mv-design-standards；开放 API 凭据与鉴权归 mv-security-standards。
---


# 集成契约

系统内外通信与集成契约能力域：契约层判据（包络三段、HTTP 状态映射、错误码公式与域分配、幂等键与重放三分语义、RESTful 端点形态、分页契约、消息体 `eventId` 幂等、限流响应 429/Retry-After、防腐层边界与超时重试契约）由本域单一持有，前端与后端实现侧只消费。

## 真源迁移登记（R2 步二收口）

契约判据真源现居 mv-backend-engineering java-guide「API 与错误」与「外部调用与外部数据」（包络、状态映射、错误码公式与通用域表、幂等键、RESTful 形态、外部调用超时重试）；本 skill 是契约 owner，R2 步二把契约层条款迁移入本 skill references 并消解两处重叠，机制实现判据（载体定型、校验注解、异常与断言、脱敏实现、机制件骨架字面）仍归 mv-backend-engineering。迁移完成前回答契约问题按 java-guide 对应节判据作答，不以本节概要替代条款全文。

## 边界

- 服务端实现（Controller/Service/载体实现、校验注解、异常断言、机制件接线）归 mv-backend-engineering；前端消费实现归 mv-frontend-engineering。
- 同步调用还是消息队列、服务拆分与一致性方案归 mv-design-standards 架构域；本域承接其结论的契约形态立法。
- 开放 API 凭据生成、鉴权与轮换归 mv-security-standards；本域定契约形态，不管凭据安全政策。
- 消息队列、Webhook 等非 HTTP 通道的契约立法待首个真实场景登记（稀疏政策：无场景不写条款）。

规则冲突优先级：用户明确需求 → 本规范 → 工具默认行为。
