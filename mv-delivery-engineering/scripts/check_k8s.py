#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""k8s manifest 机检——mv-delivery-engineering 骨架内置验证脚本。

判据与 k8s-mapping 条款同源（compose 判据的 k8s 映射）：应用工作负载（Deployment/StatefulSet）
必带 readinessProbe + livenessProbe 双探针（探针语义分离：readiness 摘流量、liveness 重启进程）、
resources limits + requests 齐备（限额表同源）、restartPolicy Never 仅限一次性任务、
凭证不内嵌明文（走 secretKeyRef/env 引用）、应用镜像 Tag 公式（官方中间件豁免）。

结构化产物用结构化验证（PyYAML，缺失降级受限 YAML 子集解析并如实提示）。
用法：python3 check_k8s.py <项目根或 manifest 文件路径>
"""
import os
import re
import sys

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

SKIP_DIRS = {'target', 'build', 'dist', 'out', '.git', '.idea', 'node_modules', '.mv'}
# 凭证键识别词表=credentials「注入机制」凭证键识别闭集，新键类型先修订该表再入机检
SECRET_KEY = re.compile(r'(?i)(password|passwd|token|secret|api[_-]?key|access[_-]?key)')
APP_TAG_FORMULA = re.compile(r'-[0-9a-f]{12}-\d{14}$')
# 官方中间件豁免名单=build-contract「镜像身份契约」闭集，新中间件先修订该条再入机检
OFFICIAL_MIDDLEWARE = re.compile(
    r'^(postgres|mysql|mariadb|redis|nginx|minio|zot|harbor|portainer|sftpgo|registry|'
    r'k3s|traefik|eclipse-temurin|amazoncorretto)[:@]', re.I)

violations = []


def load(p):
    with open(p, encoding='utf-8', errors='surrogateescape') as f:
        return f.read()


def parse_yaml(text):
    if HAS_YAML:
        return yaml.safe_load_all(text)
    # 降级：按 `---` 分段逐段受限子集解析（多文档 manifest 常态）
    docs = []
    for seg in re.split(r'^---\s*$', text, flags=re.M):
        if seg.strip():
            docs.append(light_yaml(seg))
    return docs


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
            stack.append((indent, item))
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


def check_workload(doc, rel):
    kind = doc.get('kind')
    if kind not in ('Deployment', 'StatefulSet'):
        return
    name = (doc.get('metadata') or {}).get('name', '-')
    spec = ((doc.get('spec') or {}).get('template') or {}).get('spec') or {}
    containers = spec.get('containers') or []
    if isinstance(containers, dict):
        containers = [containers]

    # restartPolicy Never 仅限一次性任务（Deployment/StatefulSet 是常驻工作负载）
    if spec.get('restartPolicy') == 'Never':
        violations.append(('K3', rel, name,
                           '%s %s restartPolicy Never——仅限一次性任务（Job/CronJob）' % (kind, name)))

    for c in containers:
        if not isinstance(c, dict):
            continue
        cname = c.get('name', '-')

        # K1 双探针（readiness 摘流量 / liveness 重启进程——语义分离）
        probes = c.get('readinessProbe'), c.get('livenessProbe')
        missing = [n for n, p in zip(('readinessProbe', 'livenessProbe'), probes) if not isinstance(p, dict)]
        if missing:
            violations.append(('K1', rel, '%s/%s' % (name, cname),
                               '容器 %s 缺 %s——探针语义分离双探针齐备' % (cname, '+'.join(missing))))

        # K2 resources limits + requests 齐备
        res = c.get('resources') or {}
        lim, req = res.get('limits'), res.get('requests')
        if not isinstance(lim, dict) or 'memory' not in lim:
            violations.append(('K2', rel, '%s/%s' % (name, cname),
                               '容器 %s 缺 resources.limits（memory）——限额表同源' % cname))
        if not isinstance(req, dict) or 'memory' not in req:
            violations.append(('K2', rel, '%s/%s' % (name, cname),
                               '容器 %s 缺 resources.requests（memory）——limits 与 requests 同源齐备' % cname))

        # K4 凭证不内嵌明文（k8s 正形态 secretKeyRef/configMapKeyRef）
        for e in c.get('env') or []:
            if not isinstance(e, dict):
                continue
            ek = str(e.get('name', ''))
            val = e.get('value')
            if SECRET_KEY.search(ek) and val and not (str(val).startswith('${') or str(val).startswith('$(')):
                violations.append(('K4', rel, '%s/%s' % (name, cname),
                                   '容器 %s 环境变量 %s 疑似明文凭证——走 secretKeyRef 引用' % (cname, ek)))

        # K5 应用镜像 Tag 公式（官方中间件豁免；无标签镜像同样违例——镜像固定具体版本）
        image = str(c.get('image', ''))
        if image and not OFFICIAL_MIDDLEWARE.match(image.split('/')[-1]) \
                and (':' not in image or not APP_TAG_FORMULA.search(image)):
            violations.append(('K5', rel, '%s/%s' % (name, cname),
                               '容器 %s 镜像 %s 不合应用 Tag 公式或无标签（官方中间件豁免）' % (cname, image)))


def find_manifests(path):
    if os.path.isfile(path):
        return [path]
    found = []
    for dp, dns, fns in os.walk(path):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn.endswith(('.yaml', '.yml')) and fn not in ('docker-compose.yml', 'compose.yml', 'compose.yaml'):
                p = os.path.join(dp, fn)
                if re.search(r'\bkind\s*:', load(p)):
                    found.append(p)
    return sorted(found)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else '.'
    if not os.path.exists(path):
        print('路径不存在：%s' % path, file=sys.stderr)
        sys.exit(2)
    files = find_manifests(path)
    if not HAS_YAML:
        print('PyYAML 缺失——降级受限 YAML 子集解析（锚点不支持）', file=sys.stderr)
    if not files:
        print('k8s manifest 机检：NOT_RUN（未发现 manifest，不构成通过）')
        sys.exit(2)
    for p in files:
        rel = os.path.relpath(p, path if os.path.isdir(path) else os.path.dirname(p))
        for doc in parse_yaml(load(p)):
            if isinstance(doc, dict):
                check_workload(doc, rel)

    if violations:
        print('k8s manifest 机检：%d 处违例' % len(violations))
        for code, rel, name, msg in sorted(violations):
            print('  [%s] %s · %s: %s' % (code, rel, name, msg))
        sys.exit(1)
    print('k8s manifest 机检：通过（%d 文件零违例）' % len(files))


if __name__ == '__main__':
    main()
