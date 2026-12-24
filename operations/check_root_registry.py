#!/usr/bin/env python3
"""Check filesystem ownership and declared references; do not execute registered commands.

This is not a sandbox, source-code dependency scanner, or validator of future
execution/result record contents. Lifecycle requirements remain declarations.
"""
from pathlib import Path, PurePosixPath
import argparse
import copy
import re
import sys
import yaml

ROOT = Path(__file__).resolve().parent.parent


class RegistryError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise RegistryError(message)


class UniqueLoader(yaml.SafeLoader):
    pass


def unique_mapping(loader, node):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=True)
        require(isinstance(key, str), 'mapping keys must be strings')
        require(key not in result, 'duplicate YAML key: ' + key)
        result[key] = loader.construct_object(value_node, deep=True)
    return result


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def local_path(value, allow_root=False):
    require(isinstance(value, str) and value, 'path must be a nonempty string')
    if value == '.' and allow_root:
        return PurePosixPath('.')
    require('\\' not in value and ':' not in value, 'non-POSIX or drive path')
    path = PurePosixPath(value)
    require(not path.is_absolute() and '..' not in path.parts, 'path escapes context')
    require(path.parts and str(path) == value and value != '.', 'noncanonical local path')
    return path


def validate(registry, root):
    require(isinstance(registry, dict), 'registry must be a mapping')
    sections = {'registry_version', 'project', 'concern', 'status', 'scope', 'keywords', 'defs',
                'enums', 'rules', 'root_items', 'contexts', 'lifecycle', 'validation'}
    require(set(registry) == sections, 'missing or unknown registry section')
    require(registry['registry_version'] == '1.0.0', 'unsupported registry version')
    require(registry['concern'] == 'filesystem_contexts', 'not a filesystem registry')
    for section in sections - {'registry_version', 'project', 'concern', 'status'}:
        require(isinstance(registry[section], dict), 'section is not a mapping: ' + section)
    contexts = registry['contexts']
    items = registry['root_items']
    require(set(contexts) >= {'root', 'operations', 'execution', 'results', 'repository'},
            'required isolated contexts missing')
    expected_enums = {
        'item_kind': ['file', 'directory'],
        'context_kind': ['filesystem_root', 'specification', 'operations', 'execution', 'results', 'repository_metadata'],
        'execution_state': ['planned', 'running', 'succeeded', 'failed', 'cancelled'],
        'result_state': ['candidate', 'accepted', 'rejected'],
    }
    require(registry['enums'] == expected_enums, 'unsupported enum declarations')
    require(registry['scope']['root'] == '.' and registry['scope']['owner_context'] == 'root', 'wrong root scope')
    require(registry['scope']['inheritance'] == 'none', 'implicit inheritance forbidden')
    paths = {}
    for cid, context in contexts.items():
        require(re.fullmatch(r'[a-z][a-z0-9_]*', cid) is not None, 'invalid context id')
        require(set(context) == {'path', 'kind', 'isolated', 'exports', 'imports'}, 'context fields differ')
        path = local_path(context['path'], allow_root=cid == 'root')
        require(str(path) not in paths, 'duplicate context path')
        paths[str(path)] = cid
        require(cid == 'root' or len(path.parts) == 1, 'context must be an immediate root directory')
        require(context['isolated'] is True, 'context is not isolated')
        require(context['kind'] in expected_enums['context_kind'], 'unknown context kind')
        require((root / path).is_dir() and not (root / path).is_symlink(), 'missing or symlinked context')
        require(isinstance(context['exports'], dict) and isinstance(context['imports'], list), 'invalid reference declarations')
    require(contexts['root']['path'] == '.' and contexts['root']['kind'] == 'filesystem_root', 'invalid root context')
    for cid in ('operations', 'execution', 'results'):
        require(contexts[cid]['kind'] == cid, 'lifecycle context kinds must stay distinct')
    require(contexts['repository']['path'] == '.git' and contexts['repository']['kind'] == 'repository_metadata', 'invalid Git context')
    require(not contexts['repository']['exports'] and not contexts['repository']['imports'], 'Git is internal')
    require(set(items) == {p.name for p in root.iterdir()}, 'root items differ from filesystem')
    for name, item in items.items():
        path = local_path(name)
        require(len(path.parts) == 1, 'root item is not immediate')
        require(set(item) == {'kind', 'context', 'role'}, 'root item fields differ')
        require(item['kind'] in expected_enums['item_kind'], 'unknown root item kind')
        require(item['context'] in contexts, 'unknown root item owner')
        require(isinstance(item['role'], str) and item['role'], 'missing item role')
        target = root / path
        require(not target.is_symlink(), 'symlinked root item')
        if item['kind'] == 'directory':
            require(target.is_dir() and paths.get(name) == item['context'], 'directory context ownership differs')
        else:
            require(target.is_file() and item['context'] == 'root', 'root file must belong to root')
    require(set(paths) - {'.'} == {name for name, item in items.items() if item['kind'] == 'directory'}, 'unregistered directory context')
    for cid, context in contexts.items():
        exported_paths = set()
        for identifier, value in context['exports'].items():
            require(re.fullmatch(r'[a-z][a-z0-9_]*', identifier) is not None, 'invalid export id')
            relative = local_path(value)
            require(str(relative) not in exported_paths, 'duplicate export target')
            exported_paths.add(str(relative))
            require(cid != 'root' or len(relative.parts) == 1, 'root cannot export a child context file')
            require((root / context['path'] / relative).is_file(), 'missing export file')
        seen = set()
        for imported in context['imports']:
            require(isinstance(imported, dict) and set(imported) == {'context', 'items'}, 'invalid import record')
            target = imported['context']
            require(target in contexts and target not in (cid, 'repository'), 'invalid imported context')
            require(isinstance(imported['items'], list) and imported['items'], 'empty import')
            for identifier in imported['items']:
                require(identifier in contexts[target]['exports'], 'imported item not exported')
                pair = (target, identifier)
                require(pair not in seen, 'duplicate import')
                seen.add(pair)
    commands = registry['validation']['commands']
    require(isinstance(commands, list) and commands, 'missing validation operations')
    for command in commands:
        require(set(command) == {'context', 'export', 'argv'}, 'command fields differ')
        cid = command['context']
        require(cid in contexts and cid != 'repository', 'invalid command context')
        require(command['export'] in contexts[cid]['exports'], 'command is not exported')
        argv = command['argv']
        require(isinstance(argv, list) and len(argv) >= 2 and all(isinstance(x, str) for x in argv), 'invalid argv')
        require(argv[0] == 'python3' and argv[1] == contexts[cid]['exports'][command['export']], 'command/export mismatch')
    def walk(directory):
        for path in directory.iterdir():
            if path == root / '.git':
                continue
            require(not path.is_symlink(), 'symlink in delivered tree')
            require(re.search(r'(?i)(?:^|\.)json(?:\.|$)', path.name) is None, 'prohibited .json filename component')
            if path.is_dir():
                walk(path)
    walk(root)
    return len(contexts), sum(len(c['exports']) for c in contexts.values())


def self_test(registry, root):
    mutations = [
        lambda r: r['root_items'].pop('operations'),
        lambda r: r['contexts']['execution'].update(isolated=False),
        lambda r: r['contexts']['execution'].update(path='../escape'),
        lambda r: r['contexts']['execution'].update(path='/tmp'),
        lambda r: r['contexts']['execution'].update(path='operations'),
        lambda r: r['contexts']['execution'].update(kind='results'),
        lambda r: r['contexts']['operations']['imports'][0].update(context='unknown'),
        lambda r: r['contexts']['operations']['imports'][0].update(items=['unknown']),
        lambda r: r['contexts']['operations']['imports'][0].update(context='repository'),
        lambda r: r['contexts']['root']['exports'].update(leak='formal-specification/m2.meta.yaml'),
        lambda r: r['contexts']['operations']['exports'].update(leak='../project-root-registry.yaml'),
        lambda r: r['contexts']['operations']['exports'].update(missing='absent.py'),
        lambda r: r['root_items']['project-root-registry.yaml'].update(context='execution'),
        lambda r: r['validation']['commands'][0].update(argv=['sh', '-c', 'echo wrong']),
        lambda r: r['scope'].update(inheritance='implicit'),
    ]
    for mutate in mutations:
        bad = copy.deepcopy(registry)
        mutate(bad)
        try:
            validate(bad, root)
        except RegistryError:
            pass
        else:
            raise RegistryError('invalid mutation accepted')
    try:
        yaml.load('key: one\nkey: two\n', Loader=UniqueLoader)
    except RegistryError:
        pass
    else:
        raise RegistryError('duplicate YAML keys accepted')
    return len(mutations) + 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    registry = yaml.load((ROOT / 'project-root-registry.yaml').read_text(encoding='utf-8'), Loader=UniqueLoader)
    contexts, exports = validate(registry, ROOT)
    print(f'Filesystem registry PASS: {contexts} isolated contexts, {exports} named exports; exact root ownership and declared imports checked.')
    if args.self_test:
        print(f'Registry negative tests PASS: {self_test(registry, ROOT)} invalid cases rejected.')
    print('No registered command executed; no sandbox, source-dependency, execution-record or accepted-result certification claimed.')


if __name__ == '__main__':
    try:
        main()
    except (RegistryError, KeyError, TypeError, OSError, yaml.YAMLError) as error:
        print('FAILED: ' + str(error), file=sys.stderr)
        sys.exit(1)
