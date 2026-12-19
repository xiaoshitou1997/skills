import { MV_THEME_COLORS } from '@xiaoshitou1997/mui-theme';
import type { MvThemeMode } from '@xiaoshitou1997/mui-theme';
import type { AppLocale, ThemeColorKey } from './i18n';

export const APPEARANCE_STORAGE = {
  themeMode: 'mv.admin.themeMode',
  themeColor: 'mv.admin.themeColor',
  locale: 'mv.admin.locale',
} as const;

export type ThemeModePreference = 'system' | MvThemeMode;

export function readStored(key: string, fallback: string): string {
  try {
    if (typeof window === 'undefined') return fallback;
    return window.localStorage.getItem(key) ?? fallback;
  } catch {
    return fallback;
  }
}

export function writeStored(key: string, value: string): void {
  try {
    if (typeof window !== 'undefined') window.localStorage.setItem(key, value);
  } catch {
    // 浏览器禁用存储时退回会话内状态，不影响页面使用
  }
}

export function isThemeColorKey(value: string): value is ThemeColorKey {
  return MV_THEME_COLORS.some((preset) => preset.key === value);
}

export function resolveMode(preference: ThemeModePreference, systemDark: boolean): MvThemeMode {
  if (preference === 'system') return systemDark ? 'dark' : 'light';
  return preference;
}

export function initialThemePreference(): ThemeModePreference {
  const stored = readStored(APPEARANCE_STORAGE.themeMode, 'system');
  return stored === 'light' || stored === 'dark' ? stored : 'system';
}

export function initialThemeColor(): ThemeColorKey {
  const stored = readStored(APPEARANCE_STORAGE.themeColor, 'green');
  return isThemeColorKey(stored) ? stored : 'green';
}

export function initialLocale(): AppLocale {
  return readStored(APPEARANCE_STORAGE.locale, 'zh-CN') === 'en-US' ? 'en-US' : 'zh-CN';
}

export function nextThemePreference(current: ThemeModePreference): ThemeModePreference {
  return current === 'system' ? 'light' : current === 'light' ? 'dark' : 'system';
}
