#!/usr/bin/env python3
"""需求规格与追溯机械校验（零依赖，只读）。

按 references/requirement-trace-template.md 的结构校验：
必需章节、需求/验收表格、需求→验收→追溯覆盖、未决类型与占位残留。
退出码：0=通过，1=存在违例，2=用法或读取错误（BLOCKED）。
"""
import argparse
import re
import sys
from pathlib import Path

REQUIRED_SECTIONS = [
    ('SEC', '范围与目标', ('范围',)),
    ('SEC', '角色与术语', ('角色', '术语')),
    ('SEC', '业务规则', ('业务规则',)),
    ('SEC', '流程与状态机', ('流程', '状态机')),
    ('SEC', '需求条目', ('需求条目',)),
    ('SEC', '验收条件', ('验收条件',)),
    ('SEC', '未决项与假设', ('未决项',)),
    ('SEC', '追溯映射', ('追溯',)),
]
REQ_ID_RE = re.compile(r'\bREQ-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*\b')
AC_ID_RE = re.compile(r'\bAC-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*\b')
PLACEHOLDER_RE = re.compile(r'<[^<>\n]{1,60}>')
OPEN_TYPES = {'OPEN', 'ASSUMPTION'}
H2_RE = re.compile(r'^##\s+(.+?)\s*$')


def split_sections(lines):
    sections, current = {}, None
    for line in lines:
        m = H2_RE.match(line)
        if m:
            current = m.group(1).strip()
            sections.setdefault(current, [])
        elif current is not None:
            sections[current].append(line)
    return sections


def table_rows(section_lines):
    rows = []
    for raw in section_lines:
        line = raw.strip()
        if not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        if not cells or all(set(c) <= set('-: ') for c in cells):
            continue
        if any('需求编号' in c or '验收编号' in c or '编号' == c for c in cells):
            continue
        rows.append(cells)
    return rows


def find_section(sections, keywords):
    # 章节标题须同时命中全部关键词，避免「流程概览」之类近名章节顶替必需章节
    for title, body in sections.items():
        if all(kw in title for kw in keywords):
            return title, body
    return None, None


def check(path):
    violations = []
    try:
        text = path.read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError) as exc:
        return None, ['读取失败: %s' % exc]

    lines = text.splitlines()
    sections = split_sections(lines)
    found = {}
    for code, label, keywords in REQUIRED_SECTIONS:
        title, body = find_section(sections, keywords)
        if title is None:
            violations.append((code, '缺少必需章节: %s' % label))
            continue
        if not any(part.strip() for part in body):
            violations.append((code, '章节内容为空: %s' % title))
        found[label] = body

    # 占位残留检查（仅表格行，避免误伤正文 HTML 标签）
    for lineno, line in enumerate(lines, 1):
        if line.strip().startswith('|') and PLACEHOLDER_RE.search(line):
            violations.append(('PLACEHOLDER', 'L%d 表格残留占位符 <...>' % lineno))

    # 需求条目
    req_ids, req_ok = [], True
    req_body = found.get('需求条目')
    if req_body is not None:
        for row in table_rows(req_body):
            if not REQ_ID_RE.fullmatch(row[0] if row else ''):
                if row and row[0].startswith('<'):
                    continue
                continue
            rid = row[0]
            req_ids.append(rid)
            if len(row) < 5 or any(not c for c in row[:5]):
                violations.append(('REQ', '%s 需求条目列数不足或存在空单元格' % rid))
                req_ok = False
        if not req_ids:
            violations.append(('REQ', '需求条目表没有任何 REQ-* 条目'))
            req_ok = False
        dup = sorted({r for r in req_ids if req_ids.count(r) > 1})
        for rid in dup:
            violations.append(('REQ', '需求编号重复: %s' % rid))
            req_ok = False
        if len(req_ids) != len(set(req_ids)):
            req_ok = False

    # 验收条件
    ac_ids, accepted_reqs = [], set()
    ac_body = found.get('验收条件')
    if ac_body is not None:
        for row in table_rows(ac_body):
            if not row or not AC_ID_RE.fullmatch(row[0]):
                continue
            aid = row[0]
            ac_ids.append(aid)
            if len(row) < 7 or any(not c for c in row[:7]):
                violations.append(('AC', '%s 验收条目列数不足或存在空单元格' % aid))
            linked = set(REQ_ID_RE.findall(' '.join(row[1:2])))
            if not linked:
                violations.append(('AC', '%s 未关联任何 REQ-* 需求' % aid))
            accepted_reqs.update(linked)
        if not ac_ids:
            violations.append(('AC', '验收条件表没有任何 AC-* 条目'))
        for aid in sorted({a for a in ac_ids if ac_ids.count(a) > 1}):
            violations.append(('AC', '验收编号重复: %s' % aid))

    # 需求→验收覆盖
    for rid in sorted(set(req_ids) - accepted_reqs):
        violations.append(('AC', '需求 %s 无对应验收条件' % rid))

    # 追溯映射覆盖（需求与验收）
    trace_body = found.get('追溯映射')
    if trace_body is not None:
        trace_text = '\n'.join(trace_body)
        trace_reqs = set(REQ_ID_RE.findall(trace_text))
        trace_acs = set(AC_ID_RE.findall(trace_text))
        for rid in sorted(set(req_ids) - trace_reqs):
            violations.append(('TRACE', '需求 %s 未出现在追溯映射' % rid))
        for aid in sorted(set(ac_ids) - trace_acs):
            violations.append(('TRACE', '验收 %s 未出现在追溯映射' % aid))
        for row in table_rows(trace_body):
            if row and REQ_ID_RE.fullmatch(row[0]) and len(row) < 4:
                violations.append(('TRACE', '%s 追溯行列数不足' % row[0]))
            if row and REQ_ID_RE.fullmatch(row[0]) and any(not c for c in row[:3]):
                violations.append(('TRACE', '%s 追溯行前 3 列存在空单元格' % row[0]))

    # 未决项类型
    open_body = found.get('未决项与假设')
    if open_body is not None:
        for row in table_rows(open_body):
            if len(row) < 2:
                continue
            kind = row[1].strip().upper()
            if kind and kind not in OPEN_TYPES:
                violations.append(('OPEN', '未决项 %s 类型非法: %s（应为 OPEN/ASSUMPTION）' % (row[0], row[1])))

    stats = {'req': len(req_ids), 'ac': len(ac_ids)}
    return stats, violations


def main():
    ap = argparse.ArgumentParser(description='需求规格与追溯机械校验（零依赖）')
    ap.add_argument('spec', help='需求规格 Markdown 路径')
    args = ap.parse_args()
    path = Path(args.spec)
    if not path.is_file():
        print('check_requirements_spec.py: 文件不存在: %s' % path, file=sys.stderr)
        return 2
    stats, violations = check(path)
    if stats is None:
        for code, msg in violations:
            print('FAIL: [%s] %s' % (code, msg), file=sys.stderr)
        print('check_requirements_spec.py: 读取失败，按 BLOCKED 处理', file=sys.stderr)
        return 2
    for code, msg in violations:
        print('FAIL: [%s] %s' % (code, msg))
    if violations:
        print('FAIL: %s 共 %d 处违例' % (path, len(violations)))
        return 1
    print('PASS: %s（需求 %d 条 / 验收 %d 条，0 处违例）' % (path, stats['req'], stats['ac']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
