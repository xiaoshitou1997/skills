# backend-checks 载体契约迁移期机检

存量项目按 `mv-coding-standards` 立法对齐改造期间的**文本级扫描工具**，不依赖编译，违例即非零退出。判据与 `java-guide.md`「构建期机检」条款同源并同批维护；工具判据与条款判据不一致按双真源漂移处理。

**定位边界**：本工具覆盖机械可判定判据的文本近似，服务迁移期「先扫出来再改」；新项目与已完成对齐的项目以**项目内构建期机检为准**（ArchUnit 规则单测样板见 `common-skeleton.md` 测试样板节，机检清单全量见 `java-guide.md`「构建期机检」），对齐完成即退役本工具。

## 用法

```bash
python3 tools/backend-checks/check_contracts.py <项目根>
```

扫描域自动发现：从项目根向下 walk（跳过 `target/`、`build/`、`dist/`、`out/`、`.git`、`.idea`、`node_modules`、`.mv`），凡目录名为 `request/`、`response/`、`controller/` 的即入对应扫描域（含互斥子域二级包整棵子树）；`XxxService` 类按类名识别（模块包根与 `service` 包同名撞名的布局下仍准确定位）。零依赖，标准库实现。

## 判据与条款映射

| 判据 | 检查内容 | 条款锚（java-guide.md） |
|---|---|---|
| A1 | 类名与文件名一致 | Java 语言规则 |
| A2 | 条目类三态检查：分页条目 `Page${Entity}Item` 合法（无方向中缀）；写动作条目 `${Action}${Entity\}ReqItem/ResponseItem` 前缀须动作词起头；交叉形态（`Page${Entity\}RespItem`，带方向中缀）与裸 `XxxItem` 违例 | 「构建期机检」载体动作词白名单与方向一致性；载体命名条款（条目双公式） |
| A3 | 方向一致性：`\*ReqItem` 仅 `\*Req` 容器声明、`\*RespItem` 仅 `\*Resp` 容器声明 | 「构建期机检」方向一致性；载体命名条款 |
| A4 | 嵌套从属结构中性命名：`response` 包载体字段不得引用同包另一 `\*Resp` | 载体命名条款「公式域两层封顶」（深层业务物即名） |
| A5 | 单字段直通包装：响应载体唯一业务字段恰为同包载体即拦 | 「构建期机检」单字段直通包装；载体命名条款（直通包装禁令） |
| A6 | per-实体 `Page\*Resp` 容器退役（出网统一 `PageResp<E>`） | 「列表机制分层各归其位」条款 |
| B1 | `Result<Page<...>>` 出网禁（controller 域） | 「构建期机检」Page 族止步 Service；`Result<T>` 闭集三族 |
| B2 | 载体字段不声明 `Page`/`Pageable`/`PageRequest` | 「构建期机检」Page 族止步 Service |
| B3 | Controller 返回裸码列表 `Result<List<String>>` | `Result<T>` 闭集三族（JDK 集合一律不作 `T`） |
| B4 | `XxxService` 公有方法签名返回 Spring `Page` 族——Page 穿透 Service 边界 | 「构建期机检」Page 族止步 Service |
| C1 | 码列表字段须命名 `permissionCodes`（禁裸复数 `permissions`） | 载体命名条款「标量集合字段名带元素类型语义」 |
| C2 | 列表入参旧形态：`page`/`size` 字段（应 `pageNumber`/`pageSize`）、`sort` 字段（排序退役）；类名双态（存量 `List\*Req` 与终态 `Page\*Req`） | 「列表机制分层各归其位」条款（`PageReq` 基类、排序退役） |
| C3 | `@Schema` 自述恒空的死字段 | 「同一功能一个接口」条款（载体字段集=出口真实提供的字段集） |
| D1 | 契约件不互为数据源：公式后缀类的显式构造器、静态工厂（`of` 豁免）与 `@AllArgsConstructor` 生成构造器不得以公式后缀类型为源 | 载体命名条款（契约件不互为数据源，各自从实体投影） |
| E1 | 载体全拼尾缀违例（`*Request`/`*Response`——现行词形 `*Req`/`*Resp`，给出改名建议） | 载体命名条款词形 |
| E2 | 条目全拼尾缀违例（`*RequestItem`/`*ResponseItem`——现行词形 `*ReqItem`/`*RespItem`） | 载体命名条款词形 |
| E3 | 旧容器名残留（`class Paging`/`class Paged`——现行固定件 `PageReq`/`PageResp`） | 列表条款（列表机制分层各归其位） |

## 局限（如实声明）

- 文本级近似：Lombok 生成件的语义、方法体内行为、跨包继承形态超出文本判据，由项目内 ArchUnit 构建期机检兜底。
- `@AllArgsConstructor` 判据只在源码可见注解时触发；显式构造器判据只匹配单参数首参形态。
- 语义判据条款（本体分族归属、方法名业务动词等）不进本工具——不硬造机械规则误伤合法形态（`java-guide`「构建期机检」纪律）。
