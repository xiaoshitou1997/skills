import { useEffect, useMemo, useState } from 'react';
import { CssBaseline, MenuItem, Select, Typography } from '@mui/material';
import { ThemeProvider } from '@mui/material/styles';
import {
  createAdminApi,
  AuthProvider,
  AppShell,
  LoginPage,
  RequireAuth,
  RequirePermission,
  useAuth,
  useHashRoute,
} from '@xiaoshitou1997/app-shell';
import { createMvTheme, MV_THEME_COLORS, resolveThemeColor } from '@xiaoshitou1997/mui-theme';
import { PageContainer, PageHeader, PageSection, StatusBadge, ToastProvider } from '@xiaoshitou1997/admin-kit';
import type { MvThemeMode } from '@xiaoshitou1997/mui-theme';
import { messagesFor } from './i18n';
import type { AppLocale, ThemeColorKey } from './i18n';

const api = createAdminApi({ baseUrl: '/api/v1' });
const STORAGE = {
  themeMode: 'mv.admin.themeMode',
  themeColor: 'mv.admin.themeColor',
  locale: 'mv.admin.locale',
};
type ThemeModePreference = 'system' | MvThemeMode;

function readStored(key: string, fallback: string): string {
  try {
    if (typeof window === 'undefined') return fallback;
    return window.localStorage.getItem(key) ?? fallback;
  } catch {
    return fallback;
  }
}

function writeStored(key: string, value: string): void {
  try {
    if (typeof window !== 'undefined') window.localStorage.setItem(key, value);
  } catch {
    // 浏览器禁用存储时退回会话内状态，不影响页面使用
  }
}

function isThemeColorKey(value: string): value is ThemeColorKey {
  return MV_THEME_COLORS.some((preset) => preset.key === value);
}

function resolveMode(preference: ThemeModePreference, systemDark: boolean): MvThemeMode {
  if (preference === 'system') return systemDark ? 'dark' : 'light';
  return preference;
}

function Shell({
  locale,
  onToggleLocale,
  themeColor,
  onChangeThemeColor,
  onToggleTheme,
}: {
  locale: AppLocale;
  onToggleLocale: () => void;
  themeColor: ThemeColorKey;
  onChangeThemeColor: (next: ThemeColorKey) => void;
  onToggleTheme: () => void;
}) {
  const auth = useAuth();
  const [route, navigate] = useHashRoute('#/admin/');
  const t = messagesFor(locale);

  const navigation = [{ key: 'home', label: t.homeTitle, href: '#/admin/' }];
  const activeKey = route.startsWith('#/admin/') ? 'home' : 'home';

  return (
    <AppShell
      brand={__PROJECT_TITLE_JSON__}
      navigation={navigation}
      activeKey={activeKey}
      user={auth.user}
      locale={locale}
      onNavigate={(item) => navigate(item.href || '#/admin/')}
      onLogout={() => { void auth.logout(); }}
      onToggleTheme={onToggleTheme}
      onToggleLocale={onToggleLocale}
      topbarActions={(
        <Select
          size="small"
          value={themeColor}
          onChange={(event) => onChangeThemeColor(event.target.value as ThemeColorKey)}
          inputProps={{ 'aria-label': t.themeColorLabel }}
          sx={{ minWidth: 112 }}
        >
          {MV_THEME_COLORS.map((preset) => (
            <MenuItem key={preset.key} value={preset.key}>{t.themeColors[preset.key]}</MenuItem>
          ))}
        </Select>
      )}
    >
      <RequirePermission permission="ROLE_ADMIN">
        <PageContainer sx={{ p: 0 }}>
          <PageHeader
            title={t.homeTitle}
            subtitle={t.homeSubtitle}
            actions={<StatusBadge tone="success">{t.readyBadge}</StatusBadge>}
          />
          <PageSection title={t.readyTitle}>
            <Typography variant="body2" color="text.secondary">{t.readyDescription}</Typography>
          </PageSection>
        </PageContainer>
      </RequirePermission>
    </AppShell>
  );
}

export default function App() {
  const [themePreference, setThemePreference] = useState<ThemeModePreference>(() => {
    const stored = readStored(STORAGE.themeMode, 'system');
    return stored === 'light' || stored === 'dark' ? stored : 'system';
  });
  const [themeColor, setThemeColor] = useState<ThemeColorKey>(() => {
    const stored = readStored(STORAGE.themeColor, 'green');
    return isThemeColorKey(stored) ? stored : 'green';
  });
  const [locale, setLocale] = useState<AppLocale>(() => (
    readStored(STORAGE.locale, 'zh-CN') === 'en-US' ? 'en-US' : 'zh-CN'
  ));
  const [systemDark, setSystemDark] = useState<boolean>(() => (
    typeof window !== 'undefined' && typeof window.matchMedia === 'function'
      ? window.matchMedia('(prefers-color-scheme: dark)').matches
      : false
  ));

  useEffect(() => {
    if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') return undefined;
    const media = window.matchMedia('(prefers-color-scheme: dark)');
    const onChange = (event: MediaQueryListEvent) => setSystemDark(event.matches);
    media.addEventListener?.('change', onChange);
    return () => media.removeEventListener?.('change', onChange);
  }, []);

  const resolvedMode = resolveMode(themePreference, systemDark);
  const theme = useMemo(
    () => createMvTheme(resolvedMode, { 'color.focus': resolveThemeColor(themeColor, resolvedMode) }),
    [resolvedMode, themeColor],
  );

  useEffect(() => { writeStored(STORAGE.themeMode, themePreference); }, [themePreference]);
  useEffect(() => { writeStored(STORAGE.themeColor, themeColor); }, [themeColor]);
  useEffect(() => { writeStored(STORAGE.locale, locale); }, [locale]);
  useEffect(() => {
    document.documentElement.dataset.theme = resolvedMode;
    document.documentElement.lang = locale;
  }, [resolvedMode, locale]);

  const cycleTheme = () => setThemePreference((current) => (
    current === 'system' ? 'light' : current === 'light' ? 'dark' : 'system'
  ));

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <ToastProvider locale={locale}>
        <AuthProvider api={api}>
          <RequireAuth fallback={<LoginPage locale={locale} />}>
            <Shell
              locale={locale}
              onToggleLocale={() => setLocale((current) => (current === 'zh-CN' ? 'en-US' : 'zh-CN'))}
              themeColor={themeColor}
              onChangeThemeColor={setThemeColor}
              onToggleTheme={cycleTheme}
            />
          </RequireAuth>
        </AuthProvider>
      </ToastProvider>
    </ThemeProvider>
  );
}
