---
name: mv-platform-engineering
description: 规划与建设应用运行所依赖的环境与共享平台时使用：环境分层与资源边界、服务器初始化标准化、网络与入口（DNS/TLS）、容器平台规划（如 k3s）、共享服务设施（数据库/缓存/消息/对象存储的多项目共用实例）、基础设施即代码与可回退变更。用户说开环境、搭服务器、建容器平台、配共享实例、环境规划即触发。SSH 密钥轮换、访问控制策略与凭据安全规范归 mv-security-engineering；本 skill 只按安全政策配置环境并引用凭据位置；应用镜像构建与部署编排归 mv-delivery-engineering；稳态监控告警与巡检归 mv-reliability-engineering。
---

# 平台工程

应用运行所依赖的基础设施与公共平台能力域：可复现、可隔离、可追溯的环境配置与共享设施。按真实环境需求装配，不以建设内部开发者平台为目的过度抽象。references 是方法、判据与模板真源，正文按参考清单路由读取对应文件作答。

## 适用与非适用

适用：环境分层与资源边界规划、环境清单/契约维护、服务器初始化标准化与验收、网络与入口基线（DNS、反向代理、TLS 证书、端口暴露）、容器平台规划（如 k3s 节点/命名空间/配额/入口）、共享设施（PostgreSQL、Redis、消息、对象存储）多项目隔离判据、基础设施即代码变更预览与回退验收。

不适用（归其他 skill）：

- 应用镜像构建、部署编排（Compose 与 K8s 映射）、发布与回滚执行归 mv-delivery-engineering；本 skill 提供环境与共享设施，两侧以部署目标契约衔接，且不开放生产操作。
- 环境内服务的稳态观测、告警、巡检、备份恢复演练归 mv-reliability-engineering。
- 凭据分级、密钥、轮换与访问安全政策归 mv-security-engineering；本 skill 按其政策配置环境并只记录凭据引用位置。
- 宿主本地开发工具链归 mv-toolchain-manager；本 skill 管远端环境与共享平台，不管开发机。
- 单个项目工程骨架初始化归 mv-project-bootstrap；跨项目共享的环境与设施归本域。

规则冲突优先级：用户明确需求 → 本规范 → 工具默认行为。

## 输入契约

开始环境规划或平台变更前取得并记录；缺项先向用户确认：

- 环境用途、环境清单（dev/test/staging/prod 归属）与生命周期：涉及项目、负责人、环境阶段、预期变更频率。
- 资源与拓扑需求：主机/集群规格、CPU/内存/磁盘/网络配额、要部署的组件与端口、域名与 TLS 需求、是否需要容器平台（容器平台方案先由项目选型/ADR 批准）。
- 访问与安全边界：运维访问方式与来源限制、暴露面要求、数据分类、共享设施隔离要求与凭据引用方式；凭据政策引用 mv-security-engineering，不接收明文凭据。
- 现状与约束：现有服务器/容器平台/共享设施清单、网络与 DNS 记录、已有 IaC/初始化脚本位置与版本、漂移情况。
- 授权与验证条件：非生产变更流程、生产变更的用户明确授权记录、验收可用的检查命令与工具（如编排机检脚本、防火墙/证书检查命令）。

缺失处理：目标环境、暴露面或生产授权缺失时只输出规划草案并标待确认，不对任何环境执行变更；凭据值不进入清单、记录或仓库；无法验证的项标明「未执行」或 BLOCKED，不声称就绪。

## 执行步骤

1. 读取 [references/platform-method.md](references/platform-method.md)，确定任务范围：环境分层与契约、服务器基线、网络入口、容器平台、共享设施隔离或 IaC 变更。
2. 建立/更新环境清单：按 [references/environment-inventory-template.md](references/environment-inventory-template.md) 登记环境总表、环境契约、主机/节点清单、共享设施隔离矩阵、入口与网络清单、依赖；先只读盘点现状，不先改配置。
3. 规划环境分层与资源边界：环境命名前缀、项目与环境隔离、资源配额、网络与端口暴露、数据资产与备份归属（备份执行交接 mv-reliability-engineering）；共享设施按 platform-method.md 的隔离判据逐项判定，Redis 按治理基线按项目与环境隔离不跨项目共享。
4. 服务器初始化：按 [references/server-baseline-checklist.md](references/server-baseline-checklist.md) 逐项落实并留证据（台账、非 root 账号、SSH 禁用口令与 root 登录、防火墙默认拒绝、内部端口不对公网、时间同步、日志轮转、容器运行时与权限、观测采集点登记）；初始化以版本化脚本或声明式配置承载。
5. 网络与入口基线：登记 DNS、代理/负载均衡、TLS 证书引用与续期负责人、端口转发；验证解析、证书有效期与链、放行与禁止两侧端口可达性、入口到后端健康；证书私钥不落清单与记录。
6. 共享设施隔离验收：按 platform-method.md 的矩阵检查每类设施（独立库/schema、最小权限角色、独立实例或 vhost、独立 bucket 与凭据、独立卷目录、网络隔离、资源限额），跨项目访问必须失败；隔离不达标列为阻断。
7. IaC 变更与回退：填写 [references/platform-change-template.md](references/platform-change-template.md)；变更前产生 plan/diff 并评审、记录授权、导出可回退配置；按非生产到生产顺序执行并记录退出码；回退按预先定义的触发条件与步骤执行并复跑验收；生产环境变更须由用户明确授权并通过项目变更流程，本 skill 不代替 mv-delivery-engineering 执行部署或生产运行操作，只产出计划、变更记录与验收证据。
8. 验收与交接：运行可用检查（项目 IaC 校验/语法检查；涉及 compose 或 k8s 清单时复用 `mv-delivery-engineering/scripts/check_compose.py` / `mv-delivery-engineering/scripts/check_k8s.py`；网络、证书、隔离检查命令），显式取退出码并记录结果标记行；更新环境清单；缺失工具或权限写 BLOCKED/未执行。

## 质量验收与阻断

完成条件：环境清单/契约字段齐备且与现状一致；环境分层与资源边界明确；服务器初始化检查单逐项有结果与证据；网络入口与 TLS 责任明确且验证通过；共享设施隔离矩阵逐项达标；IaC 变更具备 plan/diff、授权记录、回退步骤与验收证据；凭据仅引用不落明文；未执行与 BLOCKED 项如实登记。

阻断项（任一命中即 BLOCKED 或退回，不得宣称就绪）：

- 环境用途、边界、负责人或生产授权未确认；环境与项目隔离缺失或跨环境共用数据库/缓存实例/凭据。
- 防火墙默认放行入站、SSH 口令或 root 直接登录未关闭、数据库/缓存/消息/管理端口公网可达。
- 共享设施未按隔离判据配置（跨库/跨项目可访问、共享 Redis 实例、可写存储共用、bucket 公共读、超级用户角色）。
- 环境清单、IaC 源码、初始化脚本或变更记录出现明文凭据、私钥或令牌。
- IaC 变更无 plan/diff、无回退计划、未获生产授权即执行；部署/发布/回滚动作越过边界自行执行。
- 依赖检查失败未修复；编排机检（check_compose/check_k8s）失败或未执行/脚本缺失仍宣称通过；网络、证书或隔离验收未做却写成通过。

## 输出契约

- 环境清单与环境契约：按 [references/environment-inventory-template.md](references/environment-inventory-template.md) 填写的台账（环境总表、契约、主机/节点、共享设施隔离矩阵、入口/网络、依赖）。
- 服务器基线记录：按 [references/server-baseline-checklist.md](references/server-baseline-checklist.md) 填写的检查结果、阻断项与证据位置。
- 平台变更记录：按 [references/platform-change-template.md](references/platform-change-template.md) 填写的变更单（真源与预览、执行步骤、验收证据、回退计划、授权、未决项）。
- 验证证据：IaC/语法检查、编排机检命令与退出码/结果标记行、网络与证书检查、隔离验证结果；未执行/BLOCKED 清单。
- 交接物：环境入口与访问边界给 mv-delivery-engineering，观测与备份责任交接 mv-reliability-engineering，凭据存放位置引用给 mv-security-engineering。

## 参考清单

- [references/platform-method.md](references/platform-method.md) — 平台工程方法：环境分层与资源边界、服务器初始化基线、网络入口基线、容器平台规划、共享设施隔离判据、IaC 变更与回退验收、凭据引用边界
- [references/environment-inventory-template.md](references/environment-inventory-template.md) — 环境清单与环境契约记录模板（含主机、共享设施隔离矩阵、入口与依赖）
- [references/platform-change-template.md](references/platform-change-template.md) — 平台/IaC 变更与回退记录模板（预览、执行、验收、回退、授权）
- [references/server-baseline-checklist.md](references/server-baseline-checklist.md) — 服务器初始化基线检查单与验收字段
- 复用检查：`mv-delivery-engineering/scripts/check_compose.py` 与 `mv-delivery-engineering/scripts/check_k8s.py`（编排清单机检，判据与其条款同源）；本 skill 不内置新执行运行时，其余按模板与检查单人工评审，缺失工具/权限按 BLOCKED 处理。

## 边界

本 skill 只规划、初始化与验收环境及共享平台，不执行应用镜像构建、部署、发布或回滚；部署与编排执行归 mv-delivery-engineering，稳态观测告警巡检与备份恢复演练归 mv-reliability-engineering，凭据与访问安全政策归 mv-security-engineering，开发机工具链归 mv-toolchain-manager，单项目骨架初始化归 mv-project-bootstrap；不开放生产操作，生产变更需用户明确授权并按项目变更流程执行。
