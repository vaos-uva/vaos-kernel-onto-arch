"""Test explicit suite dispatch/reporting without recursively running the suite."""
import ast
import contextlib
import io
from pathlib import Path
import signal
import sys
import tempfile
import unittest
from unittest.mock import patch

import check_root_registry as checker
import run_validation as runner
from test_root_registry import Fixture


class RunnerProcessTests(unittest.TestCase):
    def check(self, code):
        return runner.Check('fixture:script', Path(tempfile.gettempdir()),
                            (sys.executable, '-c', code))

    def test_success(self):
        outcome = runner.run_check(self.check('print("fixture success")'), 5)
        self.assertEqual(outcome.returncode, 0)
        self.assertIn('fixture success', outcome.output)

    def test_nonzero_exit(self):
        outcome = runner.run_check(self.check('raise SystemExit(3)'), 5)
        self.assertEqual(outcome.returncode, 3)

    def test_timeout_kills_process_group(self):
        outcome = runner.run_check(self.check('import signal; signal.pause()'), 0.1)
        self.assertEqual(outcome.returncode, 124)
        self.assertTrue(outcome.timed_out)

    def test_spawn_error(self):
        check = runner.Check('fixture:missing', Path(tempfile.gettempdir()), ('/definitely-missing-interpreter',))
        self.assertEqual(runner.run_check(check, 1).returncode, 127)

    def test_bounded_report_output(self):
        outcome = runner.run_check(self.check('print("x" * 50000)'), 5)
        self.assertEqual(outcome.returncode, 0)
        self.assertIn('truncated', outcome.output)
        self.assertLess(len(outcome.output), runner.MAX_LOG_BYTES + 100)

    def test_no_shell_and_bytecode_disabled(self):
        with patch.object(runner.subprocess, 'Popen') as factory:
            factory.return_value.__enter__.return_value.wait.return_value = 0
            runner.run_check(self.check('pass'), 1)
        self.assertIs(factory.call_args.kwargs['shell'], False)
        self.assertIs(factory.call_args.kwargs['start_new_session'], True)
        self.assertEqual(factory.call_args.kwargs['env']['PYTHONDONTWRITEBYTECODE'], '1')

    def test_interrupt_cleans_up(self):
        with patch.object(runner.subprocess, 'Popen') as factory, patch.object(runner.os, 'killpg') as kill:
            process = factory.return_value.__enter__.return_value
            process.pid = 123456
            process.wait.side_effect = [KeyboardInterrupt, 0]
            with self.assertRaises(KeyboardInterrupt):
                runner.run_check(self.check('pass'), 1)
        kill.assert_called_once_with(123456, signal.SIGKILL)

    def test_git_unavailable(self):
        with patch.object(runner.subprocess, 'run', side_effect=FileNotFoundError):
            self.assertEqual(runner.git_state(Path('.')), ('unavailable', 'unknown'))


class RunnerSuiteTests(Fixture):
    def dispatch(self, codes, report=True):
        checks = runner.collect_checks(self.registry, self.root)
        outcomes = [runner.Outcome(check, codes[index], 0.01, f'fixture evidence {index}')
                    for index, check in enumerate(checks)]
        path = Path(self.temporary.name) / 'report.md'
        argv = ['--root', str(self.root)] + (['--report', str(path)] if report else [])
        with patch.object(runner, 'run_check', side_effect=outcomes) as run, \
             patch.object(runner, 'git_state', return_value=('fixture', 'clean')), \
             contextlib.redirect_stdout(io.StringIO()):
            code = runner.main(argv)
        self.assertEqual(run.call_count, len(checks))
        return code, path

    def test_collect_uses_current_interpreter(self):
        checks = runner.collect_checks(self.registry, self.root)
        self.assertEqual(len(checks), len(self.registry['validation']['commands']))
        self.assertTrue(all(check.argv[0] == sys.executable for check in checks))

    def test_all_checks_pass_report(self):
        code, path = self.dispatch([0] * len(self.registry['validation']['commands']))
        self.assertEqual(code, 0)
        self.assertIn('**Overall:** PASS', path.read_text())

    def test_failure_does_not_skip_remaining_checks(self):
        codes = [0] * len(self.registry['validation']['commands'])
        codes[0] = 1
        code, path = self.dispatch(codes)
        self.assertEqual(code, 1)
        self.assertIn('FAIL (1)', path.read_text())

    def test_failed_checks_print_diagnostics(self):
        check = runner.Check('fixture:failure', self.root, (sys.executable, 'fixture.py'))
        outcome = runner.Outcome(check, 1, 0.01, 'fixture diagnostic detail')
        with patch.object(runner, 'collect_checks', return_value=[check]), \
             patch.object(runner, 'run_check', return_value=outcome), \
             patch.object(runner, 'git_state', return_value=('fixture', 'clean')), \
             contextlib.redirect_stdout(io.StringIO()) as output:
            code = runner.main(['--root', str(self.root)])
        self.assertEqual(code, 1)
        self.assertIn('fixture diagnostic detail', output.getvalue())

    def test_no_report_by_default(self):
        code, path = self.dispatch([0] * len(self.registry['validation']['commands']), report=False)
        self.assertEqual(code, 0)
        self.assertFalse(path.exists())

    def test_preflight_failure_prevents_dispatch(self):
        (self.root / 'project-root-registry.yaml').write_text('invalid: registry\n')
        path = Path(self.temporary.name) / 'failed.md'
        with patch.object(runner, 'run_check') as run, \
             patch.object(runner, 'git_state', return_value=('fixture', 'modified')), \
             contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            code = runner.main(['--root', str(self.root), '--report', str(path)])
        self.assertEqual(code, 1)
        run.assert_not_called()
        self.assertIn('no suite commands executed', path.read_text())

    def test_report_inside_project_rejected(self):
        with self.assertRaisesRegex(checker.RegistryError, 'E_REPORT'):
            runner.report_destination(self.root / 'operations/report.md', self.root)

    def test_report_symlink_rejected(self):
        path = Path(self.temporary.name) / 'report.md'
        path.symlink_to(self.root / 'operations/README.md')
        with self.assertRaisesRegex(checker.RegistryError, 'E_REPORT'):
            runner.report_destination(path, self.root)

    def test_nonmarkdown_report_rejected(self):
        with self.assertRaisesRegex(checker.RegistryError, 'E_REPORT'):
            runner.report_destination(Path(self.temporary.name) / 'report.txt', self.root)

    def test_atomic_write_preserves_existing_on_error(self):
        path = Path(self.temporary.name) / 'report.md'
        path.write_text('original')
        before = set(path.parent.iterdir())
        with patch.object(runner.os, 'replace', side_effect=OSError('fixture error')):
            with self.assertRaises(OSError):
                runner.write_report(path, 'replacement')
        self.assertEqual(path.read_text(), 'original')
        self.assertEqual(set(path.parent.iterdir()), before)

    def test_markdown_fence_cannot_be_closed_by_output(self):
        check = runner.Check('fixture:script', self.root, ('python3', 'script.py'))
        outcome = runner.Outcome(check, 0, 0.1, '```\n# untrusted output\n```')
        report = runner.markdown([outcome], 'fixture', 'clean', 'fixture UTC')
        self.assertIn('````text\n```', report)

    def test_preflight_error_is_fenced(self):
        report = runner.markdown([], 'fixture', 'modified', 'fixture UTC', preflight_error='<example>')
        self.assertIn('```text\n<example>\n```', report)

    def test_ci_declares_all_direct_imports(self):
        source_files = [path for directory in ('operations', 'formal-specification')
                        for path in (self.root / directory).glob('*.py')]
        local_modules = {path.stem for path in source_files}
        external = set()
        for path in source_files:
            for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
                if isinstance(node, ast.Import):
                    external.update(alias.name.split('.')[0] for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    external.add(node.module.split('.')[0])
        external -= set(sys.stdlib_module_names) | local_modules
        distribution_names = {'yaml': 'pyyaml'}
        required = {distribution_names.get(name, name.replace('_', '-')).lower() for name in external}
        lines = (self.root / 'operations/requirements-ci.txt').read_text().splitlines()
        entries = [line.strip() for line in lines if line.strip() and not line.lstrip().startswith('#')]
        self.assertTrue(all('==' in entry for entry in entries), 'CI direct dependencies must be pinned')
        declared = {entry.split('==', 1)[0].lower().replace('_', '-') for entry in entries}
        self.assertFalse(required - declared, f'Undeclared CI dependencies: {sorted(required - declared)}')

    def test_ci_requires_full_history_and_notes(self):
        workflow = checker.load_yaml(self.root / '.github/workflows/validate.yaml')
        steps = workflow['jobs']['validation']['steps']
        self.assertEqual(steps[0]['with']['fetch-depth'], 0)
        self.assertIs(steps[0]['with']['persist-credentials'], False)
        self.assertTrue(any('refs/notes/source-manuscript' in step.get('run', '') for step in steps))

    def test_ci_actions_pinned_and_permissions_readonly(self):
        workflow = checker.load_yaml(self.root / '.github/workflows/validate.yaml')
        self.assertEqual(workflow['permissions'], {'contents': 'read'})
        for step in workflow['jobs']['validation']['steps']:
            if 'uses' in step:
                self.assertRegex(step['uses'], r'@([0-9a-f]{40})$')
        self.assertNotIn('pull_request_target', workflow['on'])

    def test_ci_report_outside_source(self):
        workflow = checker.load_yaml(self.root / '.github/workflows/validate.yaml')
        steps = workflow['jobs']['validation']['steps']
        command = next(step['run'] for step in steps if 'run_validation.py' in step.get('run', ''))
        self.assertIn('${{ runner.temp }}', command)


for name, value in [('zero', '0'), ('negative', '-1'), ('nan', 'nan'), ('infinite', 'inf')]:
    def test(self, value=value):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as failure:
            runner.main(['--timeout', value])
        self.assertEqual(failure.exception.code, 2)
    setattr(RunnerProcessTests, 'test_invalid_timeout_' + name, test)


if __name__ == '__main__':
    unittest.main()
