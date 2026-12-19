# @xiaoshitou1997/core

服务层机制包。判据真源：frontend-guide「数据获取与服务层」——HTTP 服务层机制（包络解析、超时与取消、幂等键、错误码映射）取本包，**第二套包络语义即设计错误**。

## 判据 → 机制映射

| 判据 | 机制 |
|---|---|
| 统一 base URL | `createClient({ baseUrl })`，组件不散落裸 `fetch` 与硬编码地址 |
| 错误包络解析 | `code/message/data` 三段，仅 `code === 100000` 判成功；非包络响应统一兜底并保留原始 HTTP 状态 |
| 超时与取消 | 每请求 `AbortSignal.timeout` 与调用方 `signal` 合并（`AbortSignal.any`） |
| 幂等键 | `newIdempotencyKey()` 生成 UUID，`idempotencyKey` 选项注入 `Idempotency-Key`；同一意图重试同键，成功后弃用 |
| 错误码映射 | `mapError(code, message, envelope)` hook；未收录错误码走统一兜底并记录原始码，系统 message 原样保留 |
| 分页签名承载 | `buildPageQuery({ pageNumber, pageSize, ...筛选 })`——分页参数必填（禁无界全表），前端不传排序字段 |
| 竞态 | `latestOnly(fn)`：仅采纳最后一次调用结果，先前结果抛 `StaleResultError`，调用方按需静默 |

## 服务层形态（分页由函数签名承载，不在组件拼查询串）

```js
import { createClient, buildPageQuery, newIdempotencyKey } from '@xiaoshitou1997/core';

const request = createClient({ baseUrl: '/api', timeout: 10_000 });

// 列表：分页与筛选都在签名上
export const listUsers = (page) =>
  request('/users', { query: buildPageQuery({ pageNumber: page.pageNumber, pageSize: page.pageSize, keyword: page.keyword }) });

// 创建：前端生成幂等键，同一意图重试同键
export const createUser = (payload, intentKey = newIdempotencyKey()) =>
  request('/users', { method: 'POST', body: payload, idempotencyKey: intentKey });
```

## 测试

```powershell
npm test   # node --test，全离线 mock fetchImpl
```
