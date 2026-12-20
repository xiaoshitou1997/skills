---
name: mv-frontend-engineering
description: 编写、修改、重构或审查 React/TypeScript 网站前端业务代码时使用。仅用于技术栈已选定后的前端代码实现与验收：技术栈选型、新项目前端怎么起步、企业 Admin 模板选型归 mv-engineering-governance 与 mv-project-bootstrap，不触发本 skill，即使用户提到 React、前端、Admin 模板或问怎么起步也不触发；已选定模板项目内实现页面触发。覆盖 Vite SPA（用户前台、中后台；团队 Admin 工程基线、既有过渡基线）、MUI 基础组件与应用壳/请求层消费：组件分层、TypeScript 类型契约、数据获取与服务层与幂等键生命周期、状态管理、路由、错误与国际化文案、构建环境变量、前端安全、页面交互体验基线、品牌触点接线与前端品牌化、可访问性与性能底线。用户说写或审前端代码、接品牌触点、定组件写法、做具体页面的键盘可达性与对比度等前端可访问性验收、做前端性能验收即触发。本地 dev server 启动、热更新与运行时问题排查归 mv-toolchain-manager，不触发本 skill；仅出现 Next.js 或前端工程字样不触发。设计体系、设计令牌与组件契约归 mv-design-system；后端 Java 写法归 mv-backend-engineering；测试写法归 mv-testing-engineering。
---


# 前端网站工程规范

这是**规范型 Skill**，面向 mv 团队全部项目的前端网站编码实现与审查（React/Vite SPA、企业 Admin 工程模板与既有过渡基线），在 Agent 编码、审查期间引用；React Web（用户前台、中后台）基础组件统一使用 MUI（`@mui/material`），主题只经共享默认主题预设 `@xiaoshitou1997/mui-theme` 映射 MUI theme；样式与组件实现遵循自主 Website UI Engineering Standard（企业自有 UI 工程基线）：首发标准为企业 Admin 工程模板加公共前端资产消费（MUI、设计令牌、应用壳与请求层），既有项目或资产未可用且经项目确认时采用过渡基线；除 MUI 外不引用其他第三方商业 UI 产品名称与专有资产。条款细则按文末参考清单下沉 references——references 是条款真源，正文各条是速查快照：按目标栈并读对应 guide 的对应节作答，不以快照条目替代条款全文，快照与真源不一致时以 reference 为准并同批修快照。后端 Java 写法归 mv-backend-engineering，测试策略与写法归 mv-testing-engineering，设计体系、设计令牌与组件契约归 mv-design-system。不负责构建出包与镜像、部署与 CI 流水线。

公共前端资产（`@xiaoshitou1997/design-tokens`、`core`、`app-shell`、`mui-theme`、`admin-kit`、`test-support`）的版本坐标、候选/正式状态与消费渠道统一见 mv-engineering-governance 的 references/enterprise-assets.md；Web 基础组件依赖 MUI（`@mui/material`），表格/日期/树/图标依赖 MUI X Community 四件，Admin 通用复合组件依赖 `@xiaoshitou1997/admin-kit`，精确版本按治理基线锁定；主题只经共享默认主题预设 `@xiaoshitou1997/mui-theme` 映射，项目不自建 MUI 默认覆盖；本 Skill 不另维护版本表。未正式发行前标注本地候选，项目以精确版本与 lockfile 消费，不复制公共运行时代码。

优先级：用户明确需求和项目已正式采纳的规范 / ADR → 本规范 → 框架默认约定。前端通用条款对任意前端框架适用，React/Vite（企业 Admin 工程模板与过渡基线）条款仅在使用对应技术栈时应用，不向其他框架强加不兼容约束；项目偏离基线时项目规范优先并记录理由。

## 职责定位与适用

- 适用：React/TypeScript 网站前端业务代码的编写、修改、重构与审查，覆盖 Vite SPA（用户前台、中后台；企业 Admin 工程模板首发标准与既有过渡基线）；React Web 基础组件统一使用 MUI（`@mui/material`），主题只消费共享默认主题预设，样式与组件实现遵循自主 Website UI Engineering Standard（企业自有 UI 工程基线）。
- 非适用：设计体系、设计令牌、组件契约、页面模式与 UI 评审归 mv-design-system；后端 Java 写法归 mv-backend-engineering；测试策略与写法归 mv-testing-engineering；交互体验细则真源在 mv-interaction-design ux-interaction-guide；构建出包、镜像与部署归 mv-delivery-engineering。

## 输入契约（开始前确认）

### 必需信息

- 页面/组件范围与需求或设计稿来源。
- 目标技术栈与脚手架：企业 Admin 工程模板（首发标准）、既有过渡基线、Vite SPA 或其他。
- 接口契约、环境地址与认证来源：先按 [references/frontend-guide.md](references/frontend-guide.md)「联调信息固定入口」读取或预填非敏感联调信息，核对接口契约、地址与认证来源。
- 公共前端资产与版本基线：只读 mv-engineering-governance 的 references/enterprise-assets.md；项目技术基线声明所用资产与精确版本。
- 设计体系输入：设计令牌覆盖、组件契约、页面模式、目标形态 Profile、设计稿或契约来源（判据真源在 mv-design-system）。
- 测试框架与既有构建、lint 命令。

### 前置条件

- 代码用于说明当前实现；与已确认设计不一致时记录差距，不反向改写设计，不默认原型、旧文档或现有代码永远权威。
- 按目标端并读 Vite 条款及交互体验真源（mv-interaction-design ux-interaction-guide）；设计体系判据读 mv-design-system。
- 前端校验只改善交互，不替代后端对所有外部输入的独立校验和授权；外部契约以 mv-integration-engineering 为真源。

### 缺失处理

- 缺项向用户补问并写回已确认信息；来源冲突或无法确认时记录阻塞项，停止依赖该信息的连接与配置，继续不依赖该项的工作。
- 地址、认证方式、测试账号或契约缺失时不猜测、不写示例地址、不以 mock 成功冒充联调完成。
- 资产未正式发行时标注本地候选；资产未可用且项目未确认过渡方案时，相关页面交付标记 BLOCKED，不预先引占位依赖。
- 设计输入、设计令牌或组件契约缺失时，相关视觉与组件实现标记待确认，不以硬编码色值或自造基础组件替代。

## 最小实施路径与探测停止

1. **探测一次定论**：先读 `package.json`、锁文件与现有 `node_modules`，按项目既有包管理器最多运行一次基线 typecheck/测试；依赖可用或一次安装/检查失败结论明确后停止反复安装、切换包管理器或联网查找公共包；环境缺口标 BLOCKED，并继续可离线完成的页面、服务层、文案与测试代码。
2. **公共资产使用路径**：只消费项目技术基线已声明的 `@xiaoshitou1997/*` 精确版本，并核对 `package.json`、lockfile 与 `node_modules`；坐标与候选状态只读 mv-engineering-governance references/enterprise-assets.md。资产未声明或不可用时标 BLOCKED，按项目已确认的过渡基线与现有组件实现（未确认部分标待确认），不引入占位依赖、不复制公共源码、不反复拉取远端包。
3. **先落代码与测试再收尾**：按最小页面闭环落盘服务层、页面/组件、类型、双语资源与对应测试，再执行项目既有检查并取显式退出码与结果标记行。
4. **交付完成条件**：结束前必须落盘 `docs/frontend-delivery-note.md`（按模板列变更、公共资产版本、验证命令/退出码/结果标记行、风险、未执行与 BLOCKED 项）；验证失败或受阻时如实记录，不得留到下一轮或只以口头总结代替交付说明。

## 执行步骤

1. 核对输入契约并确定目标栈；按端读取 [frontend-guide.md](references/frontend-guide.md) 与对应 guide（[vite-spa-guide.md](references/vite-spa-guide.md)）的对应节，涉及页面与交互时并读 mv-interaction-design ux-interaction-guide。
2. 数据与契约接入：按 frontend-guide「数据获取与服务层」「企业前端资产消费」接入类型、服务层、幂等键生命周期、公共包、联调信息入口与权限显隐。
3. 实现页面与组件：按组件分层、路由与状态、表单校验、错误与双语资源、安全基线、样式与设计系统、交互体验基线、品牌触点接线逐项落位；业务代码写法与视觉判据分别以本 skill 条款与 mv-design-system 真源为准。
4. 同步测试与文档：业务逻辑与行为改动写或更新对应测试（分层与写法见 mv-testing-engineering frontend-testing）；契约或联调信息变更同步更新类型与固定入口；其余因本变更失效的文档陈述按 mv-technical-documentation quality-rules「与实现双向同步」同批改写或登记缺口。
5. 执行机检与验证：前端机检执行 `python3 <mv-backend-engineering>/scripts/backend-checks/check_frontend.py <前端工程根>`；设计消费检查执行 `python3 <mv-design-system>/scripts/check_design_usage.py <前端工程根>`（适用时）；项目级检查执行项目既有 lint、typecheck、测试与构建命令并显式记录退出码。
6. 交付与验收：按「质量验收与阻断」判定，按 [references/frontend-delivery-note-template.md](references/frontend-delivery-note-template.md) 输出交付说明。

## 前端（Vite SPA / 后台基线）

1. 组件分层：页面（路由层）只做组装与数据编排；可复用 UI 组件无业务副作用；业务逻辑进 hooks/services，不在组件体内堆叠。一个文件一个组件，命名与职责一致。
2. 类型契约：组件 props、API 响应、全局状态一律显式 TypeScript 类型；API 响应类型与后端契约字段一一对应，不随手 `any`；不把后端 Response 载体原样透传到展示层，按页面需要挑选与映射；枚举型字段按消费建模，前端区分取值（按值分支、逐值样式）时才定义与后端契约一致的字面量联合类型，纯展示与回传场景用 `string`。
3. 数据获取与幂等键：请求统一走封装的服务层（统一 base URL、错误包络、超时与取消；企业项目取 `@xiaoshitou1997/core` 与 `app-shell` 请求层），不在组件里散落裸 `fetch`/`axios` 调用；加载、错误、空三态显式建模；列表与表单处理竞态（去重、取消上次请求），不做「看起来能跑」的时序假设。写接口幂等键由调用方业务意图层生成并持有：同一意图重试复用同键，成功后弃用；请求传输层只转发显式传入的 `idempotencyKey`，不为每次 POST 自动生成新键；登录端点服务端豁免幂等缓存，登录请求不发送幂等键。CSRF 写请求携带 `X-XSRF-TOKEN` 且凭据请求启用 `credentials: include`，会话 Cookie 经后端下发。
4. 路由与状态：可安全公开的路由状态（页码、非敏感筛选、抽屉弹窗回退）进 URL，刷新与分享不丢；敏感条件及不适合分享的选中状态放受控会话或组件状态；服务端数据由请求层缓存管理，客户端 UI 状态能靠 props、URL 或组件局部解决的不引入全局 store；引入状态库须说明理由并只在一处定义。
5. 表单与校验：表单用受控校验库承载（react-hook-form + zod 等按项目脚手架），schema 与类型契约同源，字段规则（必填、长度、格式、取值域）与后端契约对齐，不一致以后端契约为准并反馈修正；前置校验错误标在字段旁，高危操作确认并设计恢复或审计，细则见交互基线。前端校验只改善交互，不替代后端对所有外部输入的独立校验和授权。
6. 错误与文案：国际化是系统基本要求——文案资源最低双语 `zh-CN`（默认）与 `en-US`，项目初始化即引入双语骨架，不在组件里硬编码任何语言的句子；前端只翻译自己生成的界面文案，响应中系统生成的描述性文案与枚举展示名由后端按 locale 给出译文、前端默认原样展示；项目显式采用 `{key, args}` 即时切换语言契约时按约定渲染（生成方判据与 key 生命周期以 mv-backend-engineering spring-guide「国际化」为唯一全文源）；取值全集（筛选、下拉）走后端接口取得，封闭值域走枚举字典端点、开放值域走该值域列表或字典接口，不维护「取值 → 展示名」映射表；`code` 走前端文案资源映射通用描述；错误边界兜底，不白屏、不吞错。
7. 构建与环境变量：区分编译期固化与运行时注入——`VITE_*` 等前端前缀变量会被打进产物，不放环境差异配置、密钥或分环境 API 地址；跨环境配置走运行时注入或相对路径（与 mv-delivery-engineering 的构建期固化条款同源）。
8. 安全基线：不将未消毒内容注入 `dangerouslySetInnerHTML` 等等价通道；不把密钥、内网地址、调试开关打进前端包；新依赖先过 mv-engineering-governance 的依赖引入评估再进。跨栈安全政策、数据分级与安全评审见 mv-security-engineering，本节只保留前端实现边界。
9. 样式与设计系统：样式方案同一项目不混用多套；React Web（用户前台、中后台）基础组件统一使用 MUI（`@mui/material`），表格/日期/树/图标使用 MUI X Community 四件，Admin 通用复合组件从 `@xiaoshitou1997/admin-kit` 消费，不在项目内重实现；主题经共享默认主题预设 `@xiaoshitou1997/mui-theme` 将设计令牌映射为 MUI theme（语义色、typography、spacing 走设计令牌，项目只传语义色彩覆盖，不自建主题映射或本地 `components` 默认覆盖），不硬编码色值绕开主题；间距、色彩走项目设计令牌，不散落魔法数值；视觉还原以设计稿为准，本规范不定义视觉风格。设计体系判据（令牌语义层、默认主题预设、组件契约、页面模式、交互状态、形态 Profile、UI 评审与视觉回归）真源在 mv-design-system；企业前端资产消费判据见 frontend-guide「企业前端资产消费」。
10. 交互与体验基线：判据真源在 mv-interaction-design 的 ux-interaction-guide（布局层级、即时反馈、表单容错、异常页、多分辨率、可访问性），实现侧按其判据落地。
11. 品牌触点接线：标题体系（入口默认标题加路由级模板）、图标族（`favicon.ico` 之外的 SVG 图标与 `apple-touch-icon`）、可安装场景 Manifest、公开站点分享卡（Open Graph/Twitter Card）、系统页与登录页品牌化（404/403/500、维护页与登录页替换脚手架默认内容）、首屏静态品牌占位，接线清单按 [references/frontend-guide.md](references/frontend-guide.md)「品牌触点接线」逐项执行，未接线项在交付说明列明原因；配色、字体等视觉风格本身以设计稿为准，本条只管触点接线。
12. 最小变更与测试：改动现有系统保持最小必要变更，新产生的死代码、未用 import 一律删除；业务逻辑与行为改动写或更新对应测试（组件渲染/工具函数单测），使用项目现有测试框架，不为规范而更换框架；测试分层策略、覆盖口径与组件交互测试写法见 mv-testing-engineering。

前端参考：条款真源为 [references/frontend-guide.md](references/frontend-guide.md)（框架中立主体）；Vite SPA（含后台基线判定与过渡基线）读 [references/vite-spa-guide.md](references/vite-spa-guide.md)；涉及页面布局、交互流程、表单容错、异常态、可访问性与性能底线读 mv-interaction-design 的 ux-interaction-guide——目标栈确定后按本次涉及主题读对应 guide 的对应节作答，不以本文件前端分节快照作答。规范中的举例和阈值不应覆盖项目实际框架版本、性能特征或已确立基线。

## 硬约束

- **所有外部输入均不可信：即使前端已限制，后端仍须独立校验并授权；前端校验只改善交互，不替代后端校验。**
- **捕获异常必须有实际处理意图，不吞异常，不用 `printStackTrace()`。**
- **禁止无界全表列表，列表查询必须有分页或数量上限；SQL 使用参数绑定，不拼接 SQL 字符串。**
- **敏感信息经运行时环境变量或 Secret Store 注入，不硬编码密钥；`.env.prod` 等生产配置不提交 Git。**
- **外部接口响应、MQ 消息、第三方回调与导入数据先校验结构、取值与来源再使用；校验不过按业务失败处理并记日志，不静默降级。**
- **外部返回的成功标志不替代本方执行结果的确认；外部传入的标识与取值不直接用作授权、资金等敏感决策依据。**
- **请求/响应载体与 API Contract 不直接泄露持久层 Entity。**
- **不将未消毒内容注入 `dangerouslySetInnerHTML` 等等价通道；不把密钥、内网地址、调试开关打进前端包。**
- **`VITE_*`、`NEXT_PUBLIC_*` 等前端前缀变量会被打进产物，不放环境差异配置、密钥或分环境 API 地址。**

## 输出契约

- 页面、组件、hooks、服务层、类型、文案资源与测试变更（最小必要变更，死代码与未用 import 已清理）。
- 交付说明按 [references/frontend-delivery-note-template.md](references/frontend-delivery-note-template.md) 输出，至少包含：目标栈与基线、页面/路由与菜单变更、公共资产精确版本与候选状态引用、联调信息入口指针与已确认环境、幂等键生命周期实现位置、设计体系交底（令牌键、组件契约名、偏离项，适用时）、逐端验证命令与显式退出码及结果标记行、发现或无法排除的风险点与影响、未执行与 BLOCKED 项及原因。
- 结合实际页面逐项标注发现或无法排除的风险点、影响及对应优化方案，区分已完成与待验证，不泛泛输出整本规范。

## 质量验收与阻断

- 完成判定：适用检查全部退出码 0 且结果标记行为通过——前端机检 check_frontend.py 零违例；设计消费检查 check_design_usage.py 零违例（适用时）；项目既有 lint、typecheck、测试、构建通过；锁文件与依赖版本符合公共资产消费条款；双语文案键齐备；交付说明模板必填项齐全。
- 失败判定：任一适用检查非零退出、出现违例、类型或测试失败、构建失败，或输出与退出码不一致，均判失败并修复后复跑；不以 mock、跳过检查、放宽 tsconfig 或删除断言换取通过。
- 阻断（BLOCKED）：必需工具链、依赖、机检脚本、联调信息、设计输入或契约基线缺失导致检查未执行时，标记 BLOCKED 并写明缺失项、影响范围与解除条件；警告、跳过与「未执行」不视为通过，未执行的检查明确写「未执行」，不虚构通过。
- 验证命令执行后显式取得退出码并出示结果标记行；管道或链式命令不以末段退出码冒充整体通过。

## 协作边界

本规范是项目规范的补充，供前端编码、自检与审查时引用；静态规范和自动检查不能互相替代。项目已有约定与本规范冲突时项目优先，偏离记录进交付说明。

- 设计体系判据（令牌语义层、组件契约、形态 Profile、UI 评审与视觉回归）归 mv-design-system，本规范只管代码实现层；后端 Java 写法归 mv-backend-engineering。
- 测试的分层口径与写法归 mv-testing-engineering；集成契约归 mv-integration-engineering；出包与镜像构建、部署归 mv-delivery-engineering。
- 交互行为与体验基线判据真源在 mv-interaction-design 的 ux-interaction-guide；本 skill 消费其判据做实现。

## 参考清单

- [references/frontend-guide.md](references/frontend-guide.md) — 前端框架中立条款：目录命名、类型契约、服务层与幂等键生命周期、公共资产消费与版本纪律、前后端联调信息固定入口、状态管理、安全与性能基线、构建期机检、品牌触点接线
- [references/vite-spa-guide.md](references/vite-spa-guide.md) — Vite SPA 条款：路由（TanStack Router）、TanStack Query、表单、主题/令牌通道、环境变量、开发代理、后台基线判定（企业 Admin 工程模板首发标准、资产消费与既有过渡基线）
- [references/frontend-delivery-note-template.md](references/frontend-delivery-note-template.md) — 前端交付说明模板：变更范围与基线、联调与契约、验证证据、风险与待验证、未执行与阻断。
