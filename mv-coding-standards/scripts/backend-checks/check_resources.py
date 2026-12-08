#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R 组：资源与配置机检（Flyway 命名与索引公式/配置断言/权限码溯源/i18n 双语齐备/错误码唯一性）。

骨架内置机检脚本集——项目初始化即复制进项目、CI 构建期首步执行；判据与 java-guide「构建期机检」条款同源。
用法：python3 check_resources.py <项目根>
"""
import os
import re
import sys

SKIP_DIRS = {'target', 'build', 'dist', 'out', '.git', '.idea', 'node_modules', '.mv'}

violations = []


def load(p):
    with open(p, encoding='utf-8', errors='surrogateescape') as f:
        return f.read()


def line_of(content, pos):
    return content[:pos].count('\n') + 1


def walk_files(root, ext):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn.endswith(ext):
                p = os.path.join(dp, fn)
                yield p, os.path.relpath(p, root), load(p)


def check_flyway_naming(root):
    """R1 Flyway 脚本命名 V{n}__动词_对象（下划线分隔，双下划线连接版本与描述）。"""
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        if not os.path.basename(dp) == 'migration':
            continue
        for fn in fns:
            if fn.endswith('.sql') and not re.match(r'^V\d+__[a-z][a-z0-9_]*(_[a-z0-9_]+)*\.sql$', fn):
                violations.append(('R1', os.path.relpath(os.path.join(dp, fn), root), 1,
                                   'Flyway 脚本命名违例——须 V{n}__动词_对象 形态'))


def check_index_formulas(root):
    """R2 索引与约束命名公式：idx_{表}_{列}/uk_{表}_{列}/fk_{表}_{引用表}/ck_{表}_{语义}。"""
    for p, rel, content in walk_files(root, '.sql'):
        stripped = re.sub(r'--.*', '', content)                     # 剥 SQL 行注释
        stripped = re.sub(r'/\*.*?\*/', '', stripped, flags=re.S)   # 剥块注释
        for m in re.finditer(r'\b(?:create\s+(?:unique\s+)?index\s+(?:if\s+not\s+exists\s+)?|(?:add\s+)?constraint\s+(?!if\b))([a-z0-9_]+)', stripped, re.I):
            name = m.group(1)
            if not re.match(r'^(idx|uk|fk|ck)_[a-z0-9_]+$', name):
                violations.append(('R2', rel, line_of(content, m.start()),
                                   '索引/约束名 %s 违反公式（idx_/uk_/fk_/ck_ 前缀 + {表}_{列}）' % name))


def check_config_assertions(root):
    """R3 配置断言：ddl-auto=none、MessageSource 不开 useCodeAsDefaultMessage、readiness/liveness 探针齐备。"""
    for p, rel, content in walk_files(root, ('.yml', '.yaml')):
        if os.path.basename(p) != 'application.yml':
            continue  # 配置断言域限主配置，profile 变体不判
        if re.search(r'ddl-auto:\s*(?!none\b)', content):
            violations.append(('R3', rel, line_of(content, content.find('ddl-auto')),
                               'spring.jpa.hibernate.ddl-auto 必须为 none'))
        if 'useCodeAsDefaultMessage: true' in content:
            violations.append(('R3', rel, line_of(content, content.find('useCodeAsDefaultMessage')),
                               'MessageSource 不开 useCodeAsDefaultMessage'))
        if 'management:' in content and 'probes' not in content:
            violations.append(('R3', rel, 1, 'readiness/liveness 探针配置缺位（management.endpoint.health.probes.enabled=true）'))


def collect_seed_codes(root):
    """从迁移 SQL 提取权限树种子码集（insert into permissions 的 code 列值）。"""
    codes = set()
    for p, rel, content in walk_files(root, '.sql'):
        for m in re.finditer(r"insert\s+into\s+permissions\s*\([^)]*\)\s*values\s*(.*?)(?:;|$)", content, re.I | re.S):
            for v in re.findall(r"'\s*([A-Za-z0-9_:]+)\s*'", m.group(1)):
                if ':' in v or (v and v[0].islower()):
                    codes.add(v)
    return codes


def check_permission_tracing(root):
    """R4 权限码溯源：@PreAuthorize 判定字面串必须存在于权限树种子码集。"""
    codes = collect_seed_codes(root)
    for p, rel, content in walk_files(root, '.java'):
        for m in re.finditer(r"hasAuthority\('([^']+)'\)", content):
            code = m.group(1)
            if codes and code not in codes:
                violations.append(('R4', rel, line_of(content, m.start()),
                                   "权限码 '%s' 不在权限树种子码集——判定串与种子同源" % code))


def check_i18n_parity(root):
    """R5 国际化双语齐备：messages_zh_CN 与 messages_en_US 键集一致。"""
    key_sets = {}
    for p, rel, content in walk_files(root, '.properties'):
        fn = os.path.basename(p)
        m = re.match(r'^messages_(\w+)\.properties$', fn)
        if m:
            key_sets[m.group(1)] = {line.split('=')[0].strip() for line in content.splitlines()
                                    if '=' in line and not line.strip().startswith('#')}
    if {'zh_CN', 'en_US'} <= set(key_sets):
        only_zh = key_sets['zh_CN'] - key_sets['en_US']
        only_en = key_sets['en_US'] - key_sets['zh_CN']
        for k in sorted(only_zh):
            violations.append(('R5', rel, 1, '键 %s 缺 en_US 双语' % k))
        for k in sorted(only_en):
            violations.append(('R5', rel, 1, '键 %s 缺 zh_CN 双语' % k))


I18N_TRAILING = {
    # 属性词族
    'message', 'label', 'title', 'description', 'name', 'text', 'reason', 'hint',
    # 校验约束族（jakarta.validation.constraints 注解名，小写首字母）
    'notblank', 'notnull', 'size', 'min', 'max', 'email', 'pattern', 'length',
    'asserttrue', 'assertfalse', 'positive', 'positiveorzero', 'negative', 'negativeorzero',
    'past', 'pastorpresent', 'future', 'futureorpresent', 'digits', 'decimalmin', 'decimalmax',
}


def check_i18n_key_shape(root, key_sets):
    """R7 国际化键四段格式与末段属性词表：{域}.{物}.{判}.{属性}，末段词表封闭
    （属性词族 + 校验约束族——jakarta validation 注解名）。"""
    for lang, keys in key_sets.items():
        for k in sorted(keys):
            segs = k.split('.')
            if len(segs) < 3 or segs[-1].lower() not in I18N_TRAILING:
                violations.append(('R7', 'messages_%s.properties' % lang, 1,
                                   '键 %s 违反四段格式与末段属性词表' % k))


def check_i18n_tracing(root, key_sets):
    """R8 国际化键溯源：资源文件键必须来自 LocaleKeys 常量集（LocaleKeys.baseKey 派生）。"""
    locale_keys = set()
    for p, rel, content in walk_files(root, '.java'):
        if 'LocaleKeys' not in os.path.basename(p):
            continue
        for m in re.finditer(r'baseKey\s*\(\s*"([\w.]+)"|"([\w.]+(?:\.[\w.]+))"\s*[,)]', content):
            base = m.group(1) or m.group(2)
            if base:
                locale_keys.add(base)
    if not locale_keys:
        return  # 项目无 LocaleKeys 常量文件（骨架件缺失由 SK1 断言），溯源跳过不误伤
    for lang, keys in key_sets.items():
        for k in sorted(keys):
            if k not in locale_keys:
                violations.append(('R8', 'messages_%s.properties' % lang, 1,
                                   '键 %s 不在 LocaleKeys 常量集——键溯源枚举派生' % k))


def check_error_code_uniqueness(root):
    """R6 错误码唯一性与同枚举高三位同段。"""
    for p, rel, content in walk_files(root, '.java'):
        m_enum = re.search(r'enum\s+(\w+ErrorCodeEnum)', content)
        if not m_enum:
            continue
        seen = {}
        for m in re.finditer(r'^\s+[A-Z][A-Z0-9_]*\s*\(\s*HttpStatus\.[A-Z_]+\s*,\s*(\d+)\s*\)', content, re.M):
            code = int(m.group(1))
            const = m.group(0).strip().split('(')[0].strip()
            if code in seen:
                violations.append(('R6', rel, line_of(content, m.start()),
                                   '错误码 %d 重复（%s 与 %s）' % (code, seen[code], const)))
            seen[code] = const
        segments = {code // 1000 for code in seen}
        if len(segments) > 1:
            violations.append(('R6', rel, 1,
                               '错误码枚举 %s 高三位跨段（%s）——同一枚举高三位同段'
                               % (m_enum.group(1), '/'.join(str(s) for s in sorted(segments)))))


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    if not os.path.isdir(root):
        print('项目根不存在：%s' % root, file=sys.stderr)
        sys.exit(2)
    root = os.path.abspath(root)

    check_flyway_naming(root)
    check_index_formulas(root)
    check_config_assertions(root)
    check_permission_tracing(root)
    key_sets = {}
    for p, rel, content in walk_files(root, '.properties'):
        fn = os.path.basename(p)
        m = re.match(r'^messages_(\w+)\.properties$', fn)
        if m:
            key_sets.setdefault(m.group(1), set()).update(
                line.split('=')[0].strip() for line in content.splitlines()
                if '=' in line and not line.strip().startswith('#'))
    check_i18n_key_shape(root, key_sets)
    check_i18n_tracing(root, key_sets)
    check_i18n_parity(root)
    check_error_code_uniqueness(root)

    if violations:
        print('资源与配置机检：%d 处违例' % len(violations))
        for code, rel, line, msg in sorted(violations):
            print('  [%s] %s:%d %s' % (code, rel, line, msg))
        sys.exit(1)
    print('资源与配置机检：通过（零违例）')


if __name__ == '__main__':
    main()
