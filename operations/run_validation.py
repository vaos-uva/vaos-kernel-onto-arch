#!/usr/bin/env python3
"""Explicitly run the registered validation suite and optionally export Markdown.

Only run a trusted checkout: registry validation is not code authentication.
No registry is executed merely by loading it. No result is auto-accepted.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import math
import os
from pathlib import Path
import platform
import re
import shlex
import signal
import subprocess
import sys
import tempfile
import time

import check_root_registry as checker

MAX_LOG_BYTES = 24_000


@dataclass(frozen=True)
class Check:
    name: str
    cwd: Path
    argv: tuple[str, ...]


@dataclass(frozen=True)
class Outcome:
    check: Check
    returncode: int
    seconds: float
    output: str
    timed_out: bool = False


def collect_checks(registry, root):
    checker.validate(registry, root)
    checks = []
    for record in registry['validation']['commands']:
        checker.resolve_reference(registry, root, 'operations', record)
        # The schema/checker requires python3 followed by the exact exported
        # script path. Use the current interpreter, not an ambient PATH lookup.
        checks.append(Check(record['context'] + ':' + record['export'],
                            root / registry['contexts'][record['context']]['path'],
                            (sys.executable, *record['argv'][1:])))
    return checks


def run_check(check, timeout):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONUNBUFFERED='1')
    start = time.monotonic()
    timed_out = False
    with tempfile.TemporaryFile() as log:
        try:
            with subprocess.Popen(check.argv, cwd=check.cwd, env=env, stdout=log,
                                  stderr=subprocess.STDOUT, shell=False,
                                  start_new_session=True) as process:
                try:
                    code = process.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    timed_out = True
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.wait()
                    code = 124
                except BaseException:
                    # Do not leave a validation process group running after an
                    # interrupt; re-raise rather than reporting false success.
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.wait()
                    raise
        except OSError as error:
            return Outcome(check, 127, time.monotonic() - start, str(error))
        size = log.tell()
        log.seek(max(0, size - MAX_LOG_BYTES))
        output = log.read().decode('utf-8', errors='replace')
        if size > MAX_LOG_BYTES:
            output = '[earlier output truncated; showing final bytes]\n' + output
    return Outcome(check, code, time.monotonic() - start, output, timed_out)


def git_state(root):
    values = []
    for args in (['rev-parse', '--short', 'HEAD'], ['status', '--porcelain']):
        try:
            result = subprocess.run(['git', *args], cwd=root, text=True, capture_output=True,
                                    timeout=10, check=False)
        except (OSError, subprocess.TimeoutExpired):
            return 'unavailable', 'unknown'
        if result.returncode:
            return 'unavailable', 'unknown'
        values.append(result.stdout.strip())
    return values[0], 'modified' if values[1] else 'clean'


def fenced(text):
    fence = '`' * max(3, max((len(part) for part in re.findall(r'`+', text)), default=0) + 1)
    return [fence + 'text', text.rstrip(), fence, '']


def markdown(outcomes, revision, tree_state, started, preflight_error=None):
    passed = bool(outcomes) and not preflight_error and all(item.returncode == 0 for item in outcomes)
    lines = [
        '# Filesystem contexts — automated validation', '',
        '**Overall:** ' + ('PASS' if passed else 'FAIL'),
        f'**Source:** `{revision}`; working tree **{tree_state}** at validation start.',
        f'**Started (UTC):** {started}',
        f'**Environment:** Python {platform.python_version()}; {platform.system()}.', '',
        '## Outcome', '',
        'The runner explicitly executes the commands declared in the validated registry. '
        'The static registry checker itself remains read-only and never dispatches commands. '
        'Scientific artefacts are not changed, and outputs are not automatically accepted as results.', '',
    ]
    if preflight_error:
        lines.extend(['**Preflight failed; no suite commands executed.**', ''])
        lines.extend(fenced(str(preflight_error)))
    lines.extend(['## Checks', '', '| Check | Outcome | Seconds |', '|---|---|---:|'])
    for item in outcomes:
        status = 'TIMEOUT' if item.timed_out else ('PASS' if item.returncode == 0 else f'FAIL ({item.returncode})')
        lines.append(f'| `{item.check.name}` | {status} | {item.seconds:.3f} |')
    lines.extend(['', '## Captured evidence', ''])
    for item in outcomes:
        lines.extend([f'### {item.check.name}', '', 'Command: `' + shlex.join(item.check.argv) + '`', ''])
        lines.extend(fenced(item.output))
    lines.extend([
        '## Boundaries and follow-up', '',
        '- Namespace validation is not an OS sandbox, process security boundary or guarantee against concurrent changes.',
        '- Declared imports and simple inline Markdown file links are checked; arbitrary code dependencies are not scanned.',
        '- Process-group timeouts apply to these local POSIX validation commands, not to deployment or untrusted code execution.',
        '- The report is an external evidence export, not a lifecycle record or an accepted scientific result. No registry or source file is auto-edited.',
        '- CI is configured separately; this local report does not demonstrate a hosted CI run or protected-branch enforcement.',
        '- Semantic graph conversion, SHACL and OWL/SPARQL execution remain outside the demonstrated checks.',
        '- Next: verify remote Git-note availability and hosted CI; resolve failures with regression tests; then prepare a scientific evidence-to-claim outline.',
        '', 'Operational instructions and the maintained next-step plan are in `operations/README.md` and `operations/PLAN.md`.', '',
    ])
    return '\n'.join(lines)


def report_destination(path, root):
    path = Path(os.path.abspath(path))
    checker.require(path.suffix == '.md', 'E_REPORT', 'report must have a .md filename')
    checker.require(not path.is_symlink(), 'E_REPORT', 'report cannot replace a symlink')
    checker.require(not path.resolve().is_relative_to(root.resolve()), 'E_REPORT',
                    'write exported reports outside the isolated source project')
    checker.require(not path.exists() or path.is_file(), 'E_REPORT', 'report destination must be a regular file')
    return path


def write_report(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent,
                                         prefix='.validation-', delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(text)
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=checker.ROOT)
    parser.add_argument('--report', type=Path, help='explicit external Markdown export path; no report by default')
    parser.add_argument('--timeout', type=float, default=120, help='positive finite timeout per check, in seconds')
    args = parser.parse_args(argv)
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error('--timeout must be positive and finite')
    root = Path(os.path.abspath(args.root))
    destination = report_destination(args.report, root) if args.report else None
    started = datetime.now(timezone.utc).isoformat()
    outcomes, preflight_error = [], None
    revision, state = git_state(root)
    try:
        checker.inventory(root)
        registry = checker.load_yaml(root / 'project-root-registry.yaml')
        checks = collect_checks(registry, root)
    except (checker.RegistryError, OSError, UnicodeError) as error:
        preflight_error = str(error)
        checks = []
        print('Preflight FAIL: ' + preflight_error, file=sys.stderr)
    for check in checks:
        outcome = run_check(check, args.timeout)
        outcomes.append(outcome)
        print(f'{check.name}: ' + ('PASS' if outcome.returncode == 0 else f'FAIL ({outcome.returncode})'), flush=True)
        if outcome.returncode != 0:
            print(f'--- {check.name}: captured diagnostic output ---', flush=True)
            print(outcome.output.rstrip() or '(no captured output)', flush=True)
    if destination:
        write_report(destination, markdown(outcomes, revision, state, started, preflight_error))
        print('Report exported: ' + str(destination))
    return 0 if outcomes and not preflight_error and all(x.returncode == 0 for x in outcomes) else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (checker.RegistryError, OSError) as error:
        print('FAILED: ' + str(error), file=sys.stderr)
        sys.exit(1)
