// 测试支持：统一包络 mock、SSR 渲染、异步刷新；只服务测试，不进入业务运行时。
import React from 'react';
import { renderToStaticMarkup as render } from 'react-dom/server';

export const SUCCESS_CODE = 100000;

export function envelope(data = null, extra = {}) {
  return { code: SUCCESS_CODE, message: 'success', data, ...extra };
}

export function errorEnvelope(code, message, data = null) {
  return { code, message, data };
}

export function createMockFetch(handler) {
  const calls = [];
  const fetchImpl = async (url, init = {}) => {
    calls.push({ url, init });
    let result;
    if (typeof handler === 'function') {
      result = await handler(url, init);
    } else {
      const key = `${init.method || 'GET'} ${url}`;
      result = handler[key] ?? handler[url] ?? { status: 404, body: errorEnvelope(404, 'not mocked') };
    }
    const status = result?.status ?? 200;
    const body = result?.body === undefined ? result : result.body;
    const headers = result?.headers ?? { 'Content-Type': 'application/json' };
    const emptyStatus = status === 204 || status === 205 || status === 304;
    const responseBody = emptyStatus || body === '' ? null : (typeof body === 'string' ? body : JSON.stringify(body));
    return new Response(responseBody, { status, headers });
  };
  return { fetchImpl, calls };
}

export function renderMarkup(element) {
  return render(element);
}

export function flushPromises() {
  return new Promise((resolve) => setTimeout(resolve, 0));
}

export { React };
