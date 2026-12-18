#!/usr/bin/env python3
"""工程文档机械质量机检（零依赖，只读）。

按 quality-rules.md 与 self-check.md 校验通用机械质量：标题层级跳级、空章节、
代码块围栏、本地相对链接目标、禁用表述（对话痕迹/无依据夸饰/TODO/FIXME）。
document-types.md 的章节是默认结构（不增加信息的章节可省略），本脚本不强制齐全。
退出码：0=通过，1=存在违例，2=用法或读取错误（BLOCKED）。
"""
import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

DOC_TYPES = ('adr', 'api', 'hld', 'lld', 'mop', 'plan', 'postmortem', 'prd', 'rfc', 'runbook')

PREFIX_TO_TYPE = [
    ('adr-', 'adr'), ('api-', 'api'), ('hld-', 'hld'), ('lld-', 'lld'),
    ('mop-', 'mop'), ('prd-', 'prd'), ('rfc-', 'rfc'),
    ('runbook-', 'runbook'), ('postmortem-', 'postmortem'), ('plan-', 'plan'),
]

BANNED_PHRASES = [
    ('对话痕迹', '根据您的要求'), ('对话痕迹', '结合之前的讨论'), ('对话痕迹', '以下是本次方案'),
    ('对话痕迹', '以下是'), ('对话痕迹', '如前所述'), ('对话痕迹', '本次调整后'),
    ('对话痕迹', '本次调整'), ('对话痕迹', '之前的版本'), ('元叙述', '本节将介绍'),
    ('无依据夸饰', '性能优异'), ('无依据夸饰', '高性能'), ('无依据夸饰', '高可用'),
    ('无依据夸饰', '安全可靠'), ('无依据夸饰', '先进'), ('无依据夸饰', '优雅'),
    ('无依据夸饰', '支持大规模并发'), ('无依据夸饰', '显著提升'),
    ('待办占位', 'TODO'), ('待办占位', 'FIXME'),
]

FENCE_RE = re.compile(r'^(\s*)(`{3,}|~{3,})(.*)$')
HEADING_RE = re.compile(r'^(#{1,6})\s+(.+?)\s*$')


def infer_type(path):
    name = path.name.lower()
    for prefix, kind in PREFIX_TO_TYPE:
        if name.startswith(prefix):
            return kind
    return None


def strip_fences(lines):
    """Return list of (lineno, text, in_fence) plus fence balanced flag."""
    out, fence = [], None
    for idx, line in enumerate(lines, 1):
        m = FENCE_RE.match(line)
        if m:
            marker = m.group(2)[0]
            if fence is None:
                fence = marker
                out.append((idx, line, True))
                continue
            if marker == fence:
                fence = None
                out.append((idx, line, True))
                continue
        out.append((idx, line, fence is not None))
    return out, fence is None


def check(path, kind):
    violations = []
    try:
        text = path.read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError) as exc:
        return None, ['读取失败: %s' % exc]
    lines = text.splitlines()
    marked, balanced = strip_fences(lines)
    if not balanced:
        violations.append('代码块围栏未闭合')

    headings = []  # (lineno, level, title)
    for lineno, line, in_fence in marked:
        if in_fence:
            continue
        m = HEADING_RE.match(line)
        if m:
            headings.append((lineno, len(m.group(1)), m.group(2).strip()))

    prev_level = 0
    for lineno, level, title in headings:
        if prev_level and level > prev_level + 1:
            violations.append('标题层级跳级 L%d -> L%d: %s' % (prev_level, level, title))
        prev_level = level

    # 空章节：标题后到下一个任意层级标题之间无非空正文（代码块内容同样算正文）
    heading_lines = [h[0] for h in headings]
    for idx, (lineno, level, title) in enumerate(headings):
        if level < 2:
            continue
        end = heading_lines[idx + 1] if idx + 1 < len(headings) else len(lines) + 1
        body = lines[lineno:end - 1]
        if not any(part.strip() for part in body):
            violations.append('空章节: %s (L%d)' % (title, lineno))

    visible = '\n'.join(line for _ln, line, in_fence in marked if not in_fence)

    for kind_label, phrase in BANNED_PHRASES:
        if phrase in visible:
            violations.append('命中禁用表述[%s]: %s' % (kind_label, phrase))

    # 本地相对链接目标存在性
    for lineno, line, in_fence in marked:
        if in_fence:
            continue
        for raw in re.findall(r'!?\[[^\]\n]*\]\(([^)\s]+)(?:\s+[^)]*)?\)', line):
            target = raw.strip('<>')
            parsed = urlsplit(target)
            if parsed.scheme in ('http', 'https', 'mailto') or not parsed.path:
                continue
            candidate = (path.parent / unquote(parsed.path)).resolve()
            if not candidate.exists():
                violations.append('本地链接目标不存在 L%d: %s' % (lineno, target))
    return len(headings), violations


def main():
    ap = argparse.ArgumentParser(description='工程文档结构与质量机检（零依赖）')
    ap.add_argument('document', help='待检查 Markdown 文档路径')
    ap.add_argument('--type', choices=sorted(DOC_TYPES), default=None,
                    help='文档类型（仅用于结果标注）；缺省按文件名前缀推断，无法推断记为 generic')
    args = ap.parse_args()
    path = Path(args.document)
    if not path.is_file():
        print('check_document.py: 文件不存在: %s' % path, file=sys.stderr)
        return 2
    kind = args.type or infer_type(path) or 'generic'
    count, violations = check(path, kind)
    if count is None:
        for msg in violations:
            print('FAIL: [%s] %s' % (kind, msg), file=sys.stderr)
        print('check_document.py: 读取失败，按 BLOCKED 处理', file=sys.stderr)
        return 2
    for msg in violations:
        print('FAIL: [%s] %s' % (kind, msg))
    if violations:
        print('FAIL: %s 共 %d 处违例' % (path, len(violations)))
        return 1
    print('PASS: [%s] %s（%d 个标题，0 处违例）' % (kind, path, count))
    return 0


if __name__ == '__main__':
    sys.exit(main())
