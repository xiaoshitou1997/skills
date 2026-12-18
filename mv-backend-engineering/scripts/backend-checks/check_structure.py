#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""F 组：包结构机检（模块一级包闭集/载体包位/实体落位/枚举后缀/消息包络/面控制器路径/入包资格/错误码构造/一资源一控制器/Service 公有签名出参白名单）。

骨架内置机检脚本集——项目初始化即复制进项目、CI 构建期首步执行；判据与 java-guide「构建期机检」条款同源。
用法：python3 check_structure.py <项目根>
"""
import os
import re
import sys

SKIP_DIRS = {'target', 'build', 'dist', 'out', '.git', '.idea', 'node_modules', '.mv'}
# 模块一级子包闭集（java-guide「代码与命名」包结构条款）
PACKAGE_CLOSE_SET = {'controller', 'service', 'repository', 'entity', 'request', 'response',
                     'message', 'integration', 'config', 'handler', 'job', 'listener'}
ITEM_SUFFIX = r'(?:ReqItem|RespItem)'
CONTAINER_SUFFIX = r'(?:Req|Resp)'

violations = []


def load(p):
    with open(p, encoding='utf-8', errors='surrogateescape') as f:
        return f.read()


def line_of(content, pos):
    return content[:pos].count('\n') + 1


def rel_of(root, p):
    return os.path.relpath(p, root)


def java_tree(root):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn.endswith('.java'):
                p = os.path.join(dp, fn)
                yield p, rel_of(root, p), load(p)


def find_module_roots(root):
    """模块包根：含有 entity/ 或 controller/ 子目录（且子目录内有 .java）的目录。"""
    roots = set()
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        subdirs = [d for d in dns if os.path.isdir(os.path.join(dp, d))]
        if {'entity', 'controller'} & set(subdirs):
            has_java = any(fn.endswith('.java') for fn in fns) or \
                any(os.path.exists(os.path.join(dp, d, x)) and x.endswith('.java')
                    for d in subdirs for x in os.listdir(os.path.join(dp, d)) if os.path.isdir(os.path.join(dp, d)))
            for fn in os.listdir(dp):
                if fn.endswith('.java'):
                    has_java = True
            if has_java:
                roots.add(dp)
    return roots


def check_close_set(root, module_roots):
    """F1 模块一级子包闭集：包根下一级子包名只在闭集内。"""
    for mr in module_roots:
        for entry in sorted(os.listdir(mr)):
            full = os.path.join(mr, entry)
            if not os.path.isdir(full) or entry in SKIP_DIRS:
                continue
            if entry not in PACKAGE_CLOSE_SET:
                has_java = any(fn.endswith('.java') for _, _, fns in os.walk(full) for fn in fns)
                if has_java:
                    violations.append(('F1', rel_of(root, full), 1,
                                       '一级子包 %s 在闭集外（闭集：%s）——新职责先修订闭集条款再落码'
                                       % (entry, '/'.join(sorted(PACKAGE_CLOSE_SET)))))


def check_carrier_position(root):
    """F2 载体包位分装：request 包内 Resp/Response 尾缀类、response 包内 Req/Request 尾缀类即违例。"""
    for domain, forbidden in (('request', r'(?:Resp|Response)(?:Item)?$'), ('response', r'(?:Req|Request)(?:Item)?$')):
        for dp, dns, fns in os.walk(root):
            dns[:] = [d for d in dns if d not in SKIP_DIRS]
            if os.path.basename(dp) != domain:
                continue
            for fn in fns:
                if fn.endswith('.java'):
                    name = fn[:-5]
                    if re.match(forbidden, name):
                        violations.append(('F2', rel_of(root, os.path.join(dp, fn)), 1,
                                           '%s 出现在 %s 包——载体请求与响应分装（%s/ 与 %s/）'
                                           % (name, domain, 'request', 'response')))


def check_entities(root):
    """F3 实体落位与命名：业务实体落 entity/ 包；-common 固定包机制实体（otp/audit 等随机制包落位）
    豁免 entity/ 包位判据，其余命名与 @Table 判据全实体同判；
    F12 实体字段禁原生浮点类型（double/float/Double/Float——金额与比率一律 BigDecimal，精确小数条款执法）。"""
    for p, rel, content in java_tree(root):
        if not re.search(r'^import\s+(?:jakarta|javax)\.persistence\.Entity;', content, re.M):
            continue
        parts = rel.replace(os.sep, '/').split('/')
        in_entity = 'entity' in parts
        in_common_fixed = any(part == 'common' or part.endswith('-common') for part in parts)
        m = re.search(r'(?:class|interface)\s+(\w+)', content)
        name = m.group(1) if m else os.path.basename(p)[:-5]
        if not in_entity and not in_common_fixed:
            violations.append(('F3', rel, line_of(content, content.find('persistence.Entity')),
                               '@Entity 实体 %s 落在 entity/ 包外（-common 固定包机制实体随机制包落位豁免）' % name))
            continue
        if not name.endswith('Entity'):
            violations.append(('F3', rel, 1, '实体类名 %s 缺 Entity 尾缀' % name))
        if '@Table' not in content:
            violations.append(('F3', rel, 1, '实体 %s 未显式声明 @Table 表名' % name))
        for fm in re.finditer(r'\b(?:private|protected|public)\s+(?:final\s+)?(double|float|Double|Float)\s+(\w+)', content):
            violations.append(('F12', rel, line_of(content, fm.start()),
                               '实体 %s 浮点字段 %s——金额与比率一律 BigDecimal（精确小数条款）'
                               % (name, fm.group(2))))


def check_enum_suffix(root):
    """F4 枚举后缀：enum 声明类名须 Enum 尾缀（错误码 ErrorCodeEnum、值域枚举同判）。"""
    for p, rel, content in java_tree(root):
        for m in re.finditer(r'(?:^|\s)enum\s+(\w+)', content):
            name = m.group(1)
            if not name.endswith('Enum'):
                violations.append(('F4', rel, line_of(content, m.start()),
                                   '枚举类名 %s 缺 Enum 尾缀' % name))
        # F4 精化：ErrorCode 接口实现的枚举须 ErrorCodeEnum 家族尾缀
        if re.search(r'implements\s+(?:[\w.]+\.)?ErrorCode\b', content):
            if not re.match(r'^\w+ErrorCodeEnum$', name):
                violations.append(('F4', rel, 1,
                                   '错误码枚举 %s 缺 ErrorCodeEnum 家族尾缀' % name))


def check_message_envelope(root):
    """F5 异步消息体必带 eventId 与 occurredAt 包络字段。"""
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        if os.path.basename(dp) != 'message':
            continue
        for fn in fns:
            if not fn.endswith('.java'):
                continue
            p = os.path.join(dp, fn)
            content = load(p)
            for field in ('eventId', 'occurredAt'):
                if not re.search(r'private\s+[\w.<>,\s]+\s+%s\s*;' % field, content):
                    violations.append(('F5', rel_of(root, p), 1,
                                       '消息体 %s 缺包络字段 %s' % (fn[:-5], field)))


def check_face_controllers(root):
    """F6 面控制器映射路径与面子包一致（admin → /api/v1/admin、external → /api/v1/external）。"""
    for face, path_prefix in (('admin', '/api/v1/admin'), ('external', '/api/v1/external')):
        for dp, dns, fns in os.walk(root):
            dns[:] = [d for d in dns if d not in SKIP_DIRS]
            if os.path.basename(dp) != face or os.path.basename(os.path.dirname(dp)) != 'controller':
                continue
            for fn in fns:
                if not fn.endswith('.java'):
                    continue
                p = os.path.join(dp, fn)
                content = load(p)
                m = re.search(r'@RequestMapping\("([^"]+)"\)', content)
                if m and not m.group(1).startswith(path_prefix):
                    violations.append(('F6', rel_of(root, p), line_of(content, m.start()),
                                       '%s 面控制器映射路径 %s 与面子包不一致（须 %s）'
                                       % (face, m.group(1), path_prefix)))


def check_carrier_eligibility(root):
    """F7 入包资格：request/response/message 包内顶层类须公式后缀类，两不沾即层间协作物落错包。"""
    formula = re.compile(r'^(?:\w+(?:%s|%s)|Page\w+Item)$' % (ITEM_SUFFIX, CONTAINER_SUFFIX))
    for domain in ('request', 'response', 'message'):
        for dp, dns, fns in os.walk(root):
            dns[:] = [d for d in dns if d not in SKIP_DIRS]
            if os.path.basename(dp) != domain:
                continue
            for fn in fns:
                if fn.endswith('.java') and not formula.match(fn[:-5]):
                    violations.append(('F7', rel_of(root, os.path.join(dp, fn)), 1,
                                       '%s 无公式后缀却落 %s 包——层间协作对象落所在服务包 package-private'
                                       % (fn[:-5], domain)))


def check_role_suffixes(root):
    """F9 角色后缀词表：Controller/Service/Repository 类名与角色目录对应。"""
    pairs = [('controller', 'Controller'), ('service', 'Service'), ('repository', 'Repository')]
    for domain, suffix in pairs:
        for dp, dns, fns in os.walk(root):
            dns[:] = [d for d in dns if d not in SKIP_DIRS]
            if os.path.basename(dp) != domain or '/src/test/' in dp.replace(os.sep, '/'):
                continue  # 测试夹具豁免（主代码范围条款）
            for fn in fns:
                if fn.endswith('.java') and not fn[:-5].endswith(suffix):
                    violations.append(('F9', os.path.relpath(os.path.join(dp, fn), root), 1,
                                       '类名 %s 与所在 %s 包角色不符（须 %s 尾缀）' % (fn[:-5], domain, suffix)))


def check_error_code_ctors(root):
    """F8 错误码枚举构造器只装 (HttpStatus, int) 两参：ErrorCodeEnum 尾缀枚举常量三参及以上即违例。"""
    for p, rel, content in java_tree(root):
        if not re.search(r'enum\s+\w+ErrorCodeEnum', content):
            continue
        for m in re.finditer(r'^\s+[A-Z][A-Z0-9_]*\s*\(([^)]*)\)', content, re.M):
            args = [a for a in m.group(1).split(',') if a.strip()]
            if len(args) > 2:
                violations.append(('F8', rel, line_of(content, m.start()),
                                   '错误码枚举常量 %s 装配 %d 参——构造器只装 (HttpStatus, int) 两参'
                                   % (m.group(0).strip().split('(')[0].strip(), len(args))))


def check_one_resource_one_controller(root):
    """F10 一资源一控制器：同一类级 @RequestMapping 路径挂多个控制器类即拦；
    单复数近名对（UsersController/UserController）同现即拦
    （java-guide「同一功能一个接口」——资源子动作并入该控制器）。类级映射近似，方法级映射不在判据域。"""
    by_path = {}
    names = set()
    for p, rel, content in java_tree(root):
        parts = rel.replace(os.sep, '/').split('/')
        if 'controller' not in parts:
            continue
        cname = os.path.basename(p)[:-5]
        if not re.match(r'^\w+Controller$', cname):
            continue
        names.add(cname)
        m = re.search(r'@RequestMapping\(\s*(?:value\s*=\s*)?"([^"]+)"', content)
        if m:
            by_path.setdefault(m.group(1), []).append((cname, rel))
    for path_, owners in sorted(by_path.items()):
        if len(owners) > 1:
            violations.append(('F10', owners[1][1], 1,
                               '资源路径 %s 挂多个控制器类（%s）——一资源一控制器，资源子动作并入该控制器'
                               % (path_, '/'.join(c for c, _ in owners))))
    seen = set()
    for cname in sorted(names):
        stem = cname[:-len('Controller')]
        pair = (stem + 's' if not stem.endswith('s') else stem[:-1]) + 'Controller'
        if pair in names and pair not in seen and pair != cname:
            seen.add(cname)
            seen.add(pair)
            violations.append(('F10', 'controller', 1,
                               '同资源近名控制器对 %s/%s 同现——一资源一控制器' % (cname, pair)))


SCALAR_TYPES = {'String', 'Long', 'Integer', 'Boolean', 'BigDecimal', 'Double', 'Float', 'Short', 'Byte', 'Character'}
FIXED_STRUCTURES = {'PageResp', 'Dict', 'Option'}
METHOD_MODIFIERS = {'static', 'final', 'abstract', 'synchronized', 'native'}


def _return_type_ok(rt):
    """出参类型过白名单：四族=载体（*Resp）/固定结构/标量与 Optional<标量或载体>/void。"""
    toks = [x for x in rt.replace('[', ' ').replace(']', ' ').split() if x not in METHOD_MODIFIERS]
    if not toks:
        return True, ''
    typ = toks[0]
    base = typ.split('<')[0]
    if base in ('void', 'boolean', 'long', 'int', 'double', 'float', 'short', 'byte', 'char') or base in SCALAR_TYPES:
        return True, ''
    if base.endswith('Entity'):
        return False, '实体禁出——持久化形态不泄漏给消费方'
    if base in FIXED_STRUCTURES or base.endswith('Resp'):
        return True, ''
    if base == 'Optional':
        inner = typ[typ.find('<') + 1:typ.rfind('>')] if '<' in typ else ''
        inner_base = inner.split('<')[0]
        if inner_base in SCALAR_TYPES or inner_base in FIXED_STRUCTURES or inner_base.endswith('Resp'):
            return True, ''
        return False, 'Optional 装载 %s 不在白名单（标量或载体）' % (inner or '空')
    return False, '不在白名单（载体/固定结构/标量与 Optional/Void 四族）'


def check_service_public_signatures(root):
    """F11 Service 公有签名出参白名单：controller、-common 与载体之外的主代码 public 方法
    （public 即消费面承诺，模块内协作优先包私有）出参四族——功能载体（*Resp）/固定通用结构
    （PageResp/Dict/Option）/标量与 Optional<标量或载体>/void；实体禁出——持久化形态不泄漏；
    集合装载体（列表已统一 PageResp 单页全集）、Result 包络（Controller 出参形态）、裸业务对象即拦。
    实体入参从宽（同模块托管实体协作惯例）。构造器声明无返回类型位，本判据不命中。
    作用域按代码角色识别而非仅按目录：Controller 注解/类名与 controller 包豁免（Controller 出参
    形态是 Result 包络）；@Entity/@Embeddable/@MappedSuperclass 与 entity 包豁免（实体工厂与
    访问器不是 Service 消费面）；enum / ErrorCode 实现豁免（ErrorCode 契约 getStatus/getCode
    为框架接口方法，不是 Service 出参）。豁免按声明位识别（行首注解/类/枚举声明），
    字符串或注释里的同名 token 不触发整文件豁免。Service 方法返回实体/Result/裸对象仍一律命中。"""
    for p, rel, content in java_tree(root):
        parts = rel.replace(os.sep, '/').split('/')
        if any(x in parts for x in ('controller', 'common', 'request', 'response', 'message', 'entity')):
            continue
        # 仅认声明位（行首注解/类/枚举声明），避免字符串或注释中的同名 token 使整文件豁免
        if re.search(r'(?m)^\s*@(?:RestController|Controller)\b[\s\S]{0,400}?\bclass\s+\w+', content):
            continue
        if re.search(r'(?m)^\s*(?:(?:public|protected|private|abstract|final|static|sealed|non-sealed)\s+)*class\s+\w+Controller\b', content):
            continue
        if re.search(r'(?m)^\s*@(?:Entity|Embeddable|MappedSuperclass)\b[\s\S]{0,400}?\b(?:class|record)\s+\w+', content):
            continue
        if re.search(r'(?m)^\s*(?:(?:public|protected|private|abstract|final|static|sealed|non-sealed)\s+)*enum\s+\w+', content):
            continue
        if re.search(r'\b(?:class|enum|record)\s+\w+[\s\S]{0,200}?\bimplements\s+(?:[\w.]+\.)?ErrorCode\b', content):
            continue
        for m in re.finditer(r'\bpublic\s+([\w.<>,\[\]\s]+?)\s+\w+\s*\(', content):
            rt = m.group(1).strip()
            if rt in ('class', 'record', 'interface', 'enum'):
                continue  # 类型声明关键词（public record X(...) 一类）不是方法签名
            ok, why = _return_type_ok(rt)
            if not ok:
                violations.append(('F11', rel, line_of(content, m.start()),
                                   'Service 公有出参 %s %s' % (rt.strip(), why)))

def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    if not os.path.isdir(root):
        print('项目根不存在：%s' % root, file=sys.stderr)
        sys.exit(2)
    root = os.path.abspath(root)

    module_roots = find_module_roots(root)
    check_close_set(root, module_roots)
    check_carrier_position(root)
    check_entities(root)
    check_enum_suffix(root)
    check_message_envelope(root)
    check_face_controllers(root)
    check_carrier_eligibility(root)
    check_role_suffixes(root)
    check_error_code_ctors(root)
    check_one_resource_one_controller(root)
    check_service_public_signatures(root)

    if violations:
        print('包结构机检：%d 处违例' % len(violations))
        for code, rel, line, msg in sorted(violations):
            print('  [%s] %s:%d %s' % (code, rel, line, msg))
        sys.exit(1)
    print('包结构机检：通过（零违例）')


if __name__ == '__main__':
    main()
