#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""模板升级影响面分类（只读，mv-software-evolution）。

读取项目根 `.mv-template.json`，逐个核对清单文件当前摘要：
- generated-unmodified：清单内且摘要一致，是模板生成后未被业务改动的文件（升级可替换候选）；
- generated-modified：清单内但摘要已变，业务/本地改动过（升级冲突，禁止覆盖）；
- generated-missing：清单内文件已不存在（需人工确认后才可决定是否补回）；
- business-files：不在清单内的项目文件（业务资产，升级不得覆盖或删除）。

用法：python3 classify_upgrade.py <项目根> [--json]；缺少/非法清单退出 2，正常退出 0。
"""
import hashlib
import json
import os
import sys

SKIP_DIRS = {'node_modules', 'target', 'dist', 'build', 'out', '.git', '.idea', '.vscode', '__pycache__', '.mv-upgrade'}
MANIFEST = '.mv-template.json'


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(65536), b''):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    args = [a for a in sys.argv[1:] if a != '--json']
    if len(args) != 1:
        print('用法: python3 classify_upgrade.py <项目根> [--json]', file=sys.stderr)
        sys.exit(2)
    root = os.path.abspath(args[0])
    manifest_path = os.path.join(root, MANIFEST)
    if not os.path.isfile(manifest_path):
        print('缺少模板清单 %s——非模板生成项目或尚未初始化，无法分类' % MANIFEST, file=sys.stderr)
        sys.exit(2)
    try:
        with open(manifest_path, encoding='utf-8') as fh:
            manifest = json.load(fh)
    except (OSError, ValueError) as exc:
        print('读取 %s 失败: %s' % (MANIFEST, exc), file=sys.stderr)
        sys.exit(2)
    files = manifest.get('files')
    if not isinstance(files, dict) or not files:
        print('%s 缺少 files 清单' % MANIFEST, file=sys.stderr)
        sys.exit(2)
    unmodified, modified, missing = [], [], []
    for rel, expected in sorted(files.items()):
        if not isinstance(expected, str) or not expected:
            modified.append({'path': rel, 'reason': '清单摘要非法'})
            continue
        target = os.path.join(root, rel.replace('/', os.sep))
        if not os.path.isfile(target):
            missing.append(rel)
        elif sha256_file(target) == expected:
            unmodified.append(rel)
        else:
            modified.append({'path': rel, 'reason': '内容与生成清单摘要不一致'})
    business = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in sorted(fns):
            rel = os.path.relpath(os.path.join(dp, fn), root).replace(os.sep, '/')
            if rel != MANIFEST and rel not in files:
                business.append(rel)
    report = {
        'projectRoot': root,
        'template': manifest.get('template'),
        'templateRevision': manifest.get('revision'),
        'project': manifest.get('project', {}),
        'counts': {
            'generatedUnmodified': len(unmodified),
            'generatedModified': len(modified),
            'generatedMissing': len(missing),
            'businessFiles': len(business),
        },
        'generatedUnmodified': unmodified,
        'generatedModified': modified,
        'generatedMissing': missing,
        'businessFiles': business,
    }
    if '--json' in sys.argv[1:]:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print('模板升级影响面分类：template=%s revision=%s' % (report['template'], report['templateRevision']))
        print('  未改动生成文件（可替换候选）：%d' % len(unmodified))
        print('  已改动生成文件（升级冲突，禁覆盖）：%d' % len(modified))
        for item in modified:
            print('    - %s (%s)' % (item['path'], item['reason']))
        print('  缺失生成文件（人工确认）：%d' % len(missing))
        for rel in missing:
            print('    - %s' % rel)
        print('  项目业务文件（升级禁覆盖/删除）：%d' % len(business))
    sys.exit(0)


if __name__ == '__main__':
    main()
