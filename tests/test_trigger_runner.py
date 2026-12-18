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


def safe_tempdir():
    return tempfile.TemporaryDirectory(dir=str(runner.safe_temp_root()))


def events(skill='mv-git-publisher', plugins=None, result=True, skills=None, tools=None, mcp_servers=None):
    init = {'type': 'system', 'subtype': 'init',
            'tools': ['Skill'] if tools is None else tools,
            'plugins': plugins or [], 'mcp_servers': mcp_servers or []}
    if skills is not None:
        init['skills'] = skills
    output = [json.dumps(init)]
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

    def test_builtin_plugins_are_allowed_by_explicit_identity_but_unknown_plugins_fail(self):
        builtin_plugins = [{'name': name} for name in sorted(runner.KNOWN_BUILTIN_CLAUDE_PLUGINS)]
        self.assertEqual(len(builtin_plugins), 7)
        with safe_tempdir() as directory:
            root = Path(directory)
            _, snapshot, hashes = self.prepare(root)
            with patch.object(runner.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, events(plugins=builtin_plugins), '')):
                self.assertEqual(runner.run_case('claude', '请求', snapshot, hashes, temp_root=root), ['mv-git-publisher'])
            for bad_plugins in ([{'name': 'cc-plugin-unknown'}], ['custom-plugin']):
                with self.subTest(bad_plugins=bad_plugins), patch.object(
                        runner.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, events(plugins=bad_plugins), '')):
                    with self.assertRaisesRegex(RuntimeError, '非内建插件'):
                        runner.run_case('claude', '请求', snapshot, hashes, temp_root=root)
            for bad_tools, bad_mcp in ((['Skill', 'Read'], []), (['Skill'], [{'name': 'mcp'}])):
                with self.subTest(tools=bad_tools, mcp=bad_mcp), patch.object(
                        runner.subprocess, 'run', return_value=subprocess.CompletedProcess(
                            [], 0, events(tools=bad_tools, mcp_servers=bad_mcp), '')):
                    with self.assertRaises(RuntimeError):
                        runner.run_case('claude', '请求', snapshot, hashes, temp_root=root)

    def test_init_skill_catalog_blocks_user_skill_leak_and_accepts_known_entries(self):
        with safe_tempdir() as directory:
            root = Path(directory)
            _, snapshot, hashes = self.prepare(root)
            good = events(skills=['mv-git-publisher', 'design', 'doctor', 'plugin-authoring'])
            with patch.object(runner.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, good, '')):
                self.assertEqual(runner.run_case('claude', '请求', snapshot, hashes, temp_root=root), ['mv-git-publisher'])
            bad = events(skills=['mv-git-publisher', 'rt-dlp-manager'])
            with patch.object(runner.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, bad, '')):
                with self.assertRaisesRegex(RuntimeError, '非候选、非内建 Skill'):
                    runner.run_case('claude', '请求', snapshot, hashes, temp_root=root)

    def test_temp_root_avoids_user_home_skills_ancestor(self):
        with safe_tempdir() as directory:
            root = Path(directory)
            fake_home = root / 'home'
            (fake_home / '.claude' / 'skills').mkdir(parents=True)
            polluted = fake_home / 'work' / 'project'
            polluted.mkdir(parents=True)
            safe = root / 'safe-root'
            safe.mkdir()
            self.assertTrue(runner._has_user_skills_ancestor(polluted))
            self.assertFalse(runner._has_user_skills_ancestor(safe))
            with patch.dict(os.environ, {'MV_EVAL_TEMP_ROOT': str(safe)}):
                self.assertEqual(runner.safe_temp_root(), safe.resolve())

            out = io.StringIO()
            with patch.object(runner.sys, 'argv', ['runner', '--acceptance', '--temp-root', str(polluted)]), \
                    patch.object(runner.shutil, 'which', return_value='claude'), \
                    patch.object(runner, 'resolve_auth_source', return_value='local-magpie-noauth'), \
                    patch.object(runner, 'local_magpie_available', return_value=(False, None)), \
                    patch.object(runner.subprocess, 'run') as run, contextlib.redirect_stdout(out):
                self.assertEqual(runner.main(), 2)
                run.assert_not_called()
            self.assertIn('隔离临时目录', out.getvalue())
            self.assertIn('ACCEPTANCE_RESULT=BLOCKED', out.getvalue())

    def test_known_builtin_skill_firing_is_tolerated_but_unknown_snapshot_identity_fails(self):
        builtin = events(skill='plugin-authoring')
        self.assertEqual(runner.skill_invocations(builtin), ['plugin-authoring'])
        with safe_tempdir() as directory:
            root = Path(directory)
            _, snapshot, hashes = self.prepare(root)
            with patch.object(runner.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, builtin, '')):
                self.assertEqual(runner.run_case('claude', '请求', snapshot, hashes, temp_root=root),
                                 ['plugin-authoring'])
                state, _ = runner.verdict({'skill': 'mv-git-publisher', 'kind': 'negative'}, ['plugin-authoring'])
                self.assertEqual(state, 'PASS')
            unknown = events(skill='unknown:mv-git-publisher')
            with patch.object(runner.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, unknown, '')):
                with self.assertRaisesRegex(RuntimeError, '非快照 skill 身份'):
                    runner.run_case('claude', '请求', snapshot, hashes, temp_root=root)

    def test_only_skill_tool_errors_fail_trigger_but_other_tool_errors_do_not(self):
        with safe_tempdir() as directory:
            root = Path(directory)
            _, snapshot, hashes = self.prepare(root)
            init = json.dumps({'type': 'system', 'subtype': 'init', 'tools': ['Skill'], 'plugins': [], 'mcp_servers': []})
            skill_use = json.dumps({'type': 'assistant', 'message': {'content': [
                {'type': 'tool_use', 'id': 'skill-1', 'name': 'Skill', 'input': {'skill': 'mv-git-publisher'}},
            ]}})
            read_use = json.dumps({'type': 'assistant', 'message': {'content': [
                {'type': 'tool_use', 'id': 'read-1', 'name': 'Read', 'input': {'file_path': 'x'}},
            ]}})
            ok_result = json.dumps({'type': 'user', 'message': {'content': [
                {'type': 'tool_result', 'tool_use_id': 'skill-1', 'is_error': False, 'content': 'Launching skill'},
            ]}})
            read_error = json.dumps({'type': 'user', 'message': {'content': [
                {'type': 'tool_result', 'tool_use_id': 'read-1', 'is_error': True, 'content': 'No such tool available: Read'},
            ]}})
            result = json.dumps({'type': 'result', 'subtype': 'success', 'is_error': False})
            non_skill_error = '\n'.join([init, skill_use, read_use, ok_result, read_error, result])
            with patch.object(runner.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, non_skill_error, '')):
                self.assertEqual(runner.run_case('claude', '请求', snapshot, hashes, temp_root=root), ['mv-git-publisher'])
            skill_error = json.dumps({'type': 'user', 'message': {'content': [
                {'type': 'tool_result', 'tool_use_id': 'skill-1', 'is_error': True, 'content': 'skill not found'},
            ]}})
            failed_skill = '\n'.join([init, skill_use, skill_error, result])
            with patch.object(runner.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, failed_skill, '')):
                with self.assertRaisesRegex(RuntimeError, 'Skill 加载失败'):
                    runner.run_case('claude', '请求', snapshot, hashes, temp_root=root)

    def test_benign_model_warning_is_not_treated_as_model_unavailable(self):
        with safe_tempdir() as directory:
            root = Path(directory)
            _, snapshot, hashes = self.prepare(root)
            warning = '[claude-code:unrecognized_model] {"model":"deepseek/deepseek-flash","query_source":"sdk"}\n'
            failed_event = events(result=False) + '\n' + json.dumps({'type': 'result', 'subtype': 'error_max_turns', 'is_error': True, 'result': 'max turns'})
            with patch.object(runner.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, failed_event, warning)):
                with self.assertRaises(RuntimeError) as ctx:
                    runner.run_case('claude', '请求', snapshot, hashes, temp_root=root)
                self.assertNotIsInstance(ctx.exception, runner.BlockedError)
            with patch.object(runner.subprocess, 'run', return_value=subprocess.CompletedProcess([], 1, '', warning)):
                with self.assertRaises(RuntimeError) as ctx:
                    runner.run_case('claude', '请求', snapshot, hashes, temp_root=root)
                self.assertNotIsInstance(ctx.exception, runner.BlockedError)
            real_model_error = events(result=False) + '\n' + json.dumps({'type': 'result', 'subtype': 'error', 'is_error': True, 'result': 'unrecognized_model: model not found'})
            with patch.object(runner.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, real_model_error, warning)):
                with self.assertRaises(runner.BlockedError):
                    runner.run_case('claude', '请求', snapshot, hashes, temp_root=root)

    def test_claude_version_and_expected_version_gate(self):
        with patch.object(runner.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, '2.1.352 (Claude Code)\n', '')) as run:
            self.assertEqual(runner.claude_version('/opt/claude'), '2.1.352 (Claude Code)')
            self.assertEqual(run.call_args.args[0], ['/opt/claude', '--version'])
        with patch.object(runner.subprocess, 'run', return_value=subprocess.CompletedProcess([], 1, '', 'err')):
            self.assertIsNone(runner.claude_version('/opt/claude'))
        with safe_tempdir() as directory:
            out = io.StringIO()
            with patch.object(runner.sys, 'argv', ['runner', '--acceptance', '--temp-root', directory,
                                                   '--expect-claude-version', '2.1.352 (Claude Code)']), \
                    patch.object(runner.shutil, 'which', return_value='/opt/claude'), \
                    patch.object(runner, 'resolve_auth_source', return_value='local-magpie-noauth'), \
                    patch.object(runner, 'local_magpie_available', return_value=(False, None)), \
                    patch.object(runner, 'claude_version', return_value='2.1.999 (Claude Code)'), \
                    patch.object(runner.subprocess, 'run') as run, contextlib.redirect_stdout(out):
                self.assertEqual(runner.main(), 2)
                run.assert_not_called()
            self.assertIn('Claude CLI 版本不匹配', out.getvalue())
            self.assertIn('ACCEPTANCE_RESULT=BLOCKED', out.getvalue())

            out2 = io.StringIO()
            case = {'skill': 'mv-git-publisher', 'kind': 'positive', 'query': 'q'}
            with patch.object(runner.sys, 'argv', ['runner', '--acceptance', '--temp-root', directory,
                                                   '--expect-claude-version', '2.1.352 (Claude Code)']), \
                    patch.object(runner.shutil, 'which', return_value='/opt/claude'), \
                    patch.object(runner, 'resolve_auth_source', return_value='local-magpie-noauth'), \
                    patch.object(runner, 'local_magpie_available', return_value=(False, None)), \
                    patch.object(runner, 'claude_version', return_value='2.1.352 (Claude Code)'), \
                    patch.object(runner, 'CASES', [case]), \
                    patch.object(runner, 'snapshot', return_value={'a': 'b'}), \
                    patch.object(runner, 'run_case', return_value=['mv-git-publisher']), \
                    contextlib.redirect_stdout(out2):
                self.assertEqual(runner.main(), 0)
            self.assertIn('CLAUDE_VERSION=2.1.352 (Claude Code)', out2.getvalue())
            self.assertIn('CLAUDE_BIN=', out2.getvalue())


if __name__ == '__main__':
    unittest.main()
