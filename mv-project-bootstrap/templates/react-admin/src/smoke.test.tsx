import { describe, expect, it } from 'vitest';
import { renderToStaticMarkup } from 'react-dom/server';
import { ThemeProvider } from '@mui/material/styles';
import { createAdminApi, AuthProvider, LoginPage } from '@xiaoshitou1997/app-shell';
import { createMvTheme } from '@xiaoshitou1997/mui-theme';

describe('react-admin template smoke', () => {
  it('renders Chinese login page through app-shell with default MUI theme and mocked API', () => {
    const api = createAdminApi({ baseUrl: '/api/v1', fetchImpl: async () => new Response('', { status: 401 }) });
    const html = renderToStaticMarkup(
      <ThemeProvider theme={createMvTheme('light')}>
        <AuthProvider api={api} loadSession={false}>
          <LoginPage />
        </AuthProvider>
      </ThemeProvider>,
    );
    expect(html).toContain('登录管理后台');
    expect(html).toContain('用户名');
  });

  it('renders English login page for en-US locale', () => {
    const api = createAdminApi({ baseUrl: '/api/v1', fetchImpl: async () => new Response('', { status: 401 }) });
    const html = renderToStaticMarkup(
      <ThemeProvider theme={createMvTheme('dark')}>
        <AuthProvider api={api} loadSession={false}>
          <LoginPage locale="en-US" />
        </AuthProvider>
      </ThemeProvider>,
    );
    expect(html).toContain('Sign in to Admin');
    expect(html).toContain('Username');
  });
});
