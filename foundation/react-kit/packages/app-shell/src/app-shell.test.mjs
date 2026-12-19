import { test } from 'node:test';
import assert from 'node:assert/strict';
import React from 'react';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import { renderMarkup, createMockFetch, envelope, errorEnvelope } from '../../test-support/src/index.mjs';
import { createAdminApi, hasPermission, AppShell, LoginPage, AuthProvider, RequirePermission, formatApiError } from './index.mjs';
import { ApiError } from '@xiaoshitou1997/core';

const h = React.createElement;
const withTheme = (element) => renderMarkup(h(ThemeProvider, { theme: createTheme() }, element));

test('hasPermission：通配符、精确权限与无权限', () => {
  assert.equal(hasPermission({ permissions: ['asset:read'] }, 'asset:read'), true);
  assert.equal(hasPermission({ permissions: ['*'] }, 'asset:write'), true);
  assert.equal(hasPermission({ permissions: ['asset:read'] }, 'asset:write'), false);
  assert.equal(hasPermission(null, 'asset:read'), false);
  assert.equal(hasPermission({}, undefined), true);
});

test('createAdminApi：login 先取 CSRF，再 POST 包络，带 credentials 与 CSRF 头', async () => {
  const prev = globalThis.document;
  globalThis.document = { cookie: 'XSRF-TOKEN=csrf-test-token' };
  try {
    const responses = [
      { status: 204, body: '' },
      { status: 200, body: envelope(null) },
      { status: 200, body: envelope({ username: 'admin', permissions: ['asset:read', 'asset:write'] }) },
    ];
    const { fetchImpl, calls } = createMockFetch(() => responses.shift());
    const api = createAdminApi({ baseUrl: '/api/v1', fetchImpl });
    await api.login('admin', 'secret');
    const session = await api.currentSession();
    assert.deepEqual(session, { username: 'admin', permissions: ['asset:read', 'asset:write'] });
    assert.equal(calls.length, 3);
    assert.equal(calls[0].url, '/api/v1/sessions/csrf');
    assert.equal(calls[0].init.credentials, 'include');
    assert.equal(calls[1].url, '/api/v1/admin/sessions');
    assert.equal(calls[1].init.method, 'POST');
    assert.equal(calls[1].init.credentials, 'include');
    assert.equal(calls[1].init.headers['X-XSRF-TOKEN'], 'csrf-test-token');
    assert.equal(calls[1].init.headers['Content-Type'], 'application/json');
    assert.equal(calls[1].init.headers['Idempotency-Key'], undefined, '登录端点豁免幂等键');
    assert.equal(calls[2].init.method, 'GET');
    assert.equal(calls[2].init.headers['X-XSRF-TOKEN'], undefined);
  } finally {
    globalThis.document = prev;
  }
});

test('createAdminApi：业务 POST 只转发调用方显式幂等键，不自动生成', async () => {
  const prev = globalThis.document;
  globalThis.document = { cookie: 'XSRF-TOKEN=csrf-test-token' };
  try {
    const responses = [
      { status: 204, body: '' },
      { status: 201, body: envelope({ id: 1, code: 'AST-001' }) },
      { status: 204, body: '' },
      { status: 201, body: envelope({ id: 2, code: 'AST-002' }) },
    ];
    const { fetchImpl, calls } = createMockFetch(() => responses.shift());
    const api = createAdminApi({ baseUrl: '/api/v1', fetchImpl });
    const created = await api.post('/admin/assets', { code: 'AST-001' }, { idempotencyKey: 'intent-1' });
    assert.equal(created.id, 1);
    assert.equal(calls.length, 2);
    assert.equal(calls[1].url, '/api/v1/admin/assets');
    assert.equal(calls[1].init.method, 'POST');
    assert.equal(calls[1].init.headers['Idempotency-Key'], 'intent-1');
    assert.equal(calls[1].init.headers['X-XSRF-TOKEN'], 'csrf-test-token');
    assert.equal(calls[1].init.credentials, 'include');
    await api.post('/admin/assets', { code: 'AST-002' });
    assert.equal(calls[3].init.headers['Idempotency-Key'], undefined, '传输层不得自行生成幂等键');
  } finally {
    globalThis.document = prev;
  }
});

test('createAdminApi：登录失败抛 ApiError，错误信息可格式化', async () => {
  const responses = [
    { status: 204, body: '' },
    { status: 401, body: errorEnvelope(100005, '用户名或密码错误') },
  ];
  const { fetchImpl } = createMockFetch(() => responses.shift());
  const api = createAdminApi({ baseUrl: '/api/v1', fetchImpl });
  await assert.rejects(api.login('admin', 'bad'), (error) => error instanceof ApiError && error.code === 100005);
  assert.equal(formatApiError(new ApiError(100005, '用户名或密码错误')), '用户名或密码错误');
});

test('AppShell：渲染品牌、多级菜单树、当前用户与主内容区域', () => {
  const html = withTheme(h(AppShell, {
    brand: '资产管理',
    navigation: [{
      key: 'master-data',
      label: '基础数据',
      children: [{ key: 'assets', label: '资产列表', href: '#/assets' }],
    }],
    activeKey: 'assets',
    user: { username: 'admin' },
    onLogout: () => {},
    onNavigate: () => {},
  }, h('div', null, '业务内容')));
  assert.match(html, /资产管理/);
  assert.match(html, /基础数据/);
  assert.match(html, /资产列表/);
  assert.match(html, /aria-current="page"/);
  assert.match(html, /当前用户：admin/);
  assert.match(html, /退出登录/);
  assert.match(html, /id="mv-main"/);
});

test('AuthProvider 与 LoginPage/RequirePermission：可渲染出登录表单与无权限提示', () => {
  const api = createAdminApi({ baseUrl: '/api/v1', fetchImpl: async () => new Response('', { status: 401 }) });
  const loginHtml = withTheme(h(AuthProvider, { api, loadSession: false }, h(LoginPage, null)));
  assert.match(loginHtml, /登录管理后台/);
  assert.match(loginHtml, /用户名/);
  assert.match(loginHtml, /密码/);
  assert.match(loginHtml, /type="password"/);
  const forbidden = withTheme(h(AuthProvider, { api, loadSession: false }, h(RequirePermission, { permission: 'asset:write' }, h('div', null, 'ok'))));
  assert.match(forbidden, /无访问权限/);
  const loginEn = withTheme(h(AuthProvider, { api, loadSession: false }, h(LoginPage, { locale: 'en-US' })));
  assert.match(loginEn, /Sign in to Admin/);
  assert.match(loginEn, /Username/);
  assert.match(loginEn, /Password/);
});
