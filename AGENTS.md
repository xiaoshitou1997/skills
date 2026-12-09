# 仓库工作路由

本文件是本仓库的跨 Agent 工作入口（[AGENTS.md 开放约定](https://agents.md/)）：任何 AI Agent（Claude Code、Codex、Cursor 等）进入本仓库工作前按本文件路由；仓库根的 `CLAUDE.md` 仅指向本文件，不另写路由。

改动本仓库任何内容前，先读 [docs/authoring-rules.md](docs/authoring-rules.md)——skills 编写、立法与校验规则的唯一来源。

- 运行时行为规则（agent 执行期间需要的默认值、连接信息、操作纪律）一律落对应 skill 的 SKILL.md 或其 references；`docs/authoring-rules.md` 只管 skills 编写、立法与维护流程，不承载运行时规则——agent 运行时只加载 skills。
- 本文件只做路由与边界，不复制细则，细则一处维护。
