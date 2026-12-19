---
name: mv-performance-engineering
description: 制定性能预算、容量评估、压测方案与负载模型、性能瓶颈定位与优化评审时使用：吞吐/延迟分位数/错误率/资源指标口径、负载模型（并发与请求速率之分）、容量假设与扩展边界、前端加载与交互性能分析、性能回归同口径对照。用户说定性能预算、做容量评估、设计压测方案、建负载模型、统一指标口径、查性能瓶颈、性能优化评审即触发。写压测脚本、补 JMeter 用例或实现自动化测试代码时不触发本 skill，归 mv-testing-engineering，按测试分层补压测脚本同样不触发本 skill；把服务部署到环境并执行压测、部署操作归 mv-delivery-engineering，不触发本 skill，即使用户提到压测环境或跑一轮压测；本 skill 只定性能预算、负载模型、测量设计与指标口径，不写压测脚本也不执行压测；运行期监控告警与巡检归 mv-reliability-engineering。
---

# 性能与容量工程

性能、资源效率与容量验证能力域：统一性能目标口径（指标单位、观测点、统计窗口、分位口径）、性能预算、负载模型、容量评估假设与边界、瓶颈定位测量方法、优化前后同口径对照；覆盖前端、后端、数据库、集成与平台。先定位测量后优化，不预设所有项目引入缓存或拆服务。references 是方法与判据真源，正文按参考清单路由读取对应文件作答。

## 适用与非适用

适用：性能预算制定与评审、容量评估与扩展边界、压测方案与负载模型设计、性能指标口径统一（含 P95/TP95 等口径澄清）、瓶颈定位测量方案、前端加载/交互性能分析、优化前后同口径回归对照与性能评审。

不适用（归其他 skill）：

- 测试用例编写、测试分层、压测脚本写法与正确性证据、测试执行组织归 mv-testing-engineering；本 skill 提供预算、负载模型、测量设计与瓶颈分析，压测执行与证据账本按该 skill 的 [references/performance-testing.md](../mv-testing-engineering/references/performance-testing.md) 复用。
- 架构级容量决策（缓存、拆服务、分库）与技术选型归 mv-architecture-design；本 skill 提供测量与容量证据供其决策。
- 运行期观测、SLO 告警、巡检与容量告警运行归 mv-reliability-engineering；本 skill 定预算与测量方法。
- 压测环境的部署执行归 mv-delivery-engineering。
- 压测与性能验证涉及的真实数据保护、脱敏与授权范围归 mv-security-engineering。

规则冲突优先级：用户明确需求 → 本规范 → 工具默认行为。

## 输入契约

开始性能设计、测量或评审前取得并记录：

- 业务目标与负载来源：预期峰值流量/用户规模、增长假设、关键业务旅程与接口清单、活动或发布窗口；目标来自已确认需求或项目 SLO/ADR，未提供目标时输出草案并标「待确认」，不自行编造目标阈值。
- 当前架构与运行基线：应用拓扑、实例规格、数据库/缓存/中间件规模与版本、外部依赖及限流、现有监控与指标可取得性；部署与拓扑输入可来自 mv-architecture-design 与 mv-delivery-engineering。
- 数据与环境条件：目标数据规模与分布（表行数、热点、冷热比例）、代表性测试环境或与生产差异说明、压测数据脱敏与授权（涉及生产数据时归 mv-security-engineering 确认）。
- 指标与工具：已有指标定义、统计窗口、工具链（压测工具、监控、执行计划分析工具）；工具或环境不可用时记录缺失并在产出中按「未执行」/BLOCKED 处理。
- 压测授权与范围：允许施压的入口、账号与数据范围、时间窗口；授权或目标入口不明确时不发起压测，仅输出计划。

缺失处理：峰值流量、数据规模或目标阈值缺失时记录假设并标待确认，不把假设当已验证结论；测试环境无法代表生产时在结论中写明差异与适用范围；施压造成未授权系统或数据风险时停止并记录 BLOCKED。

## 执行步骤

1. 读取 [references/performance-method.md](references/performance-method.md)，确认任务类型：预算制定 / 负载模型与容量评估 / 瓶颈定位 / 优化评审 / 回归对照。
2. 统一指标口径：逐项填写指标、单位、观测点、统计窗口、分位/聚合定义、样本与错误处理；P95/TP95 等口径分别命名，禁止混算。
3. 建立性能预算：按 [references/performance-budget-template.md](references/performance-budget-template.md) 填前端、API、数据库、集成与资源预算；目标来源写明（用户/SLO/ADR 或外部标准；前端交互指标名称、口径与阈值引用 mv-interaction-design 交互基线真源，本 skill 不重述数值），无来源标「待确认」。
4. 设计负载模型：写明场景与业务旅程、请求配比、payload、数据规模与冷热分布、环境差异、施压机资源；区分并发（VU）与请求速率（RPS），用利特尔法则 `L ≈ λ × W` 写明换算与取值口径，选定开环或闭环负载类型，给出爬坡/稳态/峰值/恢复曲线与时长。
5. 形成容量假设：以目标负载与数据规模下的单实例实测容量为输入，按公式 `N = ceil(峰值 RPS / (单实例稳定容量 × 目标利用率))` 计算并写明目标利用率来源、瓶颈资源（CPU/内存/GC/DB 连接与锁/IO/网络/第三方限流）、扩展边界与重评估条件；无实测证据时不输出容量结论。
6. 瓶颈定位测量：按 performance-method.md 分层计时（客户端/施压机 → 网关/代理 → 应用 → 数据库/缓存/外部依赖），列出假设并每次只改一个变量验证，排除施压端瓶颈，记录查询计划/指标/转储等证据与结论置信度；先测量后优化。
7. 优化与回归对照：按 [references/performance-review-template.md](references/performance-review-template.md) 记录基线版本与优化后版本的同口径对照（相同负载模型、数据、环境、口径与窗口，多次采样），报告 RPS、P95/P99、错误率、资源水位及前端指标，标出达标/回归/不可比项。
8. 评审与输出：按 performance-method.md 检查单逐项核对；压测执行、脚本与证据账本复用 mv-testing-engineering references/performance-testing.md；未执行、缺失工具或环境记「未执行」或 BLOCKED，不冒充通过。

## 质量验收与阻断

完成条件：指标口径五要素齐全；预算表逐层填写且有来源、基线、证据与状态；负载模型写清并发/RPS 换算、负载类型、曲线、配比、数据规模与环境差异；容量结论基于实测与公式并列出瓶颈资源与适用条件；瓶颈定位有分层证据与单变量对照；优化前后同口径对照与多次采样记录完整；检查单逐项有结论与未执行/BLOCKED 项。

阻断项（任一命中即 BLOCKED 或退回，不得交付为通过）：

- 性能目标缺失且未标注待确认/假设，或使用无来源阈值冒充已确认目标。
- 指标口径五要素缺失，或混用 P95/TP95/平均值/不同观测点/不同窗口的数据做结论。
- 负载模型未区分并发与 RPS，或未写明负载类型、曲线、数据规模、环境差异；拿开发机、空库或与生产不可比的环境结果当容量结论。
- 容量结论无单实例实测依据、无计算公式或未写瓶颈资源与适用条件。
- 瓶颈定位未做分层测量、只凭猜测下根因、施压端瓶颈未排除或结论与证据不符。
- 优化前后口径/环境/版本/数据/窗口不一致仍宣称收益；回归或超预算项未列为阻断/整改。
- 未授权施压、数据未脱敏或凭据/敏感报文出现在报告；压测未执行或工具/环境缺失却声称通过。

## 输出契约

- 性能预算与负载模型记录：按 [references/performance-budget-template.md](references/performance-budget-template.md) 填写（口径定义、分层预算、负载模型、容量假设）。
- 性能评审与回归记录：按 [references/performance-review-template.md](references/performance-review-template.md) 填写（代码版本、环境、同口径对照、瓶颈定位、优化项、容量结论、未执行/BLOCKED 项）。
- 压测方案与执行证据：方案字段引用上述模板，执行脚本与报告由 mv-testing-engineering 的 performance-testing 证据格式承接；本 skill 记录命令、版本、环境、结果与证据位置。
- 架构决策输入：容量证据、瓶颈结论与假设边界交接 mv-architecture-design；运行期告警阈值输入交接 mv-reliability-engineering。

## 参考清单

- [references/performance-method.md](references/performance-method.md) — 性能专项方法：指标口径、性能预算、负载模型（并发与 RPS）、容量假设、瓶颈定位测量、同口径回归、评审检查单与工具边界
- [references/performance-budget-template.md](references/performance-budget-template.md) — 性能预算与负载/容量假设记录模板
- [references/performance-review-template.md](references/performance-review-template.md) — 性能评审、瓶颈定位与回归对照记录模板
- 复用入口：mv-testing-engineering [references/performance-testing.md](../mv-testing-engineering/references/performance-testing.md)（负载测试执行、工具、报告与证据）；mv-interaction-design [references/ux-interaction-guide.md](../mv-interaction-design/references/ux-interaction-guide.md)（前端交互性能底线）；本 skill 不内置压测运行时或独立校验脚本，预算/负载模型完备性按模板与检查单人工评审，缺失工具与环境按 BLOCKED 处理。

## 边界

本 skill 只定义性能预算、负载模型、容量假设、瓶颈测量与同口径回归的方法与评审记录；测试用例编写、压测脚本执行与证据账本归 mv-testing-engineering，架构扩展与选型决策归 mv-architecture-design，运行期监控告警与巡检归 mv-reliability-engineering，压测环境部署归 mv-delivery-engineering，数据保护与授权范围归 mv-security-engineering。
