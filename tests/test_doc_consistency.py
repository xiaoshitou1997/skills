# -*- coding: utf-8 -*-
"""文档一致性校验器正反例夹具（D1/D4/D6）。"""
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, 'tests', 'doc_consistency.py')


def write(root, rel, content):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(content)


def run(root):
    return subprocess.run([sys.executable, SCRIPT, root], capture_output=True, text=True, encoding='utf-8')


class DocConsistencyTests(unittest.TestCase):
    def test_positive_root_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, 'mv-engineering-governance/README.md', '# 说明\n\n正文。\n')
            result = run(tmp)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('通过', result.stdout)

    def test_broken_link_retired_word_and_weak_phrase_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, 'mv-engineering-governance/README.md', '# 说明\n\n[x](missing.md)\n')
            write(tmp, 'mv-backend-engineering/references/rule.md', '合理处理即可。\n')
            write(tmp, 'docs/old.md', 'mockx 旧名。\n')
            result = run(tmp)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn('[D1]', result.stdout)
            self.assertIn('[D4]', result.stdout)
            self.assertIn('[D6]', result.stdout)


if __name__ == '__main__':
    unittest.main()
