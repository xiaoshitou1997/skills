# H5 Profile（移动 H5）

适用范围：移动 H5 形态的设计体系落位——本形态在白名单内的差异面与形态专属判据。移动 H5 现态载体为 uni-app（Android+iOS App 与内嵌 H5 同源构建）；React H5、Taro 按运行时形态登记表按项目确认。体系总则见 SKILL.md「体系总览」；本文只写 H5 差异面。**首发范围**：Admin Profile 为 P2 首发验收范围；本 Profile 保留兼容支持，H5/Portal 扩展延期至后续阶段。

## 白名单差异面

| 差异面 | H5 形态 |
| --- | --- |
| 布局范式 | 单列 + 底部导航（uni tabBar） |
| 信息架构范式 | 页面栈 + 分包 |
| 密度/视口 | 移动档（<768，rpx/750 基准），typography 移动档 |
| 触点接线 | App 内嵌品牌 + 转发/分享配置（按形态条款） |

- 单列与底部导航：页面单列纵向流，一级导航收底部 tabBar；底部导航项即信息架构一级面，深层功能经页面栈进入，不在页内再铺一级导航。
- 页面栈与分包：页面组织按栈语义（返回路径明确），体量按平台分包机制划分；分包边界判据随 uni-app-guide 实态抽提补全，抽提前按项目实仓现状落位并记录。
- 触点接线：App 内嵌 H5 的品牌一致性按 mv-frontend-engineering uni-app-guide 一致性条款（双产物同源、导航交互对等）；转发与分享配置按平台通道接线，清单真源 frontend-guide「品牌触点接线」形态适用项。
- 白名单外差异即违例：移动档不私设第二密度、不为大屏私设平板专档（大屏按移动档居中限宽，判据见 [layout-responsive.md](layout-responsive.md)）。

## 令牌消费

- 色彩与语义只经令牌**主题映射派生产物**消费（uni-app 形态），禁平台侧私配色值；派生产物由令牌源生成，条件编译不承载样式分叉（白名单边界判据见 mv-frontend-engineering uni-app-guide「条件编译白名单」）。
- typography 取移动档参数、间距取 `spacing` 阶梯（4px 网格换算 rpx 按派生产物映射规则执行，映射随派生构建产出，不手算换值）。

本文只立 H5 形态差异面；uni-app 工程条款、一致性五条款与抽提补全项真源在 mv-frontend-engineering uni-app-guide。
