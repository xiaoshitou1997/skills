#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""D 组：依赖闸机检（禁引库 bannedDependencies/五名同串）。

骨架内置机检脚本集——项目初始化即复制进项目、CI 构建期首步执行；判据与 java-guide「构建期机检」条款同源。
用法：python3 check_deps.py <项目根>
"""
import os
import re
import sys

SKIP_DIRS = {'target', 'build', 'dist', 'out', '.git', '.idea', 'node_modules', '.mv'}
# 禁引库（groupId:artifactId 或 artifactId 片段）——java-guide 依赖闸条款 + spring-guide「LLM 集成」
# （Spring AI Alibaba 与 provider 专属 SDK 禁引）「缓存与 Redis」（客户端默认 Lettuce，jedis 禁引）
BANNED = ['fastjson', 'gson', 'hutool', 'liquibase', 'spring-cloud',
          'spring-ai-alibaba', 'ollama', 'dashscope', 'jedis']

violations = []


def load(p):
    with open(p, encoding='utf-8', errors='surrogateescape') as f:
        return f.read()


def line_of(content, pos):
    return content[:pos].count('\n') + 1


def check_banned_deps(root):
    """D1 禁引库：pom.xml 中出现禁引 artifactId 即违例（Maven Enforcer bannedDependencies 的迁移期近似）。"""
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn != 'pom.xml':
                continue
            p = os.path.join(dp, fn)
            content = load(p)
            for m in re.finditer(r'<artifactId>([^<]+)</artifactId>', content):
                aid = m.group(1)
                if aid.lower().startswith('spring-cloud-aws'):
                    continue  # 对象存储 starter（技术栈基线钉选），不在 spring-cloud 微服务组件禁引域
                for banned in BANNED:
                    if banned in aid.lower():
                        violations.append(('D1', os.path.relpath(p, root), line_of(content, m.start()),
                                           '禁引库 %s（禁止：%s；spring-cloud-aws 例外）' % (aid, '/'.join(BANNED))))


def check_five_names(root):
    """D2 五名同串：artifactId、目录名、finalName 前缀、spring.application.name 同串一致。"""
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn != 'pom.xml':
                continue
            p = os.path.join(dp, fn)
            content = load(p)
            own = re.sub(r'<parent>.*?</parent>', '', content, flags=re.S)  # 跳过 parent 块，取项目自身 artifactId
            m = re.search(r'<artifactId>([^<]+)</artifactId>', own)
            if not m:
                continue
            aid = m.group(1)
            dir_name = os.path.basename(dp)
            if dir_name not in ('.',) and aid != dir_name and not dir_name.endswith('-parent'):
                violations.append(('D2', os.path.relpath(p, root), line_of(content, m.start()),
                                   'artifactId %s 与目录名 %s 不同串' % (aid, dir_name)))
            m_final = re.search(r'<finalName>([^<]+)</finalName>', content)
            if m_final and aid not in m_final.group(1):
                violations.append(('D2', os.path.relpath(p, root), line_of(content, m_final.start()),
                                   'finalName %s 不含 artifactId %s 前缀' % (m_final.group(1), aid)))
        for fn in fns:
            if fn.endswith(('.yml', '.yaml')):
                p = os.path.join(dp, fn)
                content = load(p)
                m_app = re.search(r'name:\s*(\S+)', content[content.find('application:'):]) if 'application:' in content else None
                if m_app and 'pom.xml' in fns:
                    pom_content = load(os.path.join(dp, 'pom.xml'))
                    m_aid = re.search(r'<artifactId>([^<]+)</artifactId>', pom_content)
                    if m_aid and m_app.group(1) != m_aid.group(1):
                        violations.append(('D2', os.path.relpath(p, root), line_of(content, m_app.start()),
                                           'spring.application.name %s 与 artifactId %s 不同串'
                                           % (m_app.group(1), m_aid.group(1))))


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    if not os.path.isdir(root):
        print('项目根不存在：%s' % root, file=sys.stderr)
        sys.exit(2)
    root = os.path.abspath(root)

    check_banned_deps(root)
    check_five_names(root)

    if violations:
        print('依赖闸机检：%d 处违例' % len(violations))
        for code, rel, line, msg in sorted(violations):
            print('  [%s] %s:%d %s' % (code, rel, line, msg))
        sys.exit(1)
    print('依赖闸机检：通过（零违例）')


if __name__ == '__main__':
    main()
