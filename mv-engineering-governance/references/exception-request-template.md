# 条款例外与基线偏离申请模板

适用于申请 MUST 条款例外（登记到 `registries/exemptions.yaml`）或团队技术栈基线偏离（产出简版 ADR）时的申请与审批记录。优先级：规则条款的例外政策 → [registries.md](registries.md) 的字段语义 → 本模板。本模板只提供可填写的申请表单与审批判据，不另立例外字段定义。

## 使用方式

复制对应表单填写；提交前先查 `registries/rules.yaml` 中目标条款的 `exception_policy`，再按该政策准备批准与证据。字段语义与机检判据以 [registries.md](registries.md) 为唯一真源。

## A. MUST 条款例外申请（单条条款一份）

```markdown
# 例外申请：<规则编号> / <适用范围>

| 字段 | 填写 |
| --- | --- |
| rule | <已在 rules.yaml 登记的规则编号，如 INT-ENV-001> |
| scope | <项目/模块/接口/文件范围；禁止写 *> |
| reason | <偏离的真实痛点与场景，含触发事实；不写"先这样"> |
| risk | <接受的风险与最坏影响> |
| alternative | <豁免该条时补齐的替代验证方式> |
| approver | <条款 owner 或授权批准人> |
| expires | <YYYY-MM-DD；到期须复审，不自动续期> |
| evidence | <owner-approval-with-evidence 时的替代验证执行证据；其他政策可留空> |
```

提交前核对：

1. `rule` 已在 `registries/rules.yaml` 登记，且 `exception_policy` 不是 `no-exception`。
2. `scope` 为具体项目/模块/接口；出现 `*` 即拒绝，禁止全局豁免。
3. 政策为 `owner-approval-with-evidence` 时必须附 `evidence`；无证据即阻断。
4. `expires` 为未来日期且不晚于下一次复审窗口；到期未复审由机检拦截。
5. 一条例外只引用一个条款；多条偏离分条登记。

## B. 技术基线偏离申请（选型偏离）

```markdown
# 基线偏离申请：<类别> / <技术或版本>

| 字段 | 填写 |
| --- | --- |
| 基线项 | <SKILL.md 技术栈基线表中对应类别与基线值> |
| 项目现状 | <现有依赖/版本/来源文件> |
| 偏离内容 | <采用的方案与版本，精确到坐标或版本号> |
| 偏离理由 | <业务或环境约束；对应可验证事实> |
| 替代与比较 | <至少一个备选；不选的理由> |
| 影响与退出成本 | <迁移成本、维护负担、运维影响、退出路径> |
| 关联 ADR | <adr-<编号>-<主题>.md；新偏离必须同批产出> |
| 批准角色与日期 | <角色或姓名；YYYY-MM-DD> |
```

偏离判定：

- 新项目从基线默认选起；偏离基线必须记录理由并产出简版 ADR，不静默采用。
- 既有项目存量技术差异不自动触发改造；只在本次任务需要时进入升级评估，走「依赖引入与升级」流程。
- 基线未覆盖的类别按同一评估流程补齐基线候选，补齐前按项目约束记录。

## 审批输出与阻断

- 通过：把 A 表登记进 `registries/exemptions.yaml`（或把 B 表结论落项目基线记录并链接 ADR），执行 `python3 tests/validate_bundle.py` 通过后生效。
- 阻断：`no-exception` 条款、全局豁免、缺证据、缺批准人、已过期或锚点失联一律不生效；回退到条款原文执行或停止该项变更。
- 失败：validate 报 FAIL 即登记无效，修正后重跑；未运行校验记为未执行，不记为通过。

## 边界

本模板只规范例外与基线偏离的申请表单与提交前判据；条款正文与例外登记语义归 mv-engineering-governance，架构决策内容判据归 mv-architecture-design，安全类条款的豁免政策归 mv-security-engineering。
