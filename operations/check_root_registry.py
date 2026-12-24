#!/usr/bin/env python3
"""Validate static filesystem contexts; never execute registry commands.

The checker and its adjacent schema are the trusted implementation. Validation
requires a quiescent tree: it is not an OS sandbox or a race-safe access broker.
"""
from __future__ import annotations

import argparse
import copy
from datetime import datetime
from functools import lru_cache
import math
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import unicodedata
import unittest
from urllib.parse import unquote, urlsplit

import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).absolute().parent.parent
SCHEMA = Path(__file__).absolute().parent / 'filesystem-contexts.schema.yaml'
MAX_BYTES, MAX_TOKENS, MAX_DEPTH = 1_048_576, 100_000, 64
MAX_TREE_ENTRIES, MAX_TREE_DEPTH = 50_000, 64


class RegistryError(ValueError):
    """A controlled validation failure with a stable diagnostic code."""


def require(condition, code, message):
    if not condition:
        raise RegistryError(f'{code}: {message}')


class StrictLoader(yaml.SafeLoader):
    """Safe YAML with JSON-like implicit scalars, not YAML 1.1 coercions."""


StrictLoader.yaml_implicit_resolvers = copy.deepcopy(yaml.SafeLoader.yaml_implicit_resolvers)
for first, entries in StrictLoader.yaml_implicit_resolvers.items():
    StrictLoader.yaml_implicit_resolvers[first] = [
        (tag, regex) for tag, regex in entries
        if tag not in {'tag:yaml.org,2002:bool', 'tag:yaml.org,2002:timestamp',
                       'tag:yaml.org,2002:int', 'tag:yaml.org,2002:float'}]
StrictLoader.add_implicit_resolver('tag:yaml.org,2002:bool', re.compile(r'^(?:true|false)$'), list('tf'))
StrictLoader.add_implicit_resolver('tag:yaml.org,2002:int', re.compile(r'^-?(?:0|[1-9][0-9]*)$'), list('-0123456789'))
StrictLoader.add_implicit_resolver('tag:yaml.org,2002:float', re.compile(
    r'^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+(?:[eE][+-]?[0-9]+)?|[eE][+-]?[0-9]+)$'), list('-0123456789'))


def unique_mapping(loader, node):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=True)
        require(isinstance(key, str), 'E_YAML_KEY', 'mapping keys must be strings')
        require(key not in result, 'E_YAML_DUPLICATE', f'duplicate key {key!r}')
        result[key] = loader.construct_object(value_node, deep=True)
    return result


StrictLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def parse_yaml(text, source='<memory>'):
    require(len(text.encode('utf-8')) <= MAX_BYTES, 'E_YAML_LIMIT', f'{source}: file exceeds byte limit')
    depth = 0
    try:
        for count, token in enumerate(yaml.scan(text), start=1):
            require(count <= MAX_TOKENS, 'E_YAML_LIMIT', f'{source}: too many tokens')
            require(not isinstance(token, (yaml.tokens.AliasToken, yaml.tokens.AnchorToken,
                                           yaml.tokens.TagToken)), 'E_YAML_FEATURE',
                    f'{source}: anchors, aliases and explicit tags are forbidden')
            if isinstance(token, (yaml.tokens.BlockMappingStartToken, yaml.tokens.BlockSequenceStartToken,
                                  yaml.tokens.FlowMappingStartToken, yaml.tokens.FlowSequenceStartToken)):
                depth += 1
                require(depth <= MAX_DEPTH, 'E_YAML_LIMIT', f'{source}: nesting limit exceeded')
            elif isinstance(token, (yaml.tokens.BlockEndToken, yaml.tokens.FlowMappingEndToken,
                                    yaml.tokens.FlowSequenceEndToken)):
                depth -= 1
        value = yaml.load(text, Loader=StrictLoader)
    except (yaml.YAMLError, RecursionError, ValueError) as error:
        if isinstance(error, RegistryError):
            raise
        raise RegistryError(f'E_YAML: {source}: {error}') from error
    def check(item):
        if isinstance(item, dict):
            for child in item.values():
                check(child)
        elif isinstance(item, list):
            for child in item:
                check(child)
        else:
            require(item is None or isinstance(item, (str, bool, int, float)), 'E_YAML_TYPE', source)
            if isinstance(item, float):
                require(math.isfinite(item), 'E_YAML_NUMBER', 'non-finite number')
    check(value)
    return value


def load_yaml(path):
    try:
        require(path.stat().st_size <= MAX_BYTES, 'E_YAML_LIMIT', f'{path.name}: file exceeds byte limit')
        return parse_yaml(path.read_text(encoding='utf-8'), path.name)
    except (OSError, UnicodeError) as error:
        raise RegistryError(f'E_READ: {path}: {error}') from error


@lru_cache(maxsize=3)
def contract(name):
    schema = load_yaml(SCHEMA)
    def local_refs(item):
        if isinstance(item, dict):
            if '$ref' in item:
                require(item['$ref'].startswith('#/'), 'E_SCHEMA_REFERENCE', 'external schema references forbidden')
            for child in item.values():
                local_refs(child)
        elif isinstance(item, list):
            for child in item:
                local_refs(child)
    local_refs(schema)
    Draft202012Validator.check_schema(schema)
    selected = {'$schema': schema['$schema'], '$defs': schema['$defs'], '$ref': '#/$defs/' + name}
    formats = FormatChecker()
    require('date-time' in formats.checkers, 'E_DEPENDENCY', 'RFC 3339 format support is required')
    return Draft202012Validator(selected, format_checker=formats)


def shape(value, name, source):
    error = next(contract(name).iter_errors(value), None)
    if error is not None:
        location = '/'.join(map(str, error.absolute_path)) or '<root>'
        raise RegistryError(f'E_SCHEMA: {source}/{location}: {error.message}')


def local_path(value, allow_root=False):
    require(isinstance(value, str) and value, 'E_PATH', 'nonempty string required')
    if value == '.' and allow_root:
        return PurePosixPath('.')
    require(not any(ord(c) < 32 or ord(c) == 127 for c in value), 'E_PATH', 'control character')
    require('\\' not in value and ':' not in value, 'E_PATH', 'non-POSIX or drive path')
    path = PurePosixPath(value)
    require(not path.is_absolute() and '..' not in path.parts, 'E_PATH', 'absolute path or parent escape')
    require(path.parts and str(path) == value and value != '.', 'E_PATH', 'noncanonical path')
    require(all(p == p.strip() and not p.endswith('.') for p in path.parts), 'E_PATH', 'ambiguous path component')
    require(unicodedata.normalize('NFC', value) == value, 'E_PATH', 'path must use Unicode NFC')
    return path


def inventory(root):
    """lstat/scandir only; repository internals are opaque and never traversed."""
    require(root.is_dir() and not root.is_symlink(), 'E_ROOT', 'root must be an existing nonsymlink directory')
    files = set()
    pending, count = [(root, 0)], 0
    while pending:
        directory, depth = pending.pop()
        require(depth <= MAX_TREE_DEPTH, 'E_TREE_LIMIT', 'directory depth exceeded')
        seen = set()
        with os.scandir(directory) as entries:
            for entry in entries:
                count += 1
                require(count <= MAX_TREE_ENTRIES, 'E_TREE_LIMIT', 'filesystem entry limit exceeded')
                path = Path(entry.path)
                relative = path.relative_to(root).as_posix()
                local_path(relative)
                folded = entry.name.casefold()
                require(folded not in seen, 'E_COLLISION', f'case-insensitive name collision: {relative}')
                seen.add(folded)
                info = entry.stat(follow_symlinks=False)
                require(not stat.S_ISLNK(info.st_mode), 'E_SYMLINK', relative)
                if relative == '.git':
                    require(stat.S_ISDIR(info.st_mode), 'E_GIT', '.git must be a directory, not a pointer file')
                    continue
                require(re.search(r'(?i)(?:^|\.)json(?:\.|$)', entry.name) is None, 'E_EXTENSION', relative)
                if stat.S_ISDIR(info.st_mode):
                    pending.append((path, depth + 1))
                else:
                    require(stat.S_ISREG(info.st_mode), 'E_SPECIAL_FILE', relative)
                    require(info.st_nlink == 1, 'E_HARDLINK', relative)
                    files.add(path)
    return files


def owner(registry, relative):
    path = local_path(relative)
    first = path.parts[0]
    for cid, context in registry['contexts'].items():
        if context['path'] != '.' and context['path'] == first:
            return cid
    require(len(path.parts) == 1, 'E_OWNER', relative)
    return 'root'


def resolve_reference(registry, root, source, reference):
    """Return a local export only if the source has explicitly imported it."""
    target, identifier = reference['context'], reference['export']
    contexts = registry['contexts']
    require(source in contexts and target in contexts, 'E_REFERENCE', 'unknown source or target context')
    require(target != 'repository', 'E_REFERENCE', 'repository metadata is private')
    require(identifier in contexts[target]['exports'], 'E_REFERENCE', f'{target}:{identifier} is not exported')
    permitted = source == target or any(
        record['context'] == target and identifier in record['items'] for record in contexts[source]['imports'])
    require(permitted, 'E_IMPORT', f'{source} has not imported {target}:{identifier}')
    return root / contexts[target]['path'] / contexts[target]['exports'][identifier]


def check_contexts(registry, root, files):
    contexts, items = registry['contexts'], registry['root_items']
    require(set(contexts) >= {'root', 'specification', 'operations', 'execution', 'results', 'repository'},
            'E_CONTEXT', 'required contexts missing')
    paths = {}
    kind_owners = {'filesystem_root': 'root', 'specification': 'specification',
                   'operations': 'operations', 'execution': 'execution',
                   'results': 'results', 'repository_metadata': 'repository'}
    for cid, context in contexts.items():
        if context['kind'] != 'support':
            require(kind_owners[context['kind']] == cid, 'E_CONTEXT', 'reserved context kind has another owner')
        path = local_path(context['path'], allow_root=cid == 'root')
        require(cid == 'root' or len(path.parts) == 1, 'E_CONTEXT', 'contexts must be immediate root directories')
        require(str(path) not in paths, 'E_CONTEXT', 'duplicate context path')
        paths[str(path)] = cid
        require((root / path).is_dir(), 'E_CONTEXT', f'missing context directory: {path}')
    require(contexts['root']['path'] == '.' and contexts['root']['kind'] == 'filesystem_root', 'E_CONTEXT', 'invalid root context')
    for cid in ('specification', 'operations', 'execution', 'results'):
        require(contexts[cid]['kind'] == cid, 'E_CONTEXT', f'wrong kind for {cid}')
    repo = contexts['repository']
    require(repo['path'] == '.git' and repo['kind'] == 'repository_metadata', 'E_GIT', 'invalid repository context')
    require(not repo['imports'] and not repo['exports'], 'E_GIT', 'Git imports/exports forbidden')
    require(set(items) == {p.name for p in root.iterdir()}, 'E_ROOT_ITEMS', 'root items differ from filesystem')
    for name, item in items.items():
        path = local_path(name)
        require(len(path.parts) == 1, 'E_ROOT_ITEMS', 'root item is not immediate')
        require(item['context'] in contexts, 'E_OWNER', f'unknown owner for {name}')
        if item['kind'] == 'directory':
            require((root / path).is_dir() and paths.get(name) == item['context'], 'E_OWNER', name)
        else:
            require(root / path in files and item['context'] == 'root', 'E_OWNER', name)
    require(set(paths) - {'.'} == {n for n, i in items.items() if i['kind'] == 'directory'}, 'E_CONTEXT', 'directory/context mismatch')
    for cid, context in contexts.items():
        seen = set()
        for identifier, value in context['exports'].items():
            path = local_path(value)
            target = root / context['path'] / path
            require(target in files, 'E_EXPORT', f'missing regular exported file: {cid}:{identifier}')
            require(owner(registry, target.relative_to(root).as_posix()) == cid, 'E_EXPORT', 'export crosses an ownership boundary')
            require(str(path) not in seen, 'E_EXPORT', 'duplicate export target')
            seen.add(str(path))
        seen.clear()
        for imported in context['imports']:
            require(imported['context'] != cid, 'E_IMPORT', 'self-import is unnecessary and forbidden')
            for identifier in imported['items']:
                pair = (imported['context'], identifier)
                require(pair not in seen, 'E_IMPORT', 'duplicate imported reference')
                seen.add(pair)
                resolve_reference(registry, root, cid, {'context': pair[0], 'export': pair[1]})
    for command in registry['validation']['commands']:
        target = resolve_reference(registry, root, 'operations', command)
        context = contexts[command['context']]
        require(command['argv'][:2] == ['python3', context['exports'][command['export']]],
                'E_COMMAND', 'command/export mismatch or unsupported interpreter')
        require(target.suffix == '.py', 'E_COMMAND', 'operation must be a Python script')


def check_links(registry, root, files):
    """Check simple inline Markdown file links, not arbitrary code dependencies."""
    count = 0
    for path in sorted(files):
        if path.suffix.lower() != '.md':
            continue
        source = owner(registry, path.relative_to(root).as_posix())
        text = re.sub(r'^```[^\n]*\n.*?^```\s*$', '', path.read_text(encoding='utf-8'), flags=re.M | re.S)
        for raw in re.findall(r'\]\(([^)]+)\)', text):
            url = urlsplit(raw.strip().strip('<>'))
            if url.scheme in ('http', 'https', 'mailto'):
                continue
            require(not url.scheme and not url.netloc and not url.query, 'E_LINK', 'unsupported link form')
            if not url.path:
                continue
            decoded = unquote(url.path)
            require(not PurePosixPath(decoded).is_absolute() and '\\' not in decoded, 'E_LINK', 'absolute or non-POSIX link')
            target = Path(os.path.abspath(path.parent / decoded))
            require(target.is_relative_to(root), 'E_LINK', 'link escapes project root')
            require(target in files, 'E_LINK', f'missing linked file: {raw}')
            target_owner = owner(registry, target.relative_to(root).as_posix())
            if target_owner != source:
                exports = registry['contexts'][target_owner]['exports']
                name = next((key for key, value in exports.items()
                             if root / registry['contexts'][target_owner]['path'] / value == target), None)
                require(name is not None, 'E_LINK', f'cross-context target is not exported: {raw}')
                resolve_reference(registry, root, source, {'context': target_owner, 'export': name})
            count += 1
    return count


def timestamp(value):
    if value is None:
        return None
    # RFC 3339 permits lowercase t/z; JSON Schema's format checker accepts them.
    normalized = value[:-1] + '+00:00' if value.endswith(('Z', 'z')) else value
    return datetime.fromisoformat(normalized)


def check_records(registry, root, files):
    records, execution_count, result_count = {}, 0, 0
    for cid, suffix, kind in (('execution', '.execution.yaml', 'execution_record'),
                              ('results', '.result.yaml', 'result_record')):
        context_files = {p for p in files if owner(registry, p.relative_to(root).as_posix()) == cid}
        claimed, ids = set(), set()
        for path in sorted(context_files):
            if not path.name.endswith(suffix):
                continue
            value = load_yaml(path)
            shape(value, kind, path.relative_to(root).as_posix())
            require(value['id'] not in ids, 'E_RECORD', f'duplicate {cid} record id')
            ids.add(value['id'])
            artifacts = []
            for name in value['artifacts']:
                relative = local_path(name)
                target = root / registry['contexts'][cid]['path'] / relative
                require(target in context_files and target != path and target.name != '.gitkeep', 'E_ARTIFACT', name)
                require(not target.name.endswith(('.execution.yaml', '.result.yaml')), 'E_ARTIFACT', 'record is not an output artifact')
                require(target not in claimed, 'E_ARTIFACT', 'artifact claimed by multiple records')
                claimed.add(target)
                artifacts.append(target)
            records[path] = (cid, value, artifacts)
        markers = {p for p in context_files if p.name == '.gitkeep'}
        require(all(p.stat().st_size == 0 for p in markers), 'E_RECORD', 'directory markers must be empty')
        require(context_files == claimed | markers | set(records).intersection(context_files),
                'E_RECORD', f'unregistered artifacts or wrong record suffix in {cid}')
    defined_operations = {(c['context'], c['export']) for c in registry['validation']['commands']}
    for path, (cid, value, _) in records.items():
        if cid == 'execution':
            execution_count += 1
            operation = value['operation']
            resolve_reference(registry, root, cid, operation)
            require((operation['context'], operation['export']) in defined_operations, 'E_EXECUTION', 'operation is not defined')
            for reference in value['inputs']:
                resolve_reference(registry, root, cid, reference)
            started, finished, code = timestamp(value['started_at']), timestamp(value['finished_at']), value['exit_code']
            state = value['state']
            if state == 'planned':
                require(started is None and finished is None and code is None and not value['artifacts'], 'E_EXECUTION', 'planned execution has run state')
            elif state == 'running':
                require(started is not None and finished is None and code is None, 'E_EXECUTION', 'invalid running state')
            else:
                require(finished is not None, 'E_EXECUTION', 'terminal execution has no finish time')
                if state in ('succeeded', 'failed'):
                    require(started is not None and code is not None, 'E_EXECUTION', 'completed execution lacks start or exit code')
                    require((code == 0) == (state == 'succeeded'), 'E_EXECUTION', 'state/exit-code mismatch')
            require(started is None or finished is None or finished >= started, 'E_EXECUTION', 'finish precedes start')
        else:
            result_count += 1
            source = resolve_reference(registry, root, cid, value['source_execution'])
            require(source in records and records[source][0] == 'execution', 'E_RESULT', 'source is not an execution record')
            decision = value['acceptance']
            if value['state'] == 'candidate':
                require(decision['decision'] == 'pending' and decision['decided_at'] is None and decision['decided_by'] is None,
                        'E_RESULT', 'candidate must have a pending decision')
            else:
                require(decision['decision'] == value['state'] and decision['decided_at'] is not None and decision['decided_by'] is not None,
                        'E_RESULT', 'terminal result lacks a matching explicit acceptance decision')
                if value['state'] == 'accepted':
                    execution = records[source][1]
                    require(execution['state'] == 'succeeded', 'E_RESULT', 'accepted result requires a succeeded execution')
                    require(timestamp(decision['decided_at']) >= timestamp(execution['finished_at']),
                            'E_RESULT', 'acceptance precedes source execution completion')
    return execution_count, result_count


def validate(registry, root):
    root = Path(os.path.abspath(root))
    shape(registry, 'registry', 'project-root-registry.yaml')
    files = inventory(root)
    check_contexts(registry, root, files)
    links = check_links(registry, root, files)
    executions, results = check_records(registry, root, files)
    return {'contexts': len(registry['contexts']), 'exports': sum(len(c['exports']) for c in registry['contexts'].values()),
            'files': len(files), 'links': links, 'executions': executions, 'results': results}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT, help='project root; default is independent of the working directory')
    parser.add_argument('--self-test', action='store_true', help='run independent temporary-filesystem unit tests')
    args = parser.parse_args(argv)
    root = Path(os.path.abspath(args.root))
    # Check tree types before reading a possibly symlinked registry.
    inventory(root)
    report = validate(load_yaml(root / 'project-root-registry.yaml'), root)
    print('Filesystem contexts PASS: ' + ', '.join(f'{key}={value}' for key, value in report.items()) + '.', flush=True)
    if args.self_test:
        suite = unittest.defaultTestLoader.discover(str(SCHEMA.parent), pattern='test_root_registry.py')
        result = unittest.TextTestRunner(verbosity=1).run(suite)
        if not result.wasSuccessful():
            return 1
    print('Read-only validation; commands not executed. Namespace checks are not an OS sandbox or scientific certification.')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (RegistryError, OSError, UnicodeError) as error:
        print('FAILED: ' + str(error), file=sys.stderr)
        sys.exit(1)
