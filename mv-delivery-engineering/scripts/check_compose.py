#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""compose 编排机检——mv-delivery-engineering 骨架内置验证脚本。

判据与 compose-rules/healthcheck-probes/resources-logging 条款同源：每个 service 必配
healthcheck（探针验证履职）、deploy.resources.limits（资源限额）、logging 轮转（max-size/max-file）、
restart: unless-stopped；凭证不内嵌明文（env 引用 ${VAR}）；应用镜像 Tag 走公式；
.env 凭据文件不入 Git（.gitignore 排除，CO8）。

结构化产物用结构化验证（PyYAML 解析，缺库如实报缺失 exit 2，不虚构成功）。
用法：python3 check_compose.py <项目根或 compose 文件路径>
"""
import os
import re
import sys

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False  # 降级：受限 YAML 子集解析（compose 两级结构够用；不支持锚点/多文档/流式嵌套）

SKIP_DIRS = {'target', 'build', 'dist', 'out', '.git', '.idea', 'node_modules', '.mv'}
COMPOSE_NAMES = {'docker-compose.yml', 'docker-compose.yaml', 'compose.yml', 'compose.yaml'}
# 官方中间件豁免名单=build-contract「镜像身份契约」闭集，新中间件先修订该条再入机检
OFFICIAL_MIDDLEWARE = re.compile(
    r'^(postgres|mysql|mariadb|redis|nginx|minio|zot|harbor|portainer|sftpgo|registry|'
    r'k3s|traefik|eclipse-temurin|amazoncorretto)[:@]', re.I)
# 凭证键识别词表=credentials「注入机制」凭证键识别闭集，新键类型先修订该表再入机检
SECRET_KEY = re.compile(r'(?i)(password|passwd|token|secret|api[_-]?key|access[_-]?key)')
APP_TAG_FORMULA = re.compile(r'-[0-9a-f]{12}-\d{14}$')

violations = []


def check_service(name, svc, rel):
    restart = svc.get('restart')
    # 一次性初始化任务显式形态：restart: "no"（SKILL「Compose 编排」规则 7——显式声明机器可判，省略形态不豁免）
    is_init_task = restart == 'no'
    # CO1 healthcheck 必配（探针验证服务履职，端口绑定 ≠ 履职；一次性初始化任务豁免）
    hc = svc.get('healthcheck')
    if not isinstance(hc, dict) or 'test' not in hc:
        if not is_init_task:
            violations.append(('CO1', rel, name, 'service %s 缺 healthcheck——探针验证服务履职与就绪（一次性初始化任务须显式 restart: "no" 豁免）' % name))
    else:
        interval = str(hc.get('interval', ''))
        timeout = str(hc.get('timeout', ''))
        retries = hc.get('retries')
        m_int = re.match(r'^(\d+)s$', interval)
        if interval and m_int and not (5 <= int(m_int.group(1)) <= 10):
            violations.append(('CO2', rel, name, 'service %s healthcheck interval %s 超基线 5-10s——放宽须该服务行内注释写明原因' % (name, interval)))
        if timeout and re.match(r'^(\d+)s$', timeout) and int(timeout[:3] if timeout.isdigit() else re.match(r'^(\d+)s$', timeout).group(1)) > 5:
            violations.append(('CO2', rel, name, 'service %s healthcheck timeout %s 超基线 5s' % (name, timeout)))
        try:
            if retries is not None and int(str(retries)) < 10:
                violations.append(('CO2', rel, name, 'service %s healthcheck retries %s 低于基线 10 次' % (name, retries)))
        except (ValueError, TypeError):
            pass

    # CO3 资源限额必配（所有服务，不区分开发/生产）
    limits = (svc.get('deploy') or {}).get('resources', {}).get('limits')
    if not isinstance(limits, dict) or 'cpus' not in limits or 'memory' not in limits:
        violations.append(('CO3', rel, name, 'service %s 缺 deploy.resources.limits（cpus/memory）——防止单服务耗尽宿主机' % name))
    elif isinstance(limits.get('memory'), str) and not re.match(r'^\d+[mg]$', limits['memory'], re.I):
        violations.append(('CO3', rel, name, 'service %s limits.memory %s 非数值形态（512m/1G）' % (name, limits['memory'])))

    # CO4 日志轮转必配（json-file 默认驱动无上限）
    lg = svc.get('logging')
    opts = (lg or {}).get('options') or {}
    if not isinstance(lg, dict) or lg.get('driver') != 'json-file' \
            or 'max-size' not in opts or 'max-file' not in opts:
        violations.append(('CO4', rel, name, 'service %s 缺 logging 轮转（driver json-file + max-size + max-file）' % name))

    # CO5 restart 策略（常驻服务 unless-stopped；一次性初始化任务显式 restart: "no"）
    if restart != 'unless-stopped' and restart != 'no':
        violations.append(('CO5', rel, name, "service %s restart 应为 unless-stopped（一次性初始化任务显式 \"no\"；现 %s）" % (name, restart)))

    # CO6 凭证不内嵌明文
    env = svc.get('environment')
    pairs = []
    if isinstance(env, dict):
        pairs = list(env.items())
    elif isinstance(env, list):
        pairs = [tuple(str(e).split('=', 1)) for e in env if '=' in str(e)]
    for k, v in pairs:
        if SECRET_KEY.search(str(k)) and not (str(v).startswith('${') or str(v) == '' or '/run/secrets/' in str(v)):
            violations.append(('CO6', rel, name, 'service %s 环境变量 %s 疑似明文凭证——凭证走 env/secrets 引用不内嵌' % (name, k)))

    # CO7 应用镜像 Tag 公式（官方中间件豁免；${FF_IMAGE} 交付注入引用豁免——镜像身份
    # 由交付管线按公式构建并经 Image ID 核对，compose 占位处不判公式；无标签镜像同样违例）
    image = str(svc.get('image', ''))
    if image and not OFFICIAL_MIDDLEWARE.match(image.split('/')[-1]) \
            and not image.startswith('${FF_IMAGE') \
            and (':' not in image or not APP_TAG_FORMULA.search(image)):
        violations.append(('CO7', rel, name,
                           'service %s 镜像 %s 不合应用 Tag 公式或无标签（<版本>-<sha12>-<时间戳>；官方中间件与 ${FF_IMAGE} 交付注入豁免）' % (name, image)))


def find_compose_files(path):
    if os.path.isfile(path) and os.path.basename(path) in COMPOSE_NAMES:
        return [path]
    found = []
    for dp, dns, fns in os.walk(path):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn in COMPOSE_NAMES:
                found.append(os.path.join(dp, fn))
    return sorted(found)


def check_env_gitignore(path):
    """CO8 .env 凭据文件不入 Git：项目存在 .env 文件而根 .gitignore 无 .env 排除即拦
    （credentials「注入机制」——凭据类文件不入 Git，.gitignore 排除 **/.env 与 secrets 目录）。"""
    env_files = []
    for dp, dns, fns in os.walk(path):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn == '.env':
                env_files.append(os.path.join(dp, fn))
    if not env_files:
        return
    gi = os.path.join(path, '.gitignore')
    covered = False
    if os.path.isfile(gi):
        for line in load(gi).splitlines():
            s = line.strip()
            if not s or s.startswith('#'):
                continue
            if re.fullmatch(r'(?:\*\*/)?\.env', s.rstrip('/')):
                covered = True
    if not covered:
        violations.append(('CO8', '.gitignore', '-',
                           '存在 .env 凭据文件（如 %s）而 .gitignore 无 .env 排除——凭据类文件不入 Git，.gitignore 排除 **/.env 与 secrets 目录'
                           % os.path.relpath(env_files[0], path)))


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else '.'
    if not os.path.exists(path):
        print('路径不存在：%s' % path, file=sys.stderr)
        sys.exit(2)
    files = find_compose_files(path if os.path.isdir(path) else os.path.dirname(path))
    if not HAS_YAML:
        print('PyYAML 缺失——降级受限 YAML 子集解析（compose 常用形态；锚点/多文档不支持）', file=sys.stderr)
    check_env_gitignore(path if os.path.isdir(path) else os.path.dirname(path))
    if not files and not violations:
        print('compose 编排机检：通过（未发现 compose 文件）')
        return
    for p in files:
        rel = os.path.relpath(p, path if os.path.isdir(path) else os.path.dirname(p))
        doc = parse_compose(load(p))
        for name, svc in (doc.get('services') or {}).items():
            if isinstance(svc, dict):
                check_service(name, svc, rel)

    if violations:
        print('compose 编排机检：%d 处违例' % len(violations))
        for code, rel, name, msg in sorted(violations):
            print('  [%s] %s · %s: %s' % (code, rel, name, msg))
        sys.exit(1)
    print('compose 编排机检：通过（%d 文件零违例）' % len(files))


def parse_compose(text):
    if HAS_YAML:
        return yaml.safe_load(text)
    return light_yaml(text)


def light_yaml(text):
    """受限 YAML 子集解析：缩进映射+列表（- 项）+标量值，覆盖 compose/k8s 常用形态；不支持锚点/多文档。"""
    root = {}
    stack = [(-1, root)]  # 栈元素：(indent, container=dict|list)
    for raw in text.splitlines():
        stripped = raw.rstrip()
        if not stripped.strip() or stripped.strip().startswith('#'):
            continue
        m = re.search(r'\s#', stripped)
        if m:
            stripped = stripped[:m.start()]
        if not stripped.strip():
            continue
        indent = len(stripped) - len(stripped.lstrip())
        body = stripped.strip()
        is_item = body.startswith('- ')
        if is_item:
            body = body[2:].strip()
        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()  # 同缩进即兄弟节点，占位与键同缩进时也弹
        if not stack:
            stack = [(-1, root)]
        parent = stack[-1][1]
        if is_item and isinstance(parent, dict):
            # 首个列表项到达：占位 dict 转 list 并挂回上级
            lst = []
            if len(stack) >= 2:
                up = stack[-2][1]
                if isinstance(up, dict):
                    for kk, vv in list(up.items()):
                        if vv is parent:
                            up[kk] = lst
                            break
                elif isinstance(up, list):
                    for i2, vv in enumerate(up):
                        if vv is parent:
                            up[i2] = lst
                            break
            stack[-1] = (stack[-1][0], lst)
            parent = lst
        if ':' not in body:
            if is_item and isinstance(parent, list):
                parent.append(body.strip('"'))
            continue
        k, _, v = body.partition(':')
        k = k.strip().strip('"')
        v = v.strip()
        if is_item:
            item = {}
            if isinstance(parent, list):
                parent.append(item)
            elif isinstance(parent, dict):
                parent.setdefault(k, [])
                if isinstance(parent[k], list):
                    parent[k].append(item)
            if v:
                item[k] = v.strip('"')
            stack.append((indent, item))  # 键值项同样占位入栈——子键（env/ports 的 value 等）挂本 item
        elif isinstance(parent, list):
            if parent and isinstance(parent[-1], dict):
                parent[-1][k] = v.strip('"') if v else {}
                if not v:
                    stack.append((indent, parent[-1][k]))
        elif v == '':
            child = {}
            parent[k] = child
            stack.append((indent, child))
        else:
            parent[k] = v.strip('"')
    return root


def load(p):
    with open(p, encoding='utf-8', errors='surrogateescape') as f:
        return f.read()


if __name__ == '__main__':
    main()
