# Vite SPA 条款（后台基线见标杆项目 mockx）

项目实际使用 Vite + React SPA 时并读本文件；做运营管理后台以标杆项目 mockx（https://github.com/xiaoshitou1997/mockx）的后台实现 `mockx-web`（MUI 系）起步或对照，按项目实际功能适配裁剪，后台项目额外适用「后台基线（标杆项目 mockx）」。通用条款见 [frontend-guide.md](frontend-guide.md)。与项目已确立基线冲突时以项目为准；与 mockx-web 实现不一致时以 mockx 为准；标杆的演进是团队级决策，按 mv-design-standards 升级流程处理。

## 渲染模式与交付

- Vite 项目默认 SPA + 静态产物交付：`dist/` 走内置静态站点模板（nginx 托管，`CONTAINER_PORT=80`）；需要 SSR 的项目自备 `Dockerfile.delivery`，不混用两套交付方式。
- SPA 路由是前端路由，刷新直达与深链依赖部署侧 fallback（历史路径回退到 `index.html`）；交付确认 nginx 模板已覆盖，未覆盖按交付契约补配置，不在前端 hack 绕过。
- 需要服务端渲染、SEO 或首屏关键指标强约束的页面级需求，先回到技术选型评估（归 mv-design-standards），不在 SPA 内堆砌变通方案。

## 路由（react-router 7）

- 路由按模板结构组织：路由声明与页面组装在 `routes/`，页面实现在 `pages/`，区块组件在 `sections/`；路由层只做组装、守卫与数据编排，不堆业务逻辑。
- 可公开分享的搜索参数（页码、非敏感筛选）进 URL 并经 schema 校验（zod 同源类型），不手写字符串拼参数；敏感条件与不适合分享的选中状态放受控会话或组件状态，导航产生的临时状态（弹窗来源页）用 location state，不全局变量。
- 路由守卫（登录、权限）集中在布局层守卫组件统一处理，不在页面组件内各自判断；无权限路径重定向到约定页面并记录目标页，登录后跳回。
- 链接与跳转用 router API（`Link`、`useNavigate`）携带路径常量，不用裸字符串散落拼路径；路径常量集中定义。

## 数据获取（TanStack Query）

- 服务端状态统一由 Query 管理（基线模板不自带数据层，项目统一引入 TanStack Query）：query key 数组段公式 `[域, 场景, 参数...]`——`['user','list',query]`、`['user','detail',id]`、`['dict','order-status']` 一类，按域分层设计（列表、详情、字典各自独立 key），失效（invalidate）按段前缀匹配（`invalidateQueries({ queryKey: ['user'] })`）、范围取最小受影响集合，不整站失效。
- 变更（mutation）成功后的缓存更新显式声明：失效相关 query 或直接 setQueryData 二选一，同一域内口径一致。
- 请求执行统一走封装的服务层（统一 base URL、错误包络、超时与取消），Query 只管缓存与编排，不在 queryFn 里散落裸请求调用与硬编码地址。
- 分页、筛选参数进 query key，参数变化即新查询，由 Query 处理竞态（保留最后一次）；输入联想等高频请求启用防抖与 `cancelRefetch`，不做时序幸运假设。
- 枚举字典（下拉、筛选取值全集）走枚举字典端点并按请求 locale 缓存，用较长 staleTime 复用，不每次挂载重拉。
- 依赖身份或租户的数据在 query key 中包含主体 / 租户作用域；登出、账号或租户切换时先取消旧请求并清理对应 Query 缓存与敏感客户端状态，再加载新作用域。请求须消费取消信号，晚到的旧结果不能写入新作用域；测试切换后不展示上一主体的数据。

## 状态管理

- 服务端数据进 Query，不复制进全局 store；客户端 UI 状态（主题、侧栏折叠、当前租户）默认组件局部或 Context，跨页面共享且更新频繁的才进 zustand，一处创建、明确作用域。
- zustand store 按域拆分不建巨型单 store；store 内不缓存可从 Query 派生的服务端数据，避免双份真源。
- 表单状态归表单库（react-hook-form），不进全局 store；URL 可表达的状态不进任何 store。

## 表单与校验

- 表单用 react-hook-form + zod：schema 单一真源，`z.infer` 派生类型与提交载荷类型同源；提交前校验错误标在字段旁，服务端校验失败回填到对应字段。
- 高危操作（删除、批量变更）用确认对话（MUI `Dialog`），对话文案写明对象与后果；确认后执行 mutation，失败不关对话并展示可操作错误。

## UI 体系（MUI 7 + emotion）

- 组件用 MUI 官方组件（`@mui/material`）与项目 theme 定制承载，不引第三方二次封装 UI 包替代官方组件通道；全局组件行为差异经 `createTheme` 的组件槽位统一，不在页面散改。
- 主题走 `createTheme` 设计令牌（palette 语义色、typography、spacing），深浅色模式经 `palette.mode` 切换，不硬编码色值绕开 theme；新增语义色先补 palette 再用。中后台亮/暗两套主题必须齐备：palette 语义色两态全定义，默认跟随系统 `prefers-color-scheme`，提供手动切换三态（跟随系统/亮/暗）并持久化用户选择、加载期同步读偏好定初始 mode（防闪烁）；图表与品牌触点（theme-color meta 等）随两套主题同批适配，新增颜色两套令牌同时补。
- 布局壳（dashboard 布局、auth 布局、导航配置 `nav-config-*`）沿用模板结构，页面在壳内组装；导航配置即菜单真源，新增页面同步注册导航项。
- 图标统一 `@iconify/react`，表格用 MUI `Table` 加项目统一封装（表头、分页、排序、空态收敛在封装内），不每页手写散乱表格；引 MUI X DataGrid 是独立选型决策，按依赖引入评估。
- 通知反馈统一项目封装的 Snackbar 通道，加载进度用统一进度指示；同一动作不叠加多种反馈形态。
- 样式经 theme 与 `sx` prop 承载，同一项目不混入第二套样式体系（Tailwind、CSS Modules 等不并列引入）。

## 后台基线（标杆项目 mockx）

- 后台基线是标杆项目 mockx 的后台实现 `mockx-web`：项目以 mockx 为基准起步或对照；mockx 的演进即基线演进（团队级决策），项目不各自漂移。MUI/react-router 等栈版本细节以 mockx-web 实际声明为权威（mockx-web-shadcn 为预留目录）。
- 衍生即裁剪：模板是起点不是库存，与当前项目无关的页面、路由、菜单项、按钮、图表、`_mock/` 演示数据全部删除——导航配置（`nav-config-*`）裁剪到只剩当前项目菜单，示例 pages（dashboard 图表、blog/ecommerce/invoice/order/products 一类）与路由注册同步移除，不残留注释掉的死代码，不为「以后可能用到」保留无关元素；生产构建不含任何演示残留。
- 认证：保留模板 auth 布局与登录页壳，认证层对接本团队后端——登录走后端认证流程、路由守卫查后端会话状态、登出调用后端登出端点；不在前端自管令牌获取与刷新，长效凭据不放 localStorage；后端认证与会话基线见本 skill java-guide「认证与会话」。
- API 对接对齐团队后端包络（`code`/`message`/data 三段）：错误码走前端文案资源映射，与本 skill java-guide 的错误码/i18n 体系对齐，不沿用模板 `_mock` 层的错误语义。
- 权限视图：多用户系统按团队 RBAC 权限标识控制入口展示（见本 skill java-guide「角色与权限」；单管理员工具端无权限点，不做权限化入口），模板自带的示例页面不等于权限方案，对接时以后端权限点为准。

## 环境变量

- `VITE_*` 前缀变量会被打进产物，只放无环境差异的公开常量；分环境 API 地址与开关走运行时注入或相对路径，不靠多套构建产物区分环境（与交付侧「同一产物跨环境」约束一致）。
- 服务端专用变量不加 `VITE_` 前缀；Vite 项目无服务端运行时，凡不该公开的凭据不进前端工程，误引前缀等于泄露。
- 开发期跨域经 Vite dev proxy（`server.proxy`）转发到后端，不为开发环境在后端放开 CORS；生产走同域或网关路由，CORS 白名单条款见本 skill spring-guide「认证配置」。

## 开发代理与联调验证

- 先按 [frontend-guide.md](frontend-guide.md) 确认目标环境、前端 API 前缀、后端地址、实际路由与认证。开发期由浏览器请求同源相对路径，`server.proxy` 按确认的前缀匹配并转发到开发服务进程可访问的后端；只在后端路由要求时配置路径改写，核对改写前后的完整路径。代理目标使用本机开发配置，避免写入客户端产物或提交环境文件。
- 代理仅作用于 Vite 开发服务器；预览、生产及其他托管环境按实际网关或反向代理配置核对，不能把开发代理视为交付路由。认证采用项目约定的 header 或 cookie；涉及 cookie 时核对域、路径、Secure、SameSite 和凭据策略。
- 使用项目开发启动命令后，在浏览器网络面板核对请求 URL、方法、状态码及响应包络，并结合代理或后端日志核对实际转发路径；对照契约检查认证成功与未认证/无权限结果。记录执行命令、观察结果和未执行项，不记录凭据；代理目标或认证信息缺失时按通用条款阻塞对应联调。

## 测试

- 测试栈默认 Vitest + Testing Library（基线模板不自带测试栈），项目已有测试约定时沿用既有约定，不为统一而更换框架；路由与 Query 相关测试用内存路由（MemoryRouter）与假服务层，不发真实请求。
- 关键交互（表单提交、权限守卫、错误态渲染）有对应测试；快照测试不替代行为断言；测试分层与覆盖口径按本 skill SKILL.md「测试」分节执行。

本文只覆盖 Vite SPA 后台工程条款（基准为标杆项目 mockx）；渲染模式对应的镜像构建与部署契约归 mv-delivery-standards，技术栈选型归 mv-design-standards。
