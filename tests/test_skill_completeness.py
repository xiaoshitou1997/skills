# -*- coding: utf-8 -*-
"""专业 Skill 完整度与正式规范边界回归：十项章节覆盖、可用模板、禁用第三方 UI 产品名。"""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIRS = sorted(
    d for d in os.listdir(ROOT)
    if d.startswith('mv-') and os.path.isfile(os.path.join(ROOT, d, 'SKILL.md'))
)
REQUIRED_PATTERNS = {
    '职责或适用定位': r'职责定位|适用与非适用|作用与优先级|^# ',
    '输入契约': r'输入契约|开始前确认',
    '执行步骤': r'执行步骤|工作流程|工作流|流程',
    '输出契约': r'^## .*输出|输出契约',
    '质量验收': r'质量验收|完成判据|质量检查|验收',
    '协作边界': r'协作边界|^## 边界|输出与边界',
}
BANNED_UI = [
    'shadcn', 'Ant Design', 'antd', 'Element Plus', 'Element UI', 'Material UI', 'MUI',
    'Arco', 'Naive UI', 'Vant', 'TDesign', 'Layui', 'Tailwind', 'ProComponents',
    'Semi Design', 'Chakra', 'Radix', 'Headless UI', 'Lucide', 'Tabler', 'sonner', 'Clerk',
]


def iter_files(skill_dir, exts):
    for dp, dns, fns in os.walk(os.path.join(ROOT, skill_dir)):
        dns[:] = [d for d in dns if d not in {'__pycache__', 'node_modules'}]
        for fn in fns:
            if fn.endswith(exts):
                yield os.path.join(dp, fn)


class SkillCompletenessTests(unittest.TestCase):
    def test_every_skill_has_ten_dimension_sections(self):
        self.assertTrue(SKILL_DIRS)
        for skill in SKILL_DIRS:
            with open(os.path.join(ROOT, skill, 'SKILL.md'), encoding='utf-8') as fh:
                text = fh.read()
            for label, pattern in REQUIRED_PATTERNS.items():
                with self.subTest(skill=skill, section=label):
                    self.assertTrue(re.search(pattern, text, re.M), '缺少章节: ' + label)

    def test_every_skill_has_linked_reusable_template(self):
        for skill in SKILL_DIRS:
            refs_dir = os.path.join(ROOT, skill, 'references')
            refs = os.listdir(refs_dir) if os.path.isdir(refs_dir) else []
            templates = [f for f in refs if 'template' in f or f.endswith('spec-templates.md') or f.endswith('-checklist.md')]
            with self.subTest(skill=skill):
                self.assertTrue(templates, '缺少可直接使用的工件模板/检查单')
            with open(os.path.join(ROOT, skill, 'SKILL.md'), encoding='utf-8') as fh:
                text = fh.read()
            for tmpl in templates:
                if tmpl.endswith(('-template.md', 'templates.md', 'template.md')) or 'template' in tmpl:
                    with self.subTest(skill=skill, template=tmpl):
                        self.assertIn(tmpl, text, 'SKILL.md 未引用模板 ' + tmpl)

    def test_skill_markdown_has_no_escaped_backtick_artifacts(self):
        hits = []
        for skill in SKILL_DIRS:
            for path in iter_files(skill, ('.md',)):
                with open(path, encoding='utf-8') as fh:
                    if '\\`' in fh.read():
                        hits.append(os.path.relpath(path, ROOT))
        self.assertEqual([], hits)

    def test_formal_skills_do_not_contain_third_party_ui_product_names(self):
        hits = []
        for skill in SKILL_DIRS:
            for path in iter_files(skill, ('.md', '.yaml', '.py', '.sh')):
                with open(path, encoding='utf-8', errors='replace') as fh:
                    text = fh.read()
                for term in BANNED_UI:
                    if re.search(r'(^|[^A-Za-z])' + re.escape(term) + r'(?![A-Za-z])', text, re.I):
                        hits.append('%s: %s' % (os.path.relpath(path, ROOT), term))
        self.assertEqual([], hits)


if __name__ == '__main__':
    unittest.main()
