import { describe, expect, it } from 'vitest';
import { renderToStaticMarkup } from 'react-dom/server';
import { ApiError } from '@xiaoshitou1997/core';
import { createAdminApi, AuthProvider, RequirePermission } from '@xiaoshitou1997/app-shell';
import { ThemeProvider } from '@mui/material/styles';
import { createMvTheme } from '@xiaoshitou1997/mui-theme';
import { ErrorState } from '@xiaoshitou1997/admin-kit';
import { createMockFetch, envelope } from '@xiaoshitou1997/test-support';
import { AssetForm, AssetListPage } from './App';
import { createAssetApi, isForbidden, isNotFound } from './assets';
import type { Asset } from './assets';

const sampleAsset: Asset = {
  id: 1,
  code: 'AST-001',
  name: 'ThinkPad X1',
  category: 'Laptop',
  location: 'HQ-3F',
  owner: 'alice',
  status: 'IDLE',
  version: 0,
  createdAt: '2026-12-18T08:00:00Z',
  updatedAt: null,
  createdBy: 1,
  updatedBy: null,
};

describe('asset api client', () => {
  it('builds page query and unwraps envelope', async () => {
    const { fetchImpl, calls } = createMockFetch(() => ({
      status: 200,
      body: envelope({ pageNumber: 2, pageSize: 10, total: 1, items: [sampleAsset] }),
    }));
    const api = createAssetApi(createAdminApi({ baseUrl: '/api/v1', fetchImpl }));
    const page = await api.list({ pageNumber: 2, pageSize: 10, keyword: 'think', status: 'IDLE' });
    expect(page.total).toBe(1);
    expect(page.items[0].code).toBe('AST-001');
    expect(calls).toHaveLength(1);
    expect(calls[0].url).toBe('/api/v1/admin/assets?pageNumber=2&pageSize=10&keyword=think&status=IDLE');
    expect(calls[0].init.method).toBe('GET');
  });

  it('POST requests forward caller-supplied Idempotency-Key per intent and require it', async () => {
    const descriptor = Object.getOwnPropertyDescriptor(globalThis, 'document');
    Object.defineProperty(globalThis, 'document', {
      value: { cookie: 'XSRF-TOKEN=csrf-test-token' },
      configurable: true,
      writable: true,
    });
    try {
      const responses = [
        { status: 204, body: '' },
        { status: 201, body: envelope(sampleAsset) },
        { status: 204, body: '' },
        { status: 200, body: envelope({ ...sampleAsset, status: 'IN_USE', version: 1 }) },
      ];
      const { fetchImpl, calls } = createMockFetch(() => responses.shift()!);
      const api = createAssetApi(createAdminApi({ baseUrl: '/api/v1', fetchImpl }));

      const created = await api.create(
        { code: 'AST-001', name: 'ThinkPad X1', category: 'Laptop' },
        { idempotencyKey: 'create-intent-1' },
      );
      expect(created.id).toBe(1);
      const changed = await api.changeStatus(1, 'IN_USE', 0, { idempotencyKey: 'status-intent-1' });
      expect(changed.status).toBe('IN_USE');
      expect(changed.version).toBe(1);

      expect(calls.map((call) => call.url)).toEqual([
        '/api/v1/sessions/csrf',
        '/api/v1/admin/assets',
        '/api/v1/sessions/csrf',
        '/api/v1/admin/assets/1/status',
      ]);
      expect(calls[1].init.method).toBe('POST');
      const headersOf = (call: { init: { headers?: Record<string, string> } }) => call.init.headers ?? {};
      expect(headersOf(calls[1])['X-XSRF-TOKEN']).toBe('csrf-test-token');
      expect(headersOf(calls[1])['Idempotency-Key']).toBe('create-intent-1');
      expect(JSON.parse(String(calls[1].init.body))).toMatchObject({ code: 'AST-001', category: 'Laptop' });
      expect(headersOf(calls[3])['Idempotency-Key']).toBe('status-intent-1');
      expect(() => api.create({ code: 'AST-X', name: 'X', category: 'Laptop' }, { idempotencyKey: ' ' }))
        .toThrow(TypeError);
    } finally {
      if (descriptor) Object.defineProperty(globalThis, 'document', descriptor);
      else Reflect.deleteProperty(globalThis, 'document');
    }
  });

  it('classifies permission and not-found errors', () => {
    expect(isForbidden(new ApiError(100006, 'forbidden'))).toBe(true);
    expect(isForbidden(new ApiError(403, 'Forbidden'))).toBe(true);
    expect(isForbidden(new ApiError(401, 'unauthorized'))).toBe(false);
    expect(isNotFound(new ApiError(300001, 'not found'))).toBe(true);
    expect(isNotFound(new ApiError(404, 'Not Found'))).toBe(true);
    expect(isNotFound(new ApiError(100006, 'forbidden'))).toBe(false);
  });
});

describe('asset UI', () => {
  it('renders asset form fields and initial values', () => {
    const html = renderToStaticMarkup(
      <AssetForm
        initial={{ code: 'AST-009', name: 'Dell Monitor', category: 'Display', location: 'HQ-2F', owner: 'carol' }}
        submitLabel="创建资产"
        onSubmit={() => {}}
        onCancel={() => {}}
      />,
    );
    expect(html).toContain('资产编号');
    expect(html).toContain('资产名称');
    expect(html).toContain('资产分类');
    expect(html).toContain('存放位置');
    expect(html).toContain('责任人');
    expect(html).toContain('value="AST-009"');
    expect(html).toContain('创建资产');
  });

  it('renders English asset form for en-US locale', () => {
    const html = renderToStaticMarkup(
      <AssetForm
        locale="en-US"
        initial={{ code: 'AST-009', name: 'Dell Monitor', category: 'Display' }}
        submitLabel="Create asset"
        onSubmit={() => {}}
        onCancel={() => {}}
      />,
    );
    expect(html).toContain('Asset code');
    expect(html).toContain('Asset name');
    expect(html).toContain('Category');
    expect(html).toContain('Create asset');
    expect(html).toContain('Cancel');
  });

  it('renders permission denial without exposing business content', () => {
    const api = createAdminApi({ baseUrl: '/api/v1', fetchImpl: async () => new Response('', { status: 401 }) });
    const html = renderToStaticMarkup(
      <ThemeProvider theme={createMvTheme('light')}>
        <AuthProvider api={api} loadSession={false}>
          <RequirePermission permission="ROLE_ADMIN" fallback={<ErrorState title="无访问权限" description="缺少管理员权限" />}>
            <AssetListPage navigate={() => {}} />
          </RequirePermission>
        </AuthProvider>
      </ThemeProvider>,
    );
    expect(html).toContain('无访问权限');
    expect(html).toContain('缺少管理员权限');
    expect(html).not.toContain('新建资产');
  });
});
