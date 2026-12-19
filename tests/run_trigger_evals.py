#!/usr/bin/env python3
"""触发契约评测：将当前工作区快照复制到隔离项目，只暴露该快照。

需要 claude CLI 与可在隔离配置中使用的登录或 API 环境；不复制用户凭据、
已安装 skills 或插件。--list 离线查看；缺 CLI 时明确 SKIP。
模型仅有 Skill 工具，不执行构建、部署、提交或安装操作。
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

# Sibling imports must work on restricted pythons too (embeddable builds skip the
# script directory in sys.path); insert explicitly before the imports.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from trigger_cases import CASES
from validate_bundle import SKILLS

ROOT = Path(__file__).resolve().parents[1]
TIMEOUT_S = 360
MAX_TURNS = 16
# Claude Code 2.1.352 / 2.1.347 隔离实测输出的内建组件白名单；只按明确身份放行，未知插件/技能一律判隔离失败。
KNOWN_BUILTIN_CLAUDE_PLUGINS = frozenset({
    'cc-plugin-agents-md',
    'cc-plugin-telemetry',
    'cc-plugin-privacy',
    'cc-plugin-plugin-authoring',
    'cc-plugin-flag-gate',
    'cc-plugin-flag',
    'cc-plugin-verbs',
})
KNOWN_BUILTIN_CLAUDE_SKILLS = frozenset({'design', 'doctor', 'plugin-authoring'})


def _entry_name(entry):
    if isinstance(entry, dict):
        return str(entry.get('name') or '')
    return str(entry)


def _has_user_skills_ancestor(path):
    """路径任一祖先存在 .claude/skills 时，真实 CLI 的项目发现会向上加载用户技能，不可作隔离根。"""
    try:
        resolved = path.resolve()
    except OSError:
        resolved = path
    for ancestor in (resolved, *resolved.parents):
        if (ancestor / '.claude' / 'skills').exists():
            return True
    return False


def safe_temp_root():
    """选择不在真实用户主目录 `.claude/skills` 影响链上的隔离临时根目录。"""
    candidates = []
    override = os.environ.get('MV_EVAL_TEMP_ROOT')
    if override:
        candidates.append(Path(override))
    candidates.append(Path(tempfile.gettempdir()))
    if os.name == 'nt':
        public = os.environ.get('PUBLIC')
        if public:
            candidates.append(Path(public))
        candidates.append(Path.home().parent / 'skills-trigger-tmp')
    else:
        if Path('/tmp').is_dir():
            candidates.append(Path('/tmp'))
        candidates.append(Path.home().parent / 'skills-trigger-tmp')
    for candidate in candidates:
        try:
            candidate.mkdir(parents=True, exist_ok=True)
            root = candidate.resolve()
            if _has_user_skills_ancestor(root):
                continue
            with tempfile.TemporaryDirectory(prefix='mv-trigger-probe-', dir=str(root)):
                pass
            return root
        except OSError:
            continue
    raise RuntimeError('无法创建不受用户主目录 .claude/skills 影响的隔离临时目录；请设置 MV_EVAL_TEMP_ROOT')


def validate_init_isolation(events):
    """校验 init 事件只包含 Skill 工具、无 MCP、插件与技能目录均只含明确允许的身份。"""
    for event in events:
        if set(event.get('tools') or []) - {'Skill'}:
            raise RuntimeError('CLI 加载了非预期工具，隔离失败')
        if event.get('mcp_servers'):
            raise RuntimeError('CLI 加载了非预期 MCP，隔离失败')
        unknown_plugins = []
        for plugin in event.get('plugins') or []:
            name = _entry_name(plugin)
            if name not in KNOWN_BUILTIN_CLAUDE_PLUGINS:
                unknown_plugins.append(name or '<unnamed>')
        if unknown_plugins:
            raise RuntimeError('CLI 加载了非内建插件，隔离失败: ' + ', '.join(sorted(unknown_plugins)))
        catalog = event.get('skills')
        if isinstance(catalog, list):
            unknown_skills = []
            for entry in catalog:
                name = _entry_name(entry)
                if name not in SKILLS and name not in KNOWN_BUILTIN_CLAUDE_SKILLS:
                    unknown_skills.append(name or '<unnamed>')
            if unknown_skills:
                raise RuntimeError('CLI 加载了非候选、非内建 Skill，隔离失败: ' + ', '.join(sorted(unknown_skills)))


def _is_unrecognized_model_error(result_text, stderr):
    # 自定义网关模型每次都会打印良性告警；只有非告警行或明确的结果错误文本才视为模型不可用。
    if 'unrecognized_model' in (result_text or ''):
        return True
    for line in (stderr or '').splitlines():
        if 'unrecognized_model' in line and '[claude-code:unrecognized_model]' not in line:
            return True
    return False


def claude_version(claude):
    try:
        proc = subprocess.run([claude, '--version'], capture_output=True, text=True,
                              encoding='utf-8', errors='replace', timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    lines = [line.strip() for line in ((proc.stdout or '') + '\n' + (proc.stderr or '')).splitlines() if line.strip()]
    return lines[0] if lines else None


def skill_invocations(stdout):
    """保留完整身份，插件同名调用不能替代待测 skill。"""
    names = []
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except (json.JSONDecodeError, ValueError):
            continue
        if not isinstance(event, dict) or event.get('type') != 'assistant':
            continue
        for item in event.get('message', {}).get('content') or []:
            if not isinstance(item, dict) or item.get('type') != 'tool_use':
                continue
            if item.get('name') == 'Skill':
                raw = item.get('input') or {}
                name = raw.get('skill') or raw.get('command') or ''
                names.append(str(name).lstrip('/'))
    return names


def snapshot(source, target):
    """复制完整候选集合，返回内容摘要，包含未提交的修改。"""
    hashes = {}
    for name in sorted(SKILLS):
        skill = source / name
        if not (skill / 'SKILL.md').is_file():
            raise RuntimeError('待测 skill 缺失: ' + name)
        if any(path.is_symlink() for path in [skill, *skill.rglob('*')]):
            raise RuntimeError('待测 skill 不得包含符号链接: ' + name)
        entry = (skill / 'SKILL.md').read_text(encoding='utf-8')
        if any(line.strip() == 'context: fork' for line in entry.splitlines()):
            raise RuntimeError('触发评测暂不支持 context: fork: ' + name)
        shutil.copytree(skill, target / name, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        for path in sorted((target / name).rglob('*')):
            if path.is_file():
                hashes[path.relative_to(target).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashes


def isolated_environment(home, auth_source=None):
    # 仅继承进程启动、网络与明确认证所需变量，不继承插件、Hook 和会话模式。
    allowed = {
        'PATH', 'PATHEXT', 'SYSTEMROOT', 'WINDIR', 'COMSPEC', 'TEMP', 'TMP',
        'APPDATA', 'LOCALAPPDATA', 'LANG', 'LC_ALL', 'PYTHONUTF8',
        'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY', 'NO_PROXY',
        'ANTHROPIC_API_KEY', 'CLAUDE_CODE_OAUTH_TOKEN', 'ANTHROPIC_AUTH_TOKEN', 'ANTHROPIC_BASE_URL',
        'NODE_EXTRA_CA_CERTS', 'SSL_CERT_FILE', 'SSL_CERT_DIR',
    }
    env = {key: value for key, value in os.environ.items() if key.upper() in allowed}
    env.update(HOME=str(home), USERPROFILE=str(home), CLAUDE_CONFIG_DIR=str(home / 'config'))
    env['CLAUDE_CODE_DISABLE_AUTO_MEMORY'] = '1'
    if auth_source == 'local-magpie-noauth':
        # 本机回环 Magpie 网关无需鉴权；CLI 仍要求非空认证变量，这里使用非秘密本地占位符。
        env['ANTHROPIC_AUTH_TOKEN'] = 'magpie-local'
    return env


LOOPBACK_HOSTS = {'127.0.0.1', 'localhost', '::1'}


class BlockedError(RuntimeError):
    pass


def local_magpie_available():
    base_url = os.environ.get('ANTHROPIC_BASE_URL', '').strip()
    if not base_url:
        return False, None
    parsed = urllib.parse.urlparse(base_url)
    if parsed.scheme not in ('http', 'https') or parsed.hostname not in LOOPBACK_HOSTS:
        return False, None
    try:
        req = urllib.request.Request(base_url.rstrip('/') + '/', headers={'Accept': 'application/json'})
        with urllib.request.urlopen(req, timeout=2) as resp:
            if resp.status != 200:
                return False, None
            info = json.loads(resp.read().decode('utf-8'))
    except Exception:
        return False, None
    if isinstance(info, dict) and info.get('name') == 'magpie' and '/v1/messages' in (info.get('apis') or []):
        return True, base_url.rstrip('/')
    return False, None


def local_magpie_models(base_url):
    if not base_url:
        return None
    try:
        with urllib.request.urlopen(base_url.rstrip('/') + '/v1/models', timeout=2) as resp:
            data = json.loads(resp.read().decode('utf-8'))
    except Exception:
        return None
    items = data.get('data') if isinstance(data, dict) else None
    if not isinstance(items, list):
        return None
    return {item.get('id') for item in items if isinstance(item, dict) and item.get('id')}


def resolve_auth_source():
    for key in ('ANTHROPIC_API_KEY', 'CLAUDE_CODE_OAUTH_TOKEN', 'ANTHROPIC_AUTH_TOKEN'):
        if os.environ.get(key):
            return 'env:' + key
    local, _ = local_magpie_available()
    if local:
        return 'local-magpie-noauth'
    return None


def run_case(claude, query, candidate_root, expected_hashes, model=None, auth_source=None, temp_root=None):
    root_base = Path(temp_root).resolve() if temp_root else safe_temp_root()
    if _has_user_skills_ancestor(root_base):
        raise RuntimeError('隔离临时目录位于含 .claude/skills 的路径链下，会污染用户 Skills：%s' % root_base)
    with tempfile.TemporaryDirectory(prefix='skills-trigger-case-', dir=str(root_base)) as directory:
        root = Path(directory)
        project = root / 'project'
        skill_root = project / '.claude' / 'skills'
        skill_root.parent.mkdir(parents=True)
        shutil.copytree(candidate_root, skill_root)
        home = root / 'home'
        home.mkdir()
        mcp = root / 'mcp.json'
        mcp.write_text('{"mcpServers": {}}\n', encoding='utf-8')
        settings = root / 'settings.json'
        settings.write_text(json.dumps({
            'disableAllHooks': True, 'disableSkillShellExecution': True,
            'disableBundledSkills': True, 'autoMemoryEnabled': False,
            'includeGitInstructions': False,
        }), encoding='utf-8')
        cmd = [claude, '-p', query,
               '--output-format', 'stream-json', '--verbose',
               '--max-turns', str(MAX_TURNS), '--tools', 'Skill',
               '--allowedTools', 'Skill', '--setting-sources', 'project',
               '--permission-mode', 'dontAsk', '--settings', str(settings),
               '--strict-mcp-config', '--mcp-config', str(mcp),
               '--no-session-persistence']
        if model:
            cmd.extend(['--model', model])
        proc = subprocess.run(cmd, cwd=project, env=isolated_environment(home, auth_source),
                              capture_output=True, text=True, encoding='utf-8',
                              errors='replace', timeout=TIMEOUT_S)
        events = []
        for line in proc.stdout.splitlines():
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(event, dict):
                events.append(event)
        initialized = [event for event in events if event.get('type') == 'system' and event.get('subtype') == 'init']
        results = [event for event in events if event.get('type') == 'result']
        result_text = str(results[-1].get('result', '')) if results else ''
        if proc.returncode:
            # 不回显第三方 CLI 的原始错误：其输出可能包含认证配置。
            combined = (proc.stdout or '') + '\n' + (proc.stderr or '')
            if 'Not logged in' in combined or 'Please run /login' in combined:
                raise BlockedError('CLI 未登录或认证不可用')
            if _is_unrecognized_model_error(result_text, proc.stderr):
                raise BlockedError('模型不可用（unrecognized_model）')
            if results and results[-1].get('subtype') == 'error_max_turns':
                raise RuntimeError(f'claude 达到最大轮次（上限 {MAX_TURNS}），未完成触发判定')
            raise RuntimeError(f'claude 退出码 {proc.returncode}；检查 CLI 版本及隔离配置下的认证可用性')
        if not initialized or not results or results[-1].get('is_error') or results[-1].get('subtype') != 'success':
            if 'Not logged in' in result_text or 'Please run /login' in result_text:
                raise BlockedError('CLI 未登录或认证不可用')
            if _is_unrecognized_model_error(result_text, proc.stderr):
                raise BlockedError('模型不可用（unrecognized_model）')
            if results and results[-1].get('subtype') == 'error_max_turns':
                raise RuntimeError(f'claude 达到最大轮次（上限 {MAX_TURNS}），未完成触发判定')
            raise RuntimeError('CLI 没有返回完整成功结果，不能判为未触发')
        for event in initialized:
            validate_init_isolation([event])
        tool_use_names = {}
        for event in events:
            if event.get('type') != 'assistant':
                continue
            for item in event.get('message', {}).get('content') or []:
                if isinstance(item, dict) and item.get('type') == 'tool_use' and item.get('id'):
                    tool_use_names[item['id']] = item.get('name')
        for event in events:
            content = event.get('message', {}).get('content') or []
            if not isinstance(content, list):
                continue
            for item in content:
                if not isinstance(item, dict) or item.get('type') != 'tool_result' or not item.get('is_error'):
                    continue
                tool_use_id = item.get('tool_use_id')
                if tool_use_id is None or tool_use_names.get(tool_use_id) == 'Skill':
                    raise RuntimeError('Skill 加载失败，不能记为有效触发')
        actual_files = {path.relative_to(skill_root).as_posix() for path in skill_root.rglob('*') if path.is_file()}
        if actual_files != set(expected_hashes):
            raise RuntimeError('待测快照文件集合发生变化')
        for name, digest in expected_hashes.items():
            path = skill_root / name
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise RuntimeError('待测快照被修改: ' + name)
        fired = skill_invocations(proc.stdout)
        unknown = set(fired) - SKILLS - KNOWN_BUILTIN_CLAUDE_SKILLS
        if unknown:
            raise RuntimeError('出现非快照 skill 身份: ' + ', '.join(sorted(unknown)))
        return fired


def verdict(case, fired):
    skill = case['skill']
    if case['kind'] == 'positive':
        required = set(case.get('required', [skill])) | {skill}
        missing = required - set(fired)
        if missing:
            return 'FAIL', f'缺少应触发项 {sorted(missing)}，实际触发 {fired or "无"}'
        return 'PASS', ''
    if skill in fired:
        return 'FAIL', f'不得触发 {skill}，实际触发 {fired}'
    instead = case.get('instead')
    if instead and instead not in fired:
        return 'WARN', f'未触发 {skill}（正确），但预期去向 {instead} 未触发，实际 {fired or "无"}'
    return 'PASS', ''


def main():
    parser = argparse.ArgumentParser(description='隔离运行当前工作区的 skill 触发契约评测')
    parser.add_argument('skill', nargs='?')
    parser.add_argument('--list', action='store_true', help='离线查看用例矩阵')
    parser.add_argument('--claude', default='claude', help='Claude CLI 可执行文件或命令名')
    parser.add_argument('--limit', type=int, help='只运行前 N 条，用于评测器冒烟')
    parser.add_argument('--model', default=os.environ.get('MV_EVAL_MODEL') or None,
                        help='传给 Claude CLI 的模型 ID（隔离环境不读取用户 settings）')
    parser.add_argument('--repeat', type=int, default=1, help='每条用例重复执行次数')
    parser.add_argument('--match', default=None, help='只运行 query 含该子串的用例')
    parser.add_argument('--temp-root', default=None,
                        help='隔离临时目录基址（不得位于含 .claude/skills 的用户主目录祖先下；默认自动选择）')
    parser.add_argument('--expect-claude-version', default=None,
                        help='要求 claude --version 输出精确匹配该版本，否则阻塞，防止双 CLI 版本混用')
    parser.add_argument('--acceptance', action='store_true',
                        help='验收模式：缺少认证、模型不可用或未执行时返回 BLOCKED/NOT_RUN 且非零退出')
    args = parser.parse_args()
    cases = [case for case in CASES if not args.skill or case['skill'] == args.skill]
    if args.match:
        cases = [case for case in cases if args.match in case['query']]
    if not cases:
        parser.error('没有对应的触发用例')
    if args.repeat < 1:
        parser.error('--repeat 必须大于 0')
    if args.limit is not None:
        if args.limit < 1:
            parser.error('--limit 必须大于 0')
        cases = cases[:args.limit]
    if args.list:
        for case in cases:
            mark = 'P' if case['kind'] == 'positive' else 'N'
            print(f'[{mark}] {case["skill"]:<30} {case["query"]}')
        return 0
    def blocked(message):
        if args.acceptance:
            print('BLOCKED/NOT_RUN: ' + message)
            print('ACCEPTANCE_RESULT=BLOCKED')
            return 2
        print('SKIP: ' + message)
        return 0
    claude = shutil.which(args.claude)
    if not claude:
        return blocked('未找到 claude CLI，模型触发契约未验证；--list 可离线检查用例。')
    claude = str(Path(claude).resolve())
    auth_source = resolve_auth_source()
    if not auth_source:
        return blocked('隔离评测需要可用认证（ANTHROPIC_API_KEY / CLAUDE_CODE_OAUTH_TOKEN / '
                       'ANTHROPIC_AUTH_TOKEN 或本机回环 Magpie 免鉴权网关）；不复制用户登录凭据，模型触发契约未验证。')
    local, base_url = local_magpie_available()
    if args.model and local:
        available = local_magpie_models(base_url)
        if available is not None and args.model not in available:
            return blocked('模型不可用：%s 不在本机 Magpie 模型列表（%s）'
                           % (args.model, ', '.join(sorted(available))))
    try:
        temp_root = Path(args.temp_root).resolve() if args.temp_root else safe_temp_root()
        if _has_user_skills_ancestor(temp_root):
            return blocked('隔离临时目录位于含 .claude/skills 的路径链下，会污染用户 Skills：%s' % temp_root)
        temp_root.mkdir(parents=True, exist_ok=True)
    except (OSError, RuntimeError) as exc:
        return blocked('无法准备隔离临时目录：%s' % exc)
    version = claude_version(claude)
    if not version:
        return blocked('无法确认 claude CLI 版本：%s' % claude)
    if args.expect_claude_version and version != args.expect_claude_version:
        return blocked('Claude CLI 版本不匹配：期望 %s，实际 %s（%s）'
                       % (args.expect_claude_version, version, claude))
    counts = {'PASS': 0, 'WARN': 0, 'FAIL': 0}
    executed = 0
    with tempfile.TemporaryDirectory(prefix='skills-trigger-snapshot-', dir=str(temp_root)) as directory:
        candidates = Path(directory) / 'skills'
        hashes = snapshot(ROOT, candidates)
        digest = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
        print(f'SNAPSHOT_SHA256={digest} SKILLS={",".join(sorted(SKILLS))} '
              f'MODEL={args.model or "(cli-default)"} AUTH_SOURCE={auth_source} '
              f'CLAUDE_BIN={claude} CLAUDE_VERSION={version}')
        for index, case in enumerate(cases, 1):
            for rep in range(1, args.repeat + 1):
                try:
                    fired = run_case(claude, case['query'], candidates, hashes,
                                     model=args.model, auth_source=auth_source, temp_root=temp_root)
                    state, detail = verdict(case, fired)
                except BlockedError as exc:
                    if args.acceptance:
                        print('BLOCKED/NOT_RUN: ' + str(exc))
                        print('ACCEPTANCE_RESULT=BLOCKED')
                        return 2
                    state, detail = 'FAIL', 'BLOCKED/NOT_RUN: ' + str(exc)
                except subprocess.TimeoutExpired:
                    state, detail = 'FAIL', f'超时（>{TIMEOUT_S}s）'
                except RuntimeError as exc:
                    state, detail = 'FAIL', str(exc)
                counts[state] += 1
                executed += 1
                suffix = f' [repeat {rep}/{args.repeat}]' if args.repeat > 1 else ''
                print(f'[{index}/{len(cases)}]{suffix} {case["skill"]} {state}'
                      + (f' {detail}' if detail else ''), flush=True)
    if executed == 0:
        print('BLOCKED/NOT_RUN: 未执行任何用例')
        if args.acceptance:
            print('ACCEPTANCE_RESULT=BLOCKED')
            return 2
        return 0
    repeat_note = f' × {args.repeat} 次' if args.repeat > 1 else ''
    print(f'共 {len(cases)} 例{repeat_note}: PASS {counts["PASS"]}, '
          f'WARN {counts["WARN"]}, FAIL {counts["FAIL"]} (runs={executed})')
    if args.acceptance:
        ok = counts['FAIL'] == 0 and counts['WARN'] == 0
        print('ACCEPTANCE_RESULT=' + ('PASS' if ok else 'FAIL'))
        return 0 if ok else 1
    return int(bool(counts['FAIL']))


if __name__ == '__main__':
    sys.exit(main())
