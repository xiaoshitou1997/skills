# -*- coding: utf-8 -*-
"""P2 确定性检查器夹具：设计消费检查与模板升级分类检查的正例/反例。"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESIGN_CHECK = os.path.join(ROOT, 'mv-design-system', 'scripts', 'check_design_usage.py')
UPGRADE_CHECK = os.path.join(ROOT, 'mv-software-evolution', 'scripts', 'classify_upgrade.py')
COMPOSE_CHECK = os.path.join(ROOT, 'mv-delivery-engineering', 'scripts', 'check_compose.py')
CHECK_STRUCTURE = os.path.join(ROOT, 'mv-backend-engineering', 'scripts', 'backend-checks', 'check_structure.py')
CHECK_ANNOTATIONS = os.path.join(ROOT, 'mv-backend-engineering', 'scripts', 'backend-checks', 'check_annotations.py')
REVIEW_CHECK = os.path.join(ROOT, 'mv-code-review', 'scripts', 'check_review_report.py')
FRONTEND_CHECK = os.path.join(ROOT, 'mv-backend-engineering', 'scripts', 'backend-checks', 'check_frontend.py')
RUN_CHECKS = os.path.join(ROOT, 'mv-backend-engineering', 'scripts', 'backend-checks', 'run_checks.py')
K8S_CHECK = os.path.join(ROOT, 'mv-delivery-engineering', 'scripts', 'check_k8s.py')


def write(root, rel, content):
    path = os.path.join(root, rel.replace('/', os.sep))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(content)
    return path


def run_script(script, *args):
    return subprocess.run([sys.executable, script, *args], capture_output=True, text=True, encoding='utf-8')


def make_design_project(root, deps=None, main=None, app=None, extra=None):
    pkg_deps = {
        '@xiaoshitou1997/design-tokens': '1.0.0',
        '@xiaoshitou1997/mui-theme': '0.1.0',
        '@xiaoshitou1997/admin-kit': '0.1.0',
        '@xiaoshitou1997/core': '0.2.0',
        '@mui/material': '9.6.0',
        '@mui/icons-material': '9.6.0',
        '@mui/x-data-grid': '9.20.0',
        '@mui/x-date-pickers': '9.20.0',
        '@mui/x-tree-view': '9.19.0',
        'dayjs': '1.11.23',
        '@xiaoshitou1997/app-shell': '0.3.0',
    }
    if deps is not None:
        pkg_deps = deps
    write(root, 'package.json', json.dumps({'name': 'fixture-web', 'dependencies': pkg_deps}))
    write(root, 'src/main.tsx', main if main is not None else (
        "import '@xiaoshitou1997/design-tokens/tokens.css';\n"
        "import '@xiaoshitou1997/app-shell/app-shell.css';\n"
    ))
    write(root, 'src/App.tsx', app if app is not None else "import { Button } from '@mui/material';\nexport default function App() { return <Button>ok</Button>; }\n")
    for rel, content in (extra or {}).items():
        write(root, rel, content)


class DesignUsageCheckTests(unittest.TestCase):
    def test_positive_project_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_design_project(tmp)
            result = run_script(DESIGN_CHECK, tmp)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('零违例', result.stdout)

    def test_each_violation_detected(self):
        cases = [
            ('DE1', {'deps': {'@xiaoshitou1997/design-tokens': '1.0.0'}}),
            ('DE1', {'deps': {
                '@xiaoshitou1997/design-tokens': '1.0.0',
                '@xiaoshitou1997/mui-theme': '0.1.0',
                '@xiaoshitou1997/admin-kit': '0.1.0',
                '@xiaoshitou1997/core': '0.2.0',
                '@mui/material': '9.6.0',
                '@mui/icons-material': '9.6.0',
                '@mui/x-data-grid': '9.20.0',
                '@mui/x-date-pickers': '9.20.0',
                '@mui/x-tree-view': '9.19.0',
                'dayjs': '1.11.23',
                '@xiaoshitou1997/app-shell': '1.0.0-SNAPSHOT'}}),
            ('DE1', {'deps': {
                '@xiaoshitou1997/design-tokens': '^1.0.0',
                '@xiaoshitou1997/mui-theme': '0.1.0',
                '@xiaoshitou1997/admin-kit': '0.1.0',
                '@xiaoshitou1997/core': '0.2.0',
                '@mui/material': '9.6.0',
                '@mui/icons-material': '9.6.0',
                '@mui/x-data-grid': '9.20.0',
                '@mui/x-date-pickers': '9.20.0',
                '@mui/x-tree-view': '9.19.0',
                'dayjs': '1.11.23',
                '@xiaoshitou1997/app-shell': '0.3.0'}}),
            ('DE1', {'deps': {
                '@xiaoshitou1997/design-tokens': '1.0.0',
                '@xiaoshitou1997/admin-kit': '0.1.0',
                '@xiaoshitou1997/core': '0.2.0',
                '@mui/material': '9.6.0',
                '@mui/icons-material': '9.6.0',
                '@mui/x-data-grid': '9.20.0',
                '@mui/x-date-pickers': '9.20.0',
                '@mui/x-tree-view': '9.19.0',
                'dayjs': '1.11.23',
                '@xiaoshitou1997/app-shell': '0.3.0'}}),
            ('DE1', {'deps': {
                '@xiaoshitou1997/design-tokens': '1.0.0',
                '@xiaoshitou1997/mui-theme': '0.1.0',
                '@xiaoshitou1997/core': '0.2.0',
                '@mui/material': '9.6.0',
                '@mui/icons-material': '9.6.0',
                '@mui/x-data-grid': '9.20.0',
                '@mui/x-date-pickers': '9.20.0',
                '@mui/x-tree-view': '9.19.0',
                'dayjs': '1.11.23',
                '@xiaoshitou1997/app-shell': '0.3.0'}}),
            ('DE2', {'main': "import '@xiaoshitou1997/app-shell/app-shell.css';\n"}),
            ('DE2', {'main': "// import '@xiaoshitou1997/design-tokens/tokens.css';\nimport '@xiaoshitou1997/app-shell/app-shell.css';\n"}),
            ('DE3', {'extra': {'src/styles.css': '.x { color: #ff0000; }\n'}}),
            ('DE4', {'app': "export default function App() { return <button>raw</button>; }\n"}),
            ('DE5', {'app': "export function Button() { return <div>x</div>; }\n"}),
            ('DE5', {'app': "export function ProTable() { return <div>x</div>; }\n"}),
            ('DE5', {'app': "export function PageHeader() { return <div>x</div>; }\n"}),
        ]
        for code, kwargs in cases:
            with self.subTest(code=code, kwargs=kwargs):
                with tempfile.TemporaryDirectory() as tmp:
                    make_design_project(tmp, **kwargs)
                    result = run_script(DESIGN_CHECK, tmp)
                    self.assertEqual(result.returncode, 1, result.stdout)
                    self.assertIn('[%s]' % code, result.stdout)


class UpgradeClassifyTests(unittest.TestCase):
    def test_classifies_unmodified_modified_missing_and_business(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = write(tmp, 'a.txt', 'alpha\n')
            b = write(tmp, 'b.txt', 'beta\n')
            c = write(tmp, 'c.txt', 'gamma\n')
            def sha(p):
                with open(p, 'rb') as fh:
                    return hashlib.sha256(fh.read()).hexdigest()
            files = {'a.txt': sha(a), 'b.txt': sha(b), 'c.txt': sha(c)}
            write(tmp, '.mv-template.json', json.dumps({
                'schemaVersion': 1, 'template': 'admin-fullstack', 'revision': '0.2.0',
                'project': {'name': 'fixture'}, 'files': files}))
            with open(b, 'w', encoding='utf-8') as fh:
                fh.write('beta changed by business\n')
            os.remove(c)
            write(tmp, 'src/Business.tsx', 'business file\n')
            result = run_script(UPGRADE_CHECK, tmp, '--json')
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report['generatedUnmodified'], ['a.txt'])
            self.assertEqual([x['path'] for x in report['generatedModified']], ['b.txt'])
            self.assertEqual(report['generatedMissing'], ['c.txt'])
            self.assertEqual(report['businessFiles'], ['src/Business.tsx'])

    def test_missing_manifest_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_script(UPGRADE_CHECK, tmp)
            self.assertEqual(result.returncode, 2)


class ComposeExplicitFileTests(unittest.TestCase):
    def test_explicit_delivery_template_file_is_checked(self):
        good = (
            'services:\n'
            '  app:\n'
            '    image: "${FF_IMAGE:?FF_IMAGE is required}"\n'
            '    restart: unless-stopped\n'
            '    healthcheck:\n'
            '      test: ["CMD-SHELL", "wget -q -O- http://127.0.0.1:8080/actuator/health/readiness || exit 1"]\n'
            '      interval: 10s\n'
            '      timeout: 5s\n'
            '      retries: 10\n'
            '    deploy:\n'
            '      resources:\n'
            '        limits:\n'
            '          cpus: "1.0"\n'
            '          memory: 1g\n'
            '    logging:\n'
            '      driver: json-file\n'
            '      options:\n'
            '        max-size: "10m"\n'
            '        max-file: "3"\n'
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, 'compose.delivery.yml', good)
            result = run_script(COMPOSE_CHECK, path)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('1 文件零违例', result.stdout)


class BackendScopeCheckerTests(unittest.TestCase):
    def test_f11_skips_controller_entity_and_error_code_enum_but_flags_service(self):
        with tempfile.TemporaryDirectory() as tmp:
            pkg = 'shop-service/src/main/java/com/shop'
            write(tmp, pkg + '/service/OrderService.java',
                  'package com.shop.service;\n'
                  'public class OrderService {\n'
                  '    public Result<OrderResp> page() { return null; }\n'
                  '    public Order detail() { return null; }\n'
                  '}\n')
            write(tmp, pkg + '/service/BypassService.java',
                  'package com.shop.service;\n'
                  'public class BypassService {\n'
                  '    private static final String NOTE = "enum Fake @Entity";\n'
                  '    public Order detail() { return null; }\n'
                  '}\n')
            write(tmp, pkg + '/asset/AssetController.java',
                  'package com.shop.asset;\n'
                  '@RestController\n'
                  'public class AssetController {\n'
                  '    public Result<AssetResp> get() { return null; }\n'
                  '}\n')
            write(tmp, pkg + '/asset/Asset.java',
                  'package com.shop.asset;\n'
                  '@Entity\n'
                  'public class Asset {\n'
                  '    public static Asset create() { return null; }\n'
                  '    public AssetStatus getStatus() { return null; }\n'
                  '}\n')
            write(tmp, pkg + '/asset/AssetErrorCodeEnum.java',
                  'package com.shop.asset;\n'
                  'public enum AssetErrorCodeEnum implements ErrorCode {\n'
                  '    A(HttpStatus.OK, 1);\n'
                  '    public HttpStatus getStatus() { return null; }\n'
                  '    public int getCode() { return 1; }\n'
                  '}\n')
            result = run_script(CHECK_STRUCTURE, tmp)
            self.assertEqual(result.returncode, 1, result.stdout)
            f11_lines = [line for line in result.stdout.splitlines() if '[F11]' in line]
            self.assertTrue(any('OrderService.java' in line and 'Result<OrderResp>' in line for line in f11_lines), result.stdout)
            self.assertTrue(any('OrderService.java' in line and '出参 Order ' in line for line in f11_lines), result.stdout)
            self.assertTrue(any('BypassService.java' in line and '出参 Order ' in line for line in f11_lines), result.stdout)
            self.assertFalse(any('AssetController.java' in line for line in f11_lines), result.stdout)
            self.assertFalse(any('Asset.java' in line for line in f11_lines), result.stdout)
            self.assertFalse(any('AssetErrorCodeEnum.java' in line for line in f11_lines), result.stdout)

    def test_g34_exempts_enum_data_fields_but_keeps_collaborator_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            pkg = 'shop-service/src/main/java/com/shop'
            write(tmp, pkg + '/asset/AssetErrorCodeEnum.java',
                  'package com.shop.asset;\n'
                  'public enum AssetErrorCodeEnum {\n'
                  '    A(HttpStatus.OK, 1);\n'
                  '    private final HttpStatus status;\n'
                  '    private final int code;\n'
                  '}\n')
            enum_result = run_script(CHECK_ANNOTATIONS, tmp)
            self.assertNotIn('[G34]', enum_result.stdout)
            write(tmp, pkg + '/service/OrderService.java',
                  'package com.shop.service;\n'
                  'public class OrderService {\n'
                  '    private final HttpStatus status;\n'
                  '}\n')
            service_result = run_script(CHECK_ANNOTATIONS, tmp)
            self.assertIn('[G34]', service_result.stdout)
            self.assertIn('OrderService.java', service_result.stdout)
            # 字符串中的 enum token 不使 Service 文件获得 enum 豁免
            write(tmp, pkg + '/service/BypassService.java',
                  'package com.shop.service;\n'
                  'public class BypassService {\n'
                  '    private static final String NOTE = "enum Fake";\n'
                  '    private final HttpStatus status;\n'
                  '}\n')
            bypass_result = run_script(CHECK_ANNOTATIONS, tmp)
            self.assertIn('BypassService.java', bypass_result.stdout)
            self.assertIn('[G34]', bypass_result.stdout)


class ReviewReportCheckerTests(unittest.TestCase):
    POSITIVE = '''## 审查基本信息
- 审查对象：分支 feature/x 与 main 差异
- 基线提交：abc1234
- 工作区状态：干净
- 审查日期：2026-12-18
- 审查者：reviewer-a
- 适用专业 Skill 与参考文件：mv-backend-engineering
- 审查模式：只读
## 结论
- 结论：通过
- 阻断项数量：BLOCKER 0 / MAJOR 0；非阻断：MINOR 0 / NIT 0
- 未执行/待验证项与原因：无
## 问题清单
无
## 已验证检查
| 检查 | 命令 | 退出码 | 结果标记行/报告路径 |
| --- | --- | --- | --- |
## 复验记录
无
## 未执行/阻塞项
无
'''

    def test_subsection_heading_and_escaped_pipe_are_preserved(self):
        text = self.POSITIVE.replace('## 已验证检查\n', '## 已验证检查\n\n### 自动检查\n')
        text = text.replace('| 检查 | 命令 | 退出码 | 结果标记行/报告路径 |\n| --- | --- | --- | --- |',
                            '| 检查 | 命令 | 退出码 | 结果标记行/报告路径 |\n| --- | --- | --- | --- |\n| lint | `cmd \\| tail -1` | 0 | PASS |')
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, 'sub.md', text)
            result = run_script(REVIEW_CHECK, os.path.join(tmp, 'sub.md'))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_positive_report_passes_and_invalid_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, 'ok.md', self.POSITIVE)
            ok = run_script(REVIEW_CHECK, os.path.join(tmp, 'ok.md'))
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn('零违例', ok.stdout)
            cases = [
                ('RR3', self.POSITIVE.replace('- 结论：通过', '- 结论：基本通过')),
                ('RR12', self.POSITIVE.replace('- 审查模式：只读', '- 审查模式：读写')),
                ('RR1', self.POSITIVE.replace('## 复验记录', '## 其他')),
                ('RR13', self.POSITIVE.replace('## 未执行/阻塞项\n无', '## 未执行/阻塞项\n')),
            ]
            for code, text in cases:
                with self.subTest(code=code):
                    write(tmp, 'bad-%s.md' % code, text)
                    result = run_script(REVIEW_CHECK, os.path.join(tmp, 'bad-%s.md' % code))
                    self.assertEqual(result.returncode, 1, result.stdout)
                    self.assertIn('[%s]' % code, result.stdout)
            missing = run_script(REVIEW_CHECK, os.path.join(tmp, 'missing.md'))
            self.assertEqual(missing.returncode, 2)


class FrontendCheckerTests(unittest.TestCase):
    def test_empty_or_non_frontend_root_is_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_script(FRONTEND_CHECK, tmp)
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertIn('不是前端项目根', result.stderr)
            self.assertNotIn('通过', result.stdout)

    def test_locale_resources_must_be_bilingual(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, 'src/index.ts', 'export const ok = 1;\n')
            write(tmp, 'src/locales/zh-CN.json', '{"common":{"ok":"好"}}')
            result = run_script(FRONTEND_CHECK, tmp)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn('[FE5]', result.stdout)
            self.assertIn('en-US', result.stdout)
            write(tmp, 'src/locales/en-US.json', '{"common":{"ok":"ok"}}')
            fixed = run_script(FRONTEND_CHECK, tmp)
            self.assertEqual(fixed.returncode, 0, fixed.stdout + fixed.stderr)


class EmptyArtifactScanTests(unittest.TestCase):
    def test_compose_and_k8s_without_artifacts_are_not_run_not_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            for script, marker in ((COMPOSE_CHECK, 'compose'), (K8S_CHECK, 'k8s')):
                with self.subTest(script=marker):
                    result = run_script(script, tmp)
                    self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                    self.assertIn('NOT_RUN', result.stdout)
                    self.assertNotIn('：通过', result.stdout)


class RunChecksAggregationTests(unittest.TestCase):
    def test_missing_project_root_is_blocked_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = os.path.join(tmp, 'missing-root')
            result = run_script(RUN_CHECKS, missing)
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertIn('BLOCKED', result.stdout)


if __name__ == '__main__':
    unittest.main()
