# @xiaoshitou1997/design-tokens

设计令牌语义层 V1.0 实现：令牌源 `tokens/semantic.json` → Web 派生产物（CSS 变量，亮暗双主题+密度双档）+ 主题映射产物通道（`tokens.json`，uni-app/Taro 消费形态）+ 校验器。

判据真源：mv-design-system design-tokens V1.0（键名结构、六域闭集、定版值、覆盖机制）。派生产物由令牌源生成，禁止手抄值；构建先过校验器（键名闭集/双主题齐备/密度双档/WCAG 对比度），违例即退出。

## 消费

```css
@import '@xiaoshitou1997/design-tokens/tokens.css';
```

- 变量名规则：`--mv-{键名，点转连字符}`，如 `color.bg` → `--mv-color-bg`
- 暗主题：`.dark` 或 `[data-theme="dark"]` 作用域生效
- 密度：`[data-density="mobile"]` 作用域生效
- 主题映射产物：`@xiaoshitou1997/design-tokens/tokens.json`

## 构建与测试

```powershell
npm run build   # 令牌源 → dist/（先过校验器）
npm run test    # 校验器夹具：正例数命中 + 每判据必违例反例
```
