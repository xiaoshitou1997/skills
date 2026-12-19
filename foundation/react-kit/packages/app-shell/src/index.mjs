// Admin 应用壳：基于 MUI 的布局壳、会话、路由权限、多级菜单树与统一请求接线；业务菜单/页面由项目提供。
import React, { createContext, useContext, useEffect, useMemo, useState } from 'react';
import { Alert, AppBar, Box, Button, CircularProgress, Stack, TextField, Toolbar, Typography } from '@mui/material';
import { createClient, ApiError } from '@xiaoshitou1997/core';

const h = React.createElement;
const SAFE_METHODS = new Set(['GET', 'HEAD', 'OPTIONS']);

const APP_SHELL_MESSAGES = {
  'zh-CN': {
    loginTitle: '登录管理后台',
    loginSubtitle: '请使用管理员账号登录',
    loginFormAria: '管理员登录',
    username: '用户名',
    usernamePlaceholder: '请输入用户名',
    password: '密码',
    passwordPlaceholder: '请输入密码',
    requiredError: '请输入用户名和密码',
    loginFailed: '登录失败',
    login: '登录',
    loggingIn: '登录中…',
    navAria: '主导航',
    currentUser: '当前用户：{name}',
    logout: '退出登录',
    toggleTheme: '切换主题',
    switchLanguage: 'English',
    loading: '正在检查登录状态…',
    forbiddenTitle: '无访问权限',
    forbiddenDescription: '当前账号没有访问此资源的权限。',
  },
  'en-US': {
    loginTitle: 'Sign in to Admin',
    loginSubtitle: 'Use your administrator account to sign in',
    loginFormAria: 'Administrator login',
    username: 'Username',
    usernamePlaceholder: 'Enter username',
    password: 'Password',
    passwordPlaceholder: 'Enter password',
    requiredError: 'Enter username and password',
    loginFailed: 'Login failed',
    login: 'Sign in',
    loggingIn: 'Signing in…',
    navAria: 'Main navigation',
    currentUser: 'Current user: {name}',
    logout: 'Sign out',
    toggleTheme: 'Toggle theme',
    switchLanguage: '中文',
    loading: 'Checking login status…',
    forbiddenTitle: 'Access denied',
    forbiddenDescription: 'This account does not have permission to access this resource.',
  },
};

function messagesFor(locale) {
  return APP_SHELL_MESSAGES[locale] || APP_SHELL_MESSAGES['zh-CN'];
}

export function getCookie(name) {
  if (typeof document === 'undefined' || !document.cookie) return '';
  const prefix = `${name}=`;
  for (const part of document.cookie.split(';')) {
    const trimmed = part.trim();
    if (trimmed.startsWith(prefix)) return decodeURIComponent(trimmed.slice(prefix.length));
  }
  return '';
}

export function useHashRoute(defaultRoute = '#/') {
  const read = () => (typeof window !== 'undefined' && window.location.hash) || defaultRoute;
  const [route, setRoute] = useState(read);
  useEffect(() => {
    if (typeof window === 'undefined') return undefined;
    const onChange = () => setRoute(read());
    window.addEventListener('hashchange', onChange);
    return () => window.removeEventListener('hashchange', onChange);
  }, [defaultRoute]);
  const navigate = (target) => {
    if (typeof window !== 'undefined') window.location.hash = target || defaultRoute;
    setRoute(target || defaultRoute);
  };
  return [route, navigate];
}

export function hasPermission(user, permission) {
  if (!permission) return true;
  const permissions = user?.permissions;
  if (!Array.isArray(permissions)) return false;
  return permissions.includes('*') || permissions.includes(permission);
}

export function createAdminApi({ baseUrl = '/api/v1', fetchImpl = globalThis.fetch } = {}) {
  if (!baseUrl || typeof baseUrl !== 'string') throw new TypeError('createAdminApi: baseUrl 必填');
  const base = baseUrl.replace(/\/+$/, '');
  const wrappedFetch = (url, init = {}) => fetchImpl(url, { ...init, credentials: 'include' });
  const client = createClient({
    baseUrl: base,
    fetchImpl: (url, init = {}) => {
      const method = (init.method || 'GET').toUpperCase();
      const token = !SAFE_METHODS.has(method) ? getCookie('XSRF-TOKEN') : '';
      return wrappedFetch(url, {
        ...init,
        headers: { ...(init.headers || {}), ...(token ? { 'X-XSRF-TOKEN': token } : {}) },
      });
    },
  });
  async function ensureCsrf() {
    const response = await wrappedFetch(`${base}/sessions/csrf`, { method: 'GET' });
    if (!response.ok) throw new ApiError(response.status, response.statusText || 'CSRF 初始化失败');
  }
  async function request(path, options = {}) {
    const method = (options.method || 'GET').toUpperCase();
    if (!SAFE_METHODS.has(method)) await ensureCsrf();
    // 幂等键生命周期归调用方（同一业务意图重试复用，成功后弃用）；传输层不自动生成。
    return client(path, { ...options, method });
  }
  return {
    request,
    get: (path, options = {}) => request(path, { ...options, method: 'GET' }),
    post: (path, body, options = {}) => request(path, { ...options, method: 'POST', body }),
    put: (path, body, options = {}) => request(path, { ...options, method: 'PUT', body }),
    patch: (path, body, options = {}) => request(path, { ...options, method: 'PATCH', body }),
    delete: (path, options = {}) => request(path, { ...options, method: 'DELETE' }),
    async login(username, password) {
      await ensureCsrf();
      return client('/admin/sessions', { method: 'POST', body: { username, password } });
    },
    async logout() {
      await ensureCsrf();
      return client('/admin/sessions/current', { method: 'DELETE' });
    },
    async currentSession() {
      return client('/admin/sessions/current', { method: 'GET' });
    },
  };
}

const AuthContext = createContext(null);

export function AuthProvider({ api, children, loadSession = true }) {
  const [state, setState] = useState({ status: loadSession ? 'loading' : 'anonymous', user: null, error: null });
  useEffect(() => {
    if (!loadSession || !api) return;
    let alive = true;
    api.currentSession()
      .then((user) => { if (alive) setState({ status: 'authenticated', user, error: null }); })
      .catch((error) => { if (alive) setState({ status: 'anonymous', user: null, error: error instanceof ApiError ? error.message : null }); });
    return () => { alive = false; };
  }, [api, loadSession]);

  const value = useMemo(() => ({
    ...state,
    async login(username, password) {
      setState((prev) => ({ ...prev, error: null }));
      await api.login(username, password);
      const user = await api.currentSession();
      setState({ status: 'authenticated', user, error: null });
      return user;
    },
    async logout() {
      try { await api.logout(); } finally { setState({ status: 'anonymous', user: null, error: null }); }
    },
    hasPermission(permission) { return hasPermission(state.user, permission); },
  }), [api, state]);

  return h(AuthContext.Provider, { value }, children);
}

export function useAuth() {
  const value = useContext(AuthContext);
  if (!value) throw new Error('useAuth 必须在 AuthProvider 内使用');
  return value;
}

export function formatApiError(error, fallback = '操作失败，请稍后重试') {
  if (error instanceof ApiError) return error.message || fallback;
  if (error && typeof error.message === 'string' && error.message) return error.message;
  return fallback;
}

function LoadingState({ text, locale = 'zh-CN' }) {
  const m = messagesFor(locale);
  return h(Box, { role: 'status', 'aria-live': 'polite', sx: { display: 'flex', alignItems: 'center', gap: 1.5, p: 4, color: 'text.secondary' } },
    h(CircularProgress, { size: 20 }),
    h(Typography, { variant: 'body2' }, text || m.loading),
  );
}

function ForbiddenState({ title, description, locale = 'zh-CN' }) {
  const m = messagesFor(locale);
  return h(Alert, { severity: 'error', sx: { mb: 2 } },
    h(Typography, { variant: 'subtitle2', component: 'div' }, title || m.forbiddenTitle),
    h(Typography, { variant: 'body2', component: 'div' }, description || m.forbiddenDescription),
  );
}

export function LoginPage({ title, subtitle, onSuccess, locale = 'zh-CN' }) {
  const m = messagesFor(locale);
  const titleText = title ?? m.loginTitle;
  const subtitleText = subtitle ?? m.loginSubtitle;
  const auth = useAuth();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  async function submit(event) {
    event.preventDefault();
    if (!username.trim() || !password) {
      setError(m.requiredError);
      return;
    }
    setSubmitting(true);
    setError('');
    try {
      const user = await auth.login(username.trim(), password);
      if (onSuccess) onSuccess(user);
    } catch (err) {
      setError(formatApiError(err, m.loginFailed));
    } finally {
      setSubmitting(false);
    }
  }

  return h(Box, { component: 'main', sx: { minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', p: 2, bgcolor: 'background.default', color: 'text.primary' } },
    h(Box, { component: 'form', onSubmit: submit, 'aria-label': m.loginFormAria, sx: { width: '100%', maxWidth: 420, bgcolor: 'background.paper', border: 1, borderColor: 'divider', borderRadius: 3, boxShadow: 1, p: 4 } },
      h(Box, { sx: { mb: 3 } },
        h(Box, { 'aria-hidden': 'true', sx: { width: 42, height: 42, display: 'grid', placeItems: 'center', borderRadius: 2, bgcolor: 'primary.main', color: 'primary.contrastText', fontWeight: 700, mb: 1.5 } }, 'MV'),
        h(Typography, { variant: 'h2', component: 'h1', gutterBottom: false }, titleText),
        h(Typography, { variant: 'body2', color: 'text.secondary', sx: { mt: 0.5 } }, subtitleText),
      ),
      error ? h(Alert, { severity: 'error', sx: { mb: 2 } }, error) : null,
      h(TextField, {
        label: m.username, id: 'login-username', name: 'username', autoComplete: 'username', autoFocus: true,
        required: true, fullWidth: true, margin: 'normal', value: username,
        onChange: (event) => setUsername(event.target.value), placeholder: m.usernamePlaceholder,
      }),
      h(TextField, {
        label: m.password, id: 'login-password', name: 'password', type: 'password', autoComplete: 'current-password',
        required: true, fullWidth: true, margin: 'normal', value: password,
        onChange: (event) => setPassword(event.target.value), placeholder: m.passwordPlaceholder,
      }),
      h(Button, { type: 'submit', variant: 'contained', fullWidth: true, disabled: submitting, sx: { mt: 2 } }, submitting ? m.loggingIn : m.login),
    ),
  );
}

function containsActive(item, activeKey) {
  if (item.key === activeKey) return true;
  return Array.isArray(item.children) && item.children.some((child) => containsActive(child, activeKey));
}

function NavNode({ item, activeKey, onNavigate, depth = 0 }) {
  const hasChildren = Array.isArray(item.children) && item.children.length > 0;
  const [open, setOpen] = useState(() => containsActive(item, activeKey));
  useEffect(() => {
    if (containsActive(item, activeKey)) setOpen(true);
  }, [activeKey, item]);
  const active = item.key === activeKey;
  const itemSx = {
    justifyContent: 'flex-start', textAlign: 'left', px: 1.5, py: 1, minHeight: 36,
    color: active ? 'text.primary' : 'text.secondary',
    bgcolor: active ? 'action.selected' : 'transparent',
    fontWeight: active ? 600 : 400,
    borderLeft: active ? 3 : 0,
    borderColor: 'primary.main',
    borderRadius: 1,
    '&:hover': { bgcolor: 'action.hover' },
  };

  if (hasChildren) {
    const groupId = `mv-nav-${String(item.key).replace(/[^A-Za-z0-9_-]/g, '-')}`;
    return h(Box, { component: 'div', sx: { display: 'flex', flexDirection: 'column', gap: 0.5 } },
      h(Button, {
        variant: 'text', fullWidth: true, onClick: () => setOpen((current) => !current),
        'aria-expanded': open, 'aria-controls': groupId, sx: itemSx,
      }, item.label),
      open ? h(Box, { id: groupId, role: 'group', sx: { display: 'flex', flexDirection: 'column', gap: 0.5, pl: depth === 0 ? 2 : 1.5 } },
        item.children.map((child) => h(NavNode, { key: child.key, item: child, activeKey, onNavigate, depth: depth + 1 })),
      ) : null,
    );
  }

  return h(Button, {
    component: 'a',
    href: item.href || `#${item.key}`,
    variant: 'text',
    fullWidth: true,
    'aria-current': active ? 'page' : undefined,
    onClick: (event) => {
      if (!onNavigate) return;
      event.preventDefault();
      onNavigate(item);
    },
    sx: itemSx,
  }, item.label);
}

export function AppShell({ brand = 'Admin', navigation = [], activeKey, user, onNavigate, onLogout, onToggleTheme, locale = 'zh-CN', onToggleLocale, topbarActions, children }) {
  const m = messagesFor(locale);
  const displayName = user ? (user.displayName || user.username || 'admin') : '';
  return h(Box, { sx: { display: 'flex', minHeight: '100vh', bgcolor: 'background.default', color: 'text.primary' } },
    h(Box, { component: 'aside', sx: { width: 240, flex: '0 0 240px', bgcolor: 'background.paper', borderRight: 1, borderColor: 'divider', display: 'flex', flexDirection: 'column', p: 2 } },
      h(Typography, { variant: 'h3', component: 'div', sx: { px: 1.5, pb: 2 } }, brand),
      h(Box, { component: 'nav', 'aria-label': m.navAria, sx: { display: 'flex', flexDirection: 'column', gap: 0.5, flex: 1 } },
        navigation.map((item) => h(NavNode, { key: item.key, item, activeKey, onNavigate })),
      ),
      user ? h(Box, { sx: { display: 'flex', flexDirection: 'column', gap: 1, borderTop: 1, borderColor: 'divider', pt: 2 } },
        h(Typography, { variant: 'body2', color: 'text.secondary', sx: { wordBreak: 'break-all' } }, m.currentUser.replace('{name}', displayName)),
        onLogout ? h(Button, { variant: 'outlined', size: 'small', onClick: onLogout }, m.logout) : null,
      ) : null,
    ),
    h(Box, { sx: { flex: 1, minWidth: 0, display: 'flex', flexDirection: 'column' } },
      h(AppBar, { position: 'static', sx: { bgcolor: 'background.paper', color: 'text.primary' } },
        h(Toolbar, { sx: { justifyContent: 'space-between' } },
          h(Typography, { variant: 'subtitle1', component: 'div', sx: { fontWeight: 600 } }, brand),
          h(Stack, { direction: 'row', spacing: 1, sx: { alignItems: 'center' } },
            topbarActions || null,
            onToggleTheme ? h(Button, { variant: 'text', size: 'small', onClick: onToggleTheme }, m.toggleTheme) : null,
            onToggleLocale ? h(Button, { variant: 'text', size: 'small', onClick: onToggleLocale }, m.switchLanguage) : null,
          ),
        ),
      ),
      h(Box, { component: 'main', id: 'mv-main', sx: { p: 3, flex: 1, minWidth: 0 } }, children),
    ),
  );
}

export function RequireAuth({ children, fallback, locale = 'zh-CN' }) {
  const auth = useAuth();
  if (auth.status === 'loading') return h(LoadingState, { locale });
  if (auth.status !== 'authenticated') return fallback || h(LoginPage, { locale });
  return children;
}

export function RequirePermission({ permission, children, fallback, locale = 'zh-CN' }) {
  const auth = useAuth();
  if (auth.status === 'loading') return h(LoadingState, { locale });
  if (!hasPermission(auth.user, permission)) return fallback || h(ForbiddenState, { locale });
  return children;
}

export const APP_SHELL_VERSION = '0.3.0';
