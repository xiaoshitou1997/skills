# 治理登记表机制

团队工程规则的登记机制：规则编号、例外、能力打包、门禁绑定、画像与基线兼容，六张登记表一处登记、机检兜底。登记表是可查询数据，不承载正文——条款正文留在 owner 的 SKILL.md/references，登记项只存编号、owner 与可解析锚点（path#anchor），不手抄正文。机检执行器是 `tests/validate_bundle.py`（GOV-REGISTRY 门，读表器 `tests/registry_io.py` 按受限 YAML 子集解析，白名单外构造一律拒绝），任何登记改动跑一遍 validate 即核。

## 登记表清单

| 文件 | 内容 | 机检要点 |
| --- | --- | --- |
| `capabilities.yaml` | 能力域 × skill 映射、skill 阶段与生命周期（first-release / compatibility）归属 | skills 集合与磁盘目录一致；阶段/生命周期取值合法；能力目标全部解析到已注册 skill；每个 skill 至少归属一个能力域；不硬编码能力域或 skill 数量 |
| `gates.yaml` | 逻辑门 ID ↔ owner ↔ 执行器绑定 | owner 解析到已发布 skill；active 门绑仓内真实执行器路径；planned 门不绑执行器 |
| `rules.yaml` | 强制条款唯一编号登记 | 编号唯一；owner/真源锚点可解析；MUST 有验证；automated 只绑 active 门；proposed 不绑现行门禁 |
| `exemptions.yaml` | MUST 条款例外审批记录 | 六要素齐备；条款已登记且可豁免；禁全局豁免；期限未过期 |
| `profiles.yaml` | 团队级技术画像与运行时形态 | ID 唯一 kebab；类别/状态合法；真源锚点可解析 |
| `compatibility.yaml` | 基线代际与迁移路径 | 基线 ID 唯一；current 至多一行；replaces/migration 可解析 |

## 规则登记（rules.yaml 字段语义）

| 字段 | 语义 |
| --- | --- |
| `id` | 稳定全局唯一，`域-族-序号` 形态（如 `INT-ENV-001`）；新增规则不重排既有编号 |
| `owner` | 权威 skill（唯一，须已发布）；规则正文与修订由 owner 审，登记机制由本 skill 维护 |
| `source` | 真源锚点 `path#anchor`：锚点须命中目标文件的标题或粗体条款词——锚点解析机检兜底，防止正文搬家登记失联 |
| `level` | MUST（阻塞违例）/ SHOULD（偏差须说明或评估）/ MAY（可选） |
| `applies_to` | 适用域（`scope`）；项目级差异走画像与项目基线，不在此层展开 |
| `verification` | `automated`（绑 active 门禁 ID）与 `review`（人工评审名）两通道；未有机检能力的 MUST 用 review 登记，不得假装自动已验证 |
| `exception_policy` | `no-exception` / `owner-approval` / `owner-approval-with-evidence` |
| `introduced_in` | 引入时的规范修订号 |
| `status` | `proposed` / `approved` / `deprecated` / `retired`；proposed 规则不得绑现行门禁——现行门禁只追已批准条款 |

## 例外管理（exemptions.yaml 判据）

一条例外一条登记，七字段缺一即机检违例：

1. `rule`——例外的条款编号，须已在 rules.yaml 登记且例外政策非 `no-exception`；
2. `scope`——适用范围，具体到项目/模块/接口；`*` 即全局豁免，机检直接拒绝；
3. `reason`——偏离理由（真实痛点，不是"先这样"）；
4. `risk`——接受的风险；
5. `alternative`——替代验证方式（机检绕开时补什么验证）；
6. `approver`——批准人（条款 owner）；
7. `expires`——失效期限 `YYYY-MM-DD`；过期未复审即机检违例，条件变化或到期即复审，不自动续期。

例外政策为 `owner-approval-with-evidence` 的条款，例外另附 `evidence`（替代验证的执行证据）。例外在授权范围内覆盖，不改变条款本身；禁止一条例外引用多个条款——多条偏离分条登记。

## 门禁绑定（gates.yaml）

逻辑门 ID 是验证矩阵的稳定词形（大写词与连字符，不带 mv- 前缀）；owner 是该门验证内容的责任 skill。`executor` 是仓内执行器文件路径——一个门可绑多个执行器，一个执行器可服务多条规则，但规则 owner 唯一。执行器尚未建的门登记 `planned`、不绑路径：门先立账，执行器落地同批改绑，不让"计划中"冒充"已在卡"。`active` 只表示执行器已接线；执行结果仍按 PASS / FAIL / BLOCKED / NOT_RUN 判定，缺环境、认证或工具时保留 BLOCKED / NOT_RUN，不以 `active` 冒充已验证通过；只做工件结构或文本前置检查的脚本不替代专业内容评审，也不因存在脚本而把未覆盖语义的门标为 `active`。

## 登记流程

1. 新增强制条款：owner 在条款正文创判据 → 同批在 rules.yaml 登记（编号顺延不重排）→ validate 过 GOV-REGISTRY；
2. 修订条款：改正文与锚点 → 同批改登记（锚点失联机检即红）；
3. 弃用条款：status 改 `deprecated`，正文退役后改 `retired`；编号不复用；
4. 批准例外：登记 exemptions.yaml 七要素 → validate 过门 → 到期复审；
5. 提议新规则：先登记 `proposed`（不绑现行门禁），批准后改 `approved` 并接验证绑定。
