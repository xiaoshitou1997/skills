---
name: mv-git-publisher
description: 用户要求提交、推送代码（两个动作可分开执行，各自先 pull --rebase）、拆分原子 commit、创建 PR、查看 PR 检查结果，或仅起草、修改、评审 commit message 与 PR 标题/描述等 Git 短文本时使用。发布模式按独立逻辑变更精细暂存并审查最终 staged diff；短文本模式只输出文稿或评审意见，不暂存、commit、push 或创建 PR。仅解释 Git 概念无需加载完整发布流程，PRD/HLD/README 等工程文档归 mv-technical-documentation。
allowed-tools: Bash(git status:*) Bash(git diff:*) Bash(git log:*) Bash(git show:*)
---

# Git 发布

本 skill 面向团队内跨项目复用；以下已确认的团队规则是默认基线，不因其他团队采用不同工作流而降为可选项。

从加载的 SKILL.md 定位实际 skill 目录并赋给 `SKILL_ROOT`；此变量不保证由 agent 设置。保持用户仓库为工作目录，路径加引号。下文 Python 命令需使用本机可用的 Python 3 解释器。

## 任务模式

- **短文本模式**：仅起草、修改或评审 commit message、PR 标题/描述时，先确认文本对应的变更范围。commit 文稿以明确指定的 diff 为依据（已暂存时优先最终 staged diff）；PR 文稿以相对目标分支的全部提交与 diff 为依据。仅有用户提供的材料时说明证据范围，不把计划写成已完成；输出文稿或评审意见后结束，不执行发布工作流中的 pull、暂存、commit、push 或创建 PR。
- **发布模式**：用户要求提交、推送或创建 PR 时，按相应工作流执行；下文发布纪律只适用于该模式。仅查看 PR/检查结果时保持只读，不因此提交或推送。

## 不可违反的原则

**一次提交 = 一个逻辑完整、语义独立且可单独 revert 的 change set。** 相同 `feat` 类型不代表同一个 Feature；同一 Feature 的 Controller、Service、DAO、测试、文档可以归为一个提交。

1. 禁止 `git add .`、`git add -A`、`git commit -am` 扫荡所有修改。
2. 不擅自清空或重置已有暂存区。
3. 禁止 `git reset --hard`、`git clean -fd`、强制推送、`--no-verify` 跳过 Git hooks。
4. 提交描述以当前最终 staged diff 为事实依据；聊天记录只用于理解意图，不能代替实际变更审查。
5. 已有暂存内容时，先识别是谁暂存的、属于哪个逻辑变更集；未经允许不混入别的变更。精细分组只在主树内用临时 index 完成，原始 index 状态必须不丢失。
6. 每次操作前确认所在仓库/分支；尤其注意单仓库父目录、多仓库目录、嵌套 Git、子模块。不得跨仓库混提交。
7. 暂存状态不表示改动归属，IDE 或其他会话可能自动暂存。必要时同时审查 HEAD→index 和 index→工作区差异；`AM` 等状态意味着暂存版与最终文件不同。
8. **commit 与 push 是两个可分开执行的动作，各自开始前都先完成 `pull --rebase`。** 同步失败、冲突未解决或 rebase/merge 未结束时停止该动作，不先 commit 再补同步。冲突解决不了时停止并交由用户处理，呈现两侧差异，不强行自动取舍。
9. **每个动作都从主树 `pull --rebase` 开始：commit 前 pull --rebase → 显式路径原子 commit；push 前重新 pull --rebase → push。全程只有一颗 worktree。** 不另开侧 worktree 提交后直推 SHA：那样远端指针前移而本地分支指针与工作树文件未跟随，表现为「已推送但暂存区还在」，此后基于本地 HEAD 的 diff、状态判断与回滚都指向错误基线。同步成功后确需临时索引时在主树内使用；树脏导致同步失败时停止，不以本地提交绕过同步。
10. **保持线性提交历史，禁止生成 merge commit。** 远端同步使用 rebase，不用 merge commit 解决分支分歧。
11. **commit message 只写不换行的一句话，概括本次实际特性或变更目的。** 不追加正文、尾注、署名或与变更目的无关的过程信息；验证结果和交付细节在交付说明或 PR 描述中记录。AI 参与的 PR 按项目及工具要求在 PR 描述中标注归属。
12. **commit 或 push 前必须核对有没有夹带：staged 内容对照本次意图清单、待推范围（`git log --oneline @{u}..HEAD`）对照本批提交清单。发现意图外文件或非本批提交（早前遗留、其他会话残留）即停止该动作，列出差异询问用户——由用户决定带上还是排除，不自行取舍，不默认一并带上。**

## 工作流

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

## 权限与风险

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
