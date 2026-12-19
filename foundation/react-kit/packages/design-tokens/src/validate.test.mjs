// 夹具测试：正例=V1.0 真源零违例且六域闭集规模逐一数命中；
// 反例=每判据配必违例样本，数违例条数与文案命中，二者缺一即测试失败。
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { validate, contrast } from './validate.mjs';

const tokens = JSON.parse(readFileSync(new URL('../tokens/semantic.json', import.meta.url), 'utf8'));
const clone = (t) => JSON.parse(JSON.stringify(t));

test('对比度函数锚点（WCAG 2.1 相对亮度公式）', () => {
  assert.equal(contrast('#000000', '#ffffff'), 21);
  assert.equal(contrast('#ffffff', '#ffffff'), 1);
});

test('正例：V1.0 真源零违例，六域闭集规模数命中', () => {
  assert.deepEqual(validate(tokens), []);
  assert.equal(Object.keys(tokens.color).length, 11);
  assert.equal(Object.keys(tokens.typography).filter((k) => k.startsWith('size.')).length, 8);
  assert.equal(Object.keys(tokens.typography).filter((k) => k.startsWith('weight.')).length, 4);
  assert.equal(Object.keys(tokens.spacing).length, 8);
  assert.equal(Object.keys(tokens.radius).length, 5);
  assert.equal(Object.keys(tokens.shadow).length, 3);
  assert.equal(Object.keys(tokens.motion).length, 6);
});

test('反例：色彩键体系外', () => {
  const t = clone(tokens);
  t.color['text.tertiary'] = { light: '#111111', dark: '#eeeeee' };
  const p = validate(t);
  assert.equal(p.length, 1);
  assert.match(p[0], /体系外/);
});

test('反例：色彩缺 dark 主题值', () => {
  const t = clone(tokens);
  delete t.color.border.dark;
  const p = validate(t);
  assert.equal(p.length, 1);
  assert.match(p[0], /双主题/);
});

test('反例：字号缺 mobile 密度档', () => {
  const t = clone(tokens);
  delete t.typography['size.body'].mobile;
  const p = validate(t);
  assert.equal(p.length, 1);
  assert.match(p[0], /密度档/);
});

test('反例：1.4.3 对比度违例（亮主题次色=底色，两配对全灭）', () => {
  const t = clone(tokens);
  t.color['text.secondary'].light = t.color.bg.light;
  const p = validate(t);
  assert.equal(p.length, 2);
  assert.ok(p.every((x) => x.includes('1.4.3') && x.includes('light')));
});

test('反例：暗主题阴影不以描边替代深度', () => {
  const t = clone(tokens);
  t.shadow.card.dark = '0 4px 12px rgba(0, 0, 0, 0.5)';
  const p = validate(t);
  assert.equal(p.length, 1);
  assert.match(p[0], /描边/);
});

test('反例：间距体系外档位（4px 网格闭集外）', () => {
  const t = clone(tokens);
  t.spacing['10'] = { value: '10px' };
  const p = validate(t);
  assert.equal(p.length, 1);
  assert.match(p[0], /体系外/);
});

test('反例：间距值与键末段不符', () => {
  const t = clone(tokens);
  t.spacing['4'].value = '5px';
  const p = validate(t);
  assert.equal(p.length, 1);
  assert.match(p[0], /不符/);
});

test('反例：字重键体系外（取值仍在闭集内，仅键名违例）', () => {
  const t = clone(tokens);
  t.typography['weight.black'] = { value: 500 };
  const p = validate(t);
  assert.equal(p.length, 1);
  assert.match(p[0], /体系外/);
});

test('反例：字号档体系外', () => {
  const t = clone(tokens);
  t.typography['size.body-xl'] = { web: '18px', mobile: '18px', lineHeight: 1.5, weight: 400 };
  const p = validate(t);
  assert.equal(p.length, 1);
  assert.match(p[0], /体系外/);
});
