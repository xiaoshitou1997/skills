# @xiaoshitou1997/mui-theme

共享默认 MUI 主题预设：把 `@xiaoshitou1997/design-tokens` 语义层映射为 MUI theme 与 MUI 组件默认覆盖的唯一通道。

- 当前候选版本：0.1.0（本地测试制品验证，未发布 GPR）。
- 导出 `createMvTheme(mode, colorOverrides?)`：`mode` 为 `light` / `dark`；`colorOverrides` 只接收已声明的语义色彩键（如 `color.focus`），字体阶梯、间距阶梯与动效不接受覆盖。
- 导出 6 种主题色预设 `MV_THEME_COLORS`（green/blue/teal/violet/orange/rose）与 `resolveThemeColor(colorKey, mode)`；默认 green（MUI 绿色 #2e7d32 / #66bb6a），亮暗两态均满足对比度判据。
- 内置动效时长/缓动、`prefers-reduced-motion` 降级以及 Snackbar/Skeleton/Progress 默认覆盖。
- 消费方式：项目用 `ThemeProvider` 注入预设并挂载 `CssBaseline`；不得自建本地 MUI `components` 默认覆盖或第二套令牌映射。
- 判据真源：mv-design-system `references/mui-theme-preset.md`；MUI 精确版本按 mv-engineering-governance 技术栈基线锁定。
