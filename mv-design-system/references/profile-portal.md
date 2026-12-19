# Portal Profile（用户后台）

适用范围：用户后台与公开站（Portal）形态的设计体系落位——本形态在白名单内的差异面与形态专属判据。体系总则见 SKILL.md「体系总览」；本文只写 Portal 差异面。**首发范围**：Admin Profile 为 P2 首发验收范围；本 Profile 保留兼容支持，Portal 深度扩展延期至后续阶段。

## 白名单差异面

| 差异面 | Portal 形态 |
| --- | --- |
| 布局范式 | 公开站 + Portal 双区 |
| 信息架构范式 | 公开路由 + 用户中心 |
| 密度/视口 | 桌面档（`xl`）+ 平板档（`md`–`lg`）双档 |
| 触点接线 | 公开站分享卡 / SEO（Open Graph、Twitter Card、页面标题体系） |

- 双区判据：公开站区（未登录可达的内容与营销页）与用户后台区（登录后个人中心、业务工作台）分路由域组织；公开路由与受保护路由的守卫分层判据沿用 vite-spa-guide 路由条款（`_authenticated` 一类布局路由），Profile 只声明双区边界。
- 用户中心属于 Portal 区，与运营管理后台（Admin）零交集：用户后台不出现权限点管理界面；权限显隐判据见 mv-frontend-engineering frontend-guide「权限显隐」。
- SEO 与分享卡仅公开站区承担；用户后台区为登录态界面，不参与搜索引擎收录，页面标题体系按公开/后台两区分别接线（触点接线清单真源 frontend-guide「品牌触点接线」）。
- 白名单外差异即违例（SKILL.md 权限边界）：不因公开站属性私增色彩语义角色或第二套组件契约；营销素材（插画、活动图）不伪装成令牌键（component-contract「裸值禁令」同判）。

## 基线与消费

- Portal 形态与 Admin 统一使用 MUI 基础组件、MUI X Community 四件（按需）、admin-kit 通用复合组件（按需）、同一设计令牌与共享默认主题预设 `@xiaoshitou1997/mui-theme`；模板 react-portal 属待验证项（自真实 Portal 项目提取解锁），提取前 Portal 项目按 Web 基线条款与本文差异面落位，不预设模板结构。

本文只立 Portal 形态差异面；工程与路由条款真源在 vite-spa-guide 与 frontend-guide，触点接线清单真源在 frontend-guide。
