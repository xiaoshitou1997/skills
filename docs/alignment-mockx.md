# mockx 对齐清单

skills 立法（真源）与 mockx 实现（标杆验证场）的双向对齐追踪。对齐执行在 mockx 工作区；mockx 验证过的形态反哺骨架与条款（骨架字面优先取 mockx 已验证实现，见 common-skeleton 头部判据）。本表随立法同批维护，对齐完成即标【已对齐】。

## 一、命名与载体

| 要求 | mockx 动作 | 状态 |
|---|---|---|
| 条目双公式：分页条目 `Page${Entity}Item`（无方向中缀）；写动作条目 `${Action}${Entity\}ReqItem/ResponseItem`（方向后缀） | 条目类 Page 前缀九类（AuditLog/RequestLog/Server/Template/User/UserConversation/Conversation/Endpoint/Scene）删方向中缀（`PageXxxRespItem` → `PageXxxItem`） | 【已对齐 2026-12-08 批 3】11 类落地 PageXxxItem；写动作条目无存量；载体词形全拼翻案 *Req/*Resp 同批完成（E1×88，契约机检归零，mockx b4401c4/c2ad44f） |
| 嵌套从属结构中性命名（无方向前缀、无 Item/Response 后缀） | ServerDiagnostic/EndpointExport/SceneExport/TemplateDetailEndpoint/TemplateDetailScene/CacheSnapshotItem/DashboardLogItem 改中性业务名 | 【已对齐 2026-12-08】（mockx c64eedb，机检 A4 通过） |
| 契约件不互为数据源（skills 4a06759） | `CreateConversationResp(ListConversationRespItem)` 构造器退役，改 `ConversationEntity` 构造 | 【已对齐 2026-12-08】（机检 D1 通过） |
| 单字段直通包装禁令 | `ExportTemplateResp{ServerTemplate}` 平铺或复用，导出走文件下载形态 | 【已对齐 2026-12-08】（mockx 88991d8 导出文件化；机检 A5 通过） |
| 恒空字段禁令（skills bb05bd6） | `PageUserRespItem.permissionCodes` 一类死字段删除 | 【已对齐 2026-12-08】（机检 C3 通过；批 3 顺删 PanelTemplate.cachePrefix 死字段） |
| 标量集合字段带类型语义 | `permissions` → `permissionCodes`（`List<String>` 装码） | 【已对齐 2026-12-08】（mockx 4e5f5af，机检 C1 通过） |
| 层间协作对象（skills bb05bd6） | 工具回执/快照落 service 包 package-private 中性名 | 部分对齐：上传回执 AttachmentReceipt 落位（2026-12-08 批 3）；protocol/response 解析器×5 留包结构批 |

## 二、列表契约（skills fe498dd/671abe5/669ef15）

| 要求 | mockx 动作 | 状态 |
|---|---|---|
| `PageReq` 基类（`Page` 动作统一分页/非分页查询，`List` 动作退役） | `page`/`size`/`sort` → `pageNumber`/`pageSize`（无 sort），入参类 `List\*Req` 改 `Page\*Req`、继承基类取归一 setter 与 safe 方法 | 【已对齐 2026-12-08 批 2】十类翻案+PageReq 入仓+排序退役（Server 白名单链删，固定 id desc）+wire 三端同步（mockx dev 批 2 提交） |
| `PageResp<E>` 统一容器 | Spring `Page` 与 per-实体 `Page\*Resp` 全退役；分页回显四字段、非分页 `singlePage` 单页全集 | 【已对齐 2026-12-08 批 3】PageResp<E> 四字段入仓（骨架字面）、12 分页端点出网翻案、角色/工作区/成员 singlePage 化、List 容器退役；Spring Page 止步 Service（B1×12/B4×14 清零） |
| 排序退役 | 前端不传排序字段，默认 `order by id desc` 后端定序 | 【已对齐 2026-12-08 批 2/3】批 2 Server 白名单链删；批 3 Template 双重归一删除 |
| Top-N 禁对外 | 消息列表 `findTop200` 改真分页（第 201 条后静默丢失） | 【已对齐 2026-12-08】消息按 id 倒序真分页落地 |
| 行元素复用 | 分页与非分页同容器复用同一条目类，不因分页另造 | 【已对齐 2026-12-08 批 3】PageResp<E> 泛型承载，条目类单套 |

## 三、字典与值域

| 要求 | mockx 动作 | 状态 |
|---|---|---|
| `Dict`/`Option` 固定结构、禁统一 dict 大表 | 按基线建模 | 待对齐 |
| 集合出口唯一 | `/api/roles/permissions` 码集端点退役，树形端点为唯一事实源、下发展示名 | 待对齐 |
| 前端静态表退役（`PERMISSION_LABELS`/`PERMISSION_GROUPS`/`MENU_PREVIEW` 删除，展示名走端点取，显隐判定走权限判定模块 + 树形端点下发——frontend-guide「权限显隐」） | `PERMISSION_LABELS`/`PERMISSION_GROUPS`/`MENU_PREVIEW` 删除，展示名走端点取 | 待对齐 |
| 权限树与判定接线 | V11 三级树（DIRECTORY/PAGE/ACTION）+ 冒号分层码（`server:detail:update`）已实装——数据层已对齐；PermissionResolver 装配接线与前端 `can()` 判定消费待做；角色创建/编辑页权限授予区=权限树组件（判据见 frontend-guide「权限显隐」权限树条）；种子冒号链一致（父 code=子 code 去尾段——R4 机检，`server:detail:update` 一类父码不一致即整改）与授予依赖完整性校验（ACTION 授予连带页面码）对表消化 | 待对齐 |

## 四、技术栈

| 要求 | mockx 动作 | 状态 |
|---|---|---|
| JDK 25（skills cb61552） | 升级 | 待对齐 |
| 对象存储 spring-cloud-aws starter（skills 48175a0） | `minio-client`/`OssProperties` 退役（若存量）；starter 兼容版本落地查证 | 待对齐 |
| SFTP Apache Mina SSHD（skills 4f1bfa4） | 客户端统一（若涉） | 按需 |

## 五、机检（Phase C）

通用版工具已接入 mockx（2026-12-08 批 1，旧版 `scripts/check_response_contracts.py` 退役含 CI step 摘除）；**载体契约模块已清零**（2026-12-08 批 2/3/4：C2×30→A2×16/B1×12/B4×14→E1×88/E2×16/E3×1/C4×1 逐批消化，check_contracts 通过零违例，基线文件 mockx-tmp/reports/contract-baseline.txt）；五模块全景余 168 处（结构 20/注解与语句 105/资源配置 11/骨架符合度 32），属包结构、Asserts/零注释/门面线格式、ddl-auto 与 i18n 键、-common 固定件各批；CI 门禁空窗按立法由终态 ArchUnit 构建期机检收敛（对齐完成时落地，样板见 common-skeleton.md 测试样板节）。注意：机检词形判据 2026-12-08 翻案（`*Req`/`*Resp`/固定件 `PageReq`/`PageResp`），批 2 期间落的 `Paging` 中间名已在批 3 归位。判据缺口回流（2026-12-08）：mockx ToolCallResp/ToolResultResp 案例（E1 词形翻案后的裸后缀死载体，integration.AgentResult 引用、元素零消费方）暴露两缺口并已同日补齐——A4 扩 Req/Resp 双向、新增 A7 integration 反向依赖禁令（check_contracts.py + README 映射同批）。R9 环境占位符与凭据字面判据 2026-12-09 新增（spring-guide「配置绑定与多环境」占位符禁令与「权限点与初始管理员」env 注入落机检：占位符/admin 凭据键/真实凭据形态值三拦，check_resources.py + README 映射同批）——mockx 重跑基线时本判据违例按条款消化。表单校验立法（2026-12-09）：frontend-guide 新增「表单与校验」节（双端同校验以后端 Bean Validation 为真源、格式字段 RFC 全形态且正则双端同一字面、placeholder 对应、联动双端同判据）+ java-guide 入口校验格式字段句 + G31 格式字段 @Pattern 机检——mockx 重跑按条款消化。链式投影与写操作回显立法（2026-12-09）：mockx 贴文回流（ImAccount toUpdatedResponse/toRowResponse 双形态——Resp 从 PageAccountItem 行转手构造）→ 写操作回显条款（更新/删除默认 `Result<Void>`、批量全部成功恒 Void、逐条差异才走 RespItem 回执、回显=衍生字段+标识条件件）+ 契约件链式转手点名句 + D1 扩链式投影调用点扫判 + E4 方法名退役词（词彙单态化延伸方法名词轴）+ G32 校验注解 messageKey 必配（含 @AssertTrue 联动注解承载立法）——UpdateAccountResp/CreateAccountResp 按条款改 Void/实体直取。协作对象字段名重合校验 G34 通用化（2026-12-09，用户裁定「规则是通用的不是靠枚举完的」——v1 复数黑名单枚举废除）：L83 本体落脚本——注入字段名必须=类型小驼峰、特化例外须经 @Qualifier（accounts/streams/entries/messageSource 一类不重合全拦，零共享词形态不再留评审盲区；jsonMapper/userRepository 重合放行；集合字段豁免）——mockx 注入字段按条款改名，messageSource 类缩写名同拦（改名 messageSourceAccessor 或加 @Qualifier）。Service 公有签名立法（2026-12-09，三问答裁定 1B/2B/3A）：出参四族白名单（载体/固定结构/标量与 Optional/Void——count/exists 内部边界单值直返）+实体禁出（入参从宽）+域=controller 与 -common 之外全部主代码 public；F11 机检（返回类型形态词法判定，零业务词表）。校验消息矩阵完备 R11（2026-12-10）：request 包注解引用的 messageKey 必须每语言资源齐备+四段格式（引用侧闭环——R5 只管文件内已有键的双语，引用缺失此前无人拦）——mockx 载体注解的 messageKey 与 messages 文件对表即消化。存量条款第二轮机械域审计（2026-12-09）再落七判据：F10 一资源一控制器、G29 ChatClient 门面止步、G30 CORS 通配与凭据并用、D1 禁引库扩（spring-ai-alibaba/ollama/dashscope/jedis）、FE6 浏览器存储长效凭据、R10 actuator exposure 通配、C8 .env 凭据文件不入 Git；同批修复 FE5 双缺陷（json 文案资源此前进不了扫描域——walk_code 只放行代码扩展名，json 分支死代码；违例文件归属泄漏）——前端文案双语判据自此真实生效。FE7 环境变量引用判据同日落（`VITE_` 凭据前缀即泄露面、非 `VITE_` 非内建引用恒 undefined——vite-spa-guide「构建环境变量」）。SK 全集同步+发现路径修复后 mockx-common 首跑基线（2026-12-09，d2af73e，14 项）：config 固定包整缺——JacksonConfig 全仓无处声明（JSON 契约唯一声明点缺失，G21 域核查对象）、SecurityConfig/JpaAuditingConfig 落 mockx-service（security/ 一级包在 F1 闭集外应归 config/）；web 缺六件（SessionsController/LoginReq/GetSessionResp/DictController/Sensitive/SensitiveSerializer——会话端点、字典端点、脱敏机制未上骨架形态）；i18n 缺 DictService 且 GetDictResponse 应改 GetDictResp（SK2 多出+E1 词形）；web 多出 RequestContext/UnreadableBodyCodeResolver（业务公共件迁 mockx-service）。imaia-common 同跑 5 项（config 缺 SecurityConfig/JpaAuditingConfig——现为业务模块 ConsoleSecurityConfig 与无 JpaAuditingConfig、error 缺 Localizable 而 i18n 多出——包位迁 error/、web 多出 SensitiveTypeEnum——骨架演进候选待裁定），供同批整改参照。

## 六、流程与自查

删功能同批清理配套（配置键/Properties/Repository 方法/前端 api/e2e 断言）；依赖闭包审计（摘 `@Lazy` 前递归到叶）；同类改动逐处核对断言防御完备性。

## 已闭环

- 迁移期机检脚本、HLD 载体契约句、CLAUDE.md 注记（mockx 仓 5d74697）
- 契约件不互为数据源立法（skills 4a06759，含 `CreateConversationResp` 案例）
- 层间协作对象/恒空字段立法（skills bb05bd6，mockx 贴文两缺口闭环）
- 1a 裁定不翻案：`List` 统一分页/非分页查询动作（skills 现行公式维持）
