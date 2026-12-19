# @xiaoshitou1997/app-shell

Admin 应用壳包：基于 MUI 的统一请求/CSRF/会话接线、AuthProvider、登录页、侧栏布局、多级菜单树与 RequireAuth/RequirePermission 路由权限守卫；不包含业务菜单与业务实体。

- 当前候选版本：0.3.0（本地测试制品验证，未发布 GPR）；0.1.0、0.2.0 为历史坐标，内容变化以 0.3.0 发布。
- 菜单树：`navigation` 支持 `children` 嵌套（目录节点分组页面节点，至少两级），目录可展开/收起；活动页面自动展开所属目录；操作节点不进导航。
- 幂等键生命周期：`createAdminApi` 传输层只转发调用方显式传入的 `idempotencyKey`，不自动生成；同一业务意图重试复用同键，成功后弃用。登录端点服务端豁免幂等缓存，`login()` 不发送幂等键。
- 判据真源：mv-frontend-engineering frontend-guide「企业前端资产消费」、vite-spa-guide「后台基线」与「路由」。
