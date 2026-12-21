"""治理登记表机检判据的正反例夹具（GOV-REGISTRY 门）。

每条机检判据配必违例样本与必合规样本并数命中（authoring-rules 机检纪律）；
真实登记表（mv-engineering-governance/registries/）作为正例全集单独断言规模。
"""
import tempfile
import unittest
from datetime import date
from pathlib import Path

from registry_io import RegistryFormatError, load_registry
from validate_bundle import (
    capability_registry_errors,
    compatibility_registry_errors,
    exemption_registry_errors,
    gate_registry_errors,
    profile_registry_errors,
    rule_registry_errors,
    skill_lifecycle_errors,
)

SKILLS = {'mv-owner-skill', 'mv-other-skill'}
GATES = {'BE-QUALITY': {'id': 'BE-QUALITY', 'owner': 'mv-owner-skill', 'status': 'active'},
         'PLANNED-GATE': {'id': 'PLANNED-GATE', 'owner': 'mv-owner-skill', 'status': 'planned'}}
TODAY = date(2026, 12, 17)


def rule(**overrides):
    entry = {'id': 'INT-ENV-001', 'owner': 'mv-owner-skill',
             'source': 'mv-owner-skill/references/guide.md#锚节',
             'level': 'MUST', 'title': '统一包络',
             'applies_to': {'scope': 'backend'},
             'verification': {'automated': ['BE-QUALITY']},
             'exception_policy': 'owner-approval', 'introduced_in': '1.1.0',
             'status': 'approved'}
    entry.update(overrides)
    return entry


def exemption(**overrides):
    entry = {'rule': 'INT-ENV-001', 'scope': 'shop-service 导出接口', 'reason': '对接方要求裸列表',
             'risk': '前端分支处理', 'alternative': '契约测试比对形态', 'approver': '条款 owner',
             'expires': '2027-06-30'}
    entry.update(overrides)
    return entry


def violations(errors, needle):
    return [e for e in errors if needle in e]


class RegistryParserTests(unittest.TestCase):
    def write_and_load(self, text):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'sample.yaml'
            path.write_text(text, encoding='utf-8')
            return load_registry(path)

    def test_block_list_of_mappings_with_nested_blocks(self):
        data = self.write_and_load(
            'rules:\n'
            '  - id: INT-ENV-001\n'
            '    applies_to:\n'
            '      scope: backend\n'
            '    verification:\n'
            '      automated: [BE-QUALITY, DELIVERY-GATE]\n'
            '      review: [接口评审]\n'
            '  - id: INT-ERR-001\n'
            '    owner: mv-owner-skill\n')
        self.assertEqual(data['rules'][0]['id'], 'INT-ENV-001')
        self.assertEqual(data['rules'][0]['applies_to'], {'scope': 'backend'})
        self.assertEqual(data['rules'][0]['verification']['automated'], ['BE-QUALITY', 'DELIVERY-GATE'])
        self.assertEqual(data['rules'][1]['owner'], 'mv-owner-skill')

    def test_hash_inside_scalar_is_value(self):
        data = self.write_and_load('source: path/guide.md#锚节\n')
        self.assertEqual(data['source'], 'path/guide.md#锚节')

    def test_rejects_out_of_subset_constructs(self):
        cases = {
            'tab 缩进': 'key:\n\t- a\n',
            '重复键': 'a: 1\na: 2\n',
            '流映射': 'a: {b: c}\n',
            '锚点': 'a: &anchor 值\n',
            '块标量': 'a: |\n  文本\n',
            '引号键': '"a": 1\n',
            '值含冒号空格': 'a: b: c\n',
            '混用列表': 'a:\n  - 文本\n  - key: 值\n',
            '键无值无子块': 'a:\nb: 2\n',
            '缩进不齐': 'outer:\n  a: 1\n   b: 2\n',
            '空文件': '# 只有注释\n',
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                with self.assertRaises(RegistryFormatError):
                    self.write_and_load(text)

    def test_inline_empty_list_and_comments(self):
        data = self.write_and_load('# 整行注释\nexemptions: []\n')
        self.assertEqual(data['exemptions'], [])


class RuleRegistryTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        guide = self.root / 'mv-owner-skill' / 'references' / 'guide.md'
        guide.parent.mkdir(parents=True)
        guide.write_text('# 指南\n\n## 锚节\n\n正文 **粗体条款**。\n', encoding='utf-8')

    def run_rules(self, entries):
        errors, _ = rule_registry_errors(self.root, SKILLS, GATES, entries=entries)
        return errors

    def test_valid_rule_has_no_errors(self):
        self.assertEqual(self.run_rules([rule()]), [])

    def test_must_without_verification(self):
        entry = rule(verification={})
        errors = self.run_rules([entry])
        self.assertTrue(violations(errors, 'MUST 条款须登记验证'))

    def test_automated_requires_registered_active_gate(self):
        unknown = rule(verification={'automated': ['UNREGISTERED-GATE']})
        self.assertTrue(violations(self.run_rules([unknown]), '绑定的门未登记'))
        planned = rule(verification={'automated': ['PLANNED-GATE']})
        self.assertTrue(violations(self.run_rules([planned]), 'automated 只绑 active 门'))

    def test_proposed_rule_must_not_bind_active_gate(self):
        proposed = rule(status='proposed')
        errors = self.run_rules([proposed])
        self.assertTrue(violations(errors, 'proposed 规则不得绑现行门禁'))
        self.assertEqual(self.run_rules([rule(status='proposed', verification={'review': ['评审']})]), [])

    def test_anchor_must_resolve(self):
        good = rule()
        bad = rule(id='INT-ERR-001', source='mv-owner-skill/references/guide.md#不存在的节')
        errors = self.run_rules([good, bad])
        self.assertEqual(violations(errors, '锚点不可解析'),
                         ['rules.yaml: INT-ERR-001: 真源锚点不可解析: mv-owner-skill/references/guide.md#不存在的节'])
        self.assertEqual(violations(errors, 'INT-ENV-001'), [])

    def test_rule_id_shape_and_uniqueness(self):
        self.assertTrue(violations(self.run_rules([rule(id='lower-001')]), '规则编号须'))
        self.assertTrue(violations(self.run_rules([rule(), rule()]), '规则编号重复'))

    def test_unknown_field_rejected(self):
        errors = self.run_rules([rule(extra='字段')])
        self.assertTrue(violations(errors, '未知字段: extra'))


class ExemptionRegistryTests(unittest.TestCase):
    def run_exemptions(self, entries, rules, today=TODAY):
        return exemption_registry_errors(Path('.'), rules, today, entries=entries)

    def test_valid_exemption_passes(self):
        self.assertEqual(self.run_exemptions([exemption()], {'INT-ENV-001': rule()}), [])

    def test_expired_exemption_flagged(self):
        errors = self.run_exemptions([exemption(expires='2026-12-16')], {'INT-ENV-001': rule()})
        self.assertTrue(violations(errors, '例外已过期须复审'))
        boundary = self.run_exemptions([exemption(expires='2026-12-17')], {'INT-ENV-001': rule()})
        self.assertEqual(boundary, [])

    def test_global_exemption_rejected(self):
        errors = self.run_exemptions([exemption(scope='*')], {'INT-ENV-001': rule()})
        self.assertTrue(violations(errors, '禁止全局豁免'))

    def test_no_exception_policy_blocks_registration(self):
        errors = self.run_exemptions([exemption(rule='SEC-CRE-001')],
                                     {'SEC-CRE-001': rule(exception_policy='no-exception')})
        self.assertTrue(violations(errors, '不接受例外'))

    def test_evidence_required_for_with_evidence_policy(self):
        rules = {'INT-ENV-001': rule(exception_policy='owner-approval-with-evidence')}
        errors = self.run_exemptions([exemption()], rules)
        self.assertTrue(violations(errors, '须附 evidence'))
        self.assertEqual(self.run_exemptions([exemption(evidence='等价测试报告链接')], rules), [])

    def test_unregistered_rule_and_missing_field(self):
        errors = self.run_exemptions([exemption(rule='INT-XXX-999')], {})
        self.assertTrue(violations(errors, '例外的条款未登记'))
        errors = self.run_exemptions([{**exemption(), 'approver': ''}], {'INT-ENV-001': rule()})
        self.assertTrue(violations(errors, '缺 approver'))


class GateRegistryTests(unittest.TestCase):
    def write_gates(self, root, text):
        registry = root / 'mv-engineering-governance' / 'registries'
        registry.mkdir(parents=True)
        (registry / 'gates.yaml').write_text(text, encoding='utf-8')

    def test_active_requires_real_executor_planned_forbids_it(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_gates(root,
                             'gates:\n'
                             '  - id: BE-QUALITY\n'
                             '    owner: mv-owner-skill\n'
                             '    verifies: 规范\n'
                             '    executor: [scripts/missing.py]\n'
                             '    status: active\n'
                             '  - id: PLANNED-GATE\n'
                             '    owner: mv-owner-skill\n'
                             '    verifies: 计划\n'
                             '    executor: [scripts/there.py]\n'
                             '    status: planned\n')
            errors, gates = gate_registry_errors(root, SKILLS)
            self.assertTrue(violations(errors, '执行器不存在'))
            self.assertTrue(violations(errors, 'planned 门不得绑执行器'))
            self.assertEqual(len(gates), 2)

    def test_active_gate_with_existing_executor_passes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = root / 'scripts' / 'check.py'
            script.parent.mkdir(parents=True)
            script.write_text('#!/usr/bin/env python3\n', encoding='utf-8')
            self.write_gates(root,
                             'gates:\n'
                             '  - id: BE-QUALITY\n'
                             '    owner: mv-owner-skill\n'
                             '    verifies: 规范\n'
                             '    executor: [scripts/check.py]\n'
                             '    status: active\n')
            errors, gates = gate_registry_errors(root, SKILLS)
            self.assertEqual(errors, [])
            self.assertEqual(gates['BE-QUALITY']['executor'], ['scripts/check.py'])

    def test_owner_must_resolve(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_gates(root,
                             'gates:\n'
                             '  - id: BE-QUALITY\n'
                             '    owner: mv-missing-skill\n'
                             '    verifies: 规范\n'
                             '    status: planned\n')
            errors, _ = gate_registry_errors(root, SKILLS)
            self.assertTrue(violations(errors, 'owner 未解析到已发布 skill'))


class ProfileAndCompatibilityTests(unittest.TestCase):
    def test_profile_checks(self):
        entries = [{'id': 'java-spring-service', 'kind': 'technical', 'status': 'adopted',
                    'source': 'x'}]
        errors = profile_registry_errors(Path('.'), SKILLS, entries=entries)
        self.assertEqual(len(violations(errors, '真源指针')), 1)
        entries.append(dict(entries[0], id='java-spring-service'))
        errors = profile_registry_errors(Path('.'), SKILLS, entries=entries)
        self.assertTrue(violations(errors, '画像 ID 重复'))
        entries[1] = dict(entries[0], id='dup', kind='unknown-kind')
        errors = profile_registry_errors(Path('.'), SKILLS, entries=entries)
        self.assertTrue(violations(errors, 'kind 取值非法'))
        entries[1] = dict(entries[0], id='child', parent='missing-parent')
        errors = profile_registry_errors(Path('.'), SKILLS, entries=entries)
        self.assertTrue(violations(errors, 'parent 未登记'))

    def test_compatibility_checks(self):
        entries = [{'baseline': 'spring-boot-4', 'status': 'current', 'replaces': 'spring-boot-3'},
                   {'baseline': 'spring-boot-3', 'status': 'maintained-legacy'}]
        self.assertEqual(compatibility_registry_errors(Path('.'), entries=entries), [])
        entries.append({'baseline': 'react-19', 'status': 'current'})
        errors = compatibility_registry_errors(Path('.'), entries=entries)
        self.assertTrue(violations(errors, 'current 基线只能一行'))
        entries[2] = {'baseline': 'react-19', 'status': 'current', 'replaces': 'react-18'}
        errors = compatibility_registry_errors(Path('.'), entries=entries)
        self.assertTrue(violations(errors, 'replaces 未登记'))
        entries[2] = {'baseline': 'react-19', 'status': 'half-migrated'}
        errors = compatibility_registry_errors(Path('.'), entries=entries)
        self.assertTrue(violations(errors, 'status 取值非法'))


class CapabilityRegistryTests(unittest.TestCase):
    """能力域与打包映射：声明与实际一致，不以固定数量做校验。"""

    def test_valid_mapping_and_lifecycle(self):
        skills = {'mv-owner-skill', 'mv-other-skill'}
        entries = [
            {'id': 'owner-capability', 'targets': ['mv-owner-skill']},
            {'id': 'other-capability', 'targets': ['mv-other-skill']},
        ]
        self.assertEqual(capability_registry_errors(skills, entries), [])
        self.assertEqual(skill_lifecycle_errors({'mv-owner-skill': 'first-release', 'mv-other-skill': 'compatibility'}), [])

    def test_rejects_bad_mapping_declarations(self):
        skills = {'mv-owner-skill', 'mv-other-skill'}
        duplicate = [
            {'id': 'cap-a', 'targets': ['mv-owner-skill']},
            {'id': 'cap-a', 'targets': ['mv-other-skill']},
        ]
        self.assertTrue(violations(capability_registry_errors(skills, duplicate), '能力域 ID 缺失或重复'))
        empty = [{'id': 'cap-a', 'targets': []}]
        self.assertTrue(violations(capability_registry_errors(skills, empty), 'targets 须为非空列表'))
        unknown = [{'id': 'cap-a', 'targets': ['mv-missing-skill']}]
        self.assertTrue(violations(capability_registry_errors(skills, unknown), '未解析到已注册 skill'))
        bad_prefix = [{'id': 'cap-a', 'targets': ['other-skill']}]
        self.assertTrue(violations(capability_registry_errors(skills, bad_prefix), '须为 mv- 前缀'))
        repeated = [{'id': 'cap-a', 'targets': ['mv-owner-skill', 'mv-owner-skill']}]
        self.assertTrue(violations(capability_registry_errors(skills, repeated), 'targets 含重复项'))
        uncovered = [{'id': 'cap-a', 'targets': ['mv-owner-skill']}]
        self.assertTrue(violations(capability_registry_errors(skills, uncovered), 'skill 未映射到任何能力域'))
        self.assertTrue(violations(skill_lifecycle_errors({'mv-owner-skill': 'unknown'}), 'lifecycle 须'))
        self.assertTrue(violations(skill_lifecycle_errors({}), '至少需声明'))


class ShippedRegistriesTests(unittest.TestCase):
    """仓内六张登记表是正例全集：声明与实际资产一致，能力/技能数量不硬编码。"""

    def test_shipped_registries_resolve_and_match_assets(self):
        repo_root = Path(__file__).resolve().parents[1]
        import validate_bundle
        actual_skills = {p.name for p in repo_root.iterdir() if p.is_dir() and (p / 'SKILL.md').is_file()}
        self.assertEqual(set(validate_bundle.SKILLS), actual_skills)
        self.assertEqual(set(validate_bundle.LIFECYCLES), actual_skills)
        gates_errors, gates = gate_registry_errors(repo_root, validate_bundle.SKILLS)
        self.assertEqual(gates_errors, [])
        rules_errors, rules = rule_registry_errors(repo_root, validate_bundle.SKILLS, gates)
        self.assertEqual(rules_errors, [])
        self.assertEqual(exemption_registry_errors(repo_root, rules, TODAY), [])
        self.assertEqual(profile_registry_errors(repo_root, validate_bundle.SKILLS), [])
        self.assertEqual(compatibility_registry_errors(repo_root), [])
        self.assertGreater(len(validate_bundle.CAPABILITIES), 0)
        self.assertTrue(any(v == 'first-release' for v in validate_bundle.LIFECYCLES.values()))
        self.assertTrue(any(v == 'compatibility' for v in validate_bundle.LIFECYCLES.values()))
        self.assertEqual(len(gates), 20)
        self.assertEqual(sum(1 for g in gates.values() if g['status'] == 'active'), 5)
        self.assertEqual(len(rules), 17)
        self.assertEqual(sum(1 for r in rules.values() if r['exception_policy'] == 'no-exception'), 1)


if __name__ == '__main__':
    unittest.main()
