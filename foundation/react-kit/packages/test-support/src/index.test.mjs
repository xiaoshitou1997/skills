import { test } from 'node:test';
import assert from 'node:assert/strict';
import React from 'react';
import { envelope, errorEnvelope, createMockFetch, renderMarkup, flushPromises } from './index.mjs';

test('envelope/errorEnvelope：包络形态稳定', () => {
  assert.deepEqual(envelope({ id: 1 }), { code: 100000, message: 'success', data: { id: 1 } });
  assert.deepEqual(errorEnvelope(404, 'missing'), { code: 404, message: 'missing', data: null });
});

test('createMockFetch：记录调用并返回 Response', async () => {
  const { fetchImpl, calls } = createMockFetch(() => ({ status: 200, body: envelope(7) }));
  const res = await fetchImpl('/api/x', { method: 'GET' });
  assert.equal(res.status, 200);
  assert.deepEqual(await res.json(), envelope(7));
  assert.equal(calls.length, 1);
});

test('createMockFetch：支持按方法与 URL 路由映射', async () => {
  const { fetchImpl } = createMockFetch({ 'GET /api/x': { body: envelope('ok') } });
  const res = await fetchImpl('/api/x', { method: 'GET' });
  assert.equal((await res.json()).data, 'ok');
});

test('renderMarkup：可渲染 React 元素为静态 HTML', () => {
  assert.equal(renderMarkup(React.createElement('span', null, 'hello')), '<span>hello</span>');
});

test('flushPromises：等待微任务与零延时任务', async () => {
  let done = false;
  Promise.resolve().then(() => { done = true; });
  await flushPromises();
  assert.equal(done, true);
});
