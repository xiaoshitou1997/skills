# Admin Profile（运营管理后台）

适用范围：运营管理后台（Enterprise Admin）形态的设计体系落位——本形态在白名单内的差异面与形态专属判据。体系总则（一套设计语言、Profile 权限边界）见 SKILL.md「体系总览」，令牌与契约见 [design-tokens.md](design-tokens.md) 与 [component-contract.md](component-contract.md)；本文只写 Admin 差异面。

## 白名单差异面

| 差异面 | Admin 形态 |
| --- | --- |
| 布局范式 | 侧栏导航 + 多栏工作台 |
| 信息架构范式 | 菜单树 + 权限点路由 |
| 密度/视口 | `xl`（≥1280）桌面档，typography Web 档 |
| 触点接线 | 管理台品牌（登录页、404/403/500、维护页） |

- 布局壳（侧栏、auth 布局）与导航数据即菜单真源的判据沿用 vite-spa-guide 与 frontend-guide 既有条款；管理台侧栏必须消费菜单树而不是一级平铺列表：一级目录为业务域名词（与需求域模型、权限树目录节点及权限码域段一致），页面节点挂在所属目录下并支持嵌套展开（目录/页面层级与权限树节点类型对齐，操作节点不进导航）；多页面至少两级，单页面不强制造目录；目录名必须标识具体业务域，不设立不承载业务域的泛化分组名，产品本身确有该业务域时可直接使用该域名词。菜单树与权限点模型判据真源在 mv-backend-engineering java-guide「角色与权限」，Profile 只消费不另立。
- 白名单外差异即违例：不私增色彩语义角色、不私设断点、不建第二套密度档、不偏离交互原则（SKILL.md「体系总览」权限边界）。
- 外观与语言基线：Admin 必须同时提供亮/暗双主题（默认跟随系统，可手动三态切换）、`zh-CN`（默认）/ `en-US` 双语资源与界面切换、6 种主题色预设（默认绿色，用户可切换）；三者均存 localStorage 并在首屏渲染前同步读取初始值防闪烁，不进用户偏好表、不随账号漫游；主题色预设见 [mui-theme-preset.md](mui-theme-preset.md)，双语文案 key 同批齐备。

## 基线与消费

- Admin 首发标准工程从企业 Admin 模板实例化，基础组件统一使用 MUI（`@mui/material`），表格/日期/树/图标使用 MUI X Community 四件，页面与通用复合组件消费 `@xiaoshitou1997/admin-kit`（PageContainer、PageHeader、SearchForm、ProTable、FormDialog、ConfirmDialog、StatusBadge、PermissionButton、EmptyState、ErrorState、LoadingState、TableSkeleton、FileUploader、DetailSection、StatCard、PageSection、ActionButton、DateField、TreePanel、ToastProvider/useToast），布局壳与菜单树消费 `@xiaoshitou1997/app-shell`，令牌派生产物消费 `@xiaoshitou1997/design-tokens`（版本坐标、候选/正式状态见 mv-engineering-governance 的 references/enterprise-assets.md）；资产未正式发行前标注本地候选。既有项目过渡与基线判定见 vite-spa-guide「后台基线」——该文件是基线判定真源，本文不复制切换条款。
- 视觉还原以令牌语义层与组件契约为准；设计稿与体系冲突时回设计侧确认，不在页面内私改键值。

## 附录：研究参考边界（非规范性）

除团队选定的 MUI 外，外部设计产品不进体系：不进令牌键名、组件契约命名、包依赖、模板文件与规范条款（外部产品边界判据见 SKILL.md 硬约束）。布局与信息架构研究以内部设计说明、企业 Admin 模板与参照应用基线为准，不引用 MUI 之外第三方 UI 产品名称、链接或专有资产；过渡基线判据见 vite-spa-guide「后台基线」。

本文只立 Admin 形态差异面；工程基线与切换判据真源在 vite-spa-guide「后台基线」。
