#!/usr/bin/env python3
"""Offline engineering skills-repo structure/static validation.

除仓结构机检外，同时是 GOV-REGISTRY 门的执行器：消费并校验
mv-engineering-governance/registries/ 六张登记表（capabilities/gates/rules/
exemptions/profiles/compatibility），登记数据不在本脚本维护——本脚本是消费方。
"""
import ast
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlsplit

# Sibling import must work on restricted pythons too (embeddable builds skip the
# script directory in sys.path); insert explicitly before the import.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from registry_io import RegistryFormatError, load_registry

ROOT = Path(sys.argv[1]).expanduser().resolve() if __name__ == '__main__' and len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
REGISTRY_SUBDIR = Path('mv-engineering-governance') / 'registries'
STAGE_VALUES = {'design', 'impl', 'build', 'delivery', 'operate', 'cross-cutting'}
LIFECYCLE_VALUES = {'first-release', 'compatibility'}
RULE_LEVELS = {'MUST', 'SHOULD', 'MAY'}
RULE_STATUSES = {'proposed', 'approved', 'deprecated', 'retired'}
EXCEPTION_POLICIES = {'no-exception', 'owner-approval', 'owner-approval-with-evidence'}


def _load_capabilities_registry():
    """skills 阶段/生命周期归属与能力→打包映射的唯一数据源是 capabilities.yaml。"""
    data = load_registry(ROOT / REGISTRY_SUBDIR / 'capabilities.yaml')
    stages = {entry['id']: entry['stage'] for entry in data.get('skills', [])}
    lifecycles = {entry['id']: entry.get('lifecycle', '') for entry in data.get('skills', [])}
    capabilities = {entry['id']: list(entry.get('targets', [])) for entry in data.get('capabilities', [])}
    return stages, lifecycles, capabilities


STAGES, LIFECYCLES, CAPABILITIES = _load_capabilities_registry()
SKILLS = set(STAGES)

# Scripts shipped verbatim in several skills so each installs independently;
# every copy must stay byte-identical so a fix cannot silently miss a sibling.
DUPLICATE_GROUPS = [
    ['mv-git-publisher/scripts/quality-check.sh',
     'mv-backend-engineering/scripts/quality-check.sh',
     'mv-delivery-engineering/scripts/quality-check.sh'],
    ['mv-git-publisher/scripts/security-scan.sh',
     'mv-delivery-engineering/scripts/security-scan.sh'],
    ['mv-toolchain-manager/scripts/doctor.py',
     'mv-delivery-engineering/scripts/doctor.py'],
]


def frontmatter(data):
    """Read the repository's scalar YAML fields, including folded descriptions.

    This is a repository check, not a general YAML parser. Nested optional
    metadata is left to the client's parser; name/description must be strings.
    """
    match = re.match(r'\A---\n(.*?)\n---(?:\n|$)', data, re.S)
    if not match:
        raise ValueError('missing YAML frontmatter')
    fields = {}
    lines = match.group(1).splitlines()
    for index, line in enumerate(lines):
        if not line.strip() or line.startswith('#') or line[0].isspace():
            continue
        field = re.fullmatch(r'([\w-]+):(?:[ \t]+(.*))?', line)
        if not field:
            raise ValueError('malformed frontmatter field: ' + line)
        key, value = field.group(1), field.group(2) or ''
        if key in fields:
            raise ValueError('duplicate frontmatter field: ' + key)
        if key not in ('name', 'description'):
            fields[key] = value
            continue
        if value in ('>', '>-', '>+', '|', '|-', '|+'):
            parts = []
            for continuation in lines[index + 1:]:
                if continuation and not continuation[0].isspace():
                    break
                parts.append(continuation.strip())
            value = (' ' if value.startswith('>') else '\n').join(parts).strip()
        elif value.startswith('"'):
            # YAML double-quoted strings used here share Python's common escapes.
            value = ast.literal_eval(value)
            if not isinstance(value, str):
                raise ValueError(key + ' must be a string')
        elif value.startswith("'"):
            if not re.fullmatch(r"'(?:[^']|'')*'", value):
                raise ValueError('invalid single-quoted ' + key)
            value = value[1:-1].replace("''", "'")
        else:
            if ': ' in value or value.startswith(('[', '{', '&', '*', '!', '#', '@', '`')):
                raise ValueError('quote YAML special characters in ' + key)
            value = re.split(r'\s+#', value, maxsplit=1)[0].rstrip()
            if value.lower() in ('true', 'false', 'null', '~') or re.fullmatch(r'[+-]?\d+(?:\.\d+)?', value):
                raise ValueError(key + ' must be a string')
        fields[key] = value
    return fields, data[match.end():]


def metadata_errors(data, directory):
    errors = []
    try:
        fields, body = frontmatter(data)
    except (ValueError, SyntaxError) as exc:
        return ['Bad frontmatter: ' + str(exc)]
    name = fields.get('name', '')
    description = fields.get('description', '')
    if not 1 <= len(name) <= 64 or not re.fullmatch(r'mv-[a-z0-9]+(?:-[a-z0-9]+)*', name):
        errors.append('name must be mv-prefixed kebab-case and at most 64 characters')
    if name != directory:
        errors.append('name must match its directory')
    if not description.strip() or len(description) > 1024:
        errors.append('description must contain 1–1024 characters')
    if re.search(r'<[^>]+>', name + description):
        errors.append('name/description must not contain XML tags')
    if len(body.splitlines()) > 500:
        errors.append('SKILL.md body exceeds repository limit of 500 lines')
    return errors


def agent_manifest_errors(text):
    """Weak check on the optional distributer CLI display manifest.

    short_description is presentation copy maintained by hand beside the
    authoritative SKILL.md description; only shape and length are enforced,
    not wording equality with the description.
    """
    errors = []
    short = re.search(r'^[ \t]*short_description:\s*"([^"]*)"\s*$', text, re.M)
    if not short:
        errors.append('short_description must be a non-empty double-quoted string')
    elif not short.group(1).strip():
        errors.append('short_description must be non-empty')
    elif len(short.group(1)) > 200:
        errors.append('short_description exceeds 200 characters')
    display = re.search(r'^[ \t]*display_name:\s*"([^"]*)"\s*$', text, re.M)
    if not display or not display.group(1).strip():
        errors.append('display_name must be a non-empty double-quoted string')
    return errors


def local_link_errors(path, data, root):
    """Check file destinations, excluding fenced examples and remote links."""
    errors = []
    text = re.sub(r'^(`{3,}|~{3,}).*?^\1[^\n]*$', '', data, flags=re.M | re.S)
    for raw in re.findall(r'!?\[[^\]\n]*\]\((<[^>]+>|[^\s)]+)(?:\s+[^)]*)?\)', text):
        target = raw.strip('<>')
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue
        destination = (path.parent / unquote(parsed.path)).resolve()
        if not destination.is_relative_to(root.resolve()):
            errors.append('Local link escapes bundle: ' + target)
        elif not destination.exists():
            errors.append('Broken local link: ' + target)
    return errors


def cross_reference_errors(root, skills):
    """Resolve plain-text mv-* mentions against shipped skills.

    Boundary sentences such as 「X 归 mv-delivery-engineering」 are prose, not
    Markdown links, so the link check never sees them; checking them here
    surfaces rename drift at validate time. docs/ stays out of scope: the
    conventions document holds abstract placeholders such as mv-Y. Foundation
    asset artifacts (mv-boot-starter-*, mv-parent, mv-foundation) are another
    namespace owned by the asset registry, not the skill registry — prefix
    carve-out keeps rename drift detection on the skill namespace only.
    """
    artifacts = ('mv-boot-starter', 'mv-parent', 'mv-foundation', 'mv-templates', 'mv-react-kit', 'mv-template')
    errors = []
    pattern = re.compile(r'\bmv-[a-z0-9]+(?:-[a-z0-9]+)*\b')
    targets = [root / 'README.md']
    for name in sorted(skills):
        skill = root / name
        targets.append(skill / 'SKILL.md')
        references = skill / 'references'
        if references.is_dir():
            targets.extend(sorted(references.glob('*.md')))
    for path in targets:
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        for token in sorted(set(pattern.findall(path.read_text(encoding='utf-8')))):
            if token not in skills and not token.startswith(artifacts):
                errors.append(f'{relative}: mention of unknown skill: {token}')
    return errors


REGISTRY_ENTRY_KEYS = {
    'skills': {'id', 'stage', 'lifecycle'},
    'capabilities': {'id', 'targets'},
    'gates': {'id', 'owner', 'verifies', 'executor', 'status'},
    'rules': {'id', 'owner', 'source', 'level', 'title', 'applies_to', 'verification', 'exception_policy', 'introduced_in', 'status'},
    'applies_to': {'scope'},
    'verification': {'automated', 'review'},
    'exemptions': {'rule', 'scope', 'reason', 'risk', 'alternative', 'approver', 'expires', 'evidence'},
    'profiles': {'id', 'kind', 'status', 'source', 'parent'},
    'compatibility': {'baseline', 'status', 'replaces', 'migration'},
}


def _unknown_keys(entry, allowed, label):
    return ['%s: 未知字段: %s' % (label, key) for key in sorted(set(entry) - allowed)]


def anchored_source_errors(root, ref, label):
    """真源指针 path#anchor 可解析：文件存在、不出仓、锚点命中标题或粗体条款词。"""
    path_part, _, anchor = ref.partition('#')
    if not path_part or not anchor:
        return ['%s: 真源指针须为 path#anchor 形态: %s' % (label, ref)]
    target = (root / path_part).resolve()
    if not target.is_relative_to(root.resolve()):
        return ['%s: 真源指针越出仓根: %s' % (label, ref)]
    if not target.is_file():
        return ['%s: 真源文件不存在: %s' % (label, ref)]
    text = target.read_text(encoding='utf-8')
    headings = {m.group(1).strip() for m in re.finditer(r'^#{1,6}\s+(.+?)\s*$', text, re.M)}
    if anchor in headings or ('**%s**' % anchor) in text:
        return []
    return ['%s: 真源锚点不可解析: %s' % (label, ref)]


def skill_lifecycle_errors(lifecycles):
    errors = []
    for skill_id, lifecycle in sorted(lifecycles.items()):
        if lifecycle not in LIFECYCLE_VALUES:
            errors.append('capabilities.yaml skills: %s: lifecycle 须 first-release/compatibility: %s' % (skill_id, lifecycle))
    if not any(v == 'first-release' for v in lifecycles.values()):
        errors.append('capabilities.yaml skills: 至少需声明一个 first-release skill')
    return errors


def capability_registry_errors(skill_ids, entries):
    """能力域登记：ID 唯一、目标非空且解析到已注册 skill、无重复目标、每个 skill 至少归属一个能力域。"""
    errors, seen, covered = [], set(), set()
    for entry in entries:
        label = 'capabilities.yaml capabilities: %s' % entry.get('id', '?')
        errors.extend(_unknown_keys(entry, REGISTRY_ENTRY_KEYS['capabilities'], label))
        capability_id = entry.get('id', '')
        if not capability_id or capability_id in seen:
            errors.append('%s: 能力域 ID 缺失或重复' % label)
        seen.add(capability_id)
        targets = entry.get('targets')
        if not isinstance(targets, list) or not targets:
            errors.append('%s: targets 须为非空列表' % label)
            continue
        if len(set(targets)) != len(targets):
            errors.append('%s: targets 含重复项' % label)
        for target in targets:
            if not target.startswith('mv-'):
                errors.append('%s: 能力目标须为 mv- 前缀 skill id: %s' % (label, target))
            elif target not in skill_ids:
                errors.append('%s: 能力目标未解析到已注册 skill: %s' % (label, target))
            else:
                covered.add(target)
    for skill_id in sorted(skill_ids - covered):
        errors.append('capabilities.yaml: skill 未映射到任何能力域: %s' % skill_id)
    return errors


def _load_list(root, name, key):
    """Load one registry file; returns (entries, errors) — parse failures short-circuit checks."""
    try:
        data = load_registry(root / REGISTRY_SUBDIR / name)
    except (RegistryFormatError, OSError) as exc:
        return [], ['%s: %s' % (name, exc)]
    entries = data.get(key, [])
    if not isinstance(entries, list):
        return [], ['%s: %s 须为列表' % (name, key)]
    return entries, []


def gate_registry_errors(root, skills, entries=None):
    """门禁绑定登记：ID 唯一、owner 解析到已发布 skill、active 有执行器且路径存在、planned 无执行器。"""
    if entries is None:
        entries, errors = _load_list(root, 'gates.yaml', 'gates')
    else:
        errors = []
    gates, seen = {}, set()
    for entry in entries:
        label = 'gates.yaml: %s' % entry.get('id', '?')
        errors.extend(_unknown_keys(entry, REGISTRY_ENTRY_KEYS['gates'], label))
        gate_id = entry.get('id', '')
        if not re.fullmatch(r'[A-Z0-9]+(?:-[A-Z0-9]+)*', gate_id):
            errors.append('%s: 门 ID 须大写词与连字符: %s' % (label, gate_id))
        if gate_id in seen:
            errors.append('%s: 门 ID 重复' % label)
        seen.add(gate_id)
        if entry.get('owner') not in skills:
            errors.append('%s: owner 未解析到已发布 skill: %s' % (label, entry.get('owner')))
        status = entry.get('status', '')
        if status not in ('active', 'planned'):
            errors.append('%s: status 须 active/planned: %s' % (label, status))
        executor = entry.get('executor')
        if status == 'active':
            if not isinstance(executor, list) or not executor:
                errors.append('%s: active 门必须绑执行器列表' % label)
            else:
                for exe in executor:
                    path = (root / exe).resolve()
                    if not path.is_relative_to(root.resolve()) or not path.is_file():
                        errors.append('%s: 执行器不存在: %s' % (label, exe))
        elif executor:
            errors.append('%s: planned 门不得绑执行器' % label)
        gates[gate_id] = entry
    return errors, gates


def rule_registry_errors(root, skills, gates, entries=None):
    """规则登记：编号/owner/真源锚点可解析、MUST 有验证、automated 只绑 active 门、proposed 不绑现行门禁。"""
    if entries is None:
        entries, errors = _load_list(root, 'rules.yaml', 'rules')
    else:
        errors = []
    rules, seen = {}, set()
    for entry in entries:
        label = 'rules.yaml: %s' % entry.get('id', '?')
        errors.extend(_unknown_keys(entry, REGISTRY_ENTRY_KEYS['rules'], label))
        rule_id = entry.get('id', '')
        if not re.fullmatch(r'[A-Z]{2,6}(?:-[A-Z]{2,8})+-\d{3}', rule_id):
            errors.append('%s: 规则编号须 域-族-序号 形态: %s' % (label, rule_id))
        if rule_id in seen:
            errors.append('%s: 规则编号重复' % label)
        seen.add(rule_id)
        if entry.get('owner') not in skills:
            errors.append('%s: owner 未解析到已发布 skill: %s' % (label, entry.get('owner')))
        source = entry.get('source', '')
        if source:
            errors.extend(anchored_source_errors(root, source, label))
        else:
            errors.append('%s: 缺真源指针 source' % label)
        if entry.get('level') not in RULE_LEVELS:
            errors.append('%s: level 须 MUST/SHOULD/MAY: %s' % (label, entry.get('level')))
        if not entry.get('title'):
            errors.append('%s: 缺 title' % label)
        applies = entry.get('applies_to')
        if not isinstance(applies, dict) or not applies.get('scope'):
            errors.append('%s: applies_to.scope 必填' % label)
        else:
            errors.extend(_unknown_keys(applies, REGISTRY_ENTRY_KEYS['applies_to'], label))
        verification = entry.get('verification', {})
        if not isinstance(verification, dict):
            errors.append('%s: verification 须为映射' % label)
            verification = {}
        else:
            errors.extend(_unknown_keys(verification, REGISTRY_ENTRY_KEYS['verification'], label))
        automated = verification.get('automated', [])
        review = verification.get('review', [])
        if entry.get('level') == 'MUST' and not automated and not review:
            errors.append('%s: MUST 条款须登记验证（机检门或人工评审）' % label)
        if entry.get('exception_policy') not in EXCEPTION_POLICIES:
            errors.append('%s: exception_policy 取值非法: %s' % (label, entry.get('exception_policy')))
        active_refs = []
        for gate_id in automated:
            if gate_id not in gates:
                errors.append('%s: automated 绑定的门未登记: %s' % (label, gate_id))
                continue
            if gates[gate_id].get('status') != 'active':
                errors.append('%s: automated 只绑 active 门: %s' % (label, gate_id))
            else:
                active_refs.append(gate_id)
        status = entry.get('status', '')
        if status not in RULE_STATUSES:
            errors.append('%s: status 取值非法: %s' % (label, status))
        if status == 'proposed' and active_refs:
            errors.append('%s: proposed 规则不得绑现行门禁: %s' % (label, ', '.join(active_refs)))
        rules[rule_id] = entry
    return errors, rules


def exemption_registry_errors(root, rules, today, entries=None):
    """例外登记：六要素齐备、条款已登记且可豁免、禁全局豁免、期限未过期。"""
    if entries is None:
        entries, errors = _load_list(root, 'exemptions.yaml', 'exemptions')
    else:
        errors = []
    for entry in entries:
        label = 'exemptions.yaml: %s' % entry.get('rule', '?')
        errors.extend(_unknown_keys(entry, REGISTRY_ENTRY_KEYS['exemptions'], label))
        for field in ('rule', 'scope', 'reason', 'risk', 'alternative', 'approver', 'expires'):
            if not entry.get(field):
                errors.append('%s: 缺 %s' % (label, field))
        rule_id = entry.get('rule', '')
        if rule_id in rules:
            policy = rules[rule_id].get('exception_policy')
            if policy == 'no-exception':
                errors.append('%s: 条款不接受例外（no-exception）' % label)
            if policy == 'owner-approval-with-evidence' and not entry.get('evidence'):
                errors.append('%s: 该条款例外须附 evidence' % label)
        elif rule_id:
            errors.append('%s: 例外的条款未登记: %s' % (label, rule_id))
        if entry.get('scope') == '*':
            errors.append('%s: 禁止全局豁免' % label)
        expires = entry.get('expires', '')
        try:
            expiry = date.fromisoformat(expires)
        except ValueError:
            if expires:
                errors.append('%s: 失效期限须 YYYY-MM-DD: %s' % (label, expires))
        else:
            if expiry < today:
                errors.append('%s: 例外已过期须复审: %s' % (label, expires))
    return errors


def profile_registry_errors(root, skills, entries=None):
    """画像登记：团队级画像 ID 唯一、类别与状态合法、真源锚点可解析。"""
    if entries is None:
        entries, errors = _load_list(root, 'profiles.yaml', 'profiles')
    else:
        errors = []
    seen = set()
    for entry in entries:
        label = 'profiles.yaml: %s' % entry.get('id', '?')
        errors.extend(_unknown_keys(entry, REGISTRY_ENTRY_KEYS['profiles'], label))
        profile_id = entry.get('id', '')
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', profile_id):
            errors.append('%s: 画像 ID 须 kebab 形态: %s' % (label, profile_id))
        if profile_id in seen:
            errors.append('%s: 画像 ID 重复' % label)
        seen.add(profile_id)
        if entry.get('kind') not in {'technical', 'runtime-form', 'product', 'environment', 'composition'}:
            errors.append('%s: kind 取值非法: %s' % (label, entry.get('kind')))
        if entry.get('status') not in {'adopted', 'planned'}:
            errors.append('%s: status 须 adopted/planned: %s' % (label, entry.get('status')))
        source = entry.get('source', '')
        if source:
            errors.extend(anchored_source_errors(root, source, label))
        else:
            errors.append('%s: 缺真源指针 source' % label)
        parent = entry.get('parent')
        if parent is not None and parent not in {e.get('id') for e in entries}:
            errors.append('%s: parent 未登记: %s' % (label, parent))
    return errors


def compatibility_registry_errors(root, entries=None):
    """兼容性登记：基线 ID 唯一、状态合法、current 唯一、引用与迁移锚点可解析。"""
    if entries is None:
        entries, errors = _load_list(root, 'compatibility.yaml', 'compatibility')
    else:
        errors = []
    seen, current = set(), []
    for entry in entries:
        label = 'compatibility.yaml: %s' % entry.get('baseline', '?')
        errors.extend(_unknown_keys(entry, REGISTRY_ENTRY_KEYS['compatibility'], label))
        baseline = entry.get('baseline', '')
        if not baseline:
            errors.append('%s: 缺 baseline' % label)
        elif baseline in seen:
            errors.append('%s: 基线 ID 重复' % label)
        seen.add(baseline)
        if entry.get('status') not in {'current', 'maintained-legacy', 'deprecated'}:
            errors.append('%s: status 取值非法: %s' % (label, entry.get('status')))
        if entry.get('status') == 'current':
            current.append(baseline)
        migration = entry.get('migration')
        if migration:
            errors.extend(anchored_source_errors(root, migration, label))
    for entry in entries:
        replaces = entry.get('replaces')
        if replaces is not None and replaces not in seen:
            errors.append('compatibility.yaml: %s: replaces 未登记: %s' % (entry.get('baseline', '?'), replaces))
    if len(current) > 1:
        errors.append('compatibility.yaml: current 基线只能一行: %s' % ', '.join(current))
    return errors


def validate():
    errors = []
    def error(msg): errors.append(msg)

    if (ROOT / '.claude-plugin').exists():
        error('.claude-plugin must not exist (plugin/marketplace packaging deferred)')
    found = {p.name for p in ROOT.iterdir() if p.is_dir() and (p / 'SKILL.md').is_file()}
    if found != SKILLS:
        error(f'expected skills {sorted(SKILLS)}, found {sorted(found)}')
    if set(STAGES) != SKILLS:
        error(f'STAGES registry must cover exactly the skill set: missing {sorted(SKILLS - set(STAGES))}, extra {sorted(set(STAGES) - SKILLS)}')
    bad_stages = sorted({v for v in STAGES.values()} - STAGE_VALUES)
    if bad_stages:
        error(f'unknown stage values: {bad_stages}')
    try:
        capability_data = load_registry(ROOT / REGISTRY_SUBDIR / 'capabilities.yaml')
    except (RegistryFormatError, OSError) as exc:
        error('capabilities.yaml: %s' % exc)
        capability_data = {}
    skill_entries = capability_data.get('skills', [])
    capability_entries = capability_data.get('capabilities', [])
    if not isinstance(skill_entries, list) or not isinstance(capability_entries, list):
        error('capabilities.yaml: skills/capabilities 须为列表')
    else:
        seen_skills = set()
        for entry in skill_entries:
            label = 'capabilities.yaml skills: %s' % entry.get('id', '?')
            errors.extend(_unknown_keys(entry, REGISTRY_ENTRY_KEYS['skills'], label))
            skill_id = entry.get('id', '')
            if not re.fullmatch(r'mv-[a-z0-9]+(?:-[a-z0-9]+)*', skill_id):
                error('%s: skill id 须 mv- kebab 形态: %s' % (label, skill_id))
            if skill_id in seen_skills:
                error('%s: skill ID 重复' % label)
            seen_skills.add(skill_id)
            if entry.get('stage') not in STAGE_VALUES:
                error('%s: stage 取值非法: %s' % (label, entry.get('stage')))
        for message in skill_lifecycle_errors(LIFECYCLES):
            error(message)
        for message in capability_registry_errors(SKILLS, capability_entries):
            error(message)
        targets = sorted({t for ids in CAPABILITIES.values() for t in ids})
        readme_path = ROOT / 'README.md'
        readme_text = readme_path.read_text(encoding='utf-8') if readme_path.is_file() else ''
        for skill_id in sorted(SKILLS):
            if ('`%s`' % skill_id) not in readme_text:
                error('README.md 未列出已注册 skill: %s' % skill_id)
    for name in sorted(SKILLS & found):
        path = ROOT / name / 'SKILL.md'
        data = path.read_text(encoding='utf-8')
        for message in metadata_errors(data, name):
            error(f'{name}: {message}')
        for ref in re.findall(r'\$\{SKILL_ROOT\}/(scripts/[\w./-]+)', data):
            if not (path.parent / ref).is_file():
                error(f'Broken script: {name}/{ref}')
        for ref in set(re.findall(r'`(?:\$\{SKILL_ROOT\}/)?(templates/[\w./-]+)`', data)):
            if not (path.parent / ref).is_file():
                error(f'Broken template: {name}/{ref}')
        if '${SKILL_ROOT}' in data and 'SKILL_ROOT`' not in data:
            error(f'SKILL_ROOT must be documented: {name}')
        manifest = path.parent / 'agents' / 'openai.yaml'
        if manifest.is_file():
            for message in agent_manifest_errors(manifest.read_text(encoding='utf-8')):
                error(f'{name}/agents/openai.yaml: {message}')

    for path in sorted(ROOT.rglob('*.md')):
        if any(part.startswith('.') for part in path.relative_to(ROOT).parts):
            continue
        for message in local_link_errors(path, path.read_text(encoding='utf-8'), ROOT):
            error(f'{path.relative_to(ROOT)}: {message}')

    for message in cross_reference_errors(ROOT, SKILLS):
        error(message)

    gate_errors, gates = gate_registry_errors(ROOT, SKILLS)
    for message in gate_errors:
        error(message)
    rule_errors, rules = rule_registry_errors(ROOT, SKILLS, gates)
    for message in rule_errors:
        error(message)
    for message in exemption_registry_errors(ROOT, rules, date.today()):
        error(message)
    for message in profile_registry_errors(ROOT, SKILLS):
        error(message)
    for message in compatibility_registry_errors(ROOT):
        error(message)

    for group in DUPLICATE_GROUPS:
        if not all((ROOT / f).is_file() for f in group):
            error(f'Duplicate group incomplete: {group}')
            continue
        blobs = [(ROOT / f).read_bytes() for f in group]
        if any(blob != blobs[0] for blob in blobs[1:]):
            error(f'Drifted duplicate copies: {group[0]} vs {[f for f, blob in zip(group, blobs) if blob != blobs[0]]}')

    bash = 'bash'
    if os.name == 'nt':
        exe = Path(os.environ.get('ProgramFiles', 'C:/Program Files')) / 'Git/bin/bash.exe'
        if not exe.exists():
            error('shell syntax checks skipped: Git Bash not found')
            bash = None
        else:
            bash = str(exe)
    if bash:
        for path in sorted(ROOT.rglob('*.sh')):
            with path.open('rb') as fh:
                proc = subprocess.run([bash, '-n'], stdin=fh, capture_output=True, text=True)
            if proc.returncode:
                error(f'Shell syntax error: {path} {proc.stderr}')
    for path in sorted(ROOT.rglob('*.py')):
        proc = subprocess.run([sys.executable, '-m', 'py_compile', str(path)], capture_output=True, text=True)
        if proc.returncode:
            error(f'Python syntax error: {path} {proc.stderr}')

    for message in errors:
        print('FAIL:', message)
    if not errors:
        print(f'PASS: {len(SKILLS)} skills / {len(CAPABILITIES)} capabilities -> {len(targets)} packaged targets; declared/assets consistency; lifecycle; metadata limits; local links; cross-skill mentions; registries (gates/rules/exemptions/profiles/compatibility); scripts; duplicates; agent manifests; Python + shell syntax')
    return int(bool(errors))


if __name__ == '__main__':
    sys.exit(validate())
