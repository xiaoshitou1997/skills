#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R 组：资源与配置机检（Flyway 命名与索引公式/精确数值列类型/配置断言/环境占位符与凭据字面/权限码溯源与种子链一致/i18n 双语齐备/错误码唯一性/校验消息矩阵完备/校验容量一致性）。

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


FLOAT_COLUMN_TYPE = re.compile(
    r'(?im)^[ \t]*["`]?(\w+)["`]?[ \t]+(double(\s+precision)?|float\d*|real|money)\b')


def check_numeric_column_types(root):
    """R12 精确数值列类型：迁移 SQL 出现 DOUBLE/FLOAT/REAL/MONEY 列类型即拦（列定义行锚定）
    ——金额与比率一律 NUMERIC 精确类型（PG money 类型 locale 依赖一并禁用；精确小数条款执法）。"""
    for p, rel, content in walk_files(root, '.sql'):
        for m in FLOAT_COLUMN_TYPE.finditer(content):
            violations.append(('R12', rel, line_of(content, m.start()),
                               '列 %s 类型 %s 非精确数值——金额与比率一律 NUMERIC（精确小数条款）'
                               % (m.group(1), m.group(2).upper())))


def check_config_assertions(root):
    """R3 配置断言：ddl-auto=none、MessageSource 不开 useCodeAsDefaultMessage、readiness/liveness 探针齐备；
R10 actuator exposure include 通配放开即拦（最小化放开——health 必开，每端点写明消费方）。"""
    for p, rel, content in walk_files(root, ('.yml', '.yaml')):
        if os.path.basename(p) != 'application.yml':
            continue  # 配置断言域限主配置，profile 变体不判
        m_ddl = re.search(r'ddl-auto:\s*(\S+)', content)
        if m_ddl and m_ddl.group(1).strip() != 'none':
            violations.append(('R3', rel, line_of(content, content.find('ddl-auto')),
                               'spring.jpa.hibernate.ddl-auto 必须为 none'))
        if 'useCodeAsDefaultMessage: true' in content:
            violations.append(('R3', rel, line_of(content, content.find('useCodeAsDefaultMessage')),
                               'MessageSource 不开 useCodeAsDefaultMessage'))
        if 'management:' in content and 'probes' not in content:
            violations.append(('R3', rel, 1, 'readiness/liveness 探针配置缺位（management.endpoint.health.probes.enabled=true）'))
        if 'jpa:' in content and 'open-in-view' not in content:
            violations.append(('R3', rel, line_of(content, content.find('jpa')),
                               'spring.jpa.open-in-view 缺显式 false（Spring 默认 true，OSIV 开启形态）'))
        m_oiv = re.search(r'open-in-view:\s*(\S+)', content)
        if m_oiv and m_oiv.group(1).strip() != 'false':
            violations.append(('R3', rel, line_of(content, content.find('open-in-view')),
                               'spring.jpa.open-in-view 必须为 false'))
        if 'exposure' in content:
            seg = content[content.find('exposure'):]
            m_exp = re.search(r'include:\s*([^\n]+)', seg)
            if m_exp and '*' in m_exp.group(1):
                violations.append(('R10', rel, line_of(content, m_exp.start()),
                                   'actuator exposure include %s——通配放开不设立，最小化放开（health 必开，每端点写明消费方）'
                                   % m_exp.group(1).strip()))


# 管理员凭据键（AdminProperties 绑定键：prefix=admin 下 username/passwordHash）
ADMIN_CRED_LEAVES = {'username', 'password-hash', 'passwordhash'}
# 凭据语义叶键词表（credentials 分级表典型字段族）——词表=java-guide「资源扫描单测」凭据叶键闭集立法，
# 新键类型先修订条款再入表
CRED_LEAF_KEYS = {
    'password', 'passwd', 'secret', 'token', 'credential',
    'api-key', 'apikey', 'api_key', 'passphrase',
    'master-key', 'masterkey', 'salt-key', 'saltkey', 'private-key',
}
# 真实凭据形态（生成值只走 env/.env 注入通道；版本化配置的合法样例默认是低熵原语如 app/127.0.0.1）
REAL_CRED_SHAPES = [
    (re.compile(r'^\$2[abxy]\$\d{2}\$'), 'BCrypt 哈希'),
    (re.compile(r'^[0-9a-fA-F]{32}$|^[0-9a-fA-F]{64}$'), '32/64 位 hex'),
    (re.compile(r'^sk-[A-Za-z0-9_-]{20,}$'), 'sk- 前缀 API key'),
]


def _yaml_key_path(stack, indent, key):
    """行级 YAML 全键路径：缩进栈维护父键链（降级解析——兄弟同缩进弹栈、深一级压栈）。"""
    while stack and stack[-1][0] >= indent:
        stack.pop()
    stack.append((indent, key))
    return '.'.join(k for _, k in stack)


def check_env_and_credentials(root):
    """R9 环境占位符与凭据字面禁令（application/bootstrap 配置，src/test 夹具域豁免）：
    1) 不预写 ${ENV} 占位符定义环境变量——环境变量覆盖走宽松绑定唯一通道，
       配置文件只写默认值原语，自造前缀占位符是与宽松绑定并存的第二套命名；
    2) admin.* 凭据键不进配置文件——初始管理员凭据只经 env 注入，文件侧不设默认值
       （骨架 AdminInitializer 的未配置即拒启检查依赖键缺省）；
    3) 凭据叶键值呈真实凭据形态（BCrypt 哈希/32 或 64 位 hex/sk- 前缀）即版本化泄漏。
    YAML 嵌套经缩进栈行级解析全键路径；properties 全键就在行上。"""
    for p, rel, content in walk_files(root, ('.yml', '.yaml', '.properties')):
        if not re.match(r'^(application|bootstrap)[\w.-]*\.(yml|yaml|properties)$', os.path.basename(p)):
            continue
        if 'src/test' in rel.replace(os.sep, '/'):
            continue  # 测试夹具域豁免（已知测试常量哈希非真实凭据）
        is_props = p.endswith('.properties')
        stack = []
        for i, line in enumerate(content.splitlines(), 1):
            stripped = line.strip()
            if not stripped or stripped.startswith(('#', '!')):
                continue
            m = re.match(r'([\w.-]+)\s*[:=]', stripped)
            if not m:
                continue
            key = m.group(1)
            if is_props:
                path = key
            else:
                path = _yaml_key_path(stack, len(line) - len(line.lstrip()), key)
            if '${' in line:
                violations.append(('R9', rel, i,
                                   '键 %s 预写 ${ENV} 占位符定义环境变量——占位符注入不设立，环境变量覆盖走宽松绑定（配置文件只写默认值原语）' % path))
                continue
            segs = path.lower().split('.')
            if len(segs) >= 2 and segs[-2] == 'admin' and segs[-1] in ADMIN_CRED_LEAVES:
                violations.append(('R9', rel, i,
                                   '管理员凭据键 %s 进配置文件——初始管理员凭据只经 env 注入（宽松绑定），文件侧不设默认值' % path))
            elif segs[-1] in CRED_LEAF_KEYS:
                val = stripped[m.end():].split(' #')[0].strip().strip('"\'')
                for pat, shape in REAL_CRED_SHAPES:
                    if pat.match(val):
                        violations.append(('R9', rel, i,
                                           '凭据键 %s 值为真实凭据形态（%s）——生成值只走 env/.env 注入通道，不进版本化配置'
                                           % (path, shape)))
                        break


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


def check_seed_code_chain(root):
    """R4 扩 种子冒号链一致：树链与码链严格一致——含冒号的码其 parent_code 必须等于码去尾段
    （树是码的投影不设第二真源；单段码无父码期望，insert 未声明 parent_code 列跳过）。"""
    for p, rel, content in walk_files(root, '.sql'):
        for m in re.finditer(r"insert\s+into\s+permissions\s*\(([^)]*)\)\s*values\s*(.*?)(?:;|$)", content, re.I | re.S):
            cols = [c.strip().strip('"`').lower() for c in m.group(1).split(',')]
            if 'code' not in cols or 'parent_code' not in cols:
                continue
            ci, pi = cols.index('code'), cols.index('parent_code')
            for tup in re.findall(r"\(([^()]*)\)", m.group(2)):
                vals = [v.strip() for v in tup.split(',')]
                if len(vals) <= max(ci, pi):
                    continue
                code = vals[ci].strip().strip("'")
                parent = vals[pi].strip().strip("'")
                if ':' not in code:
                    continue
                expected = code.rsplit(':', 1)[0]
                if parent != expected:
                    violations.append(('R4', rel, line_of(content, m.start()),
                                       "种子冒号链不一致：'%s' 父码 %s 应为 '%s'——树是码的投影（父 code=子 code 去尾段）"
                                       % (code, parent or '缺失', expected)))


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
            violations.append(('R5', 'messages_en_US.properties', 1, '键 %s 缺 en_US 双语' % k))
        for k in sorted(only_en):
            violations.append(('R5', 'messages_zh_CN.properties', 1, '键 %s 缺 zh_CN 双语' % k))


I18N_TRAILING = {
    # 属性词族封闭（java-guide「枚举与类型安全」全域统一属性词表：message/label/desc/hint；
    # 展示名 label、错误与系统文案 message；name/title 同义属性不设立。新词先修订条款再入表）
    'message', 'label', 'desc', 'hint',
}


def _constraint_trailing_words(root):
    """校验约束词两源机械可导（同 G32 约束注解判据）：jakarta/hibernate validation 包导入与
    @Constraint 元注解声明，注解名小写——零词表，jakarta 版本演进与自定义约束自动入域。"""
    words = set()
    for p, rel, content in walk_files(root, '.java'):
        for name in re.findall(
                r'import\s+(?:jakarta\.validation\.constraints|org\.hibernate\.validator\.constraints)\.(\w+)\s*;',
                content):
            words.add(name.lower())
        if re.search(r'@Constraint\s*\(', content):
            words.update(n.lower() for n in re.findall(r'@interface\s+(\w+)', content))
    return words


def check_i18n_key_shape(root, key_sets):
    """R7 国际化键四段格式与末段属性词表：{域}.{物}.{判}.{属性}，末段=属性词族封闭
    ∪ 校验约束词（两源机械可导，同 G32）。"""
    trailing = I18N_TRAILING | _constraint_trailing_words(root)
    for lang, keys in key_sets.items():
        for k in sorted(keys):
            segs = k.split('.')
            if len(segs) < 3 or segs[-1].lower() not in trailing:
                violations.append(('R7', 'messages_%s.properties' % lang, 1,
                                   '键 %s 违反四段格式与末段属性词表' % k))


def check_i18n_tracing(root, key_sets):
    """R8 国际化键溯源：资源文件键必须来自 LocaleKeys 常量集（LocaleKeys.baseKey 派生）
    或 AuditActionEnum 基座派生（audit.* 键 = 基座.result.message，前缀匹配）。"""
    locale_keys = set()
    audit_bases = set()
    for p, rel, content in walk_files(root, '.java'):
        if 'LocaleKeys' in os.path.basename(p):
            for m in re.finditer(r'baseKey\s*\(\s*"([\w.-]+)"|"([\w.-]+(?:\.[\w.-]+))"\s*[,)]', content):
                base = m.group(1) or m.group(2)
                if base:
                    locale_keys.add(base)
        if 'AuditActionEnum' in content:
            for m in re.finditer(r'"(audit\.[\w.-]+)"', content):
                audit_bases.add(m.group(1))
    if not locale_keys and not audit_bases:
        return  # 项目无 LocaleKeys/AuditActionEnum 常量（骨架件缺失由 SK1 断言），溯源跳过不误伤
    for lang, keys in key_sets.items():
        for k in sorted(keys):
            if k in locale_keys:
                continue
            if any(k.startswith(b + '.') for b in audit_bases):
                continue
            violations.append(('R8', 'messages_%s.properties' % lang, 1,
                               '键 %s 不在 LocaleKeys 常量集与 AuditActionEnum 基座派生集——键溯源枚举派生' % k))


def check_validation_matrix(root, key_sets):
    """R11 校验消息矩阵完备：message 插值引用的键必须在每套语言资源中齐备且合四段格式
    validation.{entity}.{field}.{constraint}——每个载体每个字段每个规则每个语言全矩阵覆盖，
    任一格缺失即违例（消息缺失运行期退化为裸键名）。引用侧通用判据：扫 message="{key}"
    插值（内联 + 自定义约束声明默认键，不枚举注解类型），键不存在于任一语言文件即拦。"""
    referenced = set()
    for p, rel, content in walk_files(root, '.java'):
        for m in re.finditer(r'message\s*=\s*"\{([a-zA-Z][\w.]*)\}"', content):
            referenced.add(m.group(1))
        for m in re.finditer(r'message\s*\(\s*\)\s*default\s*"\{([a-zA-Z][\w.]*)\}"', content):
            referenced.add(m.group(1))
    if not referenced:
        return
    for mk in sorted(referenced):
        if not re.match(r'^validation\.[^.]+\.[^.]+\.[^.]+$', mk):
            violations.append(('R11', 'request', 1,
                               'message 插值键 %s 不合四段格式 validation.{entity}.{field}.{constraint}' % mk))
            continue
        for lang in sorted(key_sets):
            if mk not in key_sets[lang]:
                violations.append(('R11', 'messages_%s.properties' % lang, 1,
                                   '引用键 %s 缺失——校验消息矩阵须每语言齐备' % mk))


def _snake_case(name):
    return re.sub(r'(?<!^)(?=[A-Z])', '_', name).lower()


def check_validation_size_coherence(root):
    """R13 校验容量一致性：载体 @Size 上限 ≤ 实体 @Column(length) ≤ 迁移 VARCHAR 容量——
    环一实体↔迁移按表名/列名精确映射（声明与建表不等即拦）；环二载体/实体 @Size 对同名列
    容量（字段同名映射，映射不到跳过归评审）。"""
    ddl = {}
    for p, rel, content in walk_files(root, '.sql'):
        for cm in re.finditer(r'(?is)create\s+table\s+["` ]?(\w+)["`]?\s*\((.*?)\)\s*;', content):
            table = cm.group(1).lower()
            for lm in re.finditer(
                    r'(?im)^[ \t]*["` ]?(\w+)["` ]?[ \t]+(?:VARCHAR|CHARACTER VARYING)[ \t]*\([ \t]*(\d+)[ \t]*\)',
                    cm.group(2)):
                ddl.setdefault(table, {})[lm.group(1).lower()] = int(lm.group(2))
    entity_cols = {}
    lengths_by_field = {}
    for p, rel, content in walk_files(root, '.java'):
        if '@Table' not in content:
            continue
        tm = re.search(r'@Table\(name\s*=\s*"(\w+)"', content)
        if not tm:
            continue
        table = tm.group(1).lower()
        fields = list(re.finditer(r'private\s+[\w.]+(?:<[^>;]*)?\s+(\w+)\s*;', content))
        for i, fm in enumerate(fields):
            start = fields[i - 1].end() if i else 0
            window = content[start:fm.start()]
            field = fm.group(1)
            colm = re.search(r'@Column\(([^)]*)\)', window)
            if not colm:
                continue
            cargs = colm.group(1)
            nm = re.search(r'name\s*=\s*"(\w+)"', cargs)
            col = nm.group(1).lower() if nm else _snake_case(field)
            lm = re.search(r'length\s*=\s*(\d+)', cargs)
            sm = re.search(r'@Size\([^)]*?max\s*=\s*(\d+)', window)
            if lm:
                length = int(lm.group(1))
                entity_cols.setdefault(table, {})[col] = length
                lengths_by_field.setdefault(_snake_case(field), []).append(length)
                ddl_len = ddl.get(table, {}).get(col)
                if ddl_len is not None and ddl_len != length:
                    violations.append(('R13', rel, line_of(content, colm.start()),
                                       '实体 %s 列 %s 声明长度 %d 与迁移 VARCHAR(%d) 不一致——实体与建表同源'
                                       % (table, col, length, ddl_len)))
            if sm and lm and int(sm.group(1)) > int(lm.group(1)):
                violations.append(('R13', rel, line_of(content, sm.start()),
                                   '实体字段 %s @Size(max=%d) 超出列容量 %d——校验上限 ≤ 数据库列容量'
                                   % (field, int(sm.group(1)), int(lm.group(1)))))
    for p, rel, content in walk_files(root, '.java'):
        parts = rel.replace(os.sep, '/').split('/')
        if 'request' not in parts:
            continue
        fields = list(re.finditer(r'private\s+[\w.]+(?:<[^>;]*)?\s+(\w+)\s*;', content))
        for i, fm in enumerate(fields):
            start = fields[i - 1].end() if i else 0
            window = content[start:fm.start()]
            field = fm.group(1)
            sm = re.search(r'@Size\([^)]*?max\s*=\s*(\d+)', window)
            if not sm:
                continue
            lens = lengths_by_field.get(_snake_case(field))
            if not lens:
                continue
            size = int(sm.group(1))
            target = min(lens)
            if size > target:
                violations.append(('R13', rel, line_of(content, sm.start()),
                                   '载体字段 %s @Size(max=%d) 超出列容量 %d——校验上限 ≤ 数据库列容量'
                                   % (field, size, target)))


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
    check_numeric_column_types(root)
    check_validation_size_coherence(root)
    check_config_assertions(root)
    check_env_and_credentials(root)
    check_permission_tracing(root)
    check_seed_code_chain(root)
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
    check_validation_matrix(root, key_sets)
    check_error_code_uniqueness(root)

    if violations:
        print('资源与配置机检：%d 处违例' % len(violations))
        for code, rel, line, msg in sorted(violations):
            print('  [%s] %s:%d %s' % (code, rel, line, msg))
        sys.exit(1)
    print('资源与配置机检：通过（零违例）')


if __name__ == '__main__':
    main()
