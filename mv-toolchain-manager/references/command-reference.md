# 工具链脚本命令参考

适用于使用 `scripts/detect.py`、`scripts/doctor.py` 与 `scripts/installer/runtime_cli.py` 前的命令选择与结果解读。优先级：项目有效配置与 wrapper → 本参考 → 工具默认。本参考按脚本现有实现描述行为，不替代 [detection.md](detection.md)、[portable-sources.md](portable-sources.md) 与 [mirrors.md](mirrors.md) 的判据。

## `scripts/detect.py`（只读声明清单）

```bash
python3 "${SKILL_ROOT}/scripts/detect.py" <project>
```

- 只读扫描项目根目录中的 `.nvmrc`、`.node-version`、`.java-version`、`.python-version`、`.tool-versions`、`.mise.toml`、`.yarnrc.yml` 内容片段，`package.json` 的 `engines` 与 `packageManager`，`pyproject.toml` 的 `requires-python` 与 `[tool.uv]`，`uv.lock` 是否存在，`.yarn/releases/yarn-*.cjs`，`pom.xml` 中 `java.version` / `maven.compiler.release|source|target`，Maven/Gradle wrapper 的 `distributionUrl`，以及 pnpm/yarn/npm lockfile 文件名。
- 输出为 JSON（stdout）；成功退出 0，项目目录不存在或读取异常退出 2。
- 保留多个来源供判断，不做优先级收敛，不解析父 POM、动态 Gradle 配置或版本管理器语义，也不安装任何工具；与安装器 `detect.py` 的返回结构不同。冲突时以项目有效配置与 wrapper 为准，不静默选择来源。

## `scripts/doctor.py`（只读环境诊断）

```bash
python3 "${SKILL_ROOT}/scripts/doctor.py" --profile toolchain --project .
python3 "${SKILL_ROOT}/scripts/doctor.py" --profile toolchain --project . --json
```

- 检查命令（git、ssh、gh、gitleaks、trivy、node、java、mvn、gradle、python、npm、pnpm、yarn、uv）是否存在并输出版本摘要，检查项目文件（pom.xml、build.gradle、build.gradle.kts、package.json、.nvmrc、.java-version、.python-version）是否存在，并给出提示（如未安装 gh 仅在需要 PR 工作时提示）。
- Windows 宿主命中 `.cmd`/`.bat` 包装器时经 `cmd.exe /d /s /c call` 以参数列表执行（不使用 shell 字符串拼接，参数值不触发命令注入）；执行失败或缺命令按 `not available`/`ok: false` 处理。
- 文本模式输出 `PASS` / `MISSING` 行与 `NOTE:`；`--json` 输出结构化结果。
- **诊断工具恒定退出 0**，不是门禁，不证明测试通过，不安装或修改环境；`PASS` 仅表示该命令可运行，版本要求是否满足仍需结合项目声明与同会话验证确认。

## `scripts/installer/runtime_cli.py`（便携准备）

```bash
python3 "${SKILL_ROOT}/scripts/installer/runtime_cli.py" --help
python3 "${SKILL_ROOT}/scripts/installer/runtime_cli.py" detect --project .
python3 "${SKILL_ROOT}/scripts/installer/runtime_cli.py" ensure --project .
python3 "${SKILL_ROOT}/scripts/installer/runtime_cli.py" ensure --jdk 25 --node 22 --maven 3.9.9
python3 "${SKILL_ROOT}/scripts/installer/runtime_cli.py" ensure --python 3.12 --uv
python3 "${SKILL_ROOT}/scripts/installer/runtime_cli.py" ensure --node 22 --pnpm 9.15.0
python3 "${SKILL_ROOT}/scripts/installer/runtime_cli.py" ensure --node 22 --yarn 4.6.0
python3 "${SKILL_ROOT}/scripts/installer/runtime_cli.py" list
python3 "${SKILL_ROOT}/scripts/installer/runtime_cli.py" select node 22.11.0
python3 "${SKILL_ROOT}/scripts/installer/runtime_cli.py" activate --print sh
python3 "${SKILL_ROOT}/scripts/installer/runtime_cli.py" purge --tool jdk
```

- 子命令：`detect`（扫描项目声明）、`list` / `installed`（已缓存与当前选择，`list --system` 附系统版本）、`ensure`（按声明或显式 flag 准备并选定，支持 `--project` 与 `--node` / `--jdk` / `--maven` / `--gradle` / `--python` / `--uv` / `--npm` / `--pnpm` / `--yarn`，`--print {sh,ps1,cmd,auto}` 追加激活片段）、`select`（切换已安装版本）、`activate`（输出会话级激活片段；cmd 写 `activate.cmd` 并提示 `call`）、`purge`（删除缓存安装，`--tool` 可限定工具）。
- 全局 `--mirror {cn,none}` 或环境变量 `FF_MIRROR` 控制镜像；未显式启用时只用官方源。安装根目录为 `~/.mv/toolchain-manager/`，可由 `MV_TOOLCHAIN_MANAGER_HOME` 覆盖。
- 所有子命令向 stdout 输出 JSON、向 stderr 写诊断；`ensure` 任一工具失败会在结果中带顶层 `error` 并返回退出码 1，无任何要求时也输出 `error` 并退出 1；子命令 `activate` 在尚无选择时输出 `error` 并退出 1；`purge` 拒绝清理解析为 HOME 或文件系统根的目标；参数错误由 argparse 退出 2。
- 下载前先 HEAD 校验候选 URL；下载后按发行方校验和或 SRI 摘要核对，不匹配立即失败；未取得可用校验和时如实提示未验证，不把下载成功当校验通过。激活只在当前会话生效，后续命令必须在同一进程环境执行。

## `scripts/installer/bootstrap-python.sh`（无 Python 引导）

```bash
eval "$(bash "${SKILL_ROOT}/scripts/installer/bootstrap-python.sh" 3.12)"
```

用于宿主尚无 Python 时以纯 Shell 引导器安装同一便携 CPython；stdout 即当前会话激活片段，不修改系统 PATH 与 shell profile。

## 失败与阻断对照

| 情形 | 退出或输出 | 处理 |
| --- | --- | --- |
| `detect.py` 参数目录不存在或异常 | 退出 2，stderr 报错 | 修正项目路径后重跑 |
| `doctor.py` 某命令 `MISSING` | 仍退出 0；文本含 `MISSING` | 按缺失工具准备；不得把 `MISSING` 当作满足项目要求 |
| `runtime_cli.py ensure` 任一工具失败 | JSON 含 `error`，退出 1 | 读错误定位失败工具，不把部分成功当整体成功 |
| `activate` 无当前选择 | JSON 含 `error`，退出 1 | 先 `ensure` 或 `select` |
| 校验和不匹配 | 安装立即失败 | 停止使用该归档，报告来源与摘要不一致 |
| 校验和未取得 | 提示未验证 | 如实记录「未验证」，不记为校验通过 |

## 边界

本参考只说明三个脚本及引导器的实际命令、输出与退出语义；版本检测优先级、官方来源与镜像规则分别见 [detection.md](detection.md)、[portable-sources.md](portable-sources.md)、[mirrors.md](mirrors.md)，团队版本基线归 mv-engineering-governance。
