# 构建证据与交付说明模板

适用范围：镜像构建、Compose 编排变更与容器交付阻塞报告的证据记录模板；镜像身份契约真源为 [build-contract.md](build-contract.md)，部署契约真源为 [deployment-contract.md](deployment-contract.md)，证据清单与 BLOCKED 判据聚合见 [asset-and-evidence.md](asset-and-evidence.md)。优先级：用户任务约定 → 本模板 → 默认。占位符按实际替换；不适用项写「不适用」并写明依据。边界：本模板只承载记录结构，不新增契约判据，不代替脚本校验与收据生成。

## 1. 构建证据（镜像构建任务）
- 项目、模块与 APP：
- 模板身份：`.mv-template.json` template/revision（适用时）：
- 公共资产坐标与版本（引用 mv-engineering-governance references/enterprise-assets.md，标注候选/正式状态）：
- Git SHA 与构建输入状态（staged/unstaged/untracked/删除项范围）：
- 宿主构建命令、输出路径与显式退出码、结果标记行：
- 包名与 SHA-256：
- 上传目标（`FF_BUILD_TARGET`）与服务器侧 SHA-256 核对结果：
- 镜像 Tag（`IMAGE=`）与 Image ID（`IMAGE_ID=`）：
- 包清单位置与核对结论：
- 安全扫描：源码扫描命令、退出码、结果标记行；镜像扫描（`FF_REQUIRE_SECURITY_SCAN=1` 时）结果：
- 未验证风险与未执行项：

## 2. 编排证据（Compose 或 k8s 任务）
- 栈名与目录、namespace：
- 逐服务判定记录：端口调用方归属、探针手段与实测、数据卷形态、资源限额与日志轮转：
- 偏离项与行内注释位置：
- 凭据生成与落点（只记键名与注入方式，不记录值）：
- 机检命令、显式退出码、结果标记行：
  - `check_compose.py`：路径 / 退出码 / 结果标记行
  - `check_k8s.py`（适用时）：路径 / 退出码 / 结果标记行
- 部署后校验结果（当前入口关闭时写「未执行、入口 fail-closed」）：

## 3. 交付状态
- 结论：完成 / 失败已修复 / BLOCKED
- 未执行项与原因：
- BLOCKED 项、影响范围与解除条件：
- 生产授权与部署目标标识确认记录（适用时）：

边界：本模板只记录证据与状态；镜像身份与包校验判据以 [build-contract.md](build-contract.md) 为准，部署入口 fail-closed 与授权边界以 [deployment-contract.md](deployment-contract.md) 与本 skill 硬约束为准。
