---
name: mv-security-engineering
description: 做应用安全评审、威胁建模、数据分级与保护、凭据与供应链治理、安全测试规划时使用：识别信任边界与威胁、定认证授权原则、定敏感数据采集脱敏加密与保留、管密钥与依赖漏洞、设计安全测试与漏洞响应。用户说安全评审、威胁建模、做数据分级、定密钥轮换、处置依赖漏洞、规划安全测试即触发。具体认证授权代码归 mv-backend-engineering；为出包或交付镜像执行构建期漏洞扫描（Trivy 等）与门禁归 mv-delivery-engineering，不触发本 skill；本 skill 只在已发现漏洞的处置判据、依赖漏洞治理与安全评审判据时触发。
---

# 应用安全规范

面向 mv 团队自研应用的跨栈安全基线与评审：把安全要求放进设计、编码、构建、交付与运行各阶段。具体框架实现条款留在对应规范，本 skill 只做政策、判据与评审清单。references 是判据、登记表与清单的真源，正文各条是其速查快照——做威胁建模、数据分级、凭据治理、供应链处置或安全评审前，读对应文件对应节执行，不以快照条目替代全文，不一致以 reference 为准。

## 作用与优先级

这是**规范型 Skill**，跨切设计、实现、构建、交付与运维；在威胁建模、安全评审、数据保护、凭据治理、安全测试时引用。优先级：用户明确需求与项目合规要求 → 本规范 → 框架默认。

安全是默认要求，不是上线前补丁。涉及新入口、新数据流、新第三方集成、多租户或高敏数据的变更，先做威胁建模与安全评审，再进入实现。

## 职责与适用

适用：应用安全政策与基线、威胁建模与信任边界、数据分级与工程控制、凭据与密钥治理、依赖与供应链漏洞处置、安全评审清单、安全测试规划与漏洞响应口径。

不适用：后端认证、会话、RBAC、限流与审计等具体代码与配置归 mv-backend-engineering；前端 XSS/CSP、输入渲染与前端密钥边界归 mv-frontend-engineering；测试分层与用例组织归 mv-testing-engineering；镜像构建扫描执行、上传控制、生产部署授权与回滚归 mv-delivery-engineering；备份、告警与事故响应流程归 mv-reliability-engineering；依赖选型与版本基线、系统边界与架构决策归 mv-engineering-governance 与 mv-architecture-design；独立只读代码审查归 mv-code-review（其安全观察清单引用本 skill 真源）。本 skill 不替代法务合规结论、渗透测试执行或未经验证的运行时防护能力。

## 开始前确认

开始前确认：数据敏感级别与合规要求（行业、地域、等保/GDPR 等）、用户角色与外部暴露面、部署环境与信任边界、第三方集成与回调、可接受的风险与整改期限。未确认先问，不默认「内部系统无需安全」。

## 输入契约

必需要素：

1. 变更/系统范围与版本：系统或变更名称、提交/版本、涉及模块与服务、部署环境。
2. 数据与合规：数据清单或字段范围、敏感级别、行业/地域合规要求及其来源与确认状态、留存期限要求。
3. 角色与暴露面：用户角色、外部入口（Web/API/管理端/回调/文件上传/消息消费/定时任务）、租户模型。
4. 信任边界与集成：部署拓扑、网络边界、服务间调用、第三方集成与回调、身份提供方。
5. 既有证据与现状：现有配置、架构/接口文档、扫描与测试报告、已知漏洞与未关闭整改项、可选择的风险接受责任人与期限。
6. 授权边界：允许执行的测试环境与命令范围；生产测试、外部扫描、数据访问须明确授权。

缺失处理：合规要求、数据级别、信任边界或暴露面缺失时先向用户确认并列为待确认项，不把「内部系统无需安全」当默认；单个非阻塞信息缺失时记录假设并继续独立评审项；安全扫描工具、环境或测试账号缺失时把对应检查标未执行或 BLOCKED 并交接风险，不虚构通过；纯实现问题转交对应专业 Skill，不由本 Skill 直接改写代码。

## 执行步骤

1. **确认范围与输入**：固定评审或建模对象、版本、环境与数据范围，读取需求、设计、接口与部署配置；按上方输入契约列出缺失项与待确认项。
2. **威胁建模**：按 [威胁建模](references/threat-modeling.md) 画数据流并标注信任边界，识别资产与 STRIDE 威胁；每条威胁有控制措施或明确风险接受（责任人、期限、复核日期），按 [威胁模型模板](references/threat-model-template.md) 记录并回填 HLD/LLD 安全章节与 ADR。
3. **数据与凭据基线**：按 [数据分级与保护](references/data-protection.md) 与 [数据分级与保护清单模板](references/data-protection-template.md) 建立数据清单与工程控制；按 [凭据与密钥管理](references/credentials.md) 与 [凭据清单与轮换记录模板](references/credentials-template.md) 核对凭据注入、隔离、轮换与泄露处置；凭据不得明文进入仓库、日志或报告。
4. **供应链核对**：按 [依赖与供应链安全](references/supply-chain.md) 与 [供应链漏洞与例外登记模板](references/supply-chain-template.md) 核对依赖准入、扫描证据、漏洞处置、例外审批与构建链；依赖准入与版本基线引用 mv-engineering-governance，镜像构建扫描执行引用 mv-delivery-engineering。
5. **安全评审与测试**：上线前或重大变更按 [安全评审与安全测试](references/security-review.md) 逐项记录结果、依据、问题、整改、责任人与期限，按 [安全评审记录模板](references/security-review-template.md) 输出；认证授权、注入与输入、敏感信息、依赖与镜像、动态扫描与渗透测试按适用性执行并记录证据，未执行写「未执行」或「BLOCKED」。
6. **整改、复验与结论**：对不通过与未执行项登记处置、责任人、期限与复验方式；未确定责任人或期限标待确认；有不通过项时结论为不通过，有未执行或未完成整改时不得写通过，由项目有权负责人决定是否有条件通过并记录范围、原因与复核日期，未获决定时记录待决；整改后复测并更新证据。
7. **留痕与交接**：评审记录、威胁模型、数据清单、扫描与测试证据保存到项目既有评审位置（位置不存在先询问项目约定），不含凭据与敏感数据原文；把结论与未关闭事项交给发布流程与项目责任人。

## 关键规则

1. **威胁建模先行**：新系统、新入口、新数据流先画信任边界，按 STRIDE 或等价清单识别威胁；每条威胁有控制措施或明确的风险接受（责任人、期限）。
2. **默认拒绝与最小权限**：用户、服务、管理端都按最小权限授权；管理面与业务面分离，生产与开发凭据分离；服务间调用也要身份与鉴权，不以网络位置代替。
3. **认证**：多用户系统用户认证默认本地密码账号（用户表 + BCrypt 哈希 + 本地注册/登录/改密/找回全链），OIDC 联邦按项目需求加配（对接已确认 IdP，可并存）——OIDC 接入必须完整形态（登录、RP 登出、令牌生命周期、身份映射四项缺一按未完成处理）；admin/user 会话独立（IdP 独立客户端注册）；联邦加配时多因素与验证码登录一类认证因子按合规在 IdP 侧启用，自研后端不自建认证验证码（业务确认类验证码归业务后端，判据见 mv-backend-engineering 的 references/java-guide.md「验证码（OTP）」）。初始管理员凭据经环境变量注入（BCrypt/Argon2 慢散列哈希，登录失败不区分账号与密码），账号凭据一律不进迁移脚本与代码默认值；单管理员工具端与异人群双端管理面同一套 `admin_users` 种子机制（单管理员工具端仅种子这一个账号、不建权限表），同人群团队工具初始管理员落 `users` 表并授予域内角色——启动期初始化器按环境变量幂等 upsert。毕业判据：出现第二个真实操作者或权限需要分化即升级——同人群升团队工具（单身份域 `users` + 固定 `role` 枚举，权限需细分时同域 RBAC），异人群升双身份域（管理面 `admin_users` 准入，管理端 RBAC 需求明示再升；OIDC 联邦按需加配）。实现见 mv-backend-engineering 的 references/java-guide.md「认证与会话」。
4. **授权**：功能授权按身份域内角色或 RBAC 权限点判定（形态见 mv-backend-engineering java-guide「角色与权限」），权限点在入口层统一校验，前后端共用同一标识；对象级授权每次按资源归属校验（防 IDOR），不信任客户端传入的用户/租户 ID；前端隐藏不代替后端授权。
5. **数据分级**：按公开/内部/敏感/高敏分级；最小采集、展示脱敏、传输与存储加密、日志禁打、按角色授权；留存、删除与测试数据脱敏在方案阶段定。
6. **凭据治理**：凭据不进 Git、镜像、构建上下文、日志与错误信息；按环境隔离；运行时注入或 secrets manager；定期轮换，泄露立即轮换并排查使用记录。
7. **输入与输出**：服务端校验所有外部输入；SQL 参数化；输出按上下文编码；文件上传限制类型/大小/存储位置；评估 SSRF、XXE、反序列化、命令注入；前端 XSS/CSP 细则归 mv-frontend-engineering。
8. **依赖与供应链**：新依赖过 mv-engineering-governance 评估；lockfile 锁版本；源码、依赖与镜像扫描进 CI（构建期镜像扫描执行与门禁归 mv-delivery-engineering）；扫描缺失与漏洞按供应链参考的处置表记录、评估及交接，未执行不算通过。
9. **安全测试**：认证、越权、对象级授权、租户隔离、注入、敏感信息泄露是必测项；SAST/DAST/依赖与镜像扫描按项目执行；渗透测试按合规与风险安排；测试证据如实记录。
10. **日志与审计**：登录、授权失败、敏感操作、管理操作留审计；日志不含密码、令牌与完整敏感数据；审计日志防篡改并按合规留存；时间同步。
11. **失败安全**：认证、授权、校验失败默认拒绝，不降级到宽松路径；异常不泄露堆栈、SQL 与内部地址；登录与关键接口有限流与防爆破。
12. **漏洞响应**：按严重级别定修复窗口；修复后复测；不能按窗口修复的记录补偿控制与复核日期；安全事件按 mv-reliability-engineering 的事故响应执行，复盘文档格式归 mv-technical-documentation。
13. **合规边界**：本 skill 只给工程控制；合规结论、数据出境、保留期限由项目与法务确认，不把工程措施写成合规承诺。
14. **评审留痕**：上线前按 [安全评审与安全测试](references/security-review.md) 逐项记录结果、证据、整改与结论；新增入口、数据流或第三方集成时更新威胁模型与数据清单。

## 确定性工具

本 Skill 不另造扫描器；确定性检查复用既有入口与执行所有者：

- 后端机检：`python3 mv-backend-engineering/scripts/backend-checks/run_checks.py <项目根>`，其中依赖闸、环境占位符与凭据字面、配置断言等资源扫描模块按该机检 README 与模块源码判据执行；零违例退出 0，违例非零。
- 前端机检：`python3 mv-backend-engineering/scripts/backend-checks/check_frontend.py <前端根>`，覆盖前端密钥边界与环境变量引用等模块判据（以该脚本输出为准）。
- 暂存区审计：`python3 mv-git-publisher/scripts/stage_audit.py`，只读检查暂存区敏感路径与疑似凭据并输出疑似项，存在疑似项时非零退出；提交前流程归 mv-git-publisher。
- 交付侧安全扫描与镜像扫描执行：执行器与命令形态归 mv-delivery-engineering（该 skill 的 scripts/ 与文档为准）；本 Skill 只保留扫描判据、处置窗口与例外登记，不宣称未读取或未执行的扫描结果。

任一工具缺失、无法联网、运行时不可用或返回非零时，如实记录「未执行」或「BLOCKED」、退出码与影响范围，不把警告、跳过或口头说明记为通过；扫描结果只覆盖其实际检测项，不据此宣称系统不存在未检测漏洞。

## 输出契约

安全产出：威胁模型与威胁登记表（按 [威胁模型模板](references/threat-model-template.md)）、数据分级清单（按 [数据分级与保护清单模板](references/data-protection-template.md)）、凭据清单与轮换/泄露处置记录（按 [凭据清单与轮换记录模板](references/credentials-template.md)）、供应链扫描证据/漏洞处置/例外登记（按 [供应链漏洞与例外登记模板](references/supply-chain-template.md)）、安全评审记录（按 [安全评审记录模板](references/security-review-template.md)，含结论通过/有条件通过/不通过/待决、整改项、责任人、期限）、安全测试与扫描证据、未处置风险与接受理由。状态取值只用通过 / 不通过 / 未执行 / 不适用 / BLOCKED；未执行的检查明确写「未执行」，被阻塞项写「BLOCKED」，未确定责任人或期限标待确认，不虚构通过。

## 质量验收与阻断

完成条件：输入范围与数据级别已记录；涉及新入口/数据流/第三方集成时威胁模型已更新且每条威胁有控制或风险接受；数据清单、凭据清单与供应链登记表按需齐备；评审清单逐项有结果与依据（不适用写原因、未执行写阻塞）；安全问题有编号、整改、责任人、期限与复验；结论与结果一致；未执行项与剩余风险已交接。

失败条件：评审结论写通过但存在不通过项、未执行项或未完成整改；凭据或敏感数据原文进入报告、日志或仓库；已执行扫描返回非零却被记为通过；未执行扫描以口头说明代替；未经验证的能力被写成已生效；缺威胁控制或风险接受记录；严重级别或风险接受责任人与期限缺失。任一命中即判定安全验收未通过。

阻断条件：缺少数据敏感级别、合规要求、暴露面或信任边界等关键输入；必需扫描工具、测试环境、账号或执行权限缺失；存在未修复的 Critical 或项目策略规定的阻断级 High 漏洞且无已批准处置。命中时标 BLOCKED 或未执行，不弱化 fail-closed 与凭据边界，不宣称通过；警告与跳过不算通过，由项目发布责任人对剩余风险作决定。

## 工件模板

- [references/threat-model-template.md](references/threat-model-template.md) — 数据流与信任边界、资产清单、威胁登记与评审结论。
- [references/security-review-template.md](references/security-review-template.md) — 安全评审清单核对、安全测试、问题整改与结论记录。
- [references/data-protection-template.md](references/data-protection-template.md) — 数据清单、日志/测试/导出核对与删除留存验证。
- [references/credentials-template.md](references/credentials-template.md) — 凭据清单、轮换记录与泄露处置记录。
- [references/supply-chain-template.md](references/supply-chain-template.md) — 扫描证据、漏洞处置表、例外记录与构建链核对。

## 边界

本 Skill 是应用安全政策、判据、登记表与评审清单的唯一真源。认证、会话、RBAC 的具体代码与配置归 mv-backend-engineering；前端 XSS/CSP、输入渲染与前端密钥边界归 mv-frontend-engineering；测试分层与用例组织归 mv-testing-engineering；镜像构建扫描与上传控制、生产部署授权与回滚归 mv-delivery-engineering；备份、告警与事故响应流程归 mv-reliability-engineering；依赖选型与版本升级、系统边界与架构决策归 mv-engineering-governance 与 mv-architecture-design；mv-code-review 仅执行审查观察清单并引用本 Skill 判据；跨专业业务开发由 mv-application-development 按需组合安全评审。

## 参考

参考文件是判据与清单真源，正文条目指针是读文路由——评审与建模动作执行前按涉及主题读对应文件对应节作答。

- [references/threat-modeling.md](references/threat-modeling.md)：信任边界、STRIDE 清单与威胁登记表。
- [references/data-protection.md](references/data-protection.md)：数据分级、脱敏、加密、留存删除与审计。
- [references/credentials.md](references/credentials.md)：凭据生成、注入、轮换与泄露处置。
- [references/supply-chain.md](references/supply-chain.md)：依赖引入、漏洞扫描、处置窗口与构建链。
- [references/security-review.md](references/security-review.md)：上线前评审清单与安全测试矩阵。
- 工件模板清单见「工件模板」节，字段与本 skill 参考判据同源。
