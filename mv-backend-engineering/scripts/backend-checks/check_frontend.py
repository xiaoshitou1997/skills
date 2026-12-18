#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""前端机检——骨架内置机检脚本集（mv-backend-engineering）。

判据与 frontend-guide「构建期机检」条款同源（ESLint 机检的迁移期文本近似，与项目内 ESLint 双轨）：
FE1 TS 显式 any 与双重断言 / FE2 dangerouslySetInnerHTML / FE3 组件硬编码文案 / FE4 组件直连 fetch·axios / FE5 文案资源双语 key 齐备 / FE6 长效凭据不进浏览器存储 / FE7 环境变量引用（VITE_ 凭据前缀与非 VITE_ 非内建引用）/ FE8 概览域写操作禁令（dashboard 域服务层写动词 import；locale/theme 偏好豁免锚）。
用法：python3 check_frontend.py <前端项目根>（含 package.json 或 src/ 的目录）
"""
import json
import os
import re
import sys

SKIP_DIRS = {'node_modules', 'dist', 'build', 'out', '.git', '.idea', 'target', '.mv'}
CODE_EXTS = ('.ts', '.tsx', '.js', '.jsx')
# 组件域：components/pages/routes/views 目录下的代码文件（硬编码文案与直连拦截域）
COMPONENT_DIRS = {'components', 'pages', 'routes', 'views', 'screens'}
# 数据获取收口域：api/service/services/lib/fetcher 目录豁免直连拦截
SERVICE_DIRS = {'api', 'service', 'services', 'lib', 'fetcher', 'http', 'hooks'}
LOCALE_DIRS = {'locales', 'i18n', 'lang', 'languages'}

violations = []


def load(p):
    with open(p, encoding='utf-8', errors='surrogateescape') as f:
        return f.read()


def line_of(content, pos):
    return content[:pos].count('\n') + 1


def domain_parts(rel):
    return [x for x in rel.replace(os.sep, '/').split('/') if x]


def walk_code(root):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn.endswith(CODE_EXTS):
                p = os.path.join(dp, fn)
                yield p, os.path.relpath(p, root), load(p)


def check_ts_contract(root):
    """FE1 显式 any 与双重断言。"""
    for p, rel, content in walk_code(root):
        if not rel.endswith(('.ts', '.tsx')):
            continue
        for m in re.finditer(r'\bas\s+any\b|:\s*any\b(?!\s*\))|<any>', content):
            violations.append(('FE1', rel, line_of(content, m.start()),
                               '显式 any 禁用——TypeScript 类型契约'))
        for m in re.finditer(r'as\s+unknown\s+as\b', content):
            violations.append(('FE1', rel, line_of(content, m.start()),
                               '双重断言禁用'))


def check_dangerous_html(root):
    """FE2 dangerouslySetInnerHTML 及框架等价物。"""
    patterns = (r'dangerouslySetInnerHTML', r'\bv-html\b', r'\binnerHTML\s*=')
    for p, rel, content in walk_code(root):
        if not rel.endswith(('.tsx', '.jsx', '.ts', '.js', '.vue')):
            continue
        for pat in patterns:
            for m in re.finditer(pat, content):
                violations.append(('FE2', rel, line_of(content, m.start()),
                                   '危险 HTML 注入 %s——富文本渲染前经 DOMPurify 消毒' % m.group(0).strip()))


def check_hardcoded_copy(root):
    """FE3 组件硬编码用户可见文案（中文文案字面；locales/i18n 资源域豁免）。"""
    cjk = re.compile(r'[一-鿿]')
    for p, rel, content in walk_code(root):
        if not rel.endswith(('.tsx', '.jsx', '.ts', '.js')):
            continue
        parts = domain_parts(rel)
        if any(d in LOCALE_DIRS for d in parts):
            continue
        if not any(d in COMPONENT_DIRS for d in parts):
            continue
        for m in re.finditer(r'"[^"]*[一-鿿][^"]*"|>[^<>{}]*[一-鿿][^<>{}]*<', content):
            violations.append(('FE3', rel, line_of(content, m.start()),
                               '组件硬编码用户可见文案——文案走文案资源（i18n key）'))


def check_direct_fetch(root):
    """FE4 组件直连 fetch/axios 拦截——数据获取收口服务层（服务层目录豁免）。"""
    for p, rel, content in walk_code(root):
        if not rel.endswith(('.tsx', '.jsx', '.ts', '.js')):
            continue
        parts = domain_parts(rel)
        if any(d in SERVICE_DIRS for d in parts):
            continue
        if not any(d in COMPONENT_DIRS for d in parts):
            continue
        for m in re.finditer(r"\bfetch\s*\(|\baxios\b|import\s+.*\baxios\b", content):
            violations.append(('FE4', rel, line_of(content, m.start()),
                               '组件直连 fetch/axios——数据获取收口服务层封装'))


DASHBOARD_WRITE_VERB = re.compile(r'^(create|update|delete|change|register|login|logout)')
PREFERENCE_ANCHOR = re.compile(r'(?i)locale|theme|preference|setting')


def check_dashboard_write_ops(root):
    """FE8 概览/仪表盘域写操作禁令：dashboard 域代码 import 服务层函数名以写动词起头
    （Create/Update/Delete/Change/Register/Login/Logout 词轴——查询动词分级条款同源）即拦，
    locale/theme 偏好词根豁免（特化机械锚同 G34 @Qualifier 款）——概览页交互只许导航，
    业务写操作落各自业务页面（ux-interaction-guide「布局与信息层级」概览页条款）；
    写操作由本判据机械拦截，只读内容价值（行动价值判据）属语义层、由评审按条款核对——本机检不判内容形态。"""
    for p, rel, content in walk_code(root):
        if not rel.endswith(('.tsx', '.jsx', '.ts', '.js')):
            continue
        parts = domain_parts(rel)
        if 'dashboard' not in parts:
            continue
        for m in re.finditer(r'import\s*\{([^}]+)\}\s*from\s*["\']([^"\']+)["\']', content):
            source = m.group(2)
            if not any(d in source for d in SERVICE_DIRS):
                continue
            for raw in m.group(1).split(','):
                ident = raw.strip().split(' as ')[0].strip()
                if ident and DASHBOARD_WRITE_VERB.match(ident) and not PREFERENCE_ANCHOR.search(ident):
                    violations.append(('FE8', rel, line_of(content, m.start()),
                                       '概览域 import 写操作 %s——业务操作落各自业务页面，概览页交互只许导航' % ident))


def _walk_locale_files(root):
    """文案资源扫描域：全文件 walk（仅跳 SKIP_DIRS，不按代码扩展名过滤——.json 文案资源在扫描域内）。"""
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            p = os.path.join(dp, fn)
            yield p, os.path.relpath(p, root), load(p)



def check_locale_parity(root):
    """FE5 文案资源双语 key 齐备（zh-CN 与 en-US 同批补齐）。
    资源扫描域是全文件 walk（walk_code 只放行代码扩展名，.json 文案资源经它进不了扫描域）。"""
    key_sets = {}
    file_of = {}
    for p, rel, content in _walk_locale_files(root):
        fn = os.path.basename(p)
        m = re.match(r'^(zh-CN|zh_CN|en-US|en_US)\.(json|ts)$', fn)
        if not m:
            continue
        lang = 'zh' if m.group(1).startswith('zh') else 'en'
        if fn.endswith('.json'):
            try:
                data = json.loads(content)

                def flat(obj, prefix=''):
                    out = set()
                    for k, v in obj.items():
                        key = '%s.%s' % (prefix, k) if prefix else k
                        if isinstance(v, dict):
                            out |= flat(v, key)
                        else:
                            out.add(key)
                    return out
                key_sets.setdefault(lang, set()).update(flat(data))
                file_of[lang] = rel
            except ValueError:
                violations.append(('FE5', rel, 1, '文案资源 %s 非法 JSON' % fn))
        else:
            for km in re.finditer(r"^\s*(?:['\"]?)([\w.]+)(?:['\"]?)\s*:", content, re.M):
                key_sets.setdefault(lang, set()).add(km.group(1))
                file_of[lang] = rel
    if key_sets:
        for lang, label in (('zh', 'zh-CN'), ('en', 'en-US')):
            if lang not in key_sets:
                other = 'en' if lang == 'zh' else 'zh'
                violations.append(('FE5', file_of.get(other, '<locale>'), 1, '缺少 %s 文案资源（双语资源须同时存在）' % label))
        if {'zh', 'en'} <= set(key_sets):
            for k in sorted(key_sets['zh'] - key_sets['en']):
                violations.append(('FE5', file_of['zh'], 1, '文案 key %s 缺 en-US 双语' % k))
            for k in sorted(key_sets['en'] - key_sets['zh']):
                violations.append(('FE5', file_of['en'], 1, '文案 key %s 缺 zh-CN 双语' % k))


def check_client_storage_secrets(root):
    """FE6 长效凭据不进浏览器存储：localStorage/sessionStorage.setItem 键名带
    token/jwt/refresh/secret/password/credential/session-id 一类即拦
    （vite-spa-guide「认证」——令牌获取与刷新归后端会话，不在前端自管）。"""
    for p, rel, content in walk_code(root):
        if not rel.endswith(('.ts', '.tsx', '.js', '.jsx')):
            continue
        for m in re.finditer(r'(?:localStorage|sessionStorage)\.setItem\(\s*[\'"]([^\'"]+)[\'"]', content):
            if re.search(r'token|jwt|refresh|secret|password|credential|session[_-]?id', m.group(1), re.I):
                violations.append(('FE6', rel, line_of(content, m.start()),
                                   '长效凭据键 %s 进浏览器存储——令牌获取与刷新归后端会话，不在前端自管' % m.group(1)))


def check_vite_env_refs(root):
    """FE7 环境变量引用：import.meta.env.VITE_ 键名带 token/jwt/secret/password/credential/api-key 一类
    即泄露面（vite-spa-guide「构建环境变量」——凡不该公开的凭据不进前端工程，误引前缀等于泄露）；
    引用非 VITE_ 前缀且非 Vite 内建（MODE/DEV/PROD/BASE_URL/SSR）的名字恒 undefined——
    前端工程只消费 VITE_ 前缀公开常量与内建变量。"""
    builtins = {'MODE', 'DEV', 'PROD', 'BASE_URL', 'SSR'}
    secret_word = re.compile(r'token|jwt|secret|password|passwd|credential|api[_-]?key|access[_-]?key|[_-]key|^key', re.I)
    for p, rel, content in walk_code(root):
        if not rel.endswith(('.ts', '.tsx', '.js', '.jsx')):
            continue
        names = [m.group(1) for m in re.finditer(r'import\.meta\.env\.([A-Za-z_]\w*)', content)]
        names += [m.group(1) for m in re.finditer(r'import\.meta\.env\[[\'"]([A-Za-z_]\w*)[\'"]\]', content)]
        for name in names:
            if name.startswith('VITE_'):
                if secret_word.search(name):
                    violations.append(('FE7', rel, line_of(content, content.find(name)),
                                       '环境变量 %s 带凭据语义却走 VITE_ 公开前缀——误引前缀等于泄露，凭据不进前端工程' % name))
            elif name not in builtins:
                violations.append(('FE7', rel, line_of(content, content.find(name)),
                                   '环境变量 %s 非 VITE_ 前缀且非 Vite 内建——前端只消费 VITE_ 公开常量与内建变量（MODE/DEV/PROD/BASE_URL/SSR），该引用恒 undefined' % name))


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    if not os.path.isdir(root):
        print('项目根不存在：%s' % root, file=sys.stderr)
        sys.exit(2)
    root = os.path.abspath(root)
    if not (os.path.isfile(os.path.join(root, 'package.json')) or os.path.isdir(os.path.join(root, 'src'))):
        print('不是前端项目根（缺 package.json 与 src/）：%s' % root, file=sys.stderr)
        sys.exit(2)

    check_ts_contract(root)
    check_dangerous_html(root)
    check_hardcoded_copy(root)
    check_direct_fetch(root)
    check_dashboard_write_ops(root)
    check_locale_parity(root)
    check_client_storage_secrets(root)
    check_vite_env_refs(root)

    if violations:
        print('前端机检：%d 处违例' % len(violations))
        for code, rel, line, msg in sorted(violations):
            print('  [%s] %s:%d %s' % (code, rel, line, msg))
        sys.exit(1)
    print('前端机检：通过（零违例）')


if __name__ == '__main__':
    main()
