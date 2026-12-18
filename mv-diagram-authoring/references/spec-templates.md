# 图源模板与结构约定

适用于制图模式的图源书写起点：精确布局的 layout_gen spec、文本类图的 Mermaid 源码与目录命名约定。优先级：用户指定格式与布局 → [diagram-elements.md](diagram-elements.md) 与 [svg-diagrams.md](svg-diagrams.md) 的字段语义 → 本文件示例。本文件只提供可复制的结构骨架；示例中的名称、地址与带宽均为示意值，交付前替换为来源事实。

## 目录与命名约定

- 图源落目标项目 `fig-src/`，成品图落目标项目 `fig-out/`，同名对应：`fig-src/<图名>.html` 或 `fig-src/<图名>.mmd` → `fig-out/<图名>.png`。
- 图名用小写 kebab-case，表达系统与图种，如 `order-service-arch`、`campus-network-physical`、`login-sequence`；同一图的不同版本更新同名文件，不用 `final-v2` 后缀。
- 精确布局图必须先有 spec 文件（置于同目录 `fig-src/<图名>.spec.json`）；Mermaid 源码可直接放 `fig-src/<图名>.mmd`。图进文档时复用同一目录，不另建副本。

## layout_gen 分层/组网图最小骨架

字段完整语义（`shape`、`style`、`tone`、`role`、`ghost`、`region`、`zone` 嵌套、`line-legend`）以 [svg-diagrams.md](svg-diagrams.md) 与 `python3 "${SKILL_ROOT}/scripts/layout_gen.py" --help` 为准。

```json
{
  "title": "<图题：一句话说明本图回答的问题>",
  "rows": [
    {
      "style": "core",
      "band": true,
      "label": "<分层/安全域名称>",
      "nodes": [
        {"id": "lb-1", "name": "<接入组件名>", "sub": "<职责或协议>", "w": 168}
      ]
    },
    {
      "style": "srv",
      "band": true,
      "label": "<服务层名称>",
      "nodes": [
        {"id": "svc-1", "name": "<服务名>", "sub": "<模块说明>", "w": 168},
        {"id": "db-1", "name": "<存储名>", "sub": "<数据库/实例>", "shape": "db", "w": 168}
      ]
    }
  ],
  "links": [
    {"from": "lb-1", "to": "svc-1", "kind": "L", "label": "<调用关系与协议>"},
    {"from": "svc-1", "to": "db-1", "kind": "straight", "label": "<读写与端口>"}
  ]
}
```

填写要求：

1. 节点 `id` 唯一；`name` 与用户资料术语逐字一致；未知要素在 `sub` 写「待确认」，不填猜测的 IP、端口或带宽。
2. 连线 `kind` 按 [svg-diagrams.md](svg-diagrams.md) 的 `straight`/`L`/`cross`/`dashh` 选择；需要自定义线色通道时先在顶层 `link-tones` 声明，引用未声明通道名会失败。
3. 需要图例时保留默认图例；只有 band 自解释时才设 `"legend": false`；动用通道必须进图例。

## layout_gen 时序图最小骨架

```json
{
  "template": "sequence",
  "title": "<时序图标题>",
  "lanes": ["<参与者 A>", "<参与者 B>", "<参与者 C>"],
  "messages": [
    {"from": "<参与者 A>", "to": "<参与者 B>", "text": "<请求>"},
    {"from": "<参与者 B>", "to": "<参与者 C>", "text": "<调用>", "dash": true},
    {"from": "<参与者 C>", "to": "<参与者 B>", "text": "<响应>", "dash": true}
  ]
}
```

`from == to` 为自消息；`dash: true` 为返回或异步消息。本机有 `mmdc` 时时序图按 Mermaid 出图源；无 `mmdc` 时用本模板渲染，并在交付说明注明所用路径。

## Mermaid 文本图源骨架

```mermaid
sequenceDiagram
    participant U as <用户>
    participant S as <系统>
    U->>S: <请求>
    S-->>U: <响应>
```

```mermaid
stateDiagram-v2
    [*] --> <初始状态>
    <初始状态> --> <下一状态>: <事件>
    <下一状态> --> [*]
```

```mermaid
erDiagram
    <实体A> ||--o{ <实体B> : "<关系>"
```

```mermaid
flowchart TD
    A[<步骤一>] --> B{<判断>}
    B -->|是| C[<步骤二>]
    B -->|否| D[<异常处理>]
```

填写要求：节点、参与者与状态名称使用业务术语，与正文和来源一致；Mermaid 不用于精确摆放的组网/机架图；渲染使用项目已安装的 `mmdc`，不使用隐式联网安装的 `npx`。

## 交付前核对

1. 图种与必备要素按 [diagram-elements.md](diagram-elements.md) 逐项回对来源，缺项列入「待确认要素清单」。
2. 画法按 [visual-grammar.md](visual-grammar.md) 核对一图一问、通道唯一、图例完整与黑白可辨。
3. 图源可再生成：修改先改 spec 或图源，再重渲染，不直接修改成品 PNG。

## 边界

本文件只提供图源结构骨架与目录命名约定；图种要素判定归 diagram-elements.md，spec 字段语义、断言与渲染命令归 svg-diagrams.md，文档侧插图与换图归本 skill 插图编排模式。
