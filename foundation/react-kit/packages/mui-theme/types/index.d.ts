import type { Theme } from '@mui/material/styles';

export type MvThemeMode = 'light' | 'dark';
export type MvColorOverrides = Partial<Record<`color.${string}`, string>>;

export interface MvThemeColorPreset {
  key: 'blue' | 'teal' | 'green' | 'violet' | 'orange' | 'rose';
  labelKey: string;
  light: string;
  dark: string;
}
export declare const MV_THEME_COLORS: readonly MvThemeColorPreset[];
export declare function resolveThemeColor(colorKey?: MvThemeColorPreset['key'], mode?: MvThemeMode): string;
export declare function createMvTheme(mode?: MvThemeMode, colorOverrides?: MvColorOverrides): Theme;
export declare const MV_THEME_VERSION: string;
