#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""审查报告机检（零依赖，mv-code-review）。

校验 Markdown 审查报告是否满足 references/report-template.md 的必填结构与阻断判定一致性。
用法：python3 check_review_report.py <report.md>
退出码：0 = 零违例；1 = 存在违例（逐条输出 [RRn] 到 stdout）；2 = 用法或读取错误（到 stderr）。
"""
import re
import sys

REQUIRED_SECTIONS = ['审查基本信息', '结论', '问题清单', '已验证检查', '复验记录', '未执行/阻塞项']
REQUIRED_INFO = ['审查对象', '基线提交', '工作区状态', '审查日期', '审查者', '适用专业', '审查模式']
SEVERITIES = ('BLOCKER', 'MAJOR', 'MINOR', 'NIT')
BLOCKING = ('BLOCKER', 'MAJOR')
ISSUE_STATUSES = ('待修', '已修', '复验中', '已关闭', '不修复')
REVERIFY_CONCLUSIONS = ('已关闭', '部分修复', '未修复', '待验证')
PLACEHOLDERS = {'', '-', '—', '--', 'TBD', '待填', '待补充', 'TODO', 'todo'}
ISSUE_HEADERS = ['编号', '级别', '位置', '问题与影响', '证据', '专业真源', '状态']
VERIFIED_HEADERS = ['检查', '命令', '退出码', '结果标记行']
REVERIFY_HEADERS = ['编号', '修复摘要', '复验命令', '结论']


def norm(text):
    return text.replace('　', ' ').strip().strip('`').strip()


def norm_section(name):
    name = re.sub(r'^\d+[.、)]\s*', '', name.strip())
    return re.sub(r'\s+', '', name).replace('／', '/')


def split_sections(text):
    sections = {}
    current = None
    required = {norm_section(name) for name in REQUIRED_SECTIONS}
    for line in text.splitlines():
        match = re.match(r'^#{2,4}\s+(.+?)\s*$', line)
        if match:
            key = norm_section(match.group(1))
            if key in required:
                current = key
                sections.setdefault(current, [])
                continue
            if current is not None:
                sections[current].append(line)
            continue
        if current is not None:
            sections[current].append(line)
    return sections


def section_key(sections, wanted):
    target = norm_section(wanted)
    for key in sections:
        if key == target:
            return key
    return None


def parse_tables(lines):
    tables, current = [], []
    for line in lines:
        if line.strip().startswith('|') and line.strip().endswith('|'):
            current.append(line.strip())
        elif current:
            tables.append(current)
            current = []
    if current:
        tables.append(current)
    result = []
    for table in tables:
        rows = []
        for raw in table:
            body = raw.strip()
            if body.startswith('|'):
                body = body[1:]
            if body.endswith('|') and not body.endswith('\\|'):
                body = body[:-1]
            cells = [norm(cell.replace('\\|', '|')) for cell in re.split(r'(?<!\\)\|', body)]
            if cells and all(re.fullmatch(r':?-{3,}:?', cell) for cell in cells if cell):
                continue
            rows.append(cells)
        if rows:
            result.append(rows)
    return result


def is_placeholder(value):
    return norm(value) in PLACEHOLDERS


def section_is_none(lines):
    body = [line.strip() for line in lines if line.strip() and not line.strip().startswith('|')]
    compact = ''.join(body)
    return compact in ('无', '无。', '无问题', '无问题。')


def parse_conclusion(lines):
    for line in lines:
        match = re.match(r'^\s*[-*]?\s*结论\s*[：:]\s*(.+?)\s*$', line)
        if match:
            value = norm(match.group(1))
            if value.startswith('通过'):
                return '通过', value
            if value.startswith('阻断'):
                return '阻断', value
            if value.startswith('需复验'):
                return '需复验', value
            return None, value
    return None, ''


def check_report(text):
    violations = []
    sections = split_sections(text)
    keys = {}
    for wanted in REQUIRED_SECTIONS:
        key = section_key(sections, wanted)
        if key is None:
            violations.append(('RR1', '缺少必填章节: ' + wanted))
        else:
            keys[wanted] = key

    info = {}
    if '审查基本信息' in keys:
        for line in sections[keys['审查基本信息']]:
            match = re.match(r'^\s*[-*]?\s*(?:\*\*)?([^：:*]+?)(?:\*\*)?\s*[：:]\s*(.*?)\s*$', line)
            if match:
                info[norm(match.group(1))] = norm(match.group(2))
        for field in REQUIRED_INFO:
            key = next((name for name in info if name.startswith(field)), None)
            if key is None:
                violations.append(('RR2', '审查基本信息缺字段: ' + field))
            elif is_placeholder(info[key]):
                violations.append(('RR2', '审查基本信息字段为空或占位: ' + field))
        mode_key = next((name for name in info if name.startswith('审查模式')), None)
        if mode_key is not None and info[mode_key] and '只读' not in info[mode_key]:
            violations.append(('RR12', '审查模式必须为只读: ' + info[mode_key]))

    conclusion = None
    if '结论' in keys:
        conclusion, raw = parse_conclusion(sections[keys['结论']])
        if conclusion is None:
            violations.append(('RR3', '结论须为 通过 / 阻断 / 需复验，实际: ' + (raw or '缺失')))

    issues = []
    if '问题清单' in keys:
        lines = sections[keys['问题清单']]
        tables = parse_tables(lines)
        if not tables:
            if not section_is_none(lines):
                violations.append(('RR4', '问题清单缺少可解析表格（无问题时写「无」）'))
        else:
            rows = tables[0]
            header = rows[0]
            positions = {}
            for required in ISSUE_HEADERS:
                index = next((i for i, cell in enumerate(header) if cell.startswith(required)), None)
                if index is None:
                    violations.append(('RR4', '问题清单表头缺列: ' + required))
                else:
                    positions[required] = index
            if len(positions) == len(ISSUE_HEADERS):
                seen = set()
                for row in rows[1:]:
                    if section_is_none([' '.join(row)]):
                        continue
                    cells = row + [''] * (max(positions.values()) + 1 - len(row))
                    issue = {name: cells[index] for name, index in positions.items()}
                    if issue['编号'] == '无':
                        continue
                    issue_id = issue['编号']
                    if not re.fullmatch(r'CR-\d+', issue_id):
                        violations.append(('RR5', '问题编号须为 CR-数字: ' + (issue_id or '空')))
                    elif issue_id in seen:
                        violations.append(('RR5', '问题编号重复: ' + issue_id))
                    seen.add(issue_id)
                    severity = issue['级别']
                    if severity not in SEVERITIES:
                        violations.append(('RR6', issue_id + ': 级别非法: ' + (severity or '空')))
                    for field in ('位置', '问题与影响', '证据', '专业真源'):
                        if is_placeholder(issue[field]):
                            violations.append(('RR7', issue_id + ': 必填字段为空或占位: ' + field))
                    status_raw = issue['状态']
                    status_match = re.fullmatch(r'(待修|已修|复验中|已关闭|不修复)(?:[（(](.+)[）)])?', status_raw)
                    if not status_match:
                        violations.append(('RR8', issue_id + ': 状态非法: ' + (status_raw or '空')))
                        status = ''
                    else:
                        status = status_match.group(1)
                        if status == '不修复':
                            if not (status_match.group(2) or '').strip():
                                violations.append(('RR8', issue_id + ': 不修复须附理由（说明）'))
                            if severity in BLOCKING:
                                violations.append(('RR9', issue_id + ': BLOCKER/MAJOR 不允许标记不修复'))
                    issues.append({'id': issue_id, 'severity': severity, 'status': status})

    if '已验证检查' in keys:
        lines = sections[keys['已验证检查']]
        tables = parse_tables(lines)
        if not tables:
            if not section_is_none(lines):
                violations.append(('RR10', '已验证检查缺少可解析表格（无检查时写「无」）'))
        else:
            rows = tables[0]
            header = rows[0]
            positions = {}
            for required in VERIFIED_HEADERS:
                index = next((i for i, cell in enumerate(header) if cell.startswith(required)), None)
                if index is None:
                    violations.append(('RR10', '已验证检查表头缺列: ' + required))
                else:
                    positions[required] = index
            if len(positions) == len(VERIFIED_HEADERS):
                for row in rows[1:]:
                    if section_is_none([' '.join(row)]):
                        continue
                    cells = row + [''] * (max(positions.values()) + 1 - len(row))
                    check = {name: cells[index] for name, index in positions.items()}
                    if check['检查'] in ('无', '-'):
                        continue
                    for field in ('检查', '命令', '退出码', '结果标记行'):
                        if is_placeholder(check[field]):
                            violations.append(('RR10', '已验证检查行缺必填列 %s: %s' % (field, check['检查'] or '空')))

    reverifies = {}
    if '复验记录' in keys:
        lines = sections[keys['复验记录']]
        tables = parse_tables(lines)
        if not tables:
            if not section_is_none(lines):
                violations.append(('RR11', '复验记录缺少可解析表格（无复验时写「无」）'))
        else:
            rows = tables[0]
            header = rows[0]
            positions = {}
            for required in REVERIFY_HEADERS:
                index = next((i for i, cell in enumerate(header) if cell.startswith(required)), None)
                if index is None:
                    violations.append(('RR11', '复验记录表头缺列: ' + required))
                else:
                    positions[required] = index
            if len(positions) == len(REVERIFY_HEADERS):
                issue_ids = {issue['id'] for issue in issues}
                for row in rows[1:]:
                    if section_is_none([' '.join(row)]):
                        continue
                    cells = row + [''] * (max(positions.values()) + 1 - len(row))
                    entry = {name: cells[index] for name, index in positions.items()}
                    if entry['编号'] == '无':
                        continue
                    cr = entry['编号']
                    if cr not in issue_ids:
                        violations.append(('RR11', '复验记录引用未知问题编号: ' + (cr or '空')))
                    if is_placeholder(entry['修复摘要']):
                        violations.append(('RR11', cr + ': 修复摘要为空'))
                    if is_placeholder(entry['复验命令']):
                        violations.append(('RR11', cr + ': 复验命令/证据为空'))
                    verdict = entry['结论']
                    if verdict not in REVERIFY_CONCLUSIONS:
                        violations.append(('RR11', cr + ': 复验结论非法: ' + (verdict or '空')))
                    else:
                        reverifies.setdefault(cr, []).append(verdict)

    for issue in issues:
        if issue['status'] == '已关闭':
            records = reverifies.get(issue['id'], [])
            if not records or records[-1] != '已关闭':
                violations.append(('RR9', issue['id'] + ': 状态已关闭但复验记录最终结论不是已关闭'))

    if conclusion:
        open_blocking = [issue['id'] for issue in issues
                         if issue['severity'] in BLOCKING and issue['status'] in ('待修', '已修', '复验中')]
        if open_blocking and conclusion != '阻断':
            violations.append(('RR9', '存在未关闭 BLOCKER/MAJOR（%s），结论必须为阻断' % ', '.join(open_blocking)))
        if conclusion == '阻断' and not open_blocking:
            violations.append(('RR9', '结论为阻断但问题清单无未关闭 BLOCKER/MAJOR'))
        if conclusion == '通过':
            closed_blocking = [issue['id'] for issue in issues
                               if issue['severity'] in BLOCKING and issue['status'] != '已关闭']
            if closed_blocking:
                violations.append(('RR9', '结论为通过但存在未关闭 BLOCKER/MAJOR（%s）' % ', '.join(closed_blocking)))
            for issue in issues:
                if issue['severity'] in BLOCKING and issue['id'] not in reverifies:
                    violations.append(('RR9', issue['id'] + ': 通过结论缺 BLOCKER/MAJOR 复验记录'))

    if '未执行/阻塞项' in keys:
        lines = sections[keys['未执行/阻塞项']]
        body = [line.strip() for line in lines if line.strip()]
        if not body:
            violations.append(('RR13', '未执行/阻塞项章节为空（无项时写「无」）'))

    return violations


def main():
    if len(sys.argv) != 2:
        print('用法: python3 check_review_report.py <report.md>', file=sys.stderr)
        return 2
    path = sys.argv[1]
    try:
        with open(path, encoding='utf-8') as handle:
            text = handle.read()
    except OSError as exc:
        print('读取报告失败: %s' % exc, file=sys.stderr)
        return 2
    violations = check_report(text)
    if violations:
        print('审查报告机检：%d 处违例' % len(violations))
        for code, message in violations:
            print('  [%s] %s' % (code, message))
        return 1
    print('审查报告机检：通过（零违例）')
    return 0


if __name__ == '__main__':
    sys.exit(main())
