#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""骨架内置机检脚本集——统一入口。

依次执行全部后端机检模块（载体契约 A-E、包结构 F、注解与语句 G、资源与配置 R、依赖闸 D、骨架符合度 SK；前端项目另执行 check_frontend.py），
汇总违例、任一模块非零即整体非零退出。
用法：python3 run_checks.py <项目根>
判据与 java-guide「构建期机检」条款同源；项目初始化随骨架复制本目录、CI 构建期首步执行；
ArchUnit 规则单测（构建期编译级判据）与本脚本集双轨，判据细则见同目录 README.md。
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODULES = [
    'check_contracts.py',
    'check_structure.py',
    'check_annotations.py',
    'check_resources.py',
    'check_deps.py',
    'check_skeleton.py',
]


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    failed, blocked = [], []
    for mod in MODULES:
        script = os.path.join(HERE, mod)
        result = subprocess.run([sys.executable, '-I', script, root],
                                capture_output=True, text=True, encoding='utf-8')
        for line in result.stdout.splitlines():
            if line.startswith('  ['):
                print(line)
            elif line and not line.endswith('零违例）'):
                print('%s: %s' % (mod, line))
        if result.returncode == 2:
            blocked.append(mod)
            print('%s: %s' % (mod, result.stderr.strip()), file=sys.stderr)
        elif result.returncode != 0:
            failed.append(mod)
    if blocked:
        print('骨架机检：BLOCKED（%s）' % ', '.join(blocked))
        if failed:
            print('骨架机检：同时存在违例（%s）' % ', '.join(failed))
        sys.exit(2)
    if failed:
        print('骨架机检：未通过（%s）' % ', '.join(failed))
        sys.exit(1)
    print('骨架机检：全部通过（%d 模块零违例）' % len(MODULES))


if __name__ == '__main__':
    main()
