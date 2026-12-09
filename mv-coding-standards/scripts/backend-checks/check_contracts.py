#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""载体契约迁移期机检——skills 立法判据的通用文本扫描实现。

定位：存量项目按 mv-coding-standards 立法对齐改造期间的扫描工具，文本级判据、
不依赖编译；改造完成即退役本工具，机检收敛回项目内构建期机检（ArchUnit 规则
单测等，见 java-guide「构建期机检」）。判据与条款同源并同批维护，细则与条款
映射见同目录 README.md；工具判据与条款判据不一致按双真源漂移处理。

用法：
    python3 check_contracts.py <项目根>

扫描域自动发现：从项目根向下 walk（跳过 target/、build/、.git、node_modules），
凡目录名为 request/、response/、controller/、service/ 的即入对应扫描域。
"""
import os
import re
import sys

SKIP_DIRS = {'target', 'build', 'dist', 'out', '.git', '.idea', 'node_modules', '.mv'}
DOMAIN_DIRS = {'request', 'response', 'controller', 'service'}
ACTIONS = ('Page', 'Get', 'Create', 'Update', 'Delete', 'Change', 'Register', 'Login', 'Logout')
WRITE_ACTIONS = ('Get', 'Create', 'Update', 'Delete', 'Change', 'Register', 'Login', 'Logout')
# 词形：Req/Resp 缩写为条款词形，Request/Response 全拼为存量迁移识别（工具双态）
ITEM_SUFFIX = r'(?:ReqItem|RespItem)'
CONTAINER_SUFFIX = r'(?:Req|Resp)'
FORMULA_SUFFIX = r'(?:ReqItem|RespItem|Req|Resp)'
# 方向宿主映射：条目方向中缀 → 容器尾缀
DIR_HOST = {'ReqItem': r'^\w+Req$', 'RespItem': r'^\w+Resp$',
            'RequestItem': r'^\w+Request$', 'ResponseItem': r'^\w+Response$'}

CLASS_RE = re.compile(r'(?:public\s+)?(?:final\s+|abstract\s+)*(?:class|record|interface|enum)\s+(\w+)')
FIELD_RE = re.compile(r'private\s+(?:final\s+|transient\s+)*([\w.<>,\s]+?)\s+(\w+)\s*;')
CTOR_RE = re.compile(r'public\s+(\w+)\s*\(\s*([\w.<>,\s]+?)\s+\w+\s*[,)]')
FACTORY_RE = re.compile(r'public\s+static\s+([\w.<>,\s]+?)\s+(\w+)\s*\(\s*([\w.<>,\s]+?)\s+\w+\s*[,)]')


def walk_domain(root, domain):
    """收集项目内 domain 目录整棵子树（含互斥子域二级包）的 .java 文件。"""
    found = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        if os.path.basename(dp) != domain:
            continue
        for sub, sub_dns, sub_fns in os.walk(dp):
            sub_dns[:] = [d for d in sub_dns if d not in SKIP_DIRS]
            for fn in sorted(sub_fns):
                if fn.endswith('.java'):
                    p = os.path.join(sub, fn)
                    with open(p, encoding='utf-8', errors='surrogateescape') as f:
                        found.append((p, os.path.relpath(p, root), f.read()))
        dns[:] = []  # 子树已收集，不再重复下钻
    return found


def line_of(content, pos):
    return content[:pos].count('\n') + 1


def fields_of(content):
    return [(m.group(1).strip(), m.group(2), m.start()) for m in FIELD_RE.finditer(content)]


def class_name_of(content, filename):
    m = CLASS_RE.search(content)
    return m.group(1) if m else filename[:-5]


def is_formula(name):
    return re.search(FORMULA_SUFFIX + r'\b', name) is not None


def check_carriers(root, domain, violations):
    """A 组判据：request/response 包域载体类逐条检查。"""
    files = walk_domain(root, domain)
    classes = {}
    for p, rel, content in files:
        classes[class_name_of(content, os.path.basename(p))] = {'rel': rel, 'content': content}

    for p, rel, content in files:
        name = class_name_of(content, os.path.basename(p))
        fields = fields_of(content)

        # A1 类名与文件名一致
        if name != os.path.basename(p)[:-5]:
            violations.append(('A1', rel, line_of(content, CLASS_RE.search(content).start()),
                               '类名 %s 与文件名不一致' % name))

        # A2 条目类三态检查（写动作条目带方向中缀 / 分页条目 Page 前缀无方向中缀 / 交叉与裸形态违例）
        m = re.match(r'^Page\w+(?:%s)Item$' % CONTAINER_SUFFIX, name)
        if m:
            violations.append(('A2', rel, 1,
                               '%s：分页条目不带方向中缀（方向由 Page 词机械可导），应为 %s'
                               % (name, re.sub(r'(?:%s)Item$' % CONTAINER_SUFFIX, 'Item', name))))
        elif re.match(r'^(\w+)(?:%s)$' % ITEM_SUFFIX, name):
            if not name.startswith(WRITE_ACTIONS):
                violations.append(('A2', rel, 1,
                                   '写动作条目 %s 前缀不是端点动作词（%s）'
                                   % (name, '/'.join(WRITE_ACTIONS))))
        elif re.match(r'^Page\w+Item$', name):
            pass  # 分页条目合法形态 Page${Entity}Item
        elif re.match(r'^\w+Item$', name):
            violations.append(('A2', rel, 1,
                               '裸条目类 %s（实体名+Item，无 Page 前缀无方向中缀）禁止'
                               '——分页条目 Page${Entity}Item、写动作条目 ${Action}${Entity}ReqItem/RespItem' % name))

        # A6 per-实体 Page 容器退役（统一容器 Paged）
        if re.match(r'^Page\w+Resp$', name):
            violations.append(('A6', rel, 1, '%s：per-实体 Page 容器已退役，出网统一 PageResp<E>' % name))

        for ftype, fname, fpos in fields:
            # A3 方向一致性：条目方向中缀与宿主容器尾缀一致（双态词形）
            m2 = re.search(r'\b(\w+(?:%s))\b' % ITEM_SUFFIX, ftype)
            if m2:
                item_name = m2.group(1)
                host_re = next(v for k, v in DIR_HOST.items() if item_name.endswith(k))
                if not re.match(host_re, name):
                    violations.append(('A3', rel, line_of(content, fpos),
                                       '%s.%s 声明条目 %s，宿主 %s 与其方向中缀不一致'
                                       % (name, fname, item_name, name)))

            # A4 嵌套从属结构中性命名：不得引用同包另一方向后缀载体（Req/Resp 双向；词边界保证只捕容器尾缀，条目 RespItem 不命中）
            if domain in ('response', 'request'):
                for ref in re.findall(r'\b(\w+Resp|\w+Req)\b', ftype):
                    if ref != name and ref in classes:
                        violations.append(('A4', rel, line_of(content, fpos),
                                           '%s.%s 引用方向后缀载体 %s——嵌套从属结构按业务物中性命名'
                                           % (name, fname, ref)))

            # B2 Page 族止步 Service：载体字段不声明 Page/Pageable
            if re.search(r'\b(Page<|Pageable|PageRequest)', ftype):
                violations.append(('B2', rel, line_of(content, fpos),
                                   '%s.%s 字段类型含 Spring Page 族 %s——Page 族止步 Service'
                                   % (name, fname, ftype)))

            # C1 码集字段命名带类型语义
            if ftype == 'List<String>' and fname == 'permissions':
                violations.append(('C1', rel, line_of(content, fpos),
                                   '码列表字段须命名 permissionCodes（现名 permissions）'))

        # C2 列表入参旧形态：page/size/sort 字段（类名双态：存量 List 系与终态 Page 系）
        if re.match(r'^Page\w+Req$', name):
            for ftype, fname, fpos in fields:
                if ftype in ('Integer', 'int') and fname in ('page', 'size'):
                    violations.append(('C2', rel, line_of(content, fpos),
                                       '列表入参字段 %s.%s 应为 pageNumber/pageSize（PageReq 基类）'
                                       % (name, fname)))
                if fname == 'sort':
                    violations.append(('C2', rel, line_of(content, fpos),
                                       '排序不入 API 入参：%s.%s 删除，后端定序默认 order by id desc'
                                       % (name, fname)))

        # A5 单字段直通包装
        if domain == 'response' and len(fields) == 1:
            ftype = fields[0][0]
            if ftype in classes and ftype != name and not ftype.endswith('Item'):
                violations.append(('A5', rel, 1,
                                   '%s 仅一枚业务字段且类型为同包载体 %s——直通包装平铺或复用该载体'
                                   % (name, ftype)))

        # E 组词形判据：全拼尾缀即违例（条款词形为 Req/Resp 缩写，全拼是存量迁移形态）
        m_req = re.match(r'^\w+Request$', name)
        m_resp = re.match(r'^\w+Response$', name)
        if m_req or m_resp:
            suggested = name[:-len('Request')] + 'Req' if m_req else name[:-len('Response')] + 'Resp'
            violations.append(('E1', rel, 1, '%s 全拼载体尾缀违例——现行词形 %s' % (name, suggested)))
        m_item = re.match(r'^\w+(RequestItem|ResponseItem)$', name)
        if m_item:
            suggested = name.replace('RequestItem', 'ReqItem').replace('ResponseItem', 'RespItem')
            violations.append(('E2', rel, 1, '%s 全拼条目尾缀违例——现行词形 %s' % (name, suggested)))

        # D1 契约件不互为数据源：公式后缀类的构造器/静态工厂不得以公式后缀类型为源
        if is_formula(name):
            for m4 in CTOR_RE.finditer(content):
                if m4.group(1) == name and is_formula(m4.group(2)):
                    violations.append(('D1', rel, line_of(content, m4.start()),
                                       '%s 构造器以契约件 %s 为源——载体转换的源是领域实体'
                                       % (name, m4.group(2))))
            if '@AllArgsConstructor' in content:
                for ftype, fname, fpos in fields:
                    if is_formula(ftype.split('<')[0].strip()):
                        violations.append(('D1', rel, line_of(content, fpos),
                                           '%s 带 @AllArgsConstructor 且字段 %s 为契约件 %s——'
                                           'Lombok 生成构造器以契约件为源' % (name, fname, ftype)))
            for m5 in FACTORY_RE.finditer(content):
                if is_formula(m5.group(1)) and is_formula(m5.group(3)) and m5.group(2) != 'of':
                    violations.append(('D1', rel, line_of(content, m5.start()),
                                       '%s 静态工厂 %s 以契约件 %s 为源——载体转换的源是领域实体'
                                       % (m5.group(2), m5.group(1), m5.group(3))))


def check_controllers(root, violations):
    """B 组判据：controller 包域。"""
    for p, rel, content in walk_domain(root, 'controller'):
        for m in re.finditer(r'Result<Page<', content):
            violations.append(('B1', rel, line_of(content, m.start()),
                               'Result<Page<...>>：Page 宿主出网禁，统一容器 PageResp<E>'))
        for m in re.finditer(r'Result<List<String>>', content):
            violations.append(('B3', rel, line_of(content, m.start()),
                               'Controller 返回裸码列表 Result<List<String>>——集合走结构化载体'))


def check_services(root, violations):
    """B4：XxxService 类 public 方法签名返回 Page 族——Page 穿透 Service 边界。

    按类名识别 Service（模块包根与 service 包同名撞名的布局歧义下仍准确定位）。"""
    svc_files = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn.endswith('.java') and re.match(r'^\w+Service\.java$', fn):
                p = os.path.join(dp, fn)
                with open(p, encoding='utf-8', errors='surrogateescape') as f:
                    svc_files.append((os.path.relpath(p, root), f.read()))
    for rel, content in svc_files:
        for m in re.finditer(r'public\s+[\w.<>,\s]*\bPage(?:able)?<[\w.<>,\s]*\s+\w+\s*\(', content):
            violations.append(('B4', rel, line_of(content, m.start()),
                               'Service 方法签名返回 Spring Page 族——Page 止步 Service 内部，'
                               '出口转 PageResp.of(page, mapper)'))


def check_dead_fields(root, violations):
    """C4 恒空字段粗判：response 包载体字段名在模块内仅声明处出现（无写点）即违例候选。

    文本级近似：Lombok @Data 生成 setter 无显式文本，粗判按字段名全模块出现次数。"""
    import collections
    resp_files = walk_domain(root, 'response')
    field_map = {}
    all_args_ctor = set()
    for p, rel, content in resp_files:
        if '@AllArgsConstructor' in content:
            # Lombok 生成构造器写点文本不可见，C4 粗判豁免该类（标注局限）
            nm = class_name_of(content, os.path.basename(p))
            all_args_ctor.add(nm)
        for ftype, fname, fpos in fields_of(content):
            field_map.setdefault(fname, []).append((rel, line_of(content, fpos), p, os.path.basename(p)))
    if not field_map:
        return
    all_text = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn.endswith('.java'):
                fp = os.path.join(dp, fn)
                with open(fp, encoding='utf-8', errors='surrogateescape') as f:
                    all_text.append(f.read())
    corpus = '\n'.join(all_text)
    for fname, sites in field_map.items():
        if any(os.path.basename(s[2])[:-5] in all_args_ctor for s in sites):
            continue
        if len(corpus.split(fname)) - 1 <= len(sites):
            for rel, line, *_ in sites[:1]:
                violations.append(('C4', rel, line,
                                   '载体字段 %s 模块内无写点（恒空死字段即删除信号）' % fname))


def check_schema_confession(root, violations):
    """C3 恒空自供状：@Schema 描述自述不返回该字段。"""
    for domain in ('request', 'response'):
        for p, rel, content in walk_domain(root, domain):
            for m in re.finditer(r'@Schema\([^)]*(?:不返回该字段|恒空)[^)]*\)', content):
                violations.append(('C3', rel, line_of(content, m.start()),
                                   '@Schema 自述恒空的死字段应删除（载体字段集=出口真实提供的字段集）'))


def check_legacy_containers(root, violations):
    """E3 旧容器名残留：class Paging / class Paged 声明（现行固定件 PageReq/PageResp）。"""
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if not fn.endswith('.java'):
                continue
            p = os.path.join(dp, fn)
            with open(p, encoding='utf-8', errors='surrogateescape') as f:
                content = f.read()
            for m in re.finditer(r'\b(?:class|interface|record)\s+(Paging|Paged)\b', content):
                violations.append(('E3', os.path.relpath(p, root), line_of(content, m.start()),
                                   '旧容器名 %s 残留——现行固定件 PageReq（入参基类）/PageResp（出参容器）'
                                   % m.group(1)))


def check_integration_deps(root, violations):
    """A7 集成层不消费本方契约载体：integration 包 import request/response 载体即违例。

    集成层只依赖本方线格式件与实体；层间协作对象落服务包 package-private 中性名，
    只写不读的死载体直接删除（mockx ToolCallResp/ToolResultResp 案例）。"""
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        rel_parts = os.path.relpath(dp, root).replace(chr(92), '/').split('/')
        if 'integration' not in rel_parts:
            continue
        for fn in fns:
            if not fn.endswith('.java'):
                continue
            p = os.path.join(dp, fn)
            with open(p, encoding='utf-8', errors='surrogateescape') as f:
                content = f.read()
            for m in re.finditer(r'import\s+[\w.]+\.(?:request|response)\.[\w.]+;', content):
                target = m.group(0).rstrip(';').split()[-1].rsplit('.', 1)[-1]
                violations.append(('A7', os.path.relpath(p, root), line_of(content, m.start()),
                                   'integration 引用契约载体 %s——集成层不消费本方 API 契约载体'
                                   % target))


CONTRACT_TYPE = r'(?:[A-Z]\w*(?:ReqItem|RespItem|Req|Resp)|Page\w+Item)'


def _balanced_parens(content, start):
    depth = 0
    for i in range(start, len(content)):
        c = content[i]
        if c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return content[start + 1:i], i
    return '', -1


def java_main_tree(root):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn.endswith('.java'):
                p = os.path.join(dp, fn)
                rel = os.path.relpath(p, root)
                if '/src/test/' in rel.replace(os.sep, '/'):
                    continue
                with open(p, encoding='utf-8', errors='surrogateescape') as f:
                    yield p, rel, f.read()


def check_chained_projection(root, violations):
    """D1 链式投影禁令：契约后缀类型局部变量的访问器作另一契约类构造实参即拦——
    载体转换直源实体，途中不以另一载体（列表条目/行投影）转手字段
    （「契约件不互为数据源」链式转手点名句；调用点扫判——声明侧 D1 的补位；
    var 类型推断形态文本不可判，声明局限如实）。"""
    decl_re = re.compile(r'\b' + CONTRACT_TYPE + r'\s+(\w+)\s*=')
    ctor_re = re.compile(r'\bnew\s+(' + CONTRACT_TYPE + r')\s*\(')
    for p, rel, content in java_main_tree(root):
        decls = {m.group(1) for m in decl_re.finditer(content)}
        if not decls:
            continue
        for m in ctor_re.finditer(content):
            args, end = _balanced_parens(content, m.end() - 1)
            if end == -1:
                continue
            for var in sorted(decls):
                if re.search(r'\b' + re.escape(var) + r'\.\w+\s*\(', args):
                    violations.append(('D1', rel, line_of(content, m.start()),
                                       '链式投影 %s：构造字段经载体变量 %s 转手——契约件直源实体（链式转手禁令）'
                                       % (m.group(1), var)))
                    break


def check_method_wordform(root, violations):
    """E4 方法名退役词形：方法声明名含 Response/Request 全拼即拦——词彙单态化延伸方法名词轴
    （全拼无兼容态，建议 Resp/Req 改名）。判据域：主代码方法声明（修饰符起头形态）。"""
    for p, rel, content in java_main_tree(root):
        for m in re.finditer(r'(?:public|private|protected)\s+[\w.<>,\[\]\s]+?\b(\w+)\s*\(', content):
            name = m.group(1)
            if 'Response' not in name and 'Request' not in name:
                continue
            suggested = name.replace('Response', 'Resp').replace('Request', 'Req')
            violations.append(('E4', rel, line_of(content, m.start()),
                               '方法名 %s 含退役词形 Response/Request——现行词形 Resp/Req（建议 %s）' % (name, suggested)))


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    if not os.path.isdir(root):
        print('项目根不存在：%s' % root, file=sys.stderr)
        sys.exit(2)
    root = os.path.abspath(root)

    violations = []
    check_legacy_containers(root, violations)
    for domain in ('request', 'response'):
        check_carriers(root, domain, violations)
    check_controllers(root, violations)
    check_services(root, violations)
    check_schema_confession(root, violations)
    check_dead_fields(root, violations)
    check_integration_deps(root, violations)
    check_chained_projection(root, violations)
    check_method_wordform(root, violations)

    if violations:
        print('载体契约机检：%d 处违例' % len(violations))
        for code, rel, line, msg in sorted(violations):
            print('  [%s] %s:%d %s' % (code, rel, line, msg))
        print('判据细则与条款映射见 scripts/backend-checks/README.md')
        sys.exit(1)
    print('载体契约机检：通过（零违例）')


if __name__ == '__main__':
    main()
