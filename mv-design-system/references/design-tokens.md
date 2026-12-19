# 设计令牌语义层（design tokens）

适用范围：本团队两形态（Admin/Portal）共用的设计令牌语义层——键名结构、六域闭集、V1.0 定版值、项目覆盖机制与升级纪律。令牌发布包与派生构建是`foundation/`的实现件，其构建细节不在专业 Skill 条款内重复立法；本文立法键名结构与消费判据。优先级：V1.0 定版表 → 本文件判据。边界：视觉原则与图标族约定见 [design-visual.md](design-visual.md)，组件视觉参数如何引用键见 [component-contract.md](component-contract.md)。

## 键名结构

- 语义层键为点分路径，段全小写、多词用连字符：`{域}.{语义角色}.{变体?}`，如 `color.text.primary`、`color.state.danger`、`typography.size.body`。
- 段是闭集：域与语义角色只取本文六域表所列，不私造新段；新增语义角色是体系变更，走「变更纪律」。
- 键承载语义不承载取值形态：键名不出现具体色号、像素值或平台词（如 `color.text.slate900`、`spacing.12px.web` 形态即违例）；同一语义在亮暗两主题与各密度档共用同一键名，值按主题/档位映射。
- 各形态消费派生产物：Web 形态消费 CSS 变量产物；派生产物由令牌源生成，禁止手抄值——非派生通道出现的令牌字面值即违例（机检判据，执行通道随`foundation/`派生构建落地）。

## 六域与 V1.0 定版值

> 状态：**V1.0 已签发**（2026-12-16 用户终审：键名结构、色彩语义、字体、间距圆角阴影动效四单元全签发，零修订意见；渲染载体为终审预览页，参照应用六维矩阵渲染随`foundation/` P3 落地后按 §6.3 做实现一致性核验）。签发后按「变更纪律」演进。对比度判据锚点：文本对文本对比 ≥4.5:1（WCAG 2.1 成功标准 1.4.3，非活动组件文本按该标准豁免条款免于判据，如 `text.disabled`）；界面组件与图形对象 ≥3:1（WCAG 2.1 成功标准 1.4.11——判据只约束承载组件判别语义的描边与图形（输入框描边、聚焦环、状态图标），装饰性层次描边（卡片分隔线）由面差承担判别，按 1.4.11 装饰豁免不设比值判据）；两个比值均为可校验判据，校验通道随令牌校验器落地。

### 色彩（color）

语义角色闭集：`bg`（画布底）、`surface`（面板面）、`border`（描边）、`text.primary` / `text.secondary` / `text.disabled`、`focus`（聚焦环）、`state.success` / `state.warning` / `state.danger` / `state.info`。品牌主色等声明式覆盖键在项目覆盖文件声明（见「覆盖机制」），不新增体系外键。

| 键 | 亮主题 | 暗主题 |
| --- | --- | --- |
| `color.bg` | `#f8fafc` | `#0b1220` |
| `color.surface` | `#ffffff` | `#111a2c` |
| `color.border` | `#dbe3ee` | `#2a3650` |
| `color.text.primary` | `#0f172a` | `#eef2f8` |
| `color.text.secondary` | `#51607a` | `#9aabc4` |
| `color.text.disabled` | `#94a3b8` | `#4a5a74` |
| `color.focus` | `#2563eb` | `#60a5fa` |
| `color.state.success` | `#15803d` | `#4ade80` |
| `color.state.warning` | `#b45309` | `#fbbf24` |
| `color.state.danger` | `#dc2626` | `#f87171` |
| `color.state.info` | `#0369a1` | `#7dd3fc` |

### 字体（typography）

字族栈（双语，闭集）：`-apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, "PingFang SC", "Microsoft YaHei", sans-serif`。字号阶梯八档闭集，行高与字重随档固定；Web 与移动密度两套参数共用同一键名空间，密度档由 Profile 声明（见 [layout-responsive.md](layout-responsive.md)）。

| 键 | Web 档 | 移动档 | 行高 | 字重 |
| --- | --- | --- | --- | --- |
| `typography.size.caption` | 12px | 12px | 1.5 | 400 |
| `typography.size.small` | 13px | 13px | 1.5 | 400 |
| `typography.size.body` | 14px | 15px | 1.5 | 400 |
| `typography.size.body-lg` | 16px | 16px | 1.5 | 400 |
| `typography.size.title` | 18px | 17px | 1.4 | 600 |
| `typography.size.headline` | 20px | 18px | 1.4 | 600 |
| `typography.size.page-title` | 24px | 20px | 1.3 | 600 |
| `typography.size.display` | 30px | 24px | 1.2 | 700 |

字重闭集：400（常规）、500（中等）、600（标题）、700（强调）。`typography.weight.{regular|medium|semibold|bold}` 四键，不私造中位数。

### 间距（spacing）

4px 网格阶梯闭集（与制图 layout_gen 网格同源）：`spacing.4` / `spacing.8` / `spacing.12` / `spacing.16` / `spacing.24` / `spacing.32` / `spacing.48` / `spacing.64`（键末段即像素值）。档外间距在组件契约内以既有档组合表达，不新增档。

### 圆角（radius）与阴影（shadow）

按语义角色命名，不按数值命名：`radius.none`（0）/ `radius.sm`（4px）/ `radius.md`（8px）/ `radius.lg`（12px）/ `radius.pill`（9999px）。阴影三档闭集：`shadow.card`（卡片浮起）、`shadow.popover`（浮层）、`shadow.overlay`（模态遮罩层）；亮主题给实阴影、暗主题以描边与面板色差替代阴影深度，两主题同键名。

### 动效（motion）

时长三档闭集：`motion.duration.fast`（120ms，反馈类）、`motion.duration.base`（200ms，过渡类；200ms 判据沿用 ux-interaction 既有判据）、`motion.duration.slow`（320ms，大面积切换）。缓动闭集：`motion.easing.standard`（`cubic-bezier(0.2, 0, 0, 1)`）、`motion.easing.entrance`（`cubic-bezier(0, 0, 0.2, 1)`）、`motion.easing.exit`（`cubic-bezier(0.4, 0, 1, 1)`）。

### 图标

图标族不是令牌：图标库是工程依赖不是设计资产，族约定与尺寸语义见 [design-visual.md](design-visual.md)「图标族约定」；令牌侧只有消费方（组件契约）引用 `radius`、`spacing` 表达图标留白，不设图标色彩键（图标色消费 `color.text.*` 与 `color.state.*`）。

## 主题机制

- 亮/暗双主题全键齐备：每个色彩键两主题都有值，缺一即违例；语义色两态全定义。
- Web 形态主题真源为本机 localStorage（不进用户偏好表、不随账号漫游），切换三态（跟随系统/亮/暗）与防闪烁判据沿用 vite-spa-guide 主题条款。
- 图表与品牌触点随两套主题同批适配（沿用 vite-spa-guide 既有判据）。
- React Web 的令牌到 MUI theme 映射只经共享默认主题预设 `@xiaoshitou1997/mui-theme` 承载（消费与必配覆盖见 [mui-theme-preset.md](mui-theme-preset.md)）；项目覆盖文件只改语义色彩键值，经预设的 `colorOverrides` 入口注入。

## 覆盖机制

- 项目覆盖文件只允许声明式覆盖键：品牌主色一类「键名存在于语义层、只换值」的覆盖；令牌校验器核对键名必须存在于语义层，新增体系外键即违例（校验器随`foundation/`落地，落地前评审承载）。
- V1 不开放覆盖的域：字体阶梯、间距阶梯、动效时长与缓动——这三域改值即体系变更，走「变更纪律」，不设项目覆盖键。
- 覆盖文件经模板内建覆盖脚手架落位（`foundation/`产物）；手写散落覆盖即违例。

## 变更纪律

- tokens 语义层变更 = 规范修订批：同批改本文件定版表、ui-review 清单引用、机检判据与`foundation/`派生构建输入。
- 破坏性变更（语义角色改名、键删除）走 expand–contract：新增键先行发布，旧键保留一个基线周期后移除，移除附 codemod 映射表与迁移指引，release notes 记录。
- V1.0 签发后：键名结构与中性值为定版基线，任何变更走 expand–contract（本节上一条）；终审轮次记录：2026-12-16 首轮终审四单元全签发零修订，即 V1.0 定版基线。

本文只立令牌语义层判据；令牌发布包、派生构建与校验器实现归`foundation/`，组件契约的引用形态见 [component-contract.md](component-contract.md)。
