# Admin Profile（运营管理后台）

适用范围：运营管理后台（Enterprise Admin）形态的设计体系落位——本形态在白名单内的差异面与形态专属判据。体系总则（一套设计语言、Profile 权限边界）见 SKILL.md「体系总览」，令牌与契约见 [design-tokens.md](design-tokens.md) 与 [component-contract.md](component-contract.md)；本文只写 Admin 差异面。

## 白名单差异面

| 差异面 | Admin 形态 |
| --- | --- |
| 布局范式 | 侧栏导航 + 多栏工作台 |
| 信息架构范式 | 菜单树 + 权限点路由 |
| 密度/视口 | `xl`（≥1280）桌面档，typography Web 档 |
| 触点接线 | 管理台品牌（登录页、404/403/500、维护页） |

- 布局壳（侧栏、auth 布局）与导航数据即菜单真源的判据沿用 vite-spa-guide 与 frontend-guide 既有条款；菜单树与权限点模型判据真源在 mv-backend-engineering java-guide「角色与权限」，Profile 只消费不另立。
- 白名单外差异即违例：不私增色彩语义角色、不私设断点、不建第二套密度档、不偏离交互原则（SKILL.md「体系总览」权限边界）。

## 基线与消费

- 企业前端资产（`@xiaoshitou1997/app-shell`、`@xiaoshitou1997/ui`、design-tokens 派生产物）在包注册表可用后，Admin 项目基线=企业资产起步，shadcn-admin 降为研究参考（见附录）；资产可用性判据与切换流程见 vite-spa-guide「后台基线」——该文件是基线判定真源，本文不复制切换条款。
- 视觉还原以令牌语义层与组件契约为准；设计稿与体系冲突时回设计侧确认，不在页面内私改键值。

## 附录：研究参考清单（非规范性）

以下外部产品仅作布局与信息架构研究参考，**非规范性**：不进令牌键名、组件契约命名、包依赖、模板文件与规范条款（外部产品边界判据见 SKILL.md 硬约束）。

- shadcn-admin（https://github.com/satnaing/shadcn-admin）——布局与信息架构研究参考；企业资产可用前它同时是现行工程基线（工程基线判据见 vite-spa-guide，与本研究参考身份并行不混用：资产可用后仅存研究参考身份）。

本文只立 Admin 形态差异面；工程基线与切换判据真源在 vite-spa-guide「后台基线」。
