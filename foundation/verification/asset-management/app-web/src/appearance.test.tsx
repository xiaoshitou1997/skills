import { describe, expect, it } from 'vitest';
import {
  initialLocale,
  initialThemeColor,
  initialThemePreference,
  isThemeColorKey,
  nextThemePreference,
  resolveMode,
} from './appearance';
import { fillTemplate, messagesFor } from './i18n';

describe('appearance baseline', () => {
  it('defaults to system theme, green color and zh-CN locale without browser storage', () => {
    expect(initialThemePreference()).toBe('system');
    expect(initialThemeColor()).toBe('green');
    expect(initialLocale()).toBe('zh-CN');
  });

  it('resolves system, light and dark theme modes', () => {
    expect(resolveMode('system', false)).toBe('light');
    expect(resolveMode('system', true)).toBe('dark');
    expect(resolveMode('light', true)).toBe('light');
    expect(resolveMode('dark', false)).toBe('dark');
  });

  it('cycles system -> light -> dark -> system', () => {
    expect(nextThemePreference('system')).toBe('light');
    expect(nextThemePreference('light')).toBe('dark');
    expect(nextThemePreference('dark')).toBe('system');
  });

  it('accepts exactly the six preset theme color keys', () => {
    for (const key of ['green', 'blue', 'teal', 'violet', 'orange', 'rose']) {
      expect(isThemeColorKey(key)).toBe(true);
    }
    expect(isThemeColorKey('unknown')).toBe(false);
  });

  it('provides bilingual messages and template filling', () => {
    expect(messagesFor('zh-CN').createAsset).toBe('新建资产');
    expect(messagesFor('en-US').createAsset).toBe('New asset');
    expect(fillTemplate(messagesFor('en-US').assetCodeSubtitle, { code: 'AST-001' }))
      .toBe('Asset code: AST-001');
  });
});
