#!/usr/bin/env node
// 派生构建：令牌源 tokens/semantic.json → dist/design-tokens.css（Web 形态 CSS 变量，亮/暗双主题+密度双档）
// + dist/tokens.json（主题映射产物通道：uni-app/Taro 消费形态）。
// 判据真源：mv-design-system design-tokens「键名结构」——派生产物由令牌源生成，禁止手抄值；
// 构建前先跑校验器（src/validate.mjs），违例即退出。
import { validate } from '../src/validate.mjs';
import { readFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const tokens = JSON.parse(readFileSync(path.join(root, 'tokens/semantic.json'), 'utf8'));

const problems = validate(tokens);
if (problems.length > 0) {
  console.error('令牌校验失败：');
  for (const p of problems) console.error('  -', p);
  process.exit(1);
}

const cssVar = (key) => '--mv-' + key.replaceAll('.', '-');
const px = (v) => (typeof v === 'number' ? `${v}px` : v);

const lines = [];
lines.push('/* 派生产物——由 scripts/build.mjs 从 tokens/semantic.json 生成，禁止手改；');
lines.push('   键名结构与定版值真源：mv-design-system design-tokens V1.0。 */');
lines.push(':root {');
lines.push(`  ${cssVar('typography.family')}: ${tokens.typography.family.value.replace(/'/g, '"')};`);
for (const [key, def] of Object.entries(tokens.color)) {
  lines.push(`  ${cssVar('color.' + key)}: ${def.light};`);
}
for (const [key, def] of Object.entries(tokens.spacing)) {
  lines.push(`  ${cssVar('spacing.' + key)}: ${def.value};`);
}
for (const [key, def] of Object.entries(tokens.radius)) {
  lines.push(`  ${cssVar('radius.' + key)}: ${def.value};`);
}
for (const [key, def] of Object.entries(tokens.shadow)) {
  lines.push(`  ${cssVar('shadow.' + key)}: ${def.light};`);
}
for (const [key, def] of Object.entries(tokens.motion)) {
  lines.push(`  ${cssVar('motion.' + key)}: ${def.value};`);
}
for (const [key, def] of Object.entries(tokens.typography)) {
  if (key === 'family' || key.startsWith('weight.')) continue;
  lines.push(`  ${cssVar('typography.' + key)}: ${def.web};`);
  lines.push(`  ${cssVar('typography.' + key + '.line-height')}: ${def.lineHeight};`);
  lines.push(`  ${cssVar('typography.' + key + '.weight')}: ${def.weight};`);
}
for (const [key, def] of Object.entries(tokens.typography)) {
  if (key.startsWith('weight.')) {
    lines.push(`  ${cssVar('typography.' + key)}: ${def.value};`);
  }
}
lines.push('}');
lines.push('');
lines.push('.dark, [data-theme="dark"] {');
for (const [key, def] of Object.entries(tokens.color)) {
  lines.push(`  ${cssVar('color.' + key)}: ${def.dark};`);
}
for (const [key, def] of Object.entries(tokens.shadow)) {
  lines.push(`  ${cssVar('shadow.' + key)}: ${def.dark};`);
}
lines.push('}');
lines.push('');
lines.push('[data-density="mobile"] {');
for (const [key, def] of Object.entries(tokens.typography)) {
  if (key === 'family' || key.startsWith('weight.')) continue;
  lines.push(`  ${cssVar('typography.' + key)}: ${px(def.mobile)};`);
  lines.push(`  ${cssVar('typography.' + key + '.line-height')}: ${def.lineHeight};`);
  lines.push(`  ${cssVar('typography.' + key + '.weight')}: ${def.weight};`);
}
lines.push('}');
lines.push('');

mkdirSync(path.join(root, 'dist'), { recursive: true });
writeFileSync(path.join(root, 'dist/design-tokens.css'), lines.join('\n'), 'utf8');
writeFileSync(path.join(root, 'dist/tokens.json'), JSON.stringify(tokens, null, 2) + '\n', 'utf8');
console.log(`design-tokens: 派生完成（CSS 变量 ${lines.length - 4} 行产物 + tokens.json 主题映射通道）`);
