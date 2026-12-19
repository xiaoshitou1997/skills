// 夹具测试：正例=判据逐条数命中（包络成功/同键重试/最后结果采纳），反例=包络错误、非包络兜底、
// 超时、取消、分页参数缺失、过期结果判废。全离线，mock fetchImpl，不起服务。
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  createClient, parseEnvelope, ApiError, StaleResultError,
  buildPageQuery, newIdempotencyKey, latestOnly, SUCCESS_CODE,
} from './client.mjs';

const ok = (data) => ({ code: SUCCESS_CODE, message: '成功', data, traceId: 't0' });

const mockFetch = (status, payload, statusText = '') => {
  const calls = [];
  const fetchImpl = async (url, init) => {
    calls.push({ url, init });
    return new Response(JSON.stringify(payload), { status, statusText });
  };
  return { fetchImpl, calls };
};

// 挂起直到信号中止的 fetchImpl（超时/取消通道用）
const hangingFetch = (url, init) => new Promise((_, reject) => {
  init.signal.addEventListener('abort', () => reject(new Error('signal aborted', { cause: init.signal.reason })));
});

test('包络识别：三段齐备判包络，形缺判非包络', () => {
  assert.deepEqual(parseEnvelope(ok(1)), { envelope: true, code: 100000, message: '成功', data: 1, traceId: 't0' });
  assert.equal(parseEnvelope({ code: '100000', message: 'x' }).envelope, false);
  assert.equal(parseEnvelope({ message: '无 code' }).envelope, false);
  assert.equal(parseEnvelope(null).envelope, false);
  assert.equal(parseEnvelope('text').envelope, false);
});

test('正例：包络成功仅按 code 判定，直返 data', async () => {
  const { fetchImpl, calls } = mockFetch(200, ok({ id: 1 }));
  const client = createClient({ baseUrl: 'http://api.test/', fetchImpl });
  const data = await client('/users/1');
  assert.deepEqual(data, { id: 1 });
  assert.equal(calls[0].url, 'http://api.test/users/1');
  assert.equal(calls[0].init.method, 'GET');
  assert.equal(calls[0].init.headers['Content-Type'], undefined);
});

test('反例：包络错误码抛 ApiError（保留原始码+message+traceId）', async () => {
  const { fetchImpl } = mockFetch(200, { code: 40401, message: '用户不存在', data: null, traceId: 't9' });
  const client = createClient({ baseUrl: 'http://api.test', fetchImpl });
  await assert.rejects(client('/users/9'), (e) => {
    assert.ok(e instanceof ApiError);
    assert.equal(e.code, 40401);
    assert.equal(e.message, '用户不存在');
    assert.equal(e.traceId, 't9');
    return true;
  });
});

test('反例：非包络响应统一兜底（记录原始 HTTP 状态）', async () => {
  const { fetchImpl } = mockFetch(502, '<html>Bad Gateway</html>', 'Bad Gateway');
  const client = createClient({ baseUrl: 'http://api.test', fetchImpl });
  await assert.rejects(client('/x'), (e) => {
    assert.ok(e instanceof ApiError);
    assert.equal(e.code, 502);
    assert.equal(e.message, 'Bad Gateway');
    return true;
  });
});

test('错误码映射 hook：mapError 替换默认异常且保留原始码', async () => {
  const { fetchImpl } = mockFetch(200, { code: 40101, message: '未认证', data: null });
  const client = createClient({
    baseUrl: 'http://api.test',
    fetchImpl,
    mapError: (code, message) => Object.assign(new Error(`mapped:${message}`), { code }),
  });
  await assert.rejects(client('/x'), (e) => e.code === 40101 && e.message === 'mapped:未认证');
});

test('幂等键：注入 Idempotency-Key，同一意图重试同键', async () => {
  const { fetchImpl, calls } = mockFetch(200, { code: 40901, message: '冲突', data: null });
  const client = createClient({ baseUrl: 'http://api.test', fetchImpl });
  const key = newIdempotencyKey();
  assert.match(key, /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i);
  assert.notEqual(newIdempotencyKey(), newIdempotencyKey());
  const submit = () => client('/orders', { method: 'POST', body: { sku: 'A' }, idempotencyKey: key });
  await assert.rejects(submit(), ApiError);
  await assert.rejects(submit(), ApiError);
  assert.equal(calls[0].init.headers['Idempotency-Key'], key);
  assert.equal(calls[1].init.headers['Idempotency-Key'], key);
  assert.equal(calls[0].init.headers['Content-Type'], 'application/json');
  assert.deepEqual(JSON.parse(calls[0].init.body), { sku: 'A' });
});

test('超时：merged signal 到期中止（TimeoutError 经 reason 传导）', async () => {
  const client = createClient({ baseUrl: 'http://api.test', timeout: 30, fetchImpl: hangingFetch });
  await assert.rejects(client('/slow'), (e) => e.cause?.name === 'TimeoutError');
});

test('取消：调用方 AbortSignal 生效', async () => {
  const client = createClient({ baseUrl: 'http://api.test', fetchImpl: hangingFetch });
  const controller = new AbortController();
  const pending = client('/slow', { signal: controller.signal });
  controller.abort();
  await assert.rejects(pending, (e) => e.cause?.name === 'AbortError');
});

test('竞态：仅采纳最后结果，先前结果判过期', async () => {
  let resolveA; let resolveB;
  const fn = latestOnly((tag) => new Promise((resolve) => {
    if (tag === 'a') resolveA = resolve; else resolveB = resolve;
  }));
  const pa = fn('a');
  const pb = fn('b');
  resolveB('last');
  assert.equal(await pb, 'last');
  resolveA('stale');
  await assert.rejects(pa, StaleResultError);
});

test('分页签名：pageNumber/pageSize 必填且禁缺禁零', () => {
  assert.throws(() => buildPageQuery({}), TypeError);
  assert.throws(() => buildPageQuery({ pageNumber: 1 }), TypeError);
  assert.throws(() => buildPageQuery({ pageNumber: 0, pageSize: 20 }), TypeError);
  assert.throws(() => buildPageQuery({ pageNumber: 1, pageSize: '20' }), TypeError);
});

test('分页签名：参数与筛选透传，空筛值丢弃，无排序字段', () => {
  const query = buildPageQuery({ pageNumber: 2, pageSize: 20, keyword: '张', status: 'ACTIVE', memo: '', gone: undefined, n: null });
  assert.equal(query.get('pageNumber'), '2');
  assert.equal(query.get('pageSize'), '20');
  assert.equal(query.get('keyword'), '张');
  assert.equal(query.get('status'), 'ACTIVE');
  assert.equal(query.has('memo'), false);
  assert.equal(query.has('gone'), false);
  assert.equal(query.has('n'), false);
  assert.equal(query.has('sort'), false);
  const { fetchImpl, calls } = mockFetch(200, ok([]));
  const client = createClient({ baseUrl: 'http://api.test', fetchImpl });
  return client('/users', { query }).then(() => {
    assert.equal(calls[0].url, 'http://api.test/users?pageNumber=2&pageSize=20&keyword=%E5%BC%A0&status=ACTIVE');
  });
});
