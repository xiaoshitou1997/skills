# 公共资产身份与交付验证证据

适用范围：出包、镜像构建、交付说明与晋级判断时核对模板/公共资产来源及验证证据。优先级：交付契约真源 → 本规范。镜像身份、Tag 公式、Dockerfile 基线与包校验细则见 [build-contract.md](build-contract.md)；部署健康与回滚契约见 [deployment-contract.md](deployment-contract.md)；公共资产版本坐标与候选状态真源为 mv-engineering-governance 的 [enterprise-assets.md](../../mv-engineering-governance/references/enterprise-assets.md)，本文件不重复版本表。

## 资产与模板身份

- 项目模板身份取 `.mv-template.json` 的 `template` 与 `revision`；基线锁定取 `baseline.lock.json` 的资产坐标；出包记录须写明构建输入所依据的模板修订与公共资产精确版本。
- 公共资产未正式发行前标注**本地候选**，并经候选发行清单核对来源、版本与制品 SHA-256；不得宣称已从远端正式渠道可用。正式渠道状态以 enterprise-assets.md 与发行寄存器为准。
- 禁止在交付脚本或文档中写死本机绝对仓库路径；模板根、公共资产仓库地址与凭据由项目配置或环境变量提供（凭据仅经环境变量/Secret Store 注入，不入库、不打印）。
- 禁止复制公共运行时代码进业务项目或在交付模块内重实现既有 Foundation 能力；前端产物由锁文件与精确版本依赖生成。

## 交付验证证据清单

交付说明按本次变更适用项记录以下证据；每项含命令、执行时间、显式退出码与结果标记、报告路径、未执行原因：

| 检查 | 适用变更 | 判据 |
| --- | --- | --- |
| 后端工程检查 | Java 代码/依赖/资源 | `run_checks.py <项目根>` 零违例退出 0 |
| 前端检查 | React/TypeScript 前端 | 项目既有 lint/typecheck/build/test 退出 0 且有结果标记 |
| 设计令牌与组件消费 | 前端页面或设计资产 | `check_design_usage.py <前端根>` 零违例退出 0 |
| 接口与数据库契约 | 控制器、载体、迁移 | 契约检查零违例；已执行业务迁移未重编号 |
| 安全规则 | 认证、配置、依赖、构建分层 | 安全检查无新增阻断项，镜像不分层打包密钥/配置 |
| 文档与引用完整性 | Skill/模板/文档变更 | 对应校验器退出 0（如 `validate_bundle.py`、`doc_consistency.py`） |
| 构建与测试证据 | 所有交付 | 包名与 SHA-256、镜像 Tag 与 Image ID、单测/API/E2E 证据齐全 |
| 模板生成检查 | 新模板或模板修订 | 模板实例化干跑与应用退出码 0/2 语义符合，冲突不覆盖业务文件 |

- 必要工具缺失时标记 **BLOCKED**，不以警告或跳过视为通过；不得通过删除检查或降低安全要求换取 PASS。
- 未执行部署、回滚、状态查询时如实写明当前入口 fail-closed 阻塞，不宣称部署可用或已有新收据。
- 候选版本身份保留：不得覆盖、删除 P1 候选发行清单与已验证制品证据。

本文件只定义资产身份与证据聚合方式；详细构建/部署契约分别以 build-contract.md 与 deployment-contract.md 为准；可直接填写的记录模板见 [build-evidence-template.md](build-evidence-template.md)。
