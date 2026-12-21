#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""骨架符合度机检——骨架内置机检脚本集（mv-backend-engineering）。

判据与 java-guide「构建期机检」骨架符合度条款同源：`-common` 固定件类清单按骨架字面全集封闭
（固定件缺失即违例、固定包内多出类即违例——骨架演进即规范修订，项目随同批升级）；
机制件真源二选一（薄模板形态）：声明 mv-boot-starter 依赖时 -common 缺席不违例（机制件在依赖侧），
两者皆无即拦。
用法：python3 check_skeleton.py <项目根>
"""
import os
import re
import sys

SKIP_DIRS = {'target', 'build', 'dist', 'out', '.git', '.idea', 'node_modules', '.mv'}
# -common 固定件类清单（骨架字面全集，util/ 纯工具随项目增豁免；随骨架演进同批维护）
# JsonMapper 不是项目类——是 JacksonConfig 暴露的 bean 类型（com.fasterxml JsonMapper），不进清单
COMMON_MANIFEST = {
    'web': ['Result', 'PageResp', 'PageReq', 'GlobalExceptionHandler',
            'RestAuthenticationEntryPoint', 'RestAccessDeniedHandler',
            'Sensitive', 'SensitiveTypeEnum', 'SensitiveSerializer', 'ValidationError',
            'DictController', 'SessionsController', 'LoginReq', 'GetSessionResp'],
    'error': ['ErrorCode', 'CommonErrorCodeEnum', 'ServiceException', 'Asserts', 'Localizable'],
    'i18n': ['LocaleKeys', 'I18nConfig', 'Option', 'GetDictResp', 'DictService', 'Dict'],
    'config': ['JacksonConfig', 'SecurityConfig', 'JpaAuditingConfig'],
    'audit': ['AuditService', 'AuditEvent', 'AuditActionEnum', 'AuditLogEntity', 'AuditLogRepository'],
    'boundary': ['BoundaryDirection', 'BoundaryResult', 'BoundaryMetrics', 'BoundaryMetricsProperties',
                 'BoundaryRequestFilter', 'BoundaryBusinessAdvice'],
    'export': ['CsvExporter'],
    'otp': ['OtpEntity', 'OtpCodeRepository', 'OtpService'],
    'idempotency': ['IdempotencyFilter', 'IdempotencyKeyEntity', 'IdempotencyKeyRepository'],
    'ratelimit': ['RateLimitProperties', 'RateLimitFilter', 'RateLimitRule'],
    # file/ 暂开放：通道实现（S3FileStorage/LocalFileStorage）字面待 foundation 实测补全后入清单
}

violations = []


def find_common_dirs(root):
    """发现 -common 模块固定包：路径含 /common/{固定包}/ 的目录集合的 common 根（固定包父目录）。
    扫描域限主代码——src/test 夹具树不进清单断言域（与 G 组 java_tree 域限同纪律）。"""
    found = set()
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        parts = rel_parts(root, dp)
        if '/src/test/' in ('/' + '/'.join(parts) + '/'):
            continue
        if len(parts) >= 2 and parts[-1] in COMMON_MANIFEST and parts[-2] == 'common':
            found.add(os.path.dirname(dp))
    return found


def rel_parts(root, p):
    rel = os.path.relpath(p, root)
    return [x for x in rel.replace(os.sep, '/').split('/') if x]


def check_common_manifest(root):
    for common_root in find_common_dirs(root):
        rel_prefix = os.path.relpath(common_root, root).replace(os.sep, '/')
        for pkg, expected in COMMON_MANIFEST.items():
            pkg_dir = os.path.join(common_root, pkg)
            actual = set()
            if os.path.isdir(pkg_dir):
                for fn in os.listdir(pkg_dir):
                    if fn.endswith('.java'):
                        actual.add(fn[:-5])
            for cls in expected:
                if cls not in actual:
                    violations.append(('SK1', '%s/%s' % (rel_prefix, pkg), 1,
                                       '-common 固定件 %s.%s 缺失——骨架字面全集封闭（骨架演进随同批升级项目）'
                                       % (pkg, cls)))
            for cls in sorted(actual - set(expected)):
                violations.append(('SK2', '%s/%s' % (rel_prefix, pkg), 1,
                                   '固定包 %s 多出类 %s——固定件类清单封闭，业务公共件不进 -common'
                                   % (pkg, cls)))
    if not find_common_dirs(root) and not has_starter_dependency(root):
        violations.append(('SK1', '-', 1,
                           '未发现 -common 模块且未声明 mv-boot-starter 依赖——机制件真源二选一：starter 装配（薄模板形态）或 -common 固定件（mv-project-bootstrap init-checklist）'))


def has_starter_dependency(root):
    """薄模板形态判据：任一 pom.xml 声明 mv-boot-starter 依赖即机制件真源在依赖侧（J3 装配契约）。"""
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn == 'pom.xml':
                with open(os.path.join(dp, fn), encoding='utf-8', errors='surrogateescape') as f:
                    if 'mv-boot-starter' in f.read():
                        return True
    return False


def check_crosscut_artifacts(root):
    """横切骨架清单存在性（mv-project-bootstrap init-checklist 第 3 条）：双语资源文件、Flyway 目录、机检脚本集。"""
    has_messages = False
    has_migration = False
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if re.match(r'^messages_(zh_CN|en_US)\.properties$', fn):
                has_messages = True
            if os.path.basename(dp) == 'migration' and fn.endswith('.sql'):
                has_migration = True
    if not has_messages:
        violations.append(('SK3', 'resources', 1,
                           '双语资源文件 messages_zh_CN/messages_en_US 缺失'))
    if not has_migration:
        violations.append(('SK3', 'resources', 1,
                           'Flyway migration 目录缺失（schema 策略：迁移脚本承载）'))


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    if not os.path.isdir(root):
        print('项目根不存在：%s' % root, file=sys.stderr)
        sys.exit(2)
    root = os.path.abspath(root)

    check_common_manifest(root)
    check_crosscut_artifacts(root)

    if violations:
        print('骨架符合度机检：%d 处违例' % len(violations))
        for code, rel, line, msg in sorted(violations):
            print('  [%s] %s:%d %s' % (code, rel, line, msg))
        sys.exit(1)
    print('骨架符合度机检：通过（零违例）')


if __name__ == '__main__':
    main()
