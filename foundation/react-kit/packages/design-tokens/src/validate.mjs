// 令牌校验器：键名闭集（六域+语义角色闭集）、双主题齐备、密度双档齐备、
// 值形态禁令（键名不承载色号/像素/平台词）、WCAG 对比度判据。
// 判据真源：mv-design-system design-tokens V1.0（对比度锚 1.4.3/1.4.11 及其豁免条款）。
// 用法：node src/validate.mjs 或 build 流程内调 validate(tokens) → 违例字符串数组（空数组=过）。

const COLOR_ROLES = new Set([
  'bg', 'surface', 'border', 'text.primary', 'text.secondary', 'text.disabled',
  'focus', 'state.success', 'state.warning', 'state.danger', 'state.info',
]);
const TYPE_SIZES = new Set([
  'size.caption', 'size.small', 'size.body', 'size.body-lg', 'size.title',
  'size.headline', 'size.page-title', 'size.display',
]);
const TYPE_WEIGHTS = new Set(['weight.regular', 'weight.medium', 'weight.semibold', 'weight.bold']);
const SPACING = new Set(['4', '8', '12', '16', '24', '32', '48', '64']);
const RADIUS = new Set(['none', 'sm', 'md', 'lg', 'pill']);
const SHADOWS = new Set(['card', 'popover', 'overlay']);
const MOTION = new Set([
  'duration.fast', 'duration.base', 'duration.slow',
  'easing.standard', 'easing.entrance', 'easing.exit',
]);
const DOMAINS = new Set(['color', 'typography', 'spacing', 'radius', 'shadow', 'motion']);
const HEX = /^#[0-9a-f]{6}$/i;
// 键名承载语义不承载取值形态：段里出现色号词/像素/平台词即违例
const VALUE_WORD = /(^|[-.])((?:[0-9]+px)|(?:slate|zinc|gray|blue[0-9]*)|(?:web|mobile|dark|light))($|[-.])/i;

import { pathToFileURL } from 'node:url';

const luminance = (hex) => {
  const [r, g, b] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255)
    .map((c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
export const contrast = (a, b) => {
  const [l1, l2] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (l1 + 0.05) / (l2 + 0.05);
};

// 1.4.3 文本 ≥4.5（text.disabled 按非活动组件豁免）；1.4.11 组件判别图形/描边 ≥3
const CONTRAST_TEXT = [['text.primary', 'bg'], ['text.primary', 'surface'], ['text.secondary', 'bg'], ['text.secondary', 'surface']];
const CONTRAST_GRAPHIC = [['focus', 'bg'], ['focus', 'surface'],
  ['state.success', 'bg'], ['state.warning', 'bg'], ['state.danger', 'bg'], ['state.info', 'bg'],
  ['state.success', 'surface'], ['state.warning', 'surface'], ['state.danger', 'surface'], ['state.info', 'surface']];

export function validate(tokens) {
  const problems = [];
  const domains = Object.keys(tokens).filter((k) => k !== 'meta');
  for (const d of domains) {
    if (!DOMAINS.has(d)) problems.push(`体系外域: ${d}`);
  }
  for (const d of ['color', 'typography', 'spacing', 'radius', 'shadow', 'motion']) {
    if (!domains.includes(d)) problems.push(`域缺失: ${d}`);
  }
  if (problems.length > 0) return problems;

  const colorKeys = Object.keys(tokens.color);
  for (const key of colorKeys) {
    if (!COLOR_ROLES.has(key)) problems.push(`色彩语义角色体系外: color.${key}`);
    const def = tokens.color[key];
    if (!def || typeof def.light !== 'string' || typeof def.dark !== 'string') {
      problems.push(`color.${key} 双主题齐备违例（缺 light/dark）`);
    } else {
      if (!HEX.test(def.light) || !HEX.test(def.dark)) problems.push(`color.${key} 值形态非六位 hex`);
      if (VALUE_WORD.test(key)) problems.push(`color.${key} 键名承载取值形态词`);
    }
  }
  for (const role of COLOR_ROLES) {
    if (!colorKeys.includes(role)) problems.push(`色彩语义角色缺失: color.${role}`);
  }

  if (typeof tokens.typography.family?.value !== 'string' || !tokens.typography.family.value) {
    problems.push('typography.family 字体族值缺失');
  }
  const typeKeys = Object.keys(tokens.typography);
  for (const key of typeKeys) {
    if (key === 'family') continue;
    if (key.startsWith('size.')) {
      if (!TYPE_SIZES.has(key)) problems.push(`字号阶梯体系外: typography.${key}`);
      const def = tokens.typography[key];
      for (const dim of ['web', 'mobile']) {
        if (typeof def[dim] !== 'string' || !/^\d+px$/.test(def[dim])) {
          problems.push(`typography.${key} 密度档 ${dim} 缺值或非 px 形态`);
        }
      }
      if (typeof def.lineHeight !== 'number' || typeof def.weight !== 'number') {
        problems.push(`typography.${key} 行高/字重缺失`);
      }
    } else if (key.startsWith('weight.')) {
      if (!TYPE_WEIGHTS.has(key)) problems.push(`字重闭集体系外: typography.${key}`);
      if (![400, 500, 600, 700].includes(tokens.typography[key].value)) {
        problems.push(`typography.${key} 字重不在 400/500/600/700 闭集`);
      }
    } else {
      problems.push(`字体域体系外键: typography.${key}`);
    }
  }
  for (const size of TYPE_SIZES) {
    if (!typeKeys.includes(size)) problems.push(`字号阶梯缺失: typography.${size}`);
  }

  const spacingKeys = Object.keys(tokens.spacing);
  for (const key of spacingKeys) {
    if (!SPACING.has(key)) problems.push(`间距档体系外: spacing.${key}（4px 网格闭集）`);
    else if (tokens.spacing[key].value !== `${key}px`) problems.push(`spacing.${key} 值与键末段不符`);
  }
  for (const s of SPACING) {
    if (!spacingKeys.includes(s)) problems.push(`间距档缺失: spacing.${s}`);
  }

  for (const key of Object.keys(tokens.radius)) {
    if (!RADIUS.has(key)) problems.push(`圆角角色体系外: radius.${key}`);
    else if (typeof tokens.radius[key]?.value !== 'string') problems.push(`radius.${key} 值缺失`);
  }
  for (const r of RADIUS) {
    if (!Object.keys(tokens.radius).includes(r)) problems.push(`圆角角色缺失: radius.${r}`);
  }

  for (const key of Object.keys(tokens.shadow)) {
    if (!SHADOWS.has(key)) problems.push(`阴影档体系外: shadow.${key}`);
    const def = tokens.shadow[key];
    if (!def || !def.light || !def.dark) problems.push(`shadow.${key} 双主题齐备违例`);
    else if (!def.dark.includes('var(--mv-color-border)')) {
      problems.push(`shadow.${key} 暗主题须以描边替代深度（描边引用 color.border 派生变量）`);
    }
  }

  for (const key of Object.keys(tokens.motion)) {
    if (!MOTION.has(key)) problems.push(`动效键体系外: motion.${key}`);
    else if (typeof tokens.motion[key]?.value !== 'string') problems.push(`motion.${key} 值缺失`);
  }

  // WCAG 对比度判据（亮暗两主题）
  for (const theme of ['light', 'dark']) {
    const c = (key) => tokens.color[key][theme];
    for (const [fg, bg] of CONTRAST_TEXT) {
      const ratio = contrast(c(fg), c(bg));
      if (ratio < 4.5) problems.push(`对比度 1.4.3 违例 ${theme}: color.${fg} 对 color.${bg} = ${ratio.toFixed(2)}:1 (<4.5)`);
    }
    for (const [fg, bg] of CONTRAST_GRAPHIC) {
      const ratio = contrast(c(fg), c(bg));
      if (ratio < 3) problems.push(`对比度 1.4.11 违例 ${theme}: color.${fg} 对 color.${bg} = ${ratio.toFixed(2)}:1 (<3)`);
    }
  }
  // text.disabled 按 1.4.3 非活动组件豁免条款不进对比度判据（登记性注释即豁免记录）

  return problems;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const { readFileSync } = await import('node:fs');
  const tokens = JSON.parse(readFileSync(new URL('../tokens/semantic.json', import.meta.url), 'utf8'));
  const problems = validate(tokens);
  if (problems.length > 0) {
    console.error('令牌校验失败：');
    for (const p of problems) console.error('  -', p);
    process.exit(1);
  }
  console.log('令牌校验：通过（键名闭集/双主题齐备/密度双档/WCAG 对比度）');
}
