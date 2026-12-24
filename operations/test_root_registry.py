"""Independent unittest fixtures; never mutate the live project."""
import contextlib
import copy
import io
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import yaml
import check_root_registry as checker


class Fixture(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='filesystem-contexts-')
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name) / 'project'
        shutil.copytree(checker.ROOT, self.root, ignore=shutil.ignore_patterns('.git', '__pycache__', '*.pyc'))
        (self.root / '.git').mkdir()
        self.registry = checker.load_yaml(self.root / 'project-root-registry.yaml')

    def validate(self):
        return checker.validate(self.registry, self.root)

    def reject(self, code=None):
        with self.assertRaises(checker.RegistryError) as failure:
            self.validate()
        if code:
            self.assertIn(code, str(failure.exception))

    def write(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump(value, sort_keys=False), encoding='utf-8')
        return path

    def execution(self):
        record = {
            'record_version': '1.0.0', 'record_type': 'execution', 'id': 'run_one',
            'operation': {'context': 'operations', 'export': 'filesystem_validation'},
            'state': 'succeeded', 'inputs': [], 'environment': {'python': 'test fixture'},
            'started_at': '2026-12-24T17:00:00Z', 'finished_at': '2026-12-24T17:01:00Z',
            'exit_code': 0, 'artifacts': ['run_one.log'],
        }
        (self.root / 'execution/run_one.log').write_text('fixture output\n')
        self.write('execution/run_one.execution.yaml', record)
        self.registry['contexts']['execution']['exports']['run_one'] = 'run_one.execution.yaml'
        return record

    def result(self):
        self.execution()
        record = {
            'record_version': '1.0.0', 'record_type': 'result', 'id': 'answer', 'state': 'accepted',
            'source_execution': {'context': 'execution', 'export': 'run_one'},
            'artifacts': ['answer.txt'],
            'acceptance': {'criterion': 'Fixture criterion, not real evidence', 'decision': 'accepted',
                           'decided_at': '2026-12-24T17:02:00Z', 'decided_by': 'fixture'},
        }
        (self.root / 'results/answer.txt').write_text('fixture result\n')
        self.registry['contexts']['results']['imports'] = [{'context': 'execution', 'items': ['run_one']}]
        self.write('results/answer.result.yaml', record)
        return record


class RegistryTests(Fixture):
    def test_live_copy_passes(self):
        report = self.validate()
        self.assertEqual(report['contexts'], len(self.registry['contexts']))
        self.assertEqual((report['executions'], report['results']), (0, 0))
        self.assertGreater(report['links'], 0)

    def test_positive_new_isolated_support_context(self):
        (self.root / 'notes').mkdir()
        self.registry['root_items']['notes'] = {'kind': 'directory', 'context': 'notes', 'role': 'local notes'}
        self.registry['contexts']['notes'] = {'path': 'notes', 'kind': 'support', 'isolated': True, 'exports': {}, 'imports': []}
        self.assertEqual(self.validate()['contexts'], len(self.registry['contexts']))

    def test_lifecycle_kind_cannot_be_aliased(self):
        (self.root / 'shadow_execution').mkdir()
        self.registry['root_items']['shadow_execution'] = {'kind': 'directory', 'context': 'shadow', 'role': 'invalid duplicate lifecycle'}
        self.registry['contexts']['shadow'] = {'path': 'shadow_execution', 'kind': 'execution', 'isolated': True, 'exports': {}, 'imports': []}
        self.reject('E_CONTEXT')

    def test_empty_lifecycle_directories_need_no_marker(self):
        (self.root / 'execution/.gitkeep').unlink()
        (self.root / 'results/.gitkeep').unlink()
        self.validate()

    def test_explicit_reference_resolution(self):
        target = checker.resolve_reference(self.registry, self.root, 'execution',
                    {'context': 'operations', 'export': 'filesystem_validation'})
        self.assertEqual(target, self.root / 'operations/check_root_registry.py')

    def test_no_transitive_import(self):
        with self.assertRaisesRegex(checker.RegistryError, 'E_IMPORT'):
            checker.resolve_reference(self.registry, self.root, 'execution',
                {'context': 'specification', 'export': 'core_validation'})

    def test_same_context_reference_needs_no_import(self):
        target = checker.resolve_reference(self.registry, self.root, 'operations',
            {'context': 'operations', 'export': 'filesystem_validation'})
        self.assertTrue(target.is_file())

    def test_no_command_execution(self):
        with patch('subprocess.run', side_effect=AssertionError('must not execute')), \
             patch('subprocess.Popen', side_effect=AssertionError('must not execute')), \
             patch('os.system', side_effect=AssertionError('must not execute')):
            self.validate()

    def test_extra_root_file(self):
        (self.root / 'unregistered.txt').write_text('x')
        self.reject('E_ROOT_ITEMS')

    def test_extra_root_directory(self):
        (self.root / 'unregistered').mkdir()
        self.reject('E_ROOT_ITEMS')

    def test_root_cannot_export_child_context(self):
        self.registry['contexts']['root']['exports']['leak'] = 'formal-specification/m2.meta.yaml'
        self.reject('E_EXPORT')

    def test_cross_context_markdown_import_required(self):
        self.registry['contexts']['operations']['imports'] = [
            i for i in self.registry['contexts']['operations']['imports'] if i['context'] != 'root']
        self.reject('E_IMPORT')

    def test_markdown_missing_target(self):
        (self.root / 'operations/extra.md').write_text('[missing](absent.md)')
        self.reject('E_LINK')

    def test_markdown_percent_encoded_escape(self):
        (self.root / 'operations/extra.md').write_text('[escape](%2e%2e/%2e%2e/outside.txt)')
        self.reject('E_LINK')

    def test_markdown_private_cross_context_target(self):
        (self.root / 'operations/extra.md').write_text('[private](../formal-specification/abnf_core.py)')
        self.reject('E_LINK')

    def test_markdown_external_and_fragment_links(self):
        (self.root / 'operations/extra.md').write_text('[web](https://example.org/paper) [anchor](#local)')
        self.validate()

    def test_markdown_fenced_examples_not_interpreted(self):
        (self.root / 'operations/extra.md').write_text('```text\n[example](absent.md)\n```\n')
        self.validate()

    def test_explicit_cli_root(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(checker.main(['--root', str(self.root)]), 0)
        self.assertIn('Filesystem contexts PASS', output.getvalue())

    def test_duplicate_export_target(self):
        self.registry['contexts']['operations']['exports']['duplicate'] = 'check_root_registry.py'
        self.reject('E_EXPORT')

    def test_self_import(self):
        self.registry['contexts']['operations']['imports'].append({'context': 'operations', 'items': ['filesystem_validation']})
        self.reject('E_IMPORT')

    def test_duplicate_import_across_records(self):
        self.registry['contexts']['execution']['imports'].append({'context': 'operations', 'items': ['filesystem_validation']})
        self.reject('E_IMPORT')

    def test_cwd_independence(self):
        prior = Path.cwd()
        try:
            os.chdir(self.temporary.name)
            self.validate()
        finally:
            os.chdir(prior)


class FilesystemTests(Fixture):
    def test_symlink_file(self):
        (self.root / 'operations/link.py').symlink_to('check_root_registry.py')
        self.reject('E_SYMLINK')

    def test_symlink_directory(self):
        (self.root / 'operations/linked').symlink_to('../results', target_is_directory=True)
        self.reject('E_SYMLINK')

    def test_symlink_git(self):
        (self.root / '.git').rmdir()
        (self.root / '.git').symlink_to('operations', target_is_directory=True)
        self.reject('E_SYMLINK')

    def test_symlink_registry(self):
        (self.root / 'project-root-registry.yaml').unlink()
        (self.root / 'project-root-registry.yaml').symlink_to('operations/README.md')
        self.reject('E_SYMLINK')

    def test_symlink_root(self):
        alias = Path(self.temporary.name) / 'alias'
        alias.symlink_to(self.root, target_is_directory=True)
        with self.assertRaisesRegex(checker.RegistryError, 'E_ROOT'):
            checker.validate(self.registry, alias)

    def test_hard_link(self):
        os.link(self.root / 'operations/README.md', self.root / 'operations/alias.md')
        self.reject('E_HARDLINK')

    def test_fifo(self):
        os.mkfifo(self.root / 'execution/pipe')
        self.reject('E_SPECIAL_FILE')

    def test_case_collision(self):
        (self.root / 'operations/readme.md').write_text('collision')
        self.reject('E_COLLISION')

    def test_control_character_filename(self):
        (self.root / 'operations/line\nbreak').write_text('x')
        self.reject('E_PATH')

    def test_unicode_nfc_required(self):
        (self.root / 'operations/cafe\u0301.txt').write_text('x')
        self.reject('E_PATH')

    def test_repository_is_opaque(self):
        (self.root / '.git/history.json').write_text('historical metadata')
        (self.root / '.git/symlink').symlink_to('../operations')
        self.validate()

    def test_filesystem_entry_limit(self):
        with patch.object(checker, 'MAX_TREE_ENTRIES', 2):
            self.reject('E_TREE_LIMIT')

    def test_filesystem_depth_limit(self):
        (self.root / 'operations/nested/deeper').mkdir(parents=True)
        with patch.object(checker, 'MAX_TREE_DEPTH', 1):
            self.reject('E_TREE_LIMIT')

    def test_git_pointer_file_unsupported(self):
        (self.root / '.git').rmdir()
        (self.root / '.git').write_text('gitdir: elsewhere')
        self.reject('E_GIT')


class YAMLTests(unittest.TestCase):
    def test_positive_json_like_scalars(self):
        value = checker.parse_yaml('yes: yes\ntruth: true\nnumber: 12\ndate: 2026-12-24\n')
        self.assertEqual(value, {'yes': 'yes', 'truth': True, 'number': 12, 'date': '2026-12-24'})

    def test_duplicate_key(self):
        with self.assertRaisesRegex(checker.RegistryError, 'E_YAML_DUPLICATE'):
            checker.parse_yaml('key: one\nkey: two\n')

    def test_missing_format_support_fails_closed(self):
        checker.contract.cache_clear()
        self.addCleanup(checker.contract.cache_clear)
        with patch.object(checker, 'FormatChecker') as factory:
            factory.return_value.checkers = {}
            with self.assertRaisesRegex(checker.RegistryError, 'E_DEPENDENCY'):
                checker.contract('registry')

    def test_nonstring_key(self):
        with self.assertRaisesRegex(checker.RegistryError, 'E_YAML_KEY'):
            checker.parse_yaml('12: value\n')

    def test_alias(self):
        with self.assertRaisesRegex(checker.RegistryError, 'E_YAML_FEATURE'):
            checker.parse_yaml('one: &ref value\ntwo: *ref\n')

    def test_explicit_tag(self):
        with self.assertRaisesRegex(checker.RegistryError, 'E_YAML_FEATURE'):
            checker.parse_yaml('value: !!str 12\n')

    def test_multiple_documents(self):
        with self.assertRaisesRegex(checker.RegistryError, 'E_YAML'):
            checker.parse_yaml('one: value\n---\ntwo: value\n')

    def test_nonfinite_number(self):
        with self.assertRaisesRegex(checker.RegistryError, 'E_YAML_NUMBER'):
            checker.parse_yaml('number: 1e400\n')

    def test_invalid_utf8_file(self):
        with tempfile.TemporaryDirectory(prefix='invalid-yaml-') as directory:
            path = Path(directory) / 'invalid.yaml'
            path.write_bytes(bytes([255]))
            with self.assertRaisesRegex(checker.RegistryError, 'E_READ'):
                checker.load_yaml(path)

    def test_byte_limit(self):
        with patch.object(checker, 'MAX_BYTES', 10), self.assertRaisesRegex(checker.RegistryError, 'E_YAML_LIMIT'):
            checker.parse_yaml('value: too long\n')

    def test_depth_limit(self):
        with patch.object(checker, 'MAX_DEPTH', 2), self.assertRaisesRegex(checker.RegistryError, 'E_YAML_LIMIT'):
            checker.parse_yaml('a:\n  b:\n    c: value\n')

    def test_token_limit(self):
        with patch.object(checker, 'MAX_TOKENS', 2), self.assertRaisesRegex(checker.RegistryError, 'E_YAML_LIMIT'):
            checker.parse_yaml('a: value\n')


class LifecycleTests(Fixture):
    def test_succeeded_execution(self):
        self.execution()
        self.assertEqual(self.validate()['executions'], 1)

    def test_accepted_result(self):
        self.result()
        report = self.validate()
        self.assertEqual((report['executions'], report['results']), (1, 1))

    def test_planned_execution(self):
        value = self.execution()
        value.update(state='planned', started_at=None, finished_at=None, exit_code=None, artifacts=[])
        (self.root / 'execution/run_one.log').unlink()
        self.write('execution/run_one.execution.yaml', value)
        self.validate()

    def test_running_execution(self):
        value = self.execution()
        value.update(state='running', finished_at=None, exit_code=None)
        self.write('execution/run_one.execution.yaml', value)
        self.validate()

    def test_failed_execution(self):
        value = self.execution()
        value.update(state='failed', exit_code=1)
        self.write('execution/run_one.execution.yaml', value)
        self.validate()

    def test_cancelled_before_start(self):
        value = self.execution()
        value.update(state='cancelled', started_at=None, exit_code=None)
        self.write('execution/run_one.execution.yaml', value)
        self.validate()

    def test_candidate_result(self):
        value = self.result()
        value.update(state='candidate')
        value['acceptance'].update(decision='pending', decided_at=None, decided_by=None)
        self.write('results/answer.result.yaml', value)
        self.validate()

    def test_rejected_result(self):
        value = self.result()
        value.update(state='rejected')
        value['acceptance']['decision'] = 'rejected'
        self.write('results/answer.result.yaml', value)
        self.validate()

    def test_lowercase_rfc3339(self):
        value = self.execution()
        value.update(started_at='2026-12-24t17:00:00z', finished_at='2026-12-24t17:01:00z')
        self.write('execution/run_one.execution.yaml', value)
        self.validate()

    def test_accepted_result_rejects_failed_source(self):
        self.result()
        value = checker.load_yaml(self.root / 'execution/run_one.execution.yaml')
        value.update(state='failed', exit_code=1)
        self.write('execution/run_one.execution.yaml', value)
        self.reject('E_RESULT')

    def test_source_must_be_execution_record(self):
        value = self.result()
        self.registry['contexts']['results']['imports'] = [{'context': 'operations', 'items': ['filesystem_validation']}]
        value['source_execution'] = {'context': 'operations', 'export': 'filesystem_validation'}
        self.write('results/answer.result.yaml', value)
        self.reject('E_RESULT')

    def test_operation_must_be_defined_command(self):
        value = self.execution()
        self.registry['contexts']['execution']['imports'][0]['items'].append('filesystem_guide')
        value['operation'] = {'context': 'operations', 'export': 'filesystem_guide'}
        self.write('execution/run_one.execution.yaml', value)
        self.reject('E_EXECUTION')

    def test_input_with_explicit_import(self):
        value = self.execution()
        self.registry['contexts']['execution']['imports'].append({'context': 'specification', 'items': ['meta_artefact']})
        value['inputs'] = [{'context': 'specification', 'export': 'meta_artefact'}]
        self.write('execution/run_one.execution.yaml', value)
        self.validate()

    def test_duplicate_result_id(self):
        value = self.result()
        value['artifacts'] = ['another.txt']
        (self.root / 'results/another.txt').write_text('fixture')
        self.write('results/another.result.yaml', value)
        self.reject('E_RECORD')

    def test_no_unrecorded_execution_log(self):
        (self.root / 'execution/unrecorded.log').write_text('x')
        self.reject('E_RECORD')

    def test_no_unrecorded_result(self):
        (self.root / 'results/unaccepted.txt').write_text('x')
        self.reject('E_RECORD')

    def test_nonempty_marker(self):
        (self.root / 'execution/.gitkeep').write_text('not a marker')
        self.reject('E_RECORD')

    def test_result_source_requires_explicit_import(self):
        self.result()
        self.registry['contexts']['results']['imports'] = []
        self.reject('E_IMPORT')

    def test_duplicate_execution_id(self):
        value = self.execution()
        value['artifacts'] = []
        self.write('execution/duplicate.execution.yaml', value)
        self.reject('E_RECORD')

    def test_duplicate_artifact_claim(self):
        value = self.execution()
        value['id'] = 'another_run'
        self.write('execution/duplicate.execution.yaml', value)
        self.reject('E_ARTIFACT')

    def test_operation_reference_not_imported(self):
        value = self.execution()
        value['operation'] = {'context': 'specification', 'export': 'core_validation'}
        self.write('execution/run_one.execution.yaml', value)
        self.reject('E_IMPORT')

    def test_input_reference_not_imported(self):
        value = self.execution()
        value['inputs'] = [{'context': 'specification', 'export': 'meta_artefact'}]
        self.write('execution/run_one.execution.yaml', value)
        self.reject('E_IMPORT')

    def test_artifact_cannot_be_record(self):
        value = self.execution()
        value['artifacts'].append('run_one.execution.yaml')
        self.write('execution/run_one.execution.yaml', value)
        self.reject('E_ARTIFACT')


def registry_case(path, replacement, code='E_SCHEMA'):
    def test(self):
        current = self.registry
        for key in path[:-1]:
            current = current[key]
        current[path[-1]] = copy.deepcopy(replacement)
        self.reject(code)
    return test


REGISTRY_CASES = {
    'old_version': (['registry_version'], '1.0.0'),
    'false_isolation': (['contexts', 'execution', 'isolated'], False),
    'unknown_section': (['unknown'], {}),
    'unknown_rule': (['rules', 'unknown'], True),
    'weakened_policy': (['rules', 'no_symlinks'], False),
    'unsupported_context_field': (['contexts', 'execution', 'inherited'], True),
    'context_not_mapping': (['contexts', 'execution'], []),
    'contexts_not_mapping': (['contexts'], []),
    'root_item_not_mapping': (['root_items', 'execution'], []),
    'imports_not_list': (['contexts', 'execution', 'imports'], {}),
    'nonstring_import_id': (['contexts', 'execution', 'imports', 0, 'items'], [1]),
    'duplicate_import_items': (['contexts', 'execution', 'imports', 0, 'items'], ['filesystem_validation'] * 2),
    'nonstring_command_arg': (['validation', 'commands', 0, 'argv'], ['python3', 1]),
    'implicit_inheritance': (['scope', 'inheritance'], 'implicit'),
    'unknown_kind': (['contexts', 'execution', 'kind'], 'anything'),
    'context_parent_escape': (['contexts', 'execution', 'path'], '../escape', 'E_PATH'),
    'context_absolute': (['contexts', 'execution', 'path'], '/tmp', 'E_PATH'),
    'duplicate_context_path': (['contexts', 'execution', 'path'], 'operations', 'E_CONTEXT'),
    'wrong_context_kind': (['contexts', 'execution', 'kind'], 'results', 'E_CONTEXT'),
    'unknown_import_context': (['contexts', 'execution', 'imports', 0, 'context'], 'unknown', 'E_REFERENCE'),
    'private_git_import': (['contexts', 'execution', 'imports', 0, 'context'], 'repository', 'E_REFERENCE'),
    'unknown_export': (['contexts', 'execution', 'imports', 0, 'items'], ['unknown'], 'E_REFERENCE'),
    'unknown_root_owner': (['root_items', 'execution', 'context'], 'unknown', 'E_OWNER'),
    'root_file_wrong_owner': (['root_items', 'project-root-registry.yaml', 'context'], 'execution', 'E_OWNER'),
    'missing_export_file': (['contexts', 'operations', 'exports', 'missing'], 'missing.py', 'E_EXPORT'),
    'command_shell': (['validation', 'commands', 0, 'argv'], ['sh', '-c', 'echo wrong'], 'E_COMMAND'),
}
for name, case in REGISTRY_CASES.items():
    setattr(RegistryTests, 'test_' + name, registry_case(*case))


def illegal_path_case(value):
    def test(self):
        with self.assertRaises(checker.RegistryError):
            checker.local_path(value)
    return test


for index, value in enumerate(('../x', '/x', 'C:/x', 'a\\b', './x', 'a//b', '.', 'a/../b', 'a\x00b', 'a/ ', 'a.')):
    setattr(YAMLTests, f'test_bad_path_{index:02}', illegal_path_case(value))


def extension_case(name, directory=False):
    def test(self):
        path = self.root / 'operations' / name
        if directory:
            path.mkdir()
        else:
            path.write_text('x')
        self.reject('E_EXTENSION')
    return test


for index, name in enumerate(('probe.json', 'probe.JSON', 'probe.JsOn', 'probe.json.gz', 'probe.json.yaml', '.json', '.JSON.yaml')):
    setattr(FilesystemTests, f'test_forbidden_file_{index:02}', extension_case(name))
setattr(FilesystemTests, 'test_forbidden_directory', extension_case('cache.JSON', directory=True))


def execution_case(key, replacement, code):
    def test(self):
        value = self.execution()
        value[key] = replacement
        self.write('execution/run_one.execution.yaml', value)
        self.reject(code)
    return test


for name, key, value, code in (
    ('success_nonzero', 'exit_code', 1, 'E_EXECUTION'),
    ('bool_exit_code', 'exit_code', False, 'E_SCHEMA'),
    ('finish_before_start', 'finished_at', '2026-12-24T16:59:00Z', 'E_EXECUTION'),
    ('missing_timezone', 'started_at', '2026-12-24T17:00:00', 'E_SCHEMA'),
    ('bad_timestamp', 'started_at', 'not-a-date', 'E_SCHEMA'),
    ('missing_artifact', 'artifacts', ['missing.log'], 'E_ARTIFACT'),
    ('artifact_escape', 'artifacts', ['../project-root-registry.yaml'], 'E_PATH'),
):
    setattr(LifecycleTests, 'test_' + name, execution_case(key, value, code))


def result_case(name, mutate, code):
    def test(self):
        value = self.result()
        mutate(value)
        self.write('results/answer.result.yaml', value)
        self.reject(code)
    return test


for name, mutate, code in (
    ('missing_actor', lambda v: v['acceptance'].update(decided_by=None), 'E_RESULT'),
    ('pending_accepted', lambda v: v['acceptance'].update(decision='pending'), 'E_RESULT'),
    ('acceptance_before_completion', lambda v: v['acceptance'].update(decided_at='2026-12-24T17:00:30Z'), 'E_RESULT'),
    ('empty_criterion', lambda v: v['acceptance'].update(criterion=''), 'E_SCHEMA'),
    ('blank_criterion', lambda v: v['acceptance'].update(criterion='   '), 'E_SCHEMA'),
    ('blank_actor', lambda v: v['acceptance'].update(decided_by='   '), 'E_SCHEMA'),
    ('source_not_execution', lambda v: v.update(source_execution={'context': 'operations', 'export': 'filesystem_validation'}), 'E_IMPORT'),
):
    setattr(LifecycleTests, 'test_' + name, result_case(name, mutate, code))


if __name__ == '__main__':
    unittest.main()
