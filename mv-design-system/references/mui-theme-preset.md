# 默认 MUI 主题预设（mui theme preset）

适用范围：React Web（用户前台、中后台）共享的 MUI 默认主题预设——把设计令牌语义层映射为 MUI theme 与 MUI 组件默认视觉的唯一通道。优先级：用户明确需求与项目已采纳规范 → 本文件 → MUI 默认主题。边界：令牌键名与定版值真源见 [设计令牌语义层](design-tokens.md)，组件视觉契约见 [component-contract.md](component-contract.md)，工程消费写法归 mv-frontend-engineering。

## 资产坐标与消费方式

- 预设资产为 `@xiaoshitou1997/mui-theme`，版本坐标、候选/正式状态见 mv-engineering-governance 的 references/enterprise-assets.md；MUI 精确版本按 mv-engineering-governance 技术栈基线锁定，模板 `manifest.json`、项目 `package.json` 与 lockfile 保持同一精确版本。
- 项目只消费预设导出的 `createMvTheme(mode, colorOverrides?)`：`mode` 取 `'light'` 或 `'dark'`；`colorOverrides` 只接收项目覆盖文件中已声明的语义色彩键值（键形如 `color.focus`），字体阶梯、间距阶梯、动效时长与缓动不接受覆盖。项目以 MUI `ThemeProvider` 注入该主题并在根部挂载 `CssBaseline`。
- 项目不得在预设之外新增本地 MUI `components` 默认覆盖、另写一份令牌到 MUI theme 的映射或复制预设源码；需要新增默认覆盖或映射关系时走 mv-design-system 规范修订，经`foundation/`发布新版本后由项目升级消费。

## 令牌映射

| MUI theme 通道 | 令牌来源 | 判据 |
| --- | --- | --- |
| `palette.background.default` / `paper` | `color.bg` / `color.surface` | 两主题分别取对应值；暗主题不使用 MUI elevation 叠色 |
| `palette.text.primary` / `secondary` / `disabled` | `color.text.primary` / `color.text.secondary` / `color.text.disabled` | 取值逐主题对应，不另设中性色 |
| `palette.divider` | `color.border` | 边框与分隔线同源 |
| `palette.primary.main` | `color.focus` | 主操作与焦点强调同源；`contrastText` 取 `color.surface` |
| `palette.secondary.main` | `color.text.secondary` | 次要操作使用辅助文本色 |
| `palette.success` / `warning` / `error` / `info` | `color.state.success` / `warning` / `danger` / `info` | 状态色闭集逐项对应，`danger` 映射到 MUI `error` |
| `typography` | `typography.family`、`typography.size.*` 的 Web 档与对应行高、字重 | 字号阶梯、行高与字重取自令牌；Web 档为默认密度 |
| `spacing` | `spacing.4` 作为 4px 基准单位 | MUI spacing 倍数换算到 4px 网格 |
| `shape.borderRadius` | `radius.md` | 组件默认圆角取中号圆角，组件级覆盖按下方组件表 |
| `shadows` | `shadow.card` / `popover` / `overlay` | 只从三档阴影取值，不保留 MUI 默认阴影 |
| `transitions.duration` | `motion.duration.fast` / `base` / `slow` | 动效时长取令牌档位 |

## 必配组件默认覆盖

预设必须为下列 MUI 组件提供默认视觉覆盖，未覆盖即视为预设不完整：

| MUI 组件 | 必配默认覆盖 |
| --- | --- |
| `MuiCssBaseline` | 页面背景、文字色、字体族取令牌；全局盒模型一致 |
| `MuiButtonBase` | 键盘焦点环取 `color.focus`，不靠 MUI 默认波纹表达焦点 |
| `MuiButton` | 去默认 elevation 与全大写文本；圆角 `radius.md`、内边距与最小高度取 spacing 档、字重 `typography.weight.medium` |
| `MuiOutlinedInput` / `MuiInputLabel` | 圆角 `radius.sm`；描边 `color.border`、聚焦 `color.focus`、错误 `color.state.danger`；标签颜色取 `color.text.secondary` |
| `MuiPaper` / `MuiCard` | 背景 `color.surface`、描边 `color.border`、圆角 `radius.lg`、阴影 `shadow.card`；关闭 MUI 暗色 elevation 叠色 |
| `MuiTable` / `MuiTableHead` / `MuiTableCell` | 表头背景 `color.bg`、文字 `color.text.secondary`、字重 `typography.weight.semibold`；单元格内边距取 spacing 档、分隔线 `color.border` |
| `MuiDialog` | 圆角 `radius.lg`、阴影 `shadow.overlay`、背景 `color.surface`、描边 `color.border` |
| `MuiMenu` / `MuiPopover` / `MuiTooltip` | 浮层阴影 `shadow.popover`、圆角 `radius.md`、背景 `color.surface`、描边 `color.border` |
| `MuiAlert` | 圆角 `radius.md`，四种状态描边分别取 `color.state.*` |
| `MuiChip` | 圆角 `radius.pill`，字重 `typography.weight.medium` |
| `MuiAppBar` / `MuiDrawer` / `MuiToolbar` | 管理台顶栏与侧栏背景 `color.surface`、文字 `color.text.primary`、分隔线 `color.border`；不保留 MUI 默认 elevation 阴影 |
| `MuiLink` | 链接色取 `color.focus`，键盘焦点环取 `color.focus` |
| `MuiCircularProgress` / `MuiLinearProgress` | 进度指示主色取 `color.focus`，状态色取 `color.state.*`，不自定义档外动画时长 |
| `MuiSkeleton` | 占位背景取 `color.bg`、圆角 `radius.sm`；仅用于加载占位，不用作装饰 |
| `MuiSnackbar` | 默认顶部右侧，最多同时 3 条；success/info 自动关闭 3s、warning 4s、error 6s 且可手动关闭，内容由 `Alert` 承载 |

## 主题色预设

中后台提供用户级主题色切换，预设闭集共 6 种，默认 `green`（MUI 绿色）；每个预设给亮/暗两套主强调色值，切换时只覆盖 `color.focus`（主操作、链接、焦点环与 MUI `primary` 同源），其余语义色不变。预设资产 `@xiaoshitou1997/mui-theme` 导出 `MV_THEME_COLORS` 与 `resolveThemeColor(colorKey, mode)`，项目不得自建第二套主题色表。

| 主题色 key | 展示名 key | 亮主题主色 | 暗主题主色 |
| --- | --- | --- | --- |
| `green`（默认） | `theme.color.green` | `#2e7d32` | `#66bb6a` |
| `blue` | `theme.color.blue` | `#2563eb` | `#60a5fa` |
| `teal` | `theme.color.teal` | `#0f766e` | `#2dd4bf` |
| `violet` | `theme.color.violet` | `#6d28d9` | `#a78bfa` |
| `orange` | `theme.color.orange` | `#b45309` | `#fbbf24` |
| `rose` | `theme.color.rose` | `#be123c` | `#fb7185` |

- 每种主题色须同时满足：亮主题按钮文字（`color.surface`）对主色对比度 ≥4.5:1；暗主题按钮文字对主色对比度 ≥4.5:1；主色对 `color.bg` / `color.surface` 对比度 ≥3:1。
- 主题色选择与亮/暗模式、语言同属本机界面偏好，存 localStorage 并在首屏渲染前同步读取初始值防闪烁，不进用户偏好表、不随账号漫游。
- 项目基线可声明默认主题色（缺省 `green`）；项目需要非预设品牌主色时走设计令牌项目覆盖文件，不得在项目内另建主题色切换表。

## 主题与验收

- 亮/暗两套主题由同一预设按 `mode` 生成，全部色彩键、阴影与组件覆盖在两套主题下齐备；默认跟随系统 `prefers-color-scheme`，手动切换三态（跟随系统/亮/暗）、6 种主题色切换与防闪烁按 vite-spa-guide 主题条款执行。
- 动效默认覆盖：`transitions.duration` 映射令牌 fast/base/slow（反馈 120ms、过渡 200ms、大面积切换 320ms），缓动映射 standard/entrance/exit；`prefers-reduced-motion: reduce` 下全局关闭过渡与动画。
- 预设资产测试必须断言：两主题调色板逐项等于令牌值；spacing、shape、typography 与阴影来自令牌；上表组件覆盖全部存在；6 种主题色在亮暗两态均满足对比度判据；`colorOverrides` 只覆盖语义色彩且不影响字体/间距/动效。
- 项目设计消费检查 DE1 要求声明 `@xiaoshitou1997/mui-theme` 精确版本；UI 评审核对主题由预设生成、项目本地无自建 MUI 组件默认覆盖。
- 本文只立预设契约；预设包实现与版本发布归`foundation/react-kit`，模板与验证应用按 enterprise-assets 版本坐标消费。
