#!/usr/bin/env python3
"""架构设计产物机械校验（零依赖，只读）。

校验 HLD 六项内容、固定格式 LLD 八节（含需求/验收关联结构）、ADR 必填节、
标题层级、空章节、围栏与占位残留。语义正确性（边界合理性、取舍质量等）由评审承载。
退出码：0=通过，1=存在违例，2=用法或读取错误（BLOCKED）。
"""
import argparse
import re
import sys
from pathlib import Path

HLD_SECTIONS = [
    ('目标与约束', ('目标与约束', '目标')),
    ('模块与职责', ('模块与职责', '模块')),
    ('依赖与边界', ('依赖与边界', '依赖')),
    ('集成与一致性', ('集成与一致性', '集成')),
    ('数据与安全', ('数据与安全', '数据')),
    ('部署与演进', ('部署与演进', '部署')),
]
LLD_SECTIONS = [
    ('1. 背景与范围', ('背景与范围',)),
    ('2. 模块与接口边界', ('模块与接口边界',)),
    ('3. 数据设计', ('数据设计',)),
    ('4. 流程与状态', ('流程与状态',)),
    ('5. 权限与安全', ('权限与安全',)),
    ('6. 失败与观测', ('失败与观测',)),
    ('7. 测试与验收映射', ('测试与验收映射',)),
    ('8. 风险、回退与开放问题', ('风险、回退与开放问题', '风险与回退')),
]
ADR_SECTIONS = [
    ('背景', ('背景',)),
    ('决策', ('决策',)),
    ('备选方案', ('备选',)),
    ('影响/后果', ('影响', '后果')),
    ('回退', ('回退', '回滚')),
    ('关联或开放问题', ('关联', '开放问题')),
]
PREFIX_TO_TYPE = [('hld-', 'hld'), ('lld-', 'lld'), ('adr-', 'adr')]
HEADING_RE = re.compile(r'^(#{1,6})\s+(.+?)\s*$')
FENCE_RE = re.compile(r'^\s*(`{3,}|~{3,})')
PLACEHOLDER_RE = re.compile(r'<[^<>\n]{1,60}>')


def infer_type(path):
    name = path.name.lower()
    for prefix, kind in PREFIX_TO_TYPE:
        if name.startswith(prefix):
            return kind
    return None


def section_body(lines, headings, keyword):
    for idx, (lineno, level, title) in enumerate(headings):
        if keyword in title:
            end = len(lines) + 1
            for nlineno, nlevel, _ in headings[idx + 1:]:
                if nlevel <= level:
                    end = nlineno
                    break
            return '\n'.join(lines[lineno:end - 1])
    return ''


def _substantive(value):
    text = value.strip()
    return bool(text) and '<' not in text and text.upper() not in {'TBD', 'TODO', 'N/A'} and text not in {'无', '待补', '待确认'}


def table_data_rows(text):
    rows, header_seen = [], False
    for raw in text.splitlines():
        line = raw.strip()
        if not line.startswith('|'):
            header_seen = False
            continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        if all(set(c) <= set('-: ') for c in cells if c):
            continue
        if not header_seen:
            header_seen = True
            continue
        rows.append(cells)
    return rows


def check(path, kind):
    try:
        text = path.read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError) as exc:
        return None, ['读取失败: %s' % exc]
    lines = text.splitlines()
    in_fence, fence_marker = False, None
    headings, visible_lines = [], []
    for lineno, line in enumerate(lines, 1):
        m = FENCE_RE.match(line)
        if m:
            marker = m.group(1)[0]
            if not in_fence:
                in_fence, fence_marker = True, marker
            elif marker == fence_marker:
                in_fence, fence_marker = False, None
            visible_lines.append((lineno, line, True))
            continue
        visible_lines.append((lineno, line, in_fence))
        if not in_fence:
            hm = HEADING_RE.match(line)
            if hm:
                headings.append((lineno, len(hm.group(1)), hm.group(2).strip()))

    violations = []
    if in_fence:
        violations.append(('FENCE', '代码块围栏未闭合'))

    prev = 0
    for lineno, level, title in headings:
        if prev and level > prev + 1:
            violations.append(('HEADING', '标题层级跳级 L%d -> L%d: %s' % (prev, level, title)))
        prev = level

    # 空章节（代码块内容同样算正文）
    heading_lines = [h[0] for h in headings]
    for idx, (lineno, level, title) in enumerate(headings):
        if level < 2:
            continue
        end = heading_lines[idx + 1] if idx + 1 < len(headings) else len(lines) + 1
        body = lines[lineno:end - 1]
        if not any(part.strip() for part in body):
            violations.append(('EMPTY', '空章节: %s（L%d）' % (title, lineno)))

    # 占位残留（表格或字段行中的 <...>）
    for lineno, line, inf in visible_lines:
        if inf:
            continue
        stripped = line.strip()
        if (stripped.startswith('|') or stripped.startswith('-')) and PLACEHOLDER_RE.search(line):
            violations.append(('PLACEHOLDER', 'L%d 残留模板占位符 <...>' % lineno))

    section_titles = [t for _l, lv, t in headings if lv >= 2]
    rules = {'hld': HLD_SECTIONS, 'lld': LLD_SECTIONS, 'adr': ADR_SECTIONS}[kind]
    for label, keywords in rules:
        if not any(kw in title for title in section_titles for kw in keywords):
            violations.append(('SEC', '缺少 %s 必需章节: %s' % (kind, label)))

    if kind == 'lld':
        background = section_body(lines, headings, '背景与范围')
        link = re.search(r'(?m)^\s*[-*]?\s*(?:\*\*)?关联需求(?:编号)?(?:\*\*)?\s*[：:]\s*(.+?)\s*$', background)
        if not link or not _substantive(link.group(1)):
            violations.append(('TRACE', 'LLD 第 1 节缺少具体的关联需求编号'))
        mapping = section_body(lines, headings, '测试与验收映射')
        rows = table_data_rows(mapping)
        if not any(len(row) >= 2 and all(_substantive(c) for c in row[:2]) for row in rows):
            violations.append(('TRACE', 'LLD 第 7 节缺少已填写的需求/验收映射行'))

    return len(headings), [('%s: %s' % (code, msg)) for code, msg in violations]


def main():
    ap = argparse.ArgumentParser(description='架构设计产物机械校验（零依赖）')
    ap.add_argument('artifact', help='HLD / LLD / ADR Markdown 路径')
    ap.add_argument('--type', choices=['hld', 'lld', 'adr'], default=None,
                    help='产物类型；缺省按文件名前缀（hld-/lld-/adr-）推断')
    args = ap.parse_args()
    path = Path(args.artifact)
    if not path.is_file():
        print('check_design_artifacts.py: 文件不存在: %s' % path, file=sys.stderr)
        return 2
    kind = args.type or infer_type(path)
    if not kind:
        print('check_design_artifacts.py: 无法推断产物类型，请用 --type 指定: %s' % path, file=sys.stderr)
        return 2
    count, violations = check(path, kind)
    if count is None:
        for msg in violations:
            print('FAIL: [%s] %s' % (kind, msg), file=sys.stderr)
        print('check_design_artifacts.py: 读取失败，按 BLOCKED 处理', file=sys.stderr)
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
