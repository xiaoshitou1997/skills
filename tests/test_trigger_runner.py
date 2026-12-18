"""Offline tests for source isolation and trigger verdicts; no model calls."""
import contextlib
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import run_trigger_evals as runner


def events(skill='mv-git-publisher', plugins=None, result=True):
    output = [json.dumps({'type': 'system', 'subtype': 'init', 'tools': ['Skill'], 'plugins': plugins or [], 'mcp_servers': []})]
    output.append(json.dumps({'type': 'assistant', 'message': {'content': [
        {'type': 'tool_use', 'name': 'Skill', 'input': {'skill': skill}},
    ]}}))
    if result:
        output.append(json.dumps({'type': 'result', 'subtype': 'success', 'is_error': False}))
    return '\n'.join(output)


class TriggerRunnerTests(unittest.TestCase):
    def test_plugin_identity_is_not_stripped(self):
        self.assertEqual(runner.skill_invocations(events('old:mv-git-publisher')), ['old:mv-git-publisher'])
        self.assertEqual(runner.verdict({'skill': 'mv-git-publisher', 'kind': 'positive'}, ['old:mv-git-publisher'])[0], 'FAIL')

    def test_cooperation_and_required_set(self):
        case = {'skill': 'mv-reliability-engineering', 'kind': 'positive', 'required': ['mv-requirements-engineering']}
        self.assertEqual(runner.verdict(case, ['mv-requirements-engineering', 'mv-reliability-engineering'])[0], 'PASS')
        self.assertEqual(runner.verdict(case, ['mv-reliability-engineering'])[0], 'FAIL')
        self.assertEqual(runner.verdict({'skill': 'mv-backend-engineering', 'kind': 'positive'},
                                        ['mv-toolchain-manager', 'mv-backend-engineering'])[0], 'PASS')

    def test_environment_drops_host_modes_and_preserves_environment_auth(self):
        with patch.dict(os.environ, {'CLAUDECODE': '1', 'CLAUDE_CODE_PLUGIN_DIRS': '/old',
                                     'CLAUDE_CODE_OAUTH_TOKEN': 'test-token', 'NODE_OPTIONS': '--require evil'}, clear=False):
            env = runner.isolated_environment(Path('/isolated'))
        self.assertNotIn('CLAUDECODE', env)
        self.assertNotIn('CLAUDE_CODE_PLUGIN_DIRS', env)
        self.assertNotIn('NODE_OPTIONS', env)
        self.assertEqual(env['CLAUDE_CODE_OAUTH_TOKEN'], 'test-token')
        self.assertEqual(env['CLAUDE_CONFIG_DIR'], str(Path('/isolated/config')))

    def prepare(self, root):
        source = root / 'source'
        target = root / 'snapshot'
        for name in runner.SKILLS:
            path = source / name
            path.mkdir(parents=True)
            (path / 'SKILL.md').write_text(f'---\nname: {name}\ndescription: 测试\n---\n# 测试\n', encoding='utf-8')
        return source, target, runner.snapshot(source, target)

    def test_snapshot_and_child_configuration(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, snapshot, hashes = self.prepare(root)
            (source / 'mv-git-publisher/SKILL.md').write_text('later change', encoding='utf-8')

            def fake_run(command, **kwargs):
                project = kwargs['cwd']
                self.assertEqual(project.name, 'project')
                self.assertIn('--setting-sources', command)
                self.assertEqual(command[command.index('--tools') + 1], 'Skill')
                self.assertEqual(command[command.index('--permission-mode') + 1], 'dontAsk')
                settings = json.loads(Path(command[command.index('--settings') + 1]).read_text())
                self.assertTrue(settings['disableAllHooks'])
                self.assertTrue(settings['disableSkillShellExecution'])
                self.assertTrue(settings['disableBundledSkills'])
                self.assertEqual(json.loads(Path(command[command.index('--mcp-config') + 1]).read_text()), {'mcpServers': {}})
                self.assertNotEqual((project / '.claude/skills/mv-git-publisher/SKILL.md').read_text(encoding='utf-8'), 'later change')
                return subprocess.CompletedProcess(command, 0, events(), '')

            with patch.object(runner.subprocess, 'run', side_effect=fake_run):
                self.assertEqual(runner.run_case('claude', '自然请求', snapshot, hashes), ['mv-git-publisher'])

    def test_invalid_session_cannot_pass_as_no_trigger(self):
        with tempfile.TemporaryDirectory() as directory:
            _, snapshot, hashes = self.prepare(Path(directory))
            failed_load = events() + '\n' + json.dumps({'type': 'user', 'message': {'content': [
                {'type': 'tool_result', 'is_error': True, 'content': 'skill not found'},
            ]}})
            for output in (events('old:mv-git-publisher'), events(plugins=[{'name': 'old'}]), events(result=False), failed_load, ''):
                with self.subTest(output=output), patch.object(runner.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, output, '')):
                    with self.assertRaises(RuntimeError):
                        runner.run_case('claude', '请求', snapshot, hashes)

    def test_snapshot_mutation_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            _, snapshot, hashes = self.prepare(Path(directory))

            def mutate(command, **kwargs):
                (kwargs['cwd'] / '.claude/skills/mv-git-publisher/SKILL.md').write_text('changed', encoding='utf-8')
                return subprocess.CompletedProcess(command, 0, events(), '')

            with patch.object(runner.subprocess, 'run', side_effect=mutate):
                with self.assertRaisesRegex(RuntimeError, '快照被修改'):
                    runner.run_case('claude', '请求', snapshot, hashes)

    def test_environment_preserves_gateway_auth_token_and_local_sentinel(self):
        with patch.dict(os.environ, {'ANTHROPIC_AUTH_TOKEN': 'gateway-token'}, clear=True):
            env = runner.isolated_environment(Path('/isolated'))
        self.assertEqual(env['ANTHROPIC_AUTH_TOKEN'], 'gateway-token')
        env2 = runner.isolated_environment(Path('/isolated'), 'local-magpie-noauth')
        self.assertEqual(env2['ANTHROPIC_AUTH_TOKEN'], 'magpie-local')

    def test_acceptance_missing_cli_or_auth_is_blocked_nonzero(self):
        cases = [
            (['runner', '--acceptance'], None, None),
            (['runner', '--acceptance'], 'claude', None),
        ]
        for argv, which, auth in cases:
            with self.subTest(argv=argv):
                out = io.StringIO()
                stack = [
                    patch.object(runner.sys, 'argv', argv),
                    patch.object(runner.shutil, 'which', return_value=which),
                    patch.object(runner, 'resolve_auth_source', return_value=auth),
                    contextlib.redirect_stdout(out),
                ]
                with stack[0], stack[1], stack[2], stack[3]:
                    self.assertEqual(runner.main(), 2)
                text = out.getvalue()
                self.assertIn('BLOCKED/NOT_RUN', text)
                self.assertIn('ACCEPTANCE_RESULT=BLOCKED', text)

    def test_acceptance_model_unavailable_is_blocked_nonzero(self):
        out = io.StringIO()
        with patch.object(runner.sys, 'argv', ['runner', '--acceptance', '--model', 'missing/model']), \
                patch.object(runner.shutil, 'which', return_value='claude'), \
                patch.object(runner, 'resolve_auth_source', return_value='local-magpie-noauth'), \
                patch.object(runner, 'local_magpie_available', return_value=(True, 'http://127.0.0.1:3425')), \
                patch.object(runner, 'local_magpie_models', return_value={'zhipu/glm-5.3-flash'}), \
                patch.object(runner.subprocess, 'run') as run, contextlib.redirect_stdout(out):
            self.assertEqual(runner.main(), 2)
            run.assert_not_called()
        text = out.getvalue()
        self.assertIn('BLOCKED/NOT_RUN', text)
        self.assertIn('模型不可用', text)
        self.assertIn('ACCEPTANCE_RESULT=BLOCKED', text)

    def test_run_case_passes_model_and_local_magpie_sentinel(self):
        with tempfile.TemporaryDirectory() as directory:
            _, snapshot, hashes = self.prepare(Path(directory))
            seen = {}

            def fake_run(command, **kwargs):
                seen['command'] = command
                seen['env'] = kwargs['env']
                return subprocess.CompletedProcess(command, 0, events(), '')

            with patch.object(runner.subprocess, 'run', side_effect=fake_run):
                runner.run_case('claude', '请求', snapshot, hashes, model='zhipu/glm-5.3-flash',
                                auth_source='local-magpie-noauth')
            self.assertEqual(seen['command'][seen['command'].index('--model') + 1], 'zhipu/glm-5.3-flash')
            self.assertEqual(seen['env']['ANTHROPIC_AUTH_TOKEN'], 'magpie-local')

    def test_not_logged_in_is_blocked_but_unrecognized_model_warning_on_success_is_accepted(self):
        with tempfile.TemporaryDirectory() as directory:
            _, snapshot, hashes = self.prepare(Path(directory))
            not_logged = json.dumps({'type': 'system', 'subtype': 'init', 'tools': ['Skill'], 'plugins': [], 'mcp_servers': []}) + '\n' + json.dumps({'type': 'result', 'subtype': 'success', 'is_error': True, 'result': 'Not logged in · Please run /login'})
            with patch.object(runner.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, not_logged, '')):
                with self.assertRaises(runner.BlockedError):
                    runner.run_case('claude', '请求', snapshot, hashes)
            with patch.object(runner.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, events(), '[claude-code:unrecognized_model] {"model":"zhipu/glm-5.3-flash"}')):
                self.assertEqual(runner.run_case('claude', '请求', snapshot, hashes), ['mv-git-publisher'])

    def test_missing_cli_and_auth_skip_without_running(self):
        with patch.object(runner.sys, 'argv', ['runner']), patch.object(runner.shutil, 'which', return_value=None), patch.object(runner.subprocess, 'run') as run:
            self.assertEqual(runner.main(), 0)
            run.assert_not_called()
        with patch.object(runner.sys, 'argv', ['runner']), patch.object(runner.shutil, 'which', return_value='claude'), patch.dict(os.environ, {}, clear=True), patch.object(runner.subprocess, 'run') as run:
            self.assertEqual(runner.main(), 0)
            run.assert_not_called()


if __name__ == '__main__':
    unittest.main()
