import test from 'node:test';
import assert from 'node:assert/strict';
import tokens from '@xiaoshitou1997/design-tokens/tokens.json' with { type: 'json' };
import { createMvTheme, MV_THEME_COLORS, resolveThemeColor } from './index.mjs';

test('两套主题逐项映射令牌语义层', () => {
  for (const mode of ['light', 'dark']) {
    const theme = createMvTheme(mode);
    assert.equal(theme.palette.mode, mode);
    assert.equal(theme.palette.background.default, tokens.color.bg[mode]);
    assert.equal(theme.palette.background.paper, tokens.color.surface[mode]);
    assert.equal(theme.palette.text.primary, tokens.color['text.primary'][mode]);
    assert.equal(theme.palette.text.secondary, tokens.color['text.secondary'][mode]);
    assert.equal(theme.palette.text.disabled, tokens.color['text.disabled'][mode]);
    assert.equal(theme.palette.divider, tokens.color.border[mode]);
    assert.equal(theme.palette.primary.main, resolveThemeColor('green', mode));
    assert.equal(theme.palette.success.main, tokens.color['state.success'][mode]);
    assert.equal(theme.palette.warning.main, tokens.color['state.warning'][mode]);
    assert.equal(theme.palette.error.main, tokens.color['state.danger'][mode]);
    assert.equal(theme.palette.info.main, tokens.color['state.info'][mode]);
    assert.equal(theme.typography.fontFamily, tokens.typography.family.value);
    assert.equal(theme.typography.h1.fontSize, tokens.typography['size.page-title'].web);
    assert.equal(theme.typography.body1.fontSize, tokens.typography['size.body'].web);
    assert.equal(theme.spacing(2), '8px');
    assert.equal(theme.shape.borderRadius, 8);
    assert.equal(theme.shadows[1], tokens.shadow.card[mode]);
    assert.equal(theme.shadows[3], tokens.shadow.popover[mode]);
    assert.equal(theme.shadows[13], tokens.shadow.overlay[mode]);
    for (const name of ['MuiButton', 'MuiOutlinedInput', 'MuiPaper', 'MuiCard', 'MuiTableCell', 'MuiDialog', 'MuiPopover', 'MuiAlert', 'MuiChip', 'MuiAppBar', 'MuiDrawer', 'MuiLink']) {
      assert.ok(theme.components[name], `missing component defaults: ${name}`);
    }
  }
});

test('colorOverrides 只接受已声明的语义色彩键', () => {
  const theme = createMvTheme('light', { 'color.focus': '#0055ff' });
  assert.equal(theme.palette.primary.main, '#0055ff');
  assert.throws(() => createMvTheme('light', { 'spacing.4': '8px' }), TypeError);
  assert.throws(() => createMvTheme('light', { 'color.unknown': '#000000' }), TypeError);
  assert.throws(() => createMvTheme('dark', { 'color.focus': '' }), TypeError);
  assert.throws(() => createMvTheme('sepia'), TypeError);
});

function luminance(hex) {
  const channels = hex.replace('#', '').match(/../g).map((part) => Number.parseInt(part, 16) / 255)
    .map((value) => (value <= 0.03928 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4));
  return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2];
}

function contrast(a, b) {
  const la = luminance(a);
  const lb = luminance(b);
  return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
}

test('6 种主题色预设亮暗均满足对比度', () => {
  assert.equal(MV_THEME_COLORS.length, 6);
  assert.equal(resolveThemeColor('blue', 'light'), tokens.color.focus.light);
  assert.equal(resolveThemeColor(undefined, 'light'), '#2e7d32');
  for (const preset of MV_THEME_COLORS) {
    const light = createMvTheme('light', { 'color.focus': resolveThemeColor(preset.key, 'light') });
    const dark = createMvTheme('dark', { 'color.focus': resolveThemeColor(preset.key, 'dark') });
    assert.equal(light.palette.primary.main, preset.light);
    assert.equal(dark.palette.primary.main, preset.dark);
    assert.ok(contrast(preset.light, tokens.color.surface.light) >= 4.5, preset.key + ' light text');
    assert.ok(contrast(preset.dark, tokens.color.surface.dark) >= 4.5, preset.key + ' dark text');
    assert.ok(contrast(preset.light, tokens.color.bg.light) >= 3, preset.key + ' light ui');
    assert.ok(contrast(preset.dark, tokens.color.bg.dark) >= 3, preset.key + ' dark ui');
  }
  assert.throws(() => resolveThemeColor('unknown', 'light'), TypeError);
});

test('动效与加载/反馈组件默认覆盖来自令牌', () => {
  const theme = createMvTheme('dark');
  assert.equal(theme.transitions.duration.short, 200);
  assert.equal(theme.transitions.duration.complex, 320);
  assert.equal(theme.transitions.easing.easeInOut, tokens.motion['easing.standard'].value);
  for (const name of ['MuiCircularProgress', 'MuiLinearProgress', 'MuiSkeleton', 'MuiSnackbar', 'MuiCssBaseline']) {
    assert.ok(theme.components[name], `missing component defaults: ${name}`);
  }
});
