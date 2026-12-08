# mockx 对齐清单

skills 立法（真源）与 mockx 实现（标杆验证场）的双向对齐追踪。对齐执行在 mockx 工作区；mockx 验证过的形态反哺骨架与条款（骨架字面优先取 mockx 已验证实现，见 common-skeleton 头部判据）。本表随立法同批维护，对齐完成即标【已对齐】。

## 一、命名与载体

| 要求 | mockx 动作 | 状态 |
|---|---|---|
| 条目双公式：分页条目 `Page${Entity}Item`（无方向中缀）；写动作条目 `${Action}${Entity\}ReqItem/ResponseItem`（方向后缀） | 条目类 Page 前缀九类（AuditLog/RequestLog/Server/Template/User/UserConversation/Conversation/Endpoint/Scene）删方向中缀（`PageXxxRespItem` → `PageXxxItem`） | 待对齐 |
| 嵌套从属结构中性命名（无方向前缀、无 Item/Response 后缀） | ServerDiagnostic/EndpointExport/SceneExport/TemplateDetailEndpoint/TemplateDetailScene/CacheSnapshotItem/DashboardLogItem 改中性业务名 | 待对齐 |
| 契约件不互为数据源（skills 4a06759） | `CreateConversationResp(ListConversationRespItem)` 构造器退役，改 `ConversationEntity` 构造 | 待对齐 |
| 单字段直通包装禁令 | `ExportTemplateResp{ServerTemplate}` 平铺或复用，导出走文件下载形态 | 待对齐 |
| 恒空字段禁令（skills bb05bd6） | `PageUserRespItem.permissionCodes` 一类死字段删除 | 待对齐 |
| 标量集合字段带类型语义 | `permissions` → `permissionCodes`（`List<String>` 装码） | 待对齐 |
| 层间协作对象（skills bb05bd6） | 工具回执/快照落 service 包 package-private 中性名 | 解法已定（package-private + 中性名），机检入 Phase C |

## 二、列表契约（skills fe498dd/671abe5/669ef15）

| 要求 | mockx 动作 | 状态 |
|---|---|---|
| `PageReq` 基类（`Page` 动作统一分页/非分页查询，`List` 动作退役） | `page`/`size`/`sort` → `pageNumber`/`pageSize`（无 sort），入参类 `List\*Req` 改 `Page\*Req`、继承基类取归一 setter 与 safe 方法 | 【已对齐 2026-12-08 批 2】十类翻案+PageReq 入仓+排序退役（Server 白名单链删，固定 id desc）+wire 三端同步（mockx dev 批 2 提交） |
| `PageResp<E>` 统一容器 | Spring `Page` 与 per-实体 `Page\*Resp` 全退役；分页回显四字段、非分页 `singlePage` 单页全集 | 待对齐 |
| 排序退役 | 前端不传排序字段，默认 `order by id desc` 后端定序 | 待对齐 |
| Top-N 禁对外 | 消息列表 `findTop200` 改真分页（第 201 条后静默丢失） | 待对齐 |
| 行元素复用 | 分页与非分页同容器复用同一条目类，不因分页另造 | 待对齐 |

## 三、字典与值域

| 要求 | mockx 动作 | 状态 |
|---|---|---|
| `Dict`/`Option` 固定结构、禁统一 dict 大表 | 按基线建模 | 待对齐 |
| 集合出口唯一 | `/api/roles/permissions` 码集端点退役，树形端点为唯一事实源、下发展示名 | 待对齐 |
| 前端静态表退役（`PERMISSION_LABELS`/`PERMISSION_GROUPS`/`MENU_PREVIEW` 删除，展示名走端点取，显隐判定走权限判定模块 + 树形端点下发——frontend-guide「权限显隐」） | `PERMISSION_LABELS`/`PERMISSION_GROUPS`/`MENU_PREVIEW` 删除，展示名走端点取 | 待对齐 |
| 权限树与判定接线 | V11 三级树（DIRECTORY/PAGE/ACTION）+ 冒号分层码（`server:detail:update`）已实装——数据层已对齐；PermissionResolver 装配接线与前端 `can()` 判定消费待做 | 待对齐 |

## 四、技术栈

| 要求 | mockx 动作 | 状态 |
|---|---|---|
| JDK 25（skills cb61552） | 升级 | 待对齐 |
| 对象存储 spring-cloud-aws starter（skills 48175a0） | `minio-client`/`OssProperties` 退役（若存量）；starter 兼容版本落地查证 | 待对齐 |
| SFTP Apache Mina SSHD（skills 4f1bfa4） | 客户端统一（若涉） | 按需 |

## 五、机检（Phase C）

通用版工具已接入 mockx（2026-12-08 批 1）：旧版 `scripts/check_response_contracts.py` 退役（含 CI step 摘除，mockx 5d74697 曾落迁移期版本）；当前基线 72 处（A2×16、C2×30、B4×14、B1×12——较立法时 67 处 +5 为 mockx Page 条目交叉形态新增，属预期），清单 mockx-tmp/reports/contract-baseline.txt，随迁移批 2-4 消化清零；CI 门禁空窗按立法由终态 ArchUnit 构建期机检收敛（对齐完成时落地，样板见 common-skeleton.md 测试样板节）。

## 六、流程与自查

删功能同批清理配套（配置键/Properties/Repository 方法/前端 api/e2e 断言）；依赖闭包审计（摘 `@Lazy` 前递归到叶）；同类改动逐处核对断言防御完备性。

## 已闭环

- 迁移期机检脚本、HLD 载体契约句、CLAUDE.md 注记（mockx 仓 5d74697）
- 契约件不互为数据源立法（skills 4a06759，含 `CreateConversationResp` 案例）
- 层间协作对象/恒空字段立法（skills bb05bd6，mockx 贴文两缺口闭环）
- 1a 裁定不翻案：`List` 统一分页/非分页查询动作（skills 现行公式维持）
