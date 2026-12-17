---
name: mv-toolchain-manager
description: 识别、安装、选择或切换本地 JDK、Node.js、Python、Maven、Gradle、npm、pnpm、yarn、uv 工具链；按项目声明准备便携工具并只在当前会话激活。适用于缺少工具、Java class version 不匹配、EBADENGINE、Python 版本不符和明确的运行时版本请求；技术栈版本基线归 mv-engineering-governance，镜像构建本身归 mv-delivery-engineering。
---

# 工具链管理

## 任务

为**本地调试**准备受控工具链，不污染全局环境，不负责 Git、部署与业务编码。references（detection/mirrors/portable-sources/manual-classpath）是检测、镜像源与安装判据的真源——执行检测、安装或切换前按涉及工具读对应文件对应节，不以正文摘要替代全文，不一致以 reference 为准。

从加载的 SKILL.md 定位 skill 的实际绝对路径，并赋给 `SKILL_ROOT`；不要假设 agent 自动提供此变量。脚本路径加引号，工作目录保持为用户项目。下文 `python3` 表示可用的 Python 3：Windows 可用 `python` 或 `py -3`，先核实解释器版本。

1. 先检查项目声明（`.mise.toml`、`.tool-versions`、`.nvmrc`、`.node-version`、`.java-version`、`.python-version`、`pom.xml`、Gradle Wrapper、`package.json`、`pyproject.toml`、`uv.lock`），再检查当前 Shell 实际版本；使用 `python3 "${SKILL_ROOT}/scripts/detect.py" <project>`（或从本 SKILL.md 所在目录定位脚本）。
2. 以项目自己的 wrapper / 分发包为优先：Maven `./mvnw`、Gradle `./gradlew`、提交的 `.yarn/releases`/`yarnPath`；否则再按 `packageManager` 精确版本准备 npm/pnpm/yarn。裸 `yarn.lock` 不足以判断 Yarn 主版本，必须补充 `packageManager` 或提交 Yarn 分发包。
3. 优先使用项目已采用的 SDKMAN、jenv、nvm、mise 等管理方式；不因机器同时安装 mise 而迁移项目已有约定。
4. 项目没有指定管理方式且已有 mise 时，可先 `mise ls`、`mise doctor`，按需 `mise install` 并用 `mise exec -- <command>` 在作用域内运行。安装与环境修改应符合用户请求的范围。
5. 如果没有版本管理器，使用自带的便携安装器（见下方「便携安装器 fallback」）并取得同意；避免擅自运行远程脚本、写系统 PATH 或编辑用户 shell profile。
6. 安装完成后在**同一 Debug 会话**验证 `java -version`、`mvn -v`、`node -v` 等，记录命中来源、版本及剩余风险。

## 隔离原则

- 不进行系统范围 sudo 安装，不修改注册表、`.bashrc`、`.zshrc` 或 PowerShell profile；非安装器的操作仅在用户明确授权时例外，安装器行为一律按下方「便携安装器 fallback」硬约束执行（无条件禁止，无授权例外）。
- 优先项目/用户态工具链，严格使用项目要求的 major/minor，不随意升级。
- 自带便携安装器位于 `scripts/installer/`（`runtime_cli.py`），仅在第 3-4 步均无可用方案、且用户同意后使用。
- `mv-delivery-engineering` 的二进制包在宿主构建，宿主 JDK/Maven/Gradle/Node 工具链是出包前置条件。skill 自身脚本所需 Python 同样由本 skill 按需准备（`ensure --python`），不要求用户手工下载。
- 如果 Python 3 不可用，直接人工检查版本文件；不要因为辅助探测脚本不可用就阻断开发。
- 不按缓存内容拼 classpath：依赖解析与手工验证的完整条款见 [manual-classpath](references/manual-classpath.md)。

## Windows 宿主 JDK 预设

Windows 宿主启动或 fork JVM 前统一预设 `JAVA_TOOL_OPTIONS='-Djdk.net.unixdomain.tmpdir=C:/Windows/Temp'`（daemon、test fork 与应用主进程全部 JVM 自动拾取；只改 `java.io.tmpdir` 无效）。启动或构建报 `Unable to establish loopback connection` 即该预设未生效，核查环境变量覆盖源后重试。宿主 JVM 构建/直启场景共用本预设（如 `mv-delivery-engineering` 宿主出包）。

## 便携安装器 fallback

面向无 mise/SDKMAN/nvm 的环境，安装到 `~/.mv/toolchain-manager/`，跨会话缓存、会话级激活：

自带安装器管理 JDK、Node.js、Python、Maven、Gradle、npm、pnpm、yarn、uv。npm 随选定的 Node 归档提供，只验证其内置版本，不单独下载。pnpm 与非项目内的 Yarn 必须有 `packageManager`（或命令行）给出的精确版本，使用 npm registry 的不可变 tarball 与 SRI 完整性值；Yarn 2+ 使用 `@yarnpkg/cli-dist`，不依赖 Node 是否内置 Corepack。uv 来自 Astral 官方 release 归档；Python 来自 python-build-standalone。所有路径只会在当前会话激活。

```bash
# 检测 + 比对 + 下载缺失 + 选定（支持 --jdk 17 --node 20 显式版本；--mirror cn 启用大陆镜像）
python3 "${SKILL_ROOT}/scripts/installer/runtime_cli.py" ensure --project .
# 为项目准备 Python/uv；版本也可来自 .python-version、pyproject.toml、uv.lock
python3 "${SKILL_ROOT}/scripts/installer/runtime_cli.py" ensure --python 3.12 --uv
# 精确准备项目未提交本地分发的 Node 包管理器；npm 只校验选定 Node 内置的版本
python3 "${SKILL_ROOT}/scripts/installer/runtime_cli.py" ensure --node 22 --pnpm 9.15.0
python3 "${SKILL_ROOT}/scripts/installer/runtime_cli.py" ensure --node 22 --yarn 4.6.0
# 宿主完全没有 Python 时，先用纯 Shell 引导器装上同一个便携 CPython；stdout 即激活片段
eval "$(bash "${SKILL_ROOT}/scripts/installer/bootstrap-python.sh" 3.12)"
# 激活（仅当前会话；按 shell 选择 sh / ps1 / cmd）
eval "$(python3 "${SKILL_ROOT}/scripts/installer/runtime_cli.py" activate --print sh)"
```

PowerShell 使用 `activate --print ps1` 生成片段，审查后在当前会话执行；cmd 使用 `activate --print cmd` 生成文件，再在当前会话 `call "%USERPROFILE%\.mv\toolchain-manager\activate.cmd"`。激活和后续构建必须处于同一进程环境，不能假设下一次工具调用继承环境。

硬约束：

1. 默认使用上游发布的便携归档，不运行 `.msi` / `.exe` / `.pkg` / `.dmg` 安装程序；归档模式避免要求管理员权限。显式选择镜像时记录镜像来源。
2. probe-then-GET：先 HEAD 校验候选 URL，仅对 200 响应发起下载。
3. 默认仅官方源；镜像只在 `FF_MIRROR=cn` 或 `--mirror cn` 显式启用，禁止自动选第三方源。
4. 环境变量仅当前会话生效：禁止 `setx`、写 shell profile、改注册表；cmd 激活必须 `call activate.cmd`。

安装器下载后自动核对发行方校验和：归档依次探测 `<url>.sha256`/`<url>.sha512`、nodejs.org 的 `SHASUMS256.txt`、python-build-standalone 的 `SHA256SUMS` 与 uv 的 `sha256sum.txt`；npm registry tarball 使用该精确版本 `dist.integrity` 的 SRI 摘要。命中即校验、不匹配立即失败，未取得可用校验和时如实提示未验证，不把下载成功当作校验通过。镜像源提供同名校验和时同样核对，但其可信度以镜像为准；需要来源认证时按发行方指南验证签名后再使用。检测细节见 [detection](references/detection.md)，网络和来源见 [mirrors](references/mirrors.md)，各工具链下载源、版本解析与目录约定按需读取 [portable-sources](references/portable-sources.md)。

## 输出

给出项目要求、当前版本、选择或准备的运行时、验证结果，并按意图提示调用 `mv-delivery-engineering` 出镜像与部署晋级。

## 与项目自检配合

需要一次性诊断 Git、gh 和基础运行工具是否可用时使用 `python3 "${SKILL_ROOT}/scripts/doctor.py" --profile toolchain --project .`。此工具为只读诊断，不替代工具链安装，也不能当作测试通过。
