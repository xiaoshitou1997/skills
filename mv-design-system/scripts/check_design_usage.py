#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""设计令牌与公共组件消费检查（mv-design-system）。

检查前端项目是否按设计体系消费公共资产：
DE1 依赖声明：package.json 声明 @xiaoshitou1997/design-tokens、mui-theme、admin-kit、core、app-shell、@mui/material、@mui/icons-material、@mui/x-data-grid、@mui/x-date-pickers、@mui/x-tree-view 与 dayjs（精确版本，禁 SNAPSHOT）；
DE2 入口接线：src 内导入 design-tokens/tokens.css、app-shell/app-shell.css；
DE3 颜色令牌：src 业务代码/样式不含裸颜色字面量（#hex / rgb() / hsl()）；
DE4 基础控件：src 非测试代码不直接使用原生 button/input/select/table 控件（走 MUI 组件）；
DE5 基础件/通用复合件重实现：本地 src 不导出与 MUI 基础组件或 admin-kit 通用复合组件同名的 Button/Input/Field/Select/DataTable/ProTable/PageHeader/FormDialog 等组件。

用法：python3 check_design_usage.py <前端项目根>；违例即非零退出。
"""
import json
import os
import re
import sys

SKIP_DIRS = {'node_modules', 'dist', 'build', 'out', '.git', '.idea', 'target', '.mv'}
EXACT_VERSION_RE = re.compile(r'^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$')
REQUIRED_DEPS = (
    '@xiaoshitou1997/design-tokens',
    '@xiaoshitou1997/mui-theme',
    '@xiaoshitou1997/admin-kit',
    '@xiaoshitou1997/core',
    '@mui/material',
    '@mui/icons-material',
    '@mui/x-data-grid',
    '@mui/x-date-pickers',
    '@mui/x-tree-view',
    'dayjs',
    '@xiaoshitou1997/app-shell',
)
REQUIRED_IMPORTS = (
    '@xiaoshitou1997/design-tokens/tokens.css',
    '@xiaoshitou1997/app-shell/app-shell.css',
)
BASE_COMPONENTS = (
    'Button', 'Input', 'Field', 'Select', 'DataTable', 'Pagination', 'Card', 'Alert', 'Dialog', 'StatusBadge',
    'ActionButton', 'PageContainer', 'PageHeader', 'SearchForm', 'ProTable', 'FormDialog', 'ConfirmDialog',
    'EmptyState', 'ErrorState', 'LoadingState', 'TableSkeleton', 'FileUploader', 'DetailSection', 'StatCard',
    'PageSection', 'ToastProvider',
)
violations = []


def load(path):
    with open(path, encoding='utf-8', errors='surrogateescape') as fh:
        return fh.read()


def walk_files(root, exts):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn.endswith(exts):
                path = os.path.join(dp, fn)
                yield path, os.path.relpath(path, root).replace(os.sep, '/'), load(path)


def line_of(text, pos):
    return text[:pos].count('\n') + 1


def check_deps(root):
    pkg_path = os.path.join(root, 'package.json')
    if not os.path.isfile(pkg_path):
        violations.append(('DE1', 'package.json', 1, '前端项目根缺少 package.json'))
        return
    try:
        pkg = json.loads(load(pkg_path))
    except ValueError as exc:
        violations.append(('DE1', 'package.json', 1, 'package.json 非法 JSON: %s' % exc))
        return
    deps = {}
    deps.update(pkg.get('dependencies') or {})
    deps.update(pkg.get('devDependencies') or {})
    for name in REQUIRED_DEPS:
        version = deps.get(name)
        if not isinstance(version, str) or not version.strip():
            violations.append(('DE1', 'package.json', 1, '未声明公共设计资产依赖 %s' % name))
        elif 'SNAPSHOT' in version.upper() or version.startswith(('workspace:', 'file:', 'link:')) or not EXACT_VERSION_RE.fullmatch(version.strip()):
            violations.append(('DE1', 'package.json', 1, '%s 须为精确发行/候选版本（禁范围符/标签/SNAPSHOT）: %s' % (name, version)))


def check_imports(root):
    src = os.path.join(root, 'src')
    if not os.path.isdir(src):
        violations.append(('DE2', 'src', 1, '缺少 src 目录'))
        return
    contents = [content for _p, _rel, content in walk_files(src, ('.ts', '.tsx', '.js', '.jsx', '.css', '.mjs'))]
    for spec in REQUIRED_IMPORTS:
        escaped = re.escape(spec)
        pattern = re.compile(
            r'(?m)^\s*(?:import\s+(?:[^\'\"\n]*?from\s+)?[\'\"]' + escaped + r'[\'\"]'
            r'|@import\s+(?:url\()?[\'\"]' + escaped + r'[\'\"])')
        if not any(pattern.search(content) for content in contents):
            violations.append(('DE2', 'src', 1, '入口层未以实际 import 语句导入设计资产样式 %s' % spec))


def check_raw_colors(root):
    src = os.path.join(root, 'src')
    if not os.path.isdir(src):
        return
    color = re.compile(r'#[0-9a-fA-F]{3,8}\b|\brgba?\s*\(|\bhsla?\s*\(')
    for _p, rel, content in walk_files(src, ('.css', '.ts', '.tsx', '.js', '.jsx', '.mjs')):
        if '.test.' in rel or '.spec.' in rel:
            continue
        for match in color.finditer(content):
            violations.append(('DE3', rel, line_of(content, match.start()), '裸颜色字面量 %s——使用语义令牌变量或公共组件' % match.group(0)))


def check_base_controls(root):
    src = os.path.join(root, 'src')
    if not os.path.isdir(src):
        return
    markup = re.compile(r'<(button|input|select|table)\b')
    export = re.compile(r'\bexport\s+(?:default\s+)?(?:function|const|class)\s+(%s)\b' % '|'.join(BASE_COMPONENTS))
    for _p, rel, content in walk_files(src, ('.tsx', '.jsx', '.ts', '.js')):
        if '.test.' in rel or '.spec.' in rel:
            continue
        for match in markup.finditer(content):
            violations.append(('DE4', rel, line_of(content, match.start()), '直接使用原生 <%s>——基础控件取 MUI 组件' % match.group(1)))
        for match in export.finditer(content):
            violations.append(('DE5', rel, line_of(content, match.start()), '本地重实现基础/通用复合组件 %s——MUI 基础组件、MUI X Community 与 @xiaoshitou1997/admin-kit 已是唯一实现通道' % match.group(1)))


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    if not os.path.isdir(root):
        print('前端项目根不存在：%s' % root, file=sys.stderr)
        sys.exit(2)
    root = os.path.abspath(root)
    check_deps(root)
    check_imports(root)
    check_raw_colors(root)
    check_base_controls(root)
    if violations:
        print('设计消费检查：%d 处违例' % len(violations))
        for code, rel, line, msg in sorted(violations):
            print('  [%s] %s:%d %s' % (code, rel, line, msg))
        sys.exit(1)
    print('设计消费检查：通过（零违例）')


if __name__ == '__main__':
    main()
