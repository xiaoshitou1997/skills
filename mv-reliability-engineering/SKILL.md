---
name: mv-reliability-engineering
description: 应用交付后的稳态运维时使用：定日志采集与轮转策略、暴露运行指标（Actuator/Micrometer）、设告警判据、定数据库与数据卷备份恢复策略、安排镜像与依赖老化重扫、例行巡检、生产事故响应与复盘，或排查运行期劣化。部署、晋级、回滚动作与镜像构建归 mv-delivery-engineering。
---

# 稳态运维规范

面向 mv 团队交付后应用的持续运维：观测、备份、巡检与老化治理的团队基线。单次部署与版本晋级动作、平台级监控产品选型不归本 skill。references 是做法、流程与记录模板真源，正文各条是速查快照——执行运维动作前按涉及主题读对应文件对应节，不以快照条目替代全文，不一致以 reference 为准。

## 作用与优先级

这是**规范型 Skill**，在部署完成后的运行期引用；不执行部署与回滚、不重新构建镜像（归 mv-delivery-engineering）。优先级：用户明确需求与项目既定运维约定 → 本规范 → 生态默认。

## 输入契约

开始前确认目标环境、应用清单与数据资产（数据库卷、对象存储桶、`~/.mv/` 状态目录）、现有观测手段（日志去向、指标暴露与否、既有告警）、访问方式与授权、现有运行手册与维护窗口。未确认先问，不默认对生产环境执行变更。缺失处理：

- 目标环境（dev/prod）或应用清单未确认时不执行备份、巡检或配置变更，只输出待确认项。
- 数据资产与 RPO/RTO 未确认时备份方案只出草案并标「待确认」，不声称满足恢复目标。
- 生产环境访问或变更未经用户授权时只做只读检查或计划，不执行写操作；凭据与密钥不写入记录，只记引用位置。
- 观测或检查工具（docker、ssh、备份/恢复工具、Trivy 等）缺失或不可用时如实记录 BLOCKED/未执行，不虚构结果。

## 关键规则

1. 日志基线：容器化应用日志走 stdout 由编排侧采集（`compose logs` 可回溯）；容器日志驱动配置大小与份数限额，需跨容器生命周期保留时增加持久采集，配置判据见 mv-delivery-engineering；应用侧落盘文件必须配轮转策略（按大小与时间双触发），单文件不无界增长。
2. 指标暴露：Spring Boot 应用暴露 Micrometer 指标（`/actuator/prometheus`），最小指标集为 JVM 内存与 GC、HTTP 请求量与耗时分布、数据库连接池活跃数、消息队列积压、跨边界接口监控两族计数（出站与入站，判据见 mv-backend-engineering java-guide「外部调用与外部数据」）；暴露端点不公网开放。
3. 告警判据最小集：readiness 持续 not ready 超过就绪超时、磁盘水位超 80%、备份任务失败、error 日志速率突增（告警用实时基线，项目未定阈值时先按近 1 小时均值的 10 倍；例行巡检用昨日基线对比，见 [references/ops-playbook.md](references/ops-playbook.md)「巡检清单」）；每条告警有对应处置动作，不设无人消费的告警。
4. 备份基线：按数据资产确认 RPO（允许的数据损失窗口）与 RTO（恢复时间目标），据此选择逻辑备份、数据库一致性快照、连续归档或组合方案，明确周期与恢复依赖；运行中直接复制数据卷不视为一致性备份。备份留存多份且至少一份在目标机之外；恢复演练验证业务数据与实际恢复耗时。无持久化的缓存组件不在备份范围：Redis 按基线不开启持久化，其数据可丢弃、回源重建，为缓存配置备份是无效负担。
5. `~/.mv/` 运行时状态按实际落点备份：构建服务器的包与构建记录、部署服务器的版本与发布记录、执行部署工作机的 dev 晋级收据分别登记。工作机更换或团队交接时验证收据可受控恢复，不把目标机备份当作已覆盖工作机证据。
6. 老化治理：镜像与基础镜像定期重扫（Trivy），HIGH/CRITICAL 新增漏洞安排升级窗口；依赖漏洞响应走 mv-engineering-governance 升级流程。
7. 巡检节奏：dev 环境随发布巡检，prod 环境固定周期巡检（健康端点、磁盘、备份完成状态、容器重启次数）；巡检结果记录在案，异常按告警判据升级。
8. 观测变更与业务变更同样最小化：调整日志级别、指标暴露面、告警阈值先在 dev 验证，prod 变更留记录。
9. 事故响应：按影响分级启动，先止损后定位；应用版本回滚与部署失败恢复归 mv-delivery-engineering，数据恢复按本规范的备份流程执行，安全事件与 mv-security-engineering 联动；复盘文档格式归 mv-technical-documentation，复盘结论回填巡检与告警判据。

## 执行步骤

1. 确认输入契约并判定任务类型：观测/日志基线、备份与恢复演练、例行巡检、告警处置、老化重扫、事故响应、运行期劣化排查。
2. 按任务读取 references：[references/ops-playbook.md](references/ops-playbook.md) 查日志轮转、指标暴露、备份恢复与巡检做法；事故按 [references/incident-response.md](references/incident-response.md)；所有记录按 [references/ops-record-templates.md](references/ops-record-templates.md) 填写。
3. 观测与告警基线：落实日志轮转与持久采集、指标暴露最小集、告警判据与处置动作；暴露端点不公网开放；涉及 compose 编排的健康探针、资源限额、日志轮转与 restart 判据时，复用 `mv-delivery-engineering/scripts/check_compose.py`（判据与其 healthcheck-probes、resources-logging 条款同源）并记录退出码与结果标记行。
4. 备份与恢复演练：按数据资产与 RPO/RTO 确定备份类型与周期；PostgreSQL 备份按 ops-playbook 的 `pg_dump -Fc` + `pg_restore --list` 两步验证，全部成功后原子重命名正式备份；失败保留记录并告警；异地副本同步失败按备份失败告警；按周期在隔离环境执行恢复演练（库可启动、核心表行数、关键业务记录抽查），记录恢复点、数据损失窗口与耗时。
5. 巡检：按巡检清单逐项核对健康端点、容器状态与重启、磁盘水位、备份与异地同步、error 日志速率、证书与镜像老化；异常按告警判据升级，记录负责人、下一步与期限。
6. 告警处置与事故响应：告警记录判据来源、级别、时间线与处置结果；事故按 incident-response.md 分级、分工、止损、保留证据并建立沟通节奏；应用回滚动作与门禁归 mv-delivery-engineering，数据恢复按备份流程，安全事件联动 mv-security-engineering；回归交接与证据按 incident-response.md。
7. 老化重扫：对镜像与基础镜像执行 Trivy 扫描，记录新增 HIGH/CRITICAL 与升级窗口；依赖升级走 mv-engineering-governance。
8. 记录与交接：按 ops-record-templates.md 产出对应记录并归档证据；交接与回滚/恢复后独立核对实际容器镜像、配置、readiness 与外部依赖，无法确认项标待确认并按事故流程跟踪；未执行项写「未执行」或 BLOCKED。

## 质量验收与阻断

完成条件：目标环境、应用清单与数据资产已确认；观测与告警项有处置负责人与动作；备份按方案周期完成且归档可读性检查通过，恢复演练按规定周期实际执行并有验证结果；巡检/告警/老化/事故记录字段齐备且有证据位置；观测或运行期变更先在 dev 验证且生产留记录；未执行/BLOCKED 项登记清楚。

阻断项（任一命中即 BLOCKED 或退回，不得宣称通过或可恢复）：

- 目标环境、数据资产归属或生产变更授权未确认即执行变更；生产观测/配置变更无 dev 验证或无记录。
- 备份临时文件未验证就视为正式备份；归档检查失败未告警；备份/异地同步失败未按告警处理；未实际执行恢复演练却声称满足 RPO/RTO；运行中直接复制数据卷当一致性备份。
- 告警无对应处置动作或无人消费；readiness 持续 not ready、磁盘水位超限、备份失败等命中判据未升级处置。
- 指标暴露端点公网开放或日志单文件无轮转；巡检/备份/演练/事故记录漏项或伪造结果；缺失工具、权限或环境却写成通过；未执行项未标注「未执行」/BLOCKED。
- 事故处置违背边界：自行执行应用版本回滚/部署或镜像构建、绕过安全事件联动、记录含口令/令牌/私钥或展开后的敏感配置；复盘缺少事实时间线或改进项无责任人与期限。
- 复用的 compose 健康检查/限额/日志轮转机检失败未修复，或脚本缺失/未执行仍宣称通过。

## 输出契约

运维产出按 [references/ops-record-templates.md](references/ops-record-templates.md) 记录：

- 巡检记录：时间、环境、应用与目标、检查项、判据、实际结果、状态（通过/失败/未执行/BLOCKED）、证据位置、异常升级与后续动作。
- 备份与恢复演练记录：数据资产、备份类型与周期、本次备份与恢复点、导出与 `pg_restore --list` 结果、归档大小/校验、异地副本、留存份数、隔离环境演练耗时、数据损失窗口、RPO/RTO 对照与改进项。
- 告警处置记录：判据与来源、级别、受影响范围、时间线、动作与结果、当前状态、根因或待确认、关联事故/变更。
- 老化重扫记录：扫描范围、工具与漏洞库版本、新增漏洞分级、处置窗口与负责人、证据位置。
- 事故记录：编号与分级、开始/发现/恢复时间、影响范围、发现方式、角色、时间线、止损动作、根因结论或待确认项、证据位置、复盘链接、改进项、回归交接。
- 运行期变更记录（如发生）：变更内容与原因、dev 验证证据、生产执行与授权、回退方式与结果。

未执行的检查如实写「未执行」，缺失工具/环境写 BLOCKED；记录不写秘密。

## 参考

参考文件是做法与流程真源，正文条目指针是读文路由——动作执行前按涉及主题读对应文件对应节作答。

- [references/ops-playbook.md](references/ops-playbook.md) — 日志轮转、指标暴露、备份与恢复演练、巡检清单的具体做法；记录字段见 ops-record-templates
- [references/incident-response.md](references/incident-response.md) — 事故分级、角色、沟通、时间线与复盘、修复与回归交接要求
- [references/ops-record-templates.md](references/ops-record-templates.md) — 巡检、备份与恢复演练、告警处置、老化重扫、事故与运行期变更记录模板
- 复用检查与真源：`mv-delivery-engineering/scripts/check_compose.py` / `mv-delivery-engineering/scripts/check_k8s.py`（编排健康检查、限额、日志轮转、探针判据）与 references/healthcheck-probes.md、references/configuration.md（`FF_HEALTH_URL`）；应用健康端点与日志配置规范归 mv-backend-engineering。

## 边界

部署、晋级、回滚与失败自动恢复、镜像构建期安全扫描归 mv-delivery-engineering；依赖升级决策归 mv-engineering-governance；安全事件的分级、数据保护与漏洞响应归 mv-security-engineering；监控平台与告警通道的产品选型按项目走 mv-engineering-governance 选型流程；复盘文档格式归 mv-technical-documentation。应用回滚不回滚数据库与外部副作用，数据恢复经备份流程；本 skill 不执行应用回滚或镜像构建，生产变更需用户确认或授权。
