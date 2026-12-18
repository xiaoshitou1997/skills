# 暂存审计、检查脚本与安全边界

适用于发布模式下暂存分组、提交前审查与 PR 质量/安全检查，说明本 skill 四个脚本的实际用法、退出语义与边界。优先级：用户明确需求 → SKILL.md 发布纪律 → 本文脚本说明 → 项目已有配置。本文不授权外部推送或创建 PR。

## 脚本清单与行为

| 脚本 | 用法 | 实际行为与退出码 |
| --- | --- | --- |
| `scripts/pr.sh` | `bash "${SKILL_ROOT}/scripts/pr.sh" create <base> <title> <body.md>`；`checks`；`view` | 需已安装并认证 `gh`（缺 `gh`、非 Git 仓库、未认证退出 3）；`create` 要求 4 个参数、base 分支名正则 `^[a-zA-Z0-9._/-]+$`、body 文件非空、非 detached HEAD、工作树干净、已配置 upstream，然后调用 `gh pr create --base --head --title --body-file`；`checks` 调用 `gh pr checks`；`view` 输出编号/标题/URL/状态/目标分支/源分支 JSON；参数错误退出 2。不自动 push、不 force push |
| `scripts/stage_audit.py` | `python3 "${SKILL_ROOT}/scripts/stage_audit.py"` | 只读审计已暂存索引，不修改暂存区；检查危险路径（`.env*`、密钥/证书文件、`credentials*`、`*secrets*`）、疑似 secret 内容（私钥头、AWS secret、gh token、api_key/secret/password/token 赋值等）、大于 5,000,000 字节的暂存文件；无暂存文件也计为发现；有发现输出 `WARNING:` 并退出 1，无发现退出 0，读取或 Git 调用失败退出 2 |
| `scripts/quality-check.sh` | `bash "${SKILL_ROOT}/scripts/quality-check.sh" quick|full` | 项目感知检查，不隐式安装依赖：Node 项目按 lockfile 选 pnpm/yarn/npm，依次运行 package.json 中配置的 `lint`、`typecheck`（full 另含 `test`、`build`）；Maven 项目 quick 执行 `./mvnw` 或 `mvn -B -q -DskipTests compile`，full 执行 `verify`；Gradle 项目 quick 执行 `classes`，full 执行 `check`。参数非法退出 2；缺少 Python、lockfile、包管理器、构建工具、无配置的 Node 质量脚本或不支持的项目类型退出 3（不是通过） |
| `scripts/security-scan.sh` | `bash "${SKILL_ROOT}/scripts/security-scan.sh" source [path]`；`image <image>`；`image-tar <tar>` | `source` 调用 `gitleaks dir <target> --redact --exit-code 1`（要求 gitleaks ≥ 8.19，只扫工作区文件，不扫 Git 历史）；`image`/`image-tar` 调用 `trivy image --exit-code 1 --severity HIGH,CRITICAL --no-progress`（tar 模式加 `--input`）。工具缺失时：`FF_REQUIRE_SECURITY_SCAN=1` 退出 3（门禁失败），否则输出 `SKIP: ... (not a security pass)` 并退出 0；参数非法退出 2 |

## 暂存审计流程

1. 暂存前记录意图清单：每组写明业务目的、文件/hunk 范围、type、关联测试与依赖顺序；用 `git status --short --branch` 与 `git diff --stat`、`git diff --cached --stat` 核对；untracked 文件与上游关系同时记录。
2. 逐组用 `git add -- <explicit paths>` 暂存；同文件多组修改用 `git add -p` 或经审查并 `git apply --cached --check` 的 patch；不执行 `git add .`、`git add -A`、`git commit -am`。
3. 逐组审查：`git diff --cached --check`、`git diff --cached --name-status`、`git diff --cached --` 逐行确认只属于当前组；再运行 `stage_audit.py`。
4. `stage_audit.py` 退出码 0 仅表示未命中规则；退出码 1（含无暂存文件）必须逐条核对 WARNING：疑似敏感路径或 secret 即停止本组提交并报告，不改 `.gitignore` 隐藏秘密；大文件确认是否应入 Git。退出码 2 记 BLOCKED，不跳过审计。
5. 夹带检查：staged 内容对照本次意图清单；push 前 `git log --oneline @{u}..HEAD` 对照本批提交清单；发现意图外文件或非本批提交即停止该动作，列出差异交用户决定带上或排除。
6. 验证与提交：按涉及代码运行项目已有且可用的轻量检查；`quality-check.sh` 退出码 3 或任意检查非零退出即停止本组提交并报告；失败命令不得被管道末端成功掩盖。
7. 提交后核对 HEAD SHA 与工作区剩余改动；保留的未提交内容逐项写入汇报。

## 质量与安全检查边界

- 缺少 `gh`、`gitleaks`、`trivy`、项目包管理器或构建工具时，相关检查结果记为缺失或 BLOCKED，不写成通过；`SKIP:` 输出明确不是安全通过，必须如实报告未执行。
- `quality-check.sh` 仅执行项目已配置脚本，不隐式安装依赖、不全量生成配置；无配置脚本的项目返回退出码 3，不冒充检查通过。
- `security-scan.sh source` 只扫工作区文件，不证明 Git 历史无泄漏；历史泄漏另按 mv-security-engineering 的全量扫描处置。跨栈安全政策与供应链处置见 mv-security-engineering，本 skill 只做提交前 secret 检查与镜像本地扫描入口。
- 仓库保护、CODEOWNERS、PR 审查与 CI 由 Git 平台管理；本 skill 不安装自动 Hook。

## 外部动作授权边界

- **commit、push、创建 PR 是三个独立授权动作**：每个动作以用户明确请求为授权范围；「提交」停在本地 commit，「提交并推送」依次完成两个动作，创建 PR 需明确请求且本身包含普通 push 的确认步骤，但仍不自动 push 未授权的分支。
- 未获授权的 push、PR 创建、force push、改写历史或大幅重置一律不执行；`pr.sh` 与 `security-scan.sh image*` 等写外部/调用平台的命令只在授权范围内执行。
- 多仓库各自分别完成事务，不自动批量 push 不相干仓库。

## 边界

本文只说明本 skill 脚本的实际行为、暂存审计与安全边界；发布工作流的完整纪律、同步顺序、新仓库规则与 PR 工作流以 SKILL.md 为唯一真源，安全政策归 mv-security-engineering。
