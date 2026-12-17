# -*- coding: utf-8 -*-
"""文档一致性校验（skills 仓自身，零依赖）——立法与正名批同批执行（authoring-rules 立法纪律）。

D1 链接目标存在：全仓 markdown 相对链接解析后文件必须存在
D2 节名引用存在：「见/判据见/条款见 …「X」」引用形态的 X 必须命中任一 md 的标题或粗体条款词
D3 README 映射真实性：映射表逐行编号与范围行展开后，每个编号必须存在于机检脚本 violations 编码全集
   （脚本全集 = mv-backend-engineering/scripts/backend-checks + mv-delivery-engineering/scripts 全部 *.py；
   反向不要求逐编号落 README——README 汇总句「其余判据见各模块源码头部 docstring」为合法兜底）
D4 退役词扫描：正名后退役词全仓零残留（词表随正名批登记）
D5 映射编号唯一：README 映射表逐行编号不得重复（范围行展开与逐行同源校验由 D3 覆盖）
D6 弱词形扫描：规范条款域（coding+security）规则句禁笼统词形（authoring-rules「规则句式」
   条款执法）——词表「合理/适当/尽量/必要时/及时/考虑/建议」，合法语境子串登记白名单豁免

用法：python tests/doc_consistency.py [仓根]；违例即非零退出（判词只报缺陷本身）。
"""
import os
import re
import sys

SKIP_DIRS = {'.git', 'node_modules', 'target', '.mv', '.idea'}

RETIRED_WORDS = [
    'mockx', '起步档', 'users.staff', 'setRole(', 'messageKey=', 'MOCKX_', 'mockx-web',
]

# D6 弱词形（authoring-rules「规则句式」条款执法——条款域规则句禁笼统词形）
WEAK_PHRASES = ['合理', '适当', '尽量', '必要时', '及时', '考虑', '建议']
WEAK_WHITELIST = ['suggestion', '迁移建议']   # 合法语境子串：命中行含任一即整行豁免


def collect_md(root):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn.endswith('.md'):
                p = os.path.join(dp, fn)
                with open(p, encoding='utf-8', errors='surrogateescape') as f:
                    yield p, os.path.relpath(p, root), f.read()


def collect_titles(md_files):
    """标题集合：##-#### 标题 + 编号粗体条款词（security SKILL「3. **认证**：」形态）。"""
    titles = set()
    for _p, _rel, content in md_files:
        for m in re.finditer(r'^#{2,4}\s+(.+?)\s*$', content, re.M):
            titles.add(m.group(1).strip())
        for m in re.finditer(r'^\d+\.\s+\*\*([^*]+)\*\*', content, re.M):
            titles.add(m.group(1).strip())
        for m in re.finditer(r'^-\s+\*\*([^*]+)\*\*', content, re.M):
            titles.add(m.group(1).strip())
        # 独立段首粗体主题（java-guide「**服务暴露面与路径前缀**：」形态）
        for m in re.finditer(r'^\*\*([^*]+)\*\*', content, re.M):
            titles.add(m.group(1).strip())
    return titles


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
    violations = []

    md_files = list(collect_md(root))
    titles = collect_titles(md_files)

    # D1 链接目标存在
    for p, rel, content in md_files:
        base = os.path.dirname(p)
        for m in re.finditer(r'\[[^\]]*\]\(([^)]+)\)', content):
            target = m.group(1).strip()
            if target.startswith(('http://', 'https://', 'mailto:')) or target == '#':
                continue
            path_part = target.split('#')[0]
            if not path_part:
                continue
            full = os.path.normpath(os.path.join(base, path_part))
            if not os.path.exists(full):
                violations.append(('D1', rel, target, '链接目标不存在: %s' % target))

    # D2 节名引用存在（两个精确分支：文件词紧贴「节名」；见/判据见 零间隔「节名」）
    file_word = r'[a-z][a-z0-9-]*'
    ref_pat = re.compile(
        r'(?:' + file_word + r')「([^」]+)」'
        r'|(?:(?:判据见|细则见|条款见|文档条款|见))「([^」]+)」')
    for p, rel, content in md_files:
        for m in ref_pat.finditer(content):
            name = (m.group(1) or m.group(2)).strip()
            if any(name == t or t.startswith(name) for t in titles):
                continue
            violations.append(('D2', rel, name, '节名引用未命中任何标题或粗体条款词: %s' % name))

    # D3 README 映射真实性：逐行编号与范围行展开 ⊆ 机检脚本 violations 编码全集
    scripts_roots = [
        os.path.join(root, 'mv-backend-engineering', 'scripts'),
        os.path.join(root, 'mv-delivery-engineering', 'scripts'),
    ]
    script_codes = set()
    for scripts_root in scripts_roots:
        for dp, _dns, fns in os.walk(scripts_root):
            for fn in fns:
                if not fn.endswith('.py'):
                    continue
                with open(os.path.join(dp, fn), encoding='utf-8', errors='surrogateescape') as f:
                    for m in re.finditer(r"violations\.append\(\(\s*'([A-Z][A-Z0-9]*)'", f.read()):
                        script_codes.add(m.group(1))
    readme_rel = os.path.join('mv-backend-engineering', 'scripts', 'backend-checks', 'README.md')
    readme_text = ''
    for p, rel, content in md_files:
        if rel.replace('\\', '/') == readme_rel.replace('\\', '/'):
            readme_text = content
    plain_codes = [m.group(1) for m in re.finditer(r'^\|\s*([A-Z][A-Z0-9]*)\s*\|', readme_text, re.M)]
    readme_codes = list(plain_codes)
    for m in re.finditer(r'^\|\s*([A-Z]+)([0-9]+)-([A-Z]+)([0-9]+)\s*\|', readme_text, re.M):
        pfx_lo, lo, pfx_hi, hi = m.group(1), int(m.group(2)), m.group(3), int(m.group(4))
        if pfx_lo != pfx_hi:
            violations.append(('D3', readme_rel, m.group(0), '范围行前缀不一致: %s' % m.group(0)))
            continue
        readme_codes.extend('%s%d' % (pfx_lo, i) for i in range(lo, hi + 1))
    for code in sorted(set(readme_codes) - script_codes):
        violations.append(('D3', readme_rel, code, 'README 映射 %s 在机检脚本中不存在（幻影映射）' % code))

    # D5 README 逐行编号唯一（范围行展开的同源校验由 D3 幻影判定覆盖）
    seen = set()
    for code in plain_codes:
        if code in seen:
            violations.append(('D5', readme_rel, code, '映射编号重复: %s' % code))
        seen.add(code)

    # D4 退役词（md 全仓 + backend-checks 脚本）
    for p, rel, content in md_files:
        low = content.lower()
        for word in RETIRED_WORDS:
            if word.lower() in low:
                violations.append(('D4', rel, word, '退役词残留: %s' % word))
    for scripts_root in scripts_roots:
        for dp, _dns, fns in os.walk(scripts_root):
            for fn in fns:
                if not fn.endswith('.py'):
                    continue
                with open(os.path.join(dp, fn), encoding='utf-8', errors='surrogateescape') as f:
                    low = f.read().lower()
                for word in RETIRED_WORDS:
                    if word.lower() in low:
                        violations.append(('D4', os.path.relpath(dp, root) + '/' + fn, word, '退役词残留: %s' % word))

    # D6 弱词形（规范条款域：coding + security 的 md 全部）
    weak_roots = [os.path.join(root, d) for d in ('mv-backend-engineering', 'mv-frontend-engineering', 'mv-database-engineering', 'mv-integration-engineering', 'mv-testing-engineering', 'mv-security-engineering')]
    for weak_root in weak_roots:
        for dp, _dns, fns in os.walk(weak_root):
            for fn in fns:
                if not fn.endswith('.md'):
                    continue
                fp = os.path.join(dp, fn)
                with open(fp, encoding='utf-8', errors='surrogateescape') as f:
                    for lineno, line in enumerate(f, 1):
                        if any(w in line for w in WEAK_WHITELIST):
                            continue
                        for word in WEAK_PHRASES:
                            if word in line:
                                violations.append(('D6', os.path.relpath(fp, root) + ':' + str(lineno),
                                                   word, '弱词形残留: %s' % word))
                                break   # 每行一报

    if violations:
        print('文档一致性校验：%d 处违例' % len(violations))
        for code, rel, token, msg in violations:
            print('  [%s] %s :: %s —— %s' % (code, rel, token, msg))
        sys.exit(1)
    print('文档一致性校验：通过（零违例）')
    sys.exit(0)


main()
