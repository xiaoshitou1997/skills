#!/usr/bin/env python3
"""Offline engineering skills-repo structure/static validation."""
import ast
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(sys.argv[1]).expanduser().resolve() if __name__ == '__main__' and len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
SKILLS = {
    'mv-engineering-governance',
    'mv-interaction-design',
    'mv-requirements-engineering',
    'mv-architecture-design',
    'mv-technical-documentation',
    'mv-diagram-authoring',
    'mv-project-bootstrap',
    'mv-backend-engineering',
    'mv-frontend-engineering',
    'mv-database-engineering',
    'mv-integration-engineering',
    'mv-testing-engineering',
    'mv-design-system',
    'mv-delivery-engineering',
    'mv-git-publisher',
    'mv-reliability-engineering',
    'mv-security-engineering',
    'mv-toolchain-manager',
    'mv-performance-engineering',
    'mv-software-evolution',
    'mv-platform-engineering',
}

# SDLC stage ownership for the division-of-labor vocabulary (authoring-rules 命名先例);
# stages are declared metadata, deliberately absent from skill names.
# mv-delivery-engineering 覆盖 build+delivery 两段,按交付伞词登记为 delivery。
STAGES = {
    'mv-requirements-engineering': 'design',
    'mv-architecture-design': 'design',
    'mv-technical-documentation': 'design',
    'mv-engineering-governance': 'cross-cutting',
    'mv-interaction-design': 'design',
    'mv-diagram-authoring': 'design',
    'mv-project-bootstrap': 'design',
    'mv-backend-engineering': 'impl',
    'mv-frontend-engineering': 'impl',
    'mv-database-engineering': 'impl',
    'mv-integration-engineering': 'impl',
    'mv-testing-engineering': 'impl',
    'mv-design-system': 'impl',
    'mv-delivery-engineering': 'delivery',
    'mv-reliability-engineering': 'operate',
    'mv-git-publisher': 'cross-cutting',
    'mv-toolchain-manager': 'cross-cutting',
    'mv-security-engineering': 'cross-cutting',
    'mv-performance-engineering': 'cross-cutting',
    'mv-software-evolution': 'cross-cutting',
    'mv-platform-engineering': 'cross-cutting',
}
STAGE_VALUES = {'design', 'impl', 'build', 'delivery', 'operate', 'cross-cutting'}

# EECS V1.1 目标架构的能力域→打包 skill 映射（19 能力、21 打包；1:N 两条：
# development-workflow→toolchain-manager+git-publisher、technical-documentation→technical-documentation+diagram-authoring）。
# R1 登记目标态账本：目标 ID 未落地为目录前不进 SKILLS；R2-R4 拆分/更名批次落地时
# 同步改 SKILLS/STAGES 与本表；跨文件提及未落地 ID 仍由 cross-reference 检查拦截。
CAPABILITIES = {
    'engineering-governance': ['mv-engineering-governance'],
    'project-bootstrap': ['mv-project-bootstrap'],
    'development-workflow': ['mv-toolchain-manager', 'mv-git-publisher'],
    'requirements-engineering': ['mv-requirements-engineering'],
    'architecture-design': ['mv-architecture-design'],
    'technical-documentation': ['mv-technical-documentation', 'mv-diagram-authoring'],
    'integration-engineering': ['mv-integration-engineering'],
    'backend-engineering': ['mv-backend-engineering'],
    'database-engineering': ['mv-database-engineering'],
    'frontend-engineering': ['mv-frontend-engineering'],
    'design-system': ['mv-design-system'],
    'interaction-design': ['mv-interaction-design'],
    'testing-engineering': ['mv-testing-engineering'],
    'security-engineering': ['mv-security-engineering'],
    'performance-engineering': ['mv-performance-engineering'],
    'software-evolution': ['mv-software-evolution'],
    'platform-engineering': ['mv-platform-engineering'],
    'delivery-engineering': ['mv-delivery-engineering'],
    'reliability-engineering': ['mv-reliability-engineering'],
}
CAPABILITY_COUNT = 19
PACKAGED_TARGET_COUNT = 21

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
    conventions document holds abstract placeholders such as mv-Y.
    """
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
            if token not in skills:
                errors.append(f'{relative}: mention of unknown skill: {token}')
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
    if len(CAPABILITIES) != CAPABILITY_COUNT:
        error(f'capability registry must hold exactly {CAPABILITY_COUNT} capabilities, found {len(CAPABILITIES)}')
    targets = sorted({t for ids in CAPABILITIES.values() for t in ids})
    if len(targets) != PACKAGED_TARGET_COUNT:
        error(f'capability map must cover exactly {PACKAGED_TARGET_COUNT} packaged skill targets, found {len(targets)}: {targets}')
    bad_targets = sorted(t for t in targets if not t.startswith('mv-'))
    if bad_targets:
        error(f'capability targets must be mv-prefixed skill ids: {bad_targets}')
    pending = sorted(t for t in targets if t not in SKILLS)
    if pending:
        print('INFO: capability targets pending materialization (R2-R4 splits/renames): ' + ', '.join(pending))
    carriers = sorted(SKILLS - set(targets))
    if carriers:
        print('INFO: current carriers pending split/rename (R2-R4): ' + ', '.join(carriers))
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
        print(f'PASS: {len(SKILLS)} skills / {len(CAPABILITIES)} capabilities -> {len(targets)} packaged targets; metadata limits; local links; cross-skill mentions; capability map; scripts; duplicates; agent manifests; Python + shell syntax')
    return int(bool(errors))


if __name__ == '__main__':
    sys.exit(validate())
