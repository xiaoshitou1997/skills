---
name: mv-git-publisher
description: 用户要求提交、推送代码（两个动作可分开执行，各自先 pull --rebase）、拆分原子 commit、创建 PR、查看 PR 检查结果，或仅起草、修改、评审 commit message 与 PR 标题/描述等 Git 短文本时使用。发布模式按独立逻辑变更精细暂存并审查最终 staged diff；短文本模式只输出文稿或评审意见，不暂存、commit、push 或创建 PR。仅解释 Git 概念无需加载完整发布流程，PRD/HLD/README 等工程文档归 mv-technical-documentation；把提交约定或工程规范沉淀进仓库归 mv-engineering-governance 或 mv-technical-documentation，仅出现“提交约定”不触发本 skill。
allowed-tools: Bash(git status:*) Bash(git diff:*) Bash(git log:*) Bash(git show:*)
---

# Git 发布

本 skill 面向团队内跨项目复用；以下已确认的团队规则是默认基线，不因其他团队采用不同工作流而降为可选项。

从加载的 SKILL.md 定位实际 skill 目录并赋给 `SKILL_ROOT`；此变量不保证由 agent 设置。保持用户仓库为工作目录，路径加引号。下文 Python 命令需使用本机可用的 Python 3 解释器。

## 职责定位

适用：提交、推送、将变更拆分为原子 commit、创建/查看 GitHub PR 与检查结果，以及仅起草、修改、评审 commit message 或 PR 标题/描述等 Git 短文本。

不适用：仅解释 Git 概念；工程文档正文与结构；发布包/镜像构建与部署；跨栈安全扫描政策与漏洞处置；Git 平台仓库保护与审批配置。

## 触发契约

frontmatter 的 `description` 是路由唯一真源。任务进入两种模式：用户要求提交、推送、创建 PR 或查看检查结果进入发布模式（按请求范围执行到对应动作）；用户仅要求起草、修改、评审 commit/PR 短文本进入短文本模式（只输出文稿或评审意见，不暂存、commit、push 或创建 PR）。仅解释 Git 概念不加载完整流程；工程文档归 mv-technical-documentation，安全政策归 mv-security-engineering，构建部署归 mv-delivery-engineering。

## 输入契约

| 模式 / 任务 | 必需输入 | 缺失处理 |
| --- | --- | --- |
| 短文本模式 | 文本对应的变更范围与依据（已暂存时优先最终 staged diff；PR 用相对目标分支的全部提交与 diff；无 diff 时为用户提供材料） | 证据范围不明确时先说明范围并以现有材料起草；不把计划写成已完成，不虚构验证结果 |
| 提交 | 仓库与分支状态、待提交变更的意图清单或分组范围、明确提交授权、项目质量命令（可无） | 无明确提交授权即停止在只读检查；暂存内容意图不明时列出差异询问用户；树脏无法同步时停止 |
| 推送 | 明确推送授权、当前分支与已确认 upstream/远端目标 | upstream 缺失时先确认远端与分支；不猜测 remote/branch；远端不明或含非本批提交时停止 |
| 创建 PR | 明确创建请求、目标分支（用户指定或项目发布约定）、相对目标分支的提交与 diff、标题与已填写的描述文稿 | 目标分支不能唯一确定时询问用户；工作区不干净或 upstream 未设置时 `pr.sh` 拒绝；描述文件为空拒绝创建 |
| PR 检查 / 质量检查 | 当前 PR、项目已有检查脚本与可用工具 | 工具缺失或项目未配置检查时记缺失/BLOCKED，不写成通过 |

前置：确认所在仓库与分支（含单仓库父目录、多仓库目录、嵌套 Git、子模块），不跨仓库混提交。

## 不可违反的原则

**一次提交 = 一个逻辑完整、语义独立且可单独 revert 的 change set。** 相同 `feat` 类型不代表同一个 Feature；同一 Feature 的 Controller、Service、DAO、测试、文档可以归为一个提交。

1. 禁止 `git add .`、`git add -A`、`git commit -am` 扫荡所有修改。
2. 不擅自清空或重置已有暂存区。
3. 禁止 `git reset --hard`、`git clean -fd`、强制推送、`--no-verify` 跳过 Git hooks。
4. 提交描述以当前最终 staged diff 为事实依据；聊天记录只用于理解意图，不能代替实际变更审查。
5. 已有暂存内容时，先识别是谁暂存的、属于哪个逻辑变更集；未经允许不混入别的变更。精细分组只在主树内用临时 index 完成，原始 index 状态必须不丢失。
6. 每次操作前确认所在仓库/分支；尤其注意单仓库父目录、多仓库目录、嵌套 Git、子模块。不得跨仓库混提交。
7. 暂存状态不表示改动归属，IDE 或其他会话可能自动暂存。同一变更存在暂存版与工作区差异时同时审查 HEAD→index 和 index→工作区差异；`AM` 等状态意味着暂存版与最终文件不同。
8. **commit 与 push 是两个可分开执行的动作，各自开始前都先完成 `pull --rebase`。** 同步失败、冲突未解决或 rebase/merge 未结束时停止该动作，不先 commit 再补同步。冲突解决不了时停止并交由用户处理，呈现两侧差异，不强行自动取舍。
9. **每个动作都从主树 `pull --rebase` 开始：commit 前 pull --rebase → 显式路径原子 commit；push 前重新 pull --rebase → push。全程只有一颗 worktree。** 不另开侧 worktree 提交后直推 SHA：那样远端指针前移而本地分支指针与工作树文件未跟随，表现为「已推送但暂存区还在」，此后基于本地 HEAD 的 diff、状态判断与回滚都指向错误基线。同步成功后确需临时索引时在主树内使用；树脏导致同步失败时停止，不以本地提交绕过同步。
10. **保持线性提交历史，禁止生成 merge commit。** 远端同步使用 rebase，不用 merge commit 解决分支分歧。
11. **commit message 只写不换行的一句话，概括本次实际特性或变更目的。** 不追加正文、尾注、署名或与变更目的无关的过程信息；验证结果和交付细节在交付说明或 PR 描述中记录。AI 参与的 PR 按项目及工具要求在 PR 描述中标注归属。
12. **commit 或 push 前必须核对有没有夹带：staged 内容对照本次意图清单、待推范围（`git log --oneline @{u}..HEAD`）对照本批提交清单。发现意图外文件或非本批提交（早前遗留、其他会话残留）即停止该动作，列出差异询问用户——由用户决定带上还是排除，不自行取舍，不默认一并带上。**

## 执行步骤

1. 状态检查：`git status --short --branch`、`git diff --stat`、`git diff --cached --stat`、`git log -5 --oneline`。查看 untracked 文件与分支上游关系。
2. 远端同步：按下文「远端同步与中间态」在主树内先 pull、解决冲突，再审查同步后的 diff。commit 与 push 各自先走这一步；每组 commit 前均完成第 1 步检查。
3. 形成 change-set 计划：每组写明**业务目的、文件/hunk 范围、type、关联测试、依赖顺序**。文件可能重叠，需要部分 hunk staging；用户已指定特性范围时不扩展到无关修改。
4. 按依赖顺序逐组 `git add -- <explicit paths>`。同文件有多组修改时，交互式终端可用 `git add -p`；无人值守工具使用经过审查的 patch，`git apply --cached --check` 验证后再暂存。工作树脏到无法正常暂存时改走下文「树脏时的原地提交」。保留原始 index，审查最终暂存差异，不猜测修改边界。
5. 逐组暂存审查：`git diff --cached --check`、`git diff --cached --name-status`、`git diff --cached --`，确认暂存内容**只**属于当前组；出现本次意图之外的内容即停止本组提交，列出差异询问用户带上或排除。可运行 `python3 "${SKILL_ROOT}/scripts/stage_audit.py"` 检查常见 secret/大文件风险。
6. 按涉及代码运行项目已有且可用的轻量检查（lint / typecheck / targeted tests）。没有配置的检查不虚构成功；失败时停止本组提交并报告。
7. 提交信息只用一行概括本组 staged diff 对应的实际特性或变更目的，统一用中文 Conventional Commits 格式：`<type>(<scope>): <概括>`，例如 `feat(auth): 增加短信登录验证码校验`；type 按变更性质选 `feat`/`fix`/`refactor`/`docs`/`chore`/`test`，scope 用模块或域词。用户明确指定语言或格式时按用户指定执行。不追加与变更目的无关的过程信息或尾注。
8. `git commit -m '...'` 后再次查看状态及 SHA。
9. **commit 与 push 是两个独立动作，用户要求到哪步就做到哪步**：「提交」停在本地 commit；「推送」单独要求时也先完成 pull --rebase 再 push；「提交并推送」则依次连续完成两个动作。push 前重新执行第 2 步的 pull --rebase，即使刚提交完——远端可能已在此窗口前进；推送范围核对 `git log --oneline @{u}..HEAD` 对照本批提交清单，出现非本批提交即停止推送并询问用户一并推或仅推本批；push 被拒（非快进）说明 pull 之后窗口内远端又前进，本地提交无损，`git pull --rebase` 恢复后重试 push。上游缺失时先确认远端与分支再设置；推送失败如实报告，任何情况下不重试 `--force`。
10. 汇报每组提交的 hash、type、变更目的、检查情况、push 结果，以及明确保留的未提交内容。

## 同文件不同 Feature

按 hunk 临时 staged 后审查 `git diff --cached`，测试通过才提交。

不要依赖自动语义分类脚本「猜」提交边界；这种判断需要 Agent 结合代码上下文完成。

## 远端同步与中间态

- 固定顺序对 commit 与 push 各自成立：`git fetch` → `git pull --rebase <remote> <branch>` → 解决冲突并完成 rebase → 审查、验证 → 执行该动作（显式路径原子 commit，或 push）。同步与提交都在主树内完成，不另开侧 worktree。
- **树脏时的原地提交**：先完成同步；`pull --rebase` 因工作树状态失败时停止，不以本地 HEAD 提交绕过同步。同步后确需临时索引时，以已同步 HEAD 构造并审查目标变更；提交前核对真实 index、工作树及所选 hunk，确保 HEAD 更新后能够保留其余暂存内容。不得对含其他暂存改动或仅部分提交的文件执行整文件 `git add` 来对齐 index；无法证明无损保留时停止并报告。更新分支引用须带旧值校验，并在操作后核对 HEAD、index 和工作树。
- 自动解决不了的冲突不硬解：停止操作并向用户呈现冲突文件与两侧内容，由用户裁决后继续；解决前不 commit、不 push。
- remote/branch 使用已确认的上游，不猜测。项目指令与团队规则冲突时先明确冲突，不自行改用 merge commit。
- 未配置上游时先检查远端并确认同步目标。纯本地仓库或尚无对应远端分支的首次提交，明确记录没有可 pull 的目标，不伪称同步成功。
- 已有同步目标但网络、权限或 pull 失败时停止提交。
- 工作区不干净时先确认改动归属。树脏时的提交路径是主树原地 plumbing 临时索引，不用侧 worktree，也不以 stash 为默认手段：stash 会影响共享工作区，不自动把他人 staged/untracked 内容一起藏起。确需 stash 时记录标识，并在恢复后核对文件与暂存状态。
- merge/rebase 尚未结束时，先处理或明确退出当前操作，不叠加新的 pull 或 stash 恢复。
- 命令使用明确工作目录，管道检查原始 Git 退出码，失败命令不得被输出管道的末端成功掩盖。
- 提交前检查最终信息只有一行且准确概括变更目的；PR 发布前检查描述内容及适用的归属要求。

## 新仓库首次提交与推送

- 新建 Git 仓库（`git init`）不自动授权提交；提交须由用户明确要求或取得项目已确认的提交授权。未获授权时继续初始化，保留工作区与暂存区，不执行提交。
- 获得首次提交授权后，新仓库的第一个提交为空提交，仅作仓库初始化：`git commit --only --allow-empty -m "chore: 初始化仓库"`。提交消息固定为这一条，不按仓库既有惯例另取措辞，不追加正文与尾注；README、.gitignore、代码等内容从第二个提交开始进入。即使暂存区已有文件也不夹带文件，并保留已有暂存内容。
- 新仓库的第一个推送动作是推送该空提交，先于任何内容提交；推送按工作流 push 纪律执行，尚无对应远端分支时确认远端并设置上游。空提交推送成功后创建并切换 `dev` 分支（首推用 `git push -u origin dev` 建立上游），内容提交与推送在 `dev` 分支进行；`main` 承载已发布状态，开发提交不直接落 `main`，合并回 `main` 的方式与时机按项目发布约定。
- fork 或接管既有仓库不适用本节。

## 确定性工具与安全检查

`SKILL_ROOT` 指向本 skill 实际目录，脚本路径加引号，工作目录保持为用户仓库：

```bash
SKILL_ROOT="/实际绝对路径/mv-git-publisher"
python3 "$SKILL_ROOT/scripts/stage_audit.py"                       # 只读审计已暂存索引
bash "$SKILL_ROOT/scripts/quality-check.sh" quick                  # 或 full
bash "$SKILL_ROOT/scripts/security-scan.sh" source .               # 可选 gitleaks（缺失为 SKIP，不是通过）
bash "$SKILL_ROOT/scripts/pr.sh" checks                            # 查看当前 PR 检查
bash "$SKILL_ROOT/scripts/pr.sh" create <base> <title> <body.md>   # 需显式授权与干净工作区
```

- `stage_audit.py` 退出码 0=未命中规则、1=存在发现（无暂存文件也计 1）、2=审计失败（BLOCKED）；命中 WARNING 逐条核对，不当作通过。
- `quality-check.sh` 退出码 3 表示缺工具、缺配置脚本或不支持的项目（不是通过）；不隐式安装依赖。
- `security-scan.sh` 工具缺失时输出 `SKIP: ... (not a security pass)`；`FF_REQUIRE_SECURITY_SCAN=1` 时缺工具退出 3 阻断。`source` 只扫工作区，不扫 Git 历史。
- `pr.sh` 只执行显式 `create`/`checks`/`view`，不自动 push、不 force push；缺少 `gh`、未认证、工作区不干净或未配置 upstream 均拒绝执行。
- 脚本实际行为、退出码与暂存审计流程见 [references/staging-and-safety.md](references/staging-and-safety.md)；提交与 PR 文稿格式见 [references/commit-pr-templates.md](references/commit-pr-templates.md)。

## 输出契约

| 任务 | 产物 | 最小必填内容 |
| --- | --- | --- |
| 发布模式 | 提交与推送汇报 | 每组 hash、type、变更目的、对应文件/hunk 范围、执行过的检查与结果（未执行写「未执行」）、push 结果、明确保留的未提交内容 |
| 短文本模式 | 提交信息或 PR 文稿/评审意见 | 可直接使用的文本、证据范围（diff/提交范围或用户材料）、未核验项；不执行任何 Git 写动作 |
| PR 创建 | PR 编号/URL 与描述 | 按 commit-pr-templates.md 的标题与描述结构；验证表只写实际执行结果；归属标注按项目要求 |
| PR 检查 | 检查结果 | 通过/失败/未执行状态；失败不得宣称发布质量通过 |

## 质量验收

- 完成：每组提交只含当前 change set；`git diff --cached --check` 无输出；`stage_audit.py` 退出码 0；项目已有检查实际通过（或以「无配置」如实记录，不虚构）；推送/PR 在明确授权下成功；汇报字段齐备。
- 失败：暂存夹带意图外内容、`stage_audit.py` 退出码 1 未处理、验证命令非零退出、push 被拒或 PR 检查失败即失败/停止对应动作并报告，不以说明代替修复或跳过。
- 阻断：缺少 `gh`、`gitleaks`、`trivy`、Python、项目包管理器或构建工具导致必需检查无法执行时，记缺失或 BLOCKED，不写成通过；`FF_REQUIRE_SECURITY_SCAN=1` 且工具缺失、同步冲突未解决、merge/rebase 中间态未结束、目标分支不唯一、工作区不干净等情形阻断对应动作。
- 警告、`SKIP:` 输出、未配置检查与未执行检查均不视为通过；只有退出码 0 且有实际输出记录才算通过。

## 权限与风险

- **外部动作显式授权**：commit、push、创建 PR 各自以用户明确请求（或明确包含该动作的请求）为授权；未获授权的动作不执行。短文本模式与只读查看不执行任何写动作。
- 不得改 `.gitignore` 隐藏秘密后照常提交；被怀疑含 secret 直接停止并报告。
- 多个仓库各自分别完成事务，不自动批量 push 不相干仓库。
- 推送失败不得重试 `--force`，不自动 rebase/merge 用户未同意的远端改动。
- Spec Kit Git 扩展若默认全量暂存，绕过该自动提交步骤，使用本 skill 的语义暂存规则；其他 Spec Kit 阶段保持原生实现。

## GitHub PR 工作流（明确请求才执行）

1. 确定 PR 目标分支：优先使用用户明确指定的分支，其次读取项目发布约定和平台仓库信息；多个来源冲突或不能唯一确定时询问用户，不猜测。检查本次 PR 相对该分支的全部提交与 diff。已有合适提交时直接复用，不为创建 PR 新增 commit。
2. 仍有待提交修改时按独立功能分组，避免加入无关变更。
3. 创建 PR 本身就是明确请求，push 是它的组成部分：确认当前分支正确、上游已设置、远端没有不明变更后安全普通 push。
4. GitHub 项目可复用 `gh`，先运行 `gh auth status`。创建 PR：`bash "${SKILL_ROOT}/scripts/pr.sh" create <base> <title> <body.md>`。脚本要求干净工作区及已配置上游，不会自动 Push。
5. CI 状态：`bash "${SKILL_ROOT}/scripts/pr.sh" checks`。失败不能宣称发布质量通过。审查意见用 agent 可用工具或 gh 读取，不自动合并或覆盖别人提交。
6. PR 检查覆盖相对目标分支的实际变更，不依赖此时可能为空的 staged diff。按项目需求运行 `bash "${SKILL_ROOT}/scripts/quality-check.sh" quick` 或 `full`；缺工具时停止或明确报告未执行。

## 可用增强工具

- `bash "${SKILL_ROOT}/scripts/security-scan.sh" source .`：调用已有 Gitleaks（可选；缺失应如实报告）。跨栈安全政策与供应链处置见 mv-security-engineering，本 skill 只做提交前 secret 检查。
- 本 skill 不安装自动 Hook。平台保护和项目自身 Hook 按原有约定运行。
- 仓库保护、CODEOWNERS、PR 审查和 CI 由 Git 平台管理，不在 skill 内重新实现。

## 协作边界

- 唯一真源：提交与发布纪律在本 SKILL.md；提交/PR 文稿格式在 [references/commit-pr-templates.md](references/commit-pr-templates.md)；脚本行为与暂存审计在 [references/staging-and-safety.md](references/staging-and-safety.md)。不复制其他 skill 的条款。
- 工程文档正文、PRD/HLD/README 的结构与评审归 mv-technical-documentation；安全政策、凭据分级与供应链漏洞处置归 mv-security-engineering；包/镜像构建与部署归 mv-delivery-engineering；项目代码检查由项目自身配置承载，本 skill 只调用。
- 本 skill 不负责业务代码修改、测试编写与平台仓库管理。

规则冲突优先级：用户明确需求 → 本规范 → 工具默认行为。

## 参考

按需读取，不全文加载：

- [references/commit-pr-templates.md](references/commit-pr-templates.md) — 提交信息、PR 标题/描述模板、证据边界与短文本模式输出契约。
- [references/staging-and-safety.md](references/staging-and-safety.md) — 四个脚本的实际行为与退出码、暂存审计流程、夹带检查与外部动作授权边界。
