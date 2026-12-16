# API 契约

前后端与系统间通信的契约层真源：统一包络、HTTP 状态映射、错误码语义与编号公式、通用错误域、RESTful 端点形态、写接口幂等键。本文件是契约唯一真源；Java 实现形态（错误码枚举定型、LocaleKeys 派生公式、ServiceException 与 Asserts、全局异常处理器接线、脱敏序列化）归 mv-backend-engineering java-guide「API 与错误」；前端消费实现归 mv-frontend-engineering。回答契约问题按本文件对应节作答，不以其他文件概要替代。

## 统一包络与响应形态

- 生产错误仅返回错误码、message 与 requestId，不返回堆栈；错误经全局异常处理器统一记录，不制造日志风暴。

## HTTP 状态映射

- 区分 HTTP 状态、平台包络码和内层业务码；HTTP 200 不保证业务成功。确认码的字符串/数值类型和真实响应结构，不凭字段名推断契约。业务状态冲突（库存不足、状态机不允许的转移、重复提交命中唯一约束）统一 `409 Conflict`；`422` 不使用，请求体语义错误并入 `400`。

## 错误码语义

- 每个独立业务失败场景对应唯一错误码枚举常量，一个 code 唯一映射一个业务语义；不复用既有错误码扩展语义，新增失败场景同步新增枚举。常量名与语义必须落到具体失败场景（`ORDER_NOT_FOUND`、`INSUFFICIENT_STOCK` 一类），`OPERATION_FAILED`、`REQUEST_FAILED`、`BIZ_ERROR` 一类不指向具体场景的笼统常量禁止——它们天然一码多场景，直接违反唯一映射；系统级兜底由 `-common` 的公共枚举承担（`COMMON_INTERNAL_ERROR` 语义即「未捕获异常」），业务枚举内不自造同类兜底。前端按 code 分支，前后端语义严格对齐。

## 错误码编号公式

- 三元分离，一词一职：`enumName` 是代码侧标识——以模块语义前缀开头（`ORDER_NOT_FOUND`、`USER_NOT_FOUND`），供代码引用与可读性；`code` 是数字契约——客户端与监控消费的唯一数字编号，`int` 类型，6 位数字、高三位业务域标识、低三位域内错误码标识；`getMessage()` 是文案键——完整资源键由接口派生（见下条）。三者互不派生、互不混用：`code` 与枚举常量名没有任何派生关系，域号由域分配表人工维护、每业务域一号（100 为通用错误域 `COMMON_*`，全集见下条目录），域分配表是 `code` 唯一事实源（项目 ADR 或错误码字典登记）；序号 000 全表仅成功码 `100000` 占用，业务错误从所在域 `001` 起；全集唯一性（域号不越表、域内序号不重复）由单元测试扫描全部错误码枚举校验。错误码枚举按模块分立，不设全模块合计的大枚举（`ServiceErrorCodeEnum` 一类不设立）：一个业务域一个 `${Module}ErrorCodeEnum`（通用域 `CommonErrorCodeEnum`），只装本域段码——同一枚举内所有 `code` 高三位同段与全集唯一性同批扫描校验，跨域段即违例；域内序号自 `001` 顺序分配、容量 999，弃用码不回收复用。

## 通用错误域

- 通用错误域全域定死，域 `100` 由 `-common` 的 `CommonErrorCodeEnum` 承载，全集如下——通用码是系统级具体场景（有明确 HTTP 语义与触发机制），不受笼统常量禁令限制，但业务代码不得复用通用域语义、也不得在业务域内另造同类兜底；新增通用码评审后接续序号进本目录：
| 常量 | code | HTTP | 场景 |
|---|---|---|---|
| `COMMON_SUCCESS` | 100000 | 200 | 成功 envelope（域内 000，全表唯一非错误成员；envelope message 为协议字面量，不经枚举键渲染） |
| `COMMON_INTERNAL_ERROR` | 100001 | 500 | 未捕获异常兜底 |
| `COMMON_PARAM_INVALID` | 100002 | 400 | 入口校验失败，字段明细在包络 `data` |
| `COMMON_UNAUTHORIZED` | 100003 | 401 | 未认证——无会话/令牌、令牌无效或伪造 |
| `COMMON_SESSION_EXPIRED` | 100004 | 401 | 会话/令牌过期 |
| `COMMON_LOGIN_FAILED` | 100005 | 401 | 登录失败，不区分账号不存在与凭据错误 |
| `COMMON_FORBIDDEN` | 100006 | 403 | 无所需权限点 |
| `COMMON_NOT_FOUND` | 100007 | 404 | 请求路由与资源不存在（`NoResourceFoundException` 一类） |
| `COMMON_METHOD_NOT_ALLOWED` | 100008 | 405 | HTTP 方法不支持 |
| `COMMON_UNSUPPORTED_MEDIA_TYPE` | 100009 | 415 | 请求媒体类型不支持 |
| `COMMON_TOO_MANY_REQUESTS` | 100010 | 429 | 限流命中 |
| `COMMON_SERVICE_UNAVAILABLE` | 100011 | 503 | 依赖不可用或熔断降级 |
| `COMMON_CONFLICT` | 100012 | 409 | 乐观锁冲突与未预判并发修改 |
| `COMMON_UPSTREAM_INVALID` | 100013 | 502 | 三方载荷反序列化与校验失败 |
| `COMMON_OTP_INVALID` | 100014 | 400 | 验证码不匹配或目标无待验码（同态防枚举） |
| `COMMON_OTP_EXPIRED` | 100015 | 400 | 验证码已过期 |
| `COMMON_OTP_EXHAUSTED` | 100016 | 400 | 验证码尝试次数耗尽已焚毁 |
| `COMMON_OTP_RESEND_TOO_FREQUENT` | 100017 | 429 | 重发间隔未到 |

## RESTful 端点形态

- RESTful 动词语义清晰：查询 GET、新增 POST、更新 PUT、删除 DELETE，路由声明绑定具体 HTTP 方法；URL 小写名词复数、不含动词，可带版本前缀（`/api/v1/users`）；URL 资源段不投影代码结构——Service/Controller/Registry 一类实现角色词不进路径。CRUD 五件套端点形态固定：`GET /users` 列表、`GET /users/{id}` 详情、`POST /users` 新增、`PUT /users/{id}` 更新、`DELETE /users/{id}` 删除，Controller 方法名即该动词（`list`/`get`/`create`/`update`/`delete`），Service 方法名按查询动词分级条款；非 CRUD 动作（重置密码、导出等）用 POST 加动词子路径（`POST /users/{id}/reset-password`），方法名即动作。导出/下载类端点返回文件（`ResponseEntity<byte[]>` + `Content-Disposition: attachment`，循附件下载先例），不造 `Result<XxxResp>` JSON 载体——业务本质先行：先定用户拿到的是什么（文件/数据页/选项/回执），再选端点与载体形态。入口业务动作有业务专名的以专名为方法名，不以存储视角的 CRUD 动词顶替——注册即 `POST /users/register`（方法名 `register`，载体 `RegisterUserReq`/`RegisterUserResp`），即便存储层是插入一行；会话资源同判据——`POST /sessions` 方法名 `login`、`DELETE /sessions/current` 方法名 `logout`（用户认知是登录/登出，不是创建/删除会话），载体以专名起头（`LoginReq`，实体词由专名蕴含，不拼 `LoginSessionReq`），`csrf`/`current` 为机制语义保留。存量路由不批量改写，新端点按本条执行；确需偏离时显式记录。当前主体的自服务资源固定 `/api/v1/me`：`GET /me` 详情、`PUT /me` 资料更新、动作子路径 `PUT /me/password` 改密，鉴权取会话主体——`me` 是寻址别名不是实体词，载体仍按 `${Action}${Entity}` 用真实实体词命名（`GetUserResp`、`UpdateUserReq`），会话资源形态见 spring-guide「认证配置」。列表排序服务端固定为默认形态——ORDER BY 服务端代码声明含 id 尾序（分页确定性序），不开放客户端排序参数；客户端可排是分化条件件：可排字段白名单常量集校验（禁客户端列名直拼 ORDER BY），白名单字段才可配方向。

## 写接口幂等键

- 写接口幂等键：创建类 POST 与动作子路径端点必须携带客户端生成的 `Idempotency-Key` header（意图标识——同一意图的多次请求携带同一键，键从哪来由客户端定），缺键 400 拒绝；PUT 全量更新、DELETE、GET 天然幂等豁免（HTTP 语义），multipart 上传豁免（大 body 不进缓存域）。服务端按「键+主体+请求指纹」联合校验（不同主体同键不冲突），重放语义三分：同键同指纹已完成→直接返回原响应（不重执行），同键执行中→409，同键不同指纹→409（同键不同请求=客户端缺陷）；记录 TTL 24h 基线（项目可上调不下调），过期后键可安全复用。机制收敛在 `-common` 幂等机制件（Filter+记录表，骨架字面见 common-skeleton「idempotency/」），第二份幂等实现即设计错误。
