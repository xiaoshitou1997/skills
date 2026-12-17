---
name: mv-frontend-engineering
description: 编写、修改、重构或审查 React/TypeScript 前端与跨端业务代码时使用，覆盖 Vite SPA（shadcn-admin 后台基线）、Taro H5/小程序端、uni-app App/内嵌 H5 端：组件分层、TypeScript 类型契约、数据获取与服务层、状态管理、路由、错误与国际化文案、构建环境变量、前端安全、页面交互体验基线、品牌触点接线与前端品牌化、可访问性与性能底线。用户说写或审前端代码、接品牌触点、定组件写法即触发。设计体系、设计令牌与组件契约归 mv-ui-system；后端 Java 写法归 mv-backend-engineering；测试写法归 mv-testing-engineering。
---


# 前端与跨端工程规范

这是**规范型 Skill**，面向 mv 团队全部项目的前端与跨端编码实现与审查（React/Vite SPA、shadcn-admin 后台基线、Taro H5/小程序、uni-app App/内嵌 H5），在 Agent 编码、审查期间引用；条款细则按文末参考清单下沉 references——references 是条款真源，正文各条是速查快照：按目标栈并读对应 guide 的对应节作答，不以快照条目替代条款全文，快照与真源不一致时以 reference 为准并同批修快照。后端 Java 写法归 mv-backend-engineering，测试策略与写法归 mv-testing-engineering，设计体系、设计令牌与组件契约归 mv-ui-system。不负责构建出包与镜像、部署与 CI 流水线。

优先级：用户明确需求和项目已正式采纳的规范 / ADR → 本规范 → 框架默认约定。前端通用条款对任意前端框架适用，React/Vite（shadcn-admin 后台基线）与 Taro、uni-app 专属条款仅在使用对应技术栈时应用，不向其他框架强加不兼容约束；项目偏离基线时项目规范优先并记录理由。

## 开始前确认

- 后端：确认本次业务范围、需求来源、版本及优先级，不默认原型、旧文档或现有代码永远权威。代码用于说明当前实现；与已确认需求不一致时记录差距，不反向改写需求。涉及表或接口设计先核对当前 DDL、迁移与契约基线，保留必要语义增量，避免并行修改覆盖彼此决策。业务规则、验收口径与业务术语按 mv-requirements-engineering 读取或补齐，类与方法命名复用已确认业务术语，不另造同义词；规模、网络、部署等约束只在影响本次实现决策且尚未确认时补充确认，不阻塞无关的独立工作。
- 前端：确认本次页面/组件范围、需求或设计稿来源、目标技术栈与脚手架（企业资产后台或 shadcn-admin 二开后台、Vite SPA、Taro H5/小程序、uni-app App/内嵌 H5 项目或其他），不默认原型、旧文档或现有代码永远权威。代码用于说明当前实现；与已确认设计不一致时记录差距，不反向改写设计。涉及前后端联调时，先按 [references/frontend-guide.md](references/frontend-guide.md) 读取或预填本 skill 的非敏感联调信息入口，核对接口契约、环境地址与认证来源；按目标端并读 Vite、Taro 或 uni-app 条款。缺项向用户补问并写回已确认信息，冲突或无法确认时记录阻塞项。

## 前端（Vite SPA / 后台基线 / Taro / uni-app）

1. 组件分层：页面（路由层）只做组装与数据编排；可复用 UI 组件无业务副作用；业务逻辑进 hooks/services，不在组件体内堆叠。一个文件一个组件，命名与职责一致。
2. 类型契约：组件 props、API 响应、全局状态一律显式 TypeScript 类型；API 响应类型与后端契约字段一一对应，不随手 `any`；不把后端 Response 载体原样透传到展示层，按页面需要挑选与映射；枚举型字段按消费建模，前端区分取值（按值分支、逐值样式）时才定义与后端契约一致的字面量联合类型，纯展示与回传场景用 `string`。
3. 数据获取：请求统一走封装的服务层（统一 base URL、错误包络、超时与取消），不在组件里散落裸 `fetch`/`axios` 调用；加载、错误、空三态显式建模；列表与表单处理竞态（去重、取消上次请求），不做「看起来能跑」的时序假设。
4. 路由与状态：可安全公开的路由状态（页码、非敏感筛选、抽屉弹窗回退）进 URL，刷新与分享不丢；敏感条件及不适合分享的选中状态放受控会话或组件状态；服务端数据由请求层缓存管理，客户端 UI 状态能靠 props、URL 或组件局部解决的不引入全局 store；引入状态库须说明理由并只在一处定义。
5. 表单与校验：表单用受控校验库承载（react-hook-form + zod 等按项目脚手架），schema 与类型契约同源，字段规则（必填、长度、格式、取值域）与后端契约对齐，不一致以后端契约为准并反馈修正；前置校验错误标在字段旁，高危操作确认并设计恢复或审计，细则见交互基线。前端校验只改善交互，不替代后端对所有外部输入的独立校验和授权。
6. 错误与文案：国际化是系统基本要求——文案资源最低双语 `zh-CN`（默认）与 `en-US`，项目初始化即引入双语骨架，不在组件里硬编码任何语言的句子；前端只翻译自己生成的界面文案，响应中系统生成的描述性文案与枚举展示名由后端按 locale 给出译文、前端默认原样展示；项目显式采用 `{key, args}` 即时切换语言契约时按约定渲染（生成方判据与 key 生命周期以本 skill spring-guide「国际化」为唯一全文源）；取值全集（筛选、下拉）走后端接口取得，封闭值域走枚举字典端点、开放值域走该值域列表或字典接口，不维护「取值 → 展示名」映射表；`code` 走前端文案资源映射通用描述；错误边界兜底，不白屏、不吞错。
7. 构建与环境变量：区分编译期固化与运行时注入——`VITE_*`、`TARO_APP_*` 等前端前缀变量会被打进产物，不放环境差异配置、密钥或分环境 API 地址；跨环境配置走运行时注入或相对路径（与 mv-delivery-standards 的构建期固化条款同源）。
8. 安全基线：不将未消毒内容注入 `dangerouslySetInnerHTML` 等等价通道；不把密钥、内网地址、调试开关打进前端包；新依赖先过 mv-engineering-governance 的依赖引入评估再进。跨栈安全政策、数据分级与安全评审见 mv-security-standards，本节只保留前端实现边界。
9. 样式与设计系统：样式方案同一项目不混用多套；shadcn 项目经主题令牌定制组件与设计令牌（语义色 CSS 变量、typography、spacing），不硬编码色值绕开主题；间距、色彩走项目设计令牌，不散落魔法数值；视觉还原以设计稿为准，本规范不定义视觉风格。设计体系判据（令牌语义层、组件契约、形态 Profile、UI 评审与视觉回归）真源在 mv-ui-system；企业前端资产消费判据见 frontend-guide「企业前端资产消费」，uni-app 一致性条款见 uni-app-guide。
10. 交互与体验基线：页面布局范式稳定、信息层级清晰；交互元素状态完整、操作即时反馈；空/错/加载异常页面完备；用词全站统一；色彩用于区分状态而非装饰；键盘可达并按项目约定适配多分辨率。页面级条款见 [references/ux-interaction-guide.md](references/ux-interaction-guide.md)。
11. 品牌触点接线：标题体系（入口默认标题加路由级模板）、图标族（`favicon.ico` 之外的 SVG 图标与 `apple-touch-icon`）、可安装场景 Manifest、公开站点分享卡（Open Graph/Twitter Card）、系统页与登录页品牌化（404/403/500、维护页与登录页替换脚手架默认内容）、首屏静态品牌占位、Taro 端导航栏/tabBar/转发分享配置，接线清单按 [references/frontend-guide.md](references/frontend-guide.md)「品牌触点接线」逐项执行，未接线项在交付说明列明原因；配色、字体等视觉风格本身以设计稿为准，本条只管触点接线。
12. 最小变更与测试：改动现有系统保持最小必要变更，新产生的死代码、未用 import 一律删除；业务逻辑与行为改动写或更新对应测试（组件渲染/工具函数单测），使用项目现有测试框架，不为规范而更换框架；测试分层策略、覆盖口径与组件交互测试写法见 mv-testing-engineering。

前端参考：条款真源为 [references/frontend-guide.md](references/frontend-guide.md)（框架中立主体）；Vite SPA（含后台基线判定与 shadcn-admin 过渡基线）读 [references/vite-spa-guide.md](references/vite-spa-guide.md)；Taro H5/小程序项目读 [references/taro-guide.md](references/taro-guide.md)；uni-app App/内嵌 H5 项目读 [references/uni-app-guide.md](references/uni-app-guide.md)（一致性五条款全形态适用）；涉及页面布局、交互流程、表单容错、异常态、可访问性与性能底线读 [references/ux-interaction-guide.md](references/ux-interaction-guide.md)——目标栈确定后按本次涉及主题读对应 guide 的对应节作答，不以本文件前端分节快照作答。规范中的举例和阈值不应覆盖项目实际框架版本、性能特征或已确立基线。

## 硬约束

- **所有外部输入均不可信：即使前端已限制，后端仍须独立校验并授权；前端校验只改善交互，不替代后端校验。**
- **捕获异常必须有实际处理意图，不吞异常，不用 `printStackTrace()`。**
- **禁止无界全表列表，列表查询必须有分页或数量上限；SQL 使用参数绑定，不拼接 SQL 字符串。**
- **敏感信息经运行时环境变量或 Secret Store 注入，不硬编码密钥；`.env.prod` 等生产配置不提交 Git。**
- **外部接口响应、MQ 消息、第三方回调与导入数据先校验结构、取值与来源再使用；校验不过按业务失败处理并记日志，不静默降级。**
- **外部返回的成功标志不替代本方执行结果的确认；外部传入的标识与取值不直接用作授权、资金等敏感决策依据。**
- **请求/响应载体与 API Contract 不直接泄露持久层 Entity。**
- **不将未消毒内容注入 `dangerouslySetInnerHTML` 等等价通道；不把密钥、内网地址、调试开关打进前端包。**
- **`VITE_*`、`TARO_APP_*`、`NEXT_PUBLIC_*` 等前端前缀变量会被打进产物，不放环境差异配置、密钥或分环境 API 地址。**

## 输出

- 交付说明列出关键规范决策、针对本次变更的遵循/偏离原因、实际应用的框架条款与执行的验证结果；未执行的检查明确写「未执行」，不虚构通过。
- 前端交付结合实际页面逐项标注发现或无法排除的风险点、影响及对应优化方案，区分已完成与待验证，不泛泛输出整本规范。

## 边界

本规范是项目规范的补充，供前端编码、自检与审查时引用；静态规范和自动检查不能互相替代。项目已有约定与本规范冲突时项目优先，偏离记录进交付说明。

- 设计体系判据（令牌语义层、组件契约、形态 Profile、UI 评审与视觉回归）归 mv-ui-system，本规范只管代码实现层；后端 Java 写法归 mv-backend-engineering。
- 测试的分层口径与写法归 mv-testing-engineering；集成契约归 mv-integration-engineering；出包与镜像构建、部署归 mv-delivery-standards。
- ux-interaction-guide 是交互与体验基线真源；交互能力域独立成 skill 时 ux-interaction-guide 随批迁移，届时按新真源消费。

## 参考清单

- [references/frontend-guide.md](references/frontend-guide.md) — 前端框架中立条款：目录命名、类型契约、服务层、前后端联调信息固定入口、状态管理、安全与性能基线、构建期机检、品牌触点接线
- [references/vite-spa-guide.md](references/vite-spa-guide.md) — Vite SPA 条款：路由（TanStack Router）、TanStack Query、表单、shadcn-ui 主题体系、环境变量、开发代理、后台基线判定（企业资产可用性判据与 shadcn-admin 过渡基线）
- [references/uni-app-guide.md](references/uni-app-guide.md) — uni-app App/内嵌 H5 条款：一致性五条款（双产物同源、条件编译白名单、样式同源、导航交互对等、契约共享）、四通道验收、请求层判据同源；工程细节待实仓抽提
- [references/taro-guide.md](references/taro-guide.md) — Taro H5/小程序条款：渲染目标、请求层、各端联调、平台差异、分包
- [references/ux-interaction-guide.md](references/ux-interaction-guide.md) — 交互与体验基线：布局层级、即时反馈、表单容错、用词一致性、异常页面、多分辨率适配、可访问性与性能底线
