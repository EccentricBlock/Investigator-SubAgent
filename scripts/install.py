#!/usr/bin/env python3
"""Project-local Investigator installer. No external dependencies or settings edits."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile

BASE = Path(__file__).resolve().parent.parent
VERSION = '1.1.2'
MODEL = 'claude-haiku-5-5'
MCP = ('list_projects', 'index_status', 'check_index_coverage', 'search_graph',
       'search_code', 'trace_path', 'get_code_snippet', 'get_file_outline',
       'get_graph_schema', 'get_architecture', 'query_graph', 'detect_changes', 'compare_graphs')
FILES = {'.claude/agents/investigator.md': 'investigator.md',
         '.claude/rules/investigator-delegation.md': 'delegation.md',
         '.claude/skills/investigate-codebase/SKILL.md': 'runtime-skill.md',
         '.claude/skills/investigate/SKILL.md': 'runtime-skill.md',
         '.claude/investigator/corpus.py': 'corpus.py'}
V110_FILES = frozenset(FILES) - {'.claude/investigator/corpus.py'}
PREVIOUS_FILES = V110_FILES - {'.claude/skills/investigate/SKILL.md'}
VERSION_FILES = {'1.0.0': PREVIOUS_FILES, '1.1.0': V110_FILES, '1.1.1': frozenset(FILES), VERSION: frozenset(FILES)}
STATE = '.claude/investigator-install.json'
LEGACY = ('.claude/agents/explore.md', '.claude/rules/explore-delegation.md',
          '.claude/skills/explore-codebase/SKILL.md')


# Only these two provider-neutral directory aliases are supported. All other
# path components, including the alias targets, must be physical directories.
ALIASES = {'.claude/agents': '.agents/agents', '.claude/skills': '.agents/skills'}
PHYSICAL_LAYOUT = {p: p for p in ALIASES}


def resolve_path(root, relative, directory=False):
    """Resolve supported aliases without following arbitrary symbolic links."""
    path = root
    parts = Path(relative).parts
    if not parts or Path(relative).is_absolute() or '..' in parts:
        raise ValueError('Unsafe relative path')
    for i, part in enumerate(parts):
        path = path / part
        is_dir = directory or i < len(parts) - 1
        try:
            st = path.lstat()
        except FileNotFoundError:
            continue
        if is_dir:
            if stat.S_ISLNK(st.st_mode):
                target = ALIASES.get('/'.join(parts[:i + 1]))
                if target is None:
                    raise ValueError(f'Unsafe directory: {path}')
                expected = root / target
                # Reject traversal, chains, external targets and broken aliases.
                # Accept the exact conventional relative link or absolute path.
                if os.readlink(path) not in (os.path.relpath(expected, path.parent), str(expected)):
                    raise ValueError(f'Unsupported directory alias: {path}; expected {expected}')
                for component in (expected.parent, expected):
                    try:
                        target_stat = component.lstat()
                    except FileNotFoundError as exc:
                        raise ValueError(f'Broken directory alias: {path}') from exc
                    if not stat.S_ISDIR(target_stat.st_mode):
                        raise ValueError(f'Unsafe alias target: {component}')
                path = expected
            elif not stat.S_ISDIR(st.st_mode):
                raise ValueError(f'Unsafe directory: {path}')
        elif not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            raise ValueError(f'Unsafe file: {path}')
    return path


def safe(root, relative):
    return resolve_path(root, relative)


def layout(root):
    return {p: resolve_path(root, p, directory=True).relative_to(root).as_posix()
            for p in ALIASES}


def read(root, rel):
    path = safe(root, rel)
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate JSON key: {key}')
        result[key] = value
    return result


def state(root):
    raw = read(root, STATE)
    if raw is None:
        return None, None
    obj = json.loads(raw, object_pairs_hook=unique)
    if (not isinstance(obj, dict) or type(obj.get('schema')) is not int
            or obj['schema'] not in (1, 2)
            or set(obj) != ({'schema', 'version', 'config', 'files', 'layout'} if obj['schema'] == 2
                            else {'schema', 'version', 'config', 'files'})
            or not isinstance(obj['version'], str) or obj['version'] not in VERSION_FILES or not isinstance(obj['files'], dict)
            or set(obj['files']) != VERSION_FILES[obj['version']]
            or any(not isinstance(v, str) or not re.fullmatch('[0-9a-f]{64}', v)
                   for v in obj['files'].values())):
        raise ValueError('Invalid or unsupported ownership manifest; reconcile manually')
    if (obj['version'] == VERSION) != (obj['schema'] == 2):
        raise ValueError('Manifest schema does not match release')
    recorded_layout = obj.get('layout', PHYSICAL_LAYOUT)
    if recorded_layout != layout(root):
        raise ValueError('Managed directory layout changed; restore original layout before proceeding')
    config = obj['config']
    if not isinstance(config, dict) or set(config) != {'server', 'turns', 'tools'}:
        raise ValueError('Invalid manifest config')
    validate(config)
    if obj['version'] == VERSION and obj['files'] != {p: digest(v) for p, v in render(config).items()}:
        raise ValueError('Manifest does not match current release configuration')
    return raw, obj


def validate(config):
    server, turns, tools = config['server'], config['turns'], config['tools']
    if not isinstance(server, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,99}', server) or '__' in server:
        raise ValueError('Invalid MCP registration name (simple exact names only)')
    if type(turns) is not int or not 1 <= turns <= 100:
        raise ValueError('Turns must be between 1 and 100')
    if (not isinstance(tools, list) or any(not isinstance(t, str) or t not in MCP for t in tools)
            or len(set(tools)) != len(tools)):
        raise ValueError('MCP tools must be unique members of the fixed read-query allowlist')


def names(config):
    return [f'mcp__{config["server"]}__{t}' for t in config['tools']]


def render(config):
    validate(config)
    result = {}
    for rel, template in FILES.items():
        content = (BASE / 'templates' / template).read_text(encoding='utf-8')
        if template == 'investigator.md':
            content = (content.replace('@MODEL@', MODEL).replace('@TURNS@', str(config['turns']))
                       .replace('@TOOLS@', ', '.join(['Read', 'Grep', 'Glob'] + names(config))))
        if template == 'runtime-skill.md':
            content = content.replace('@SKILL_NAME@', Path(rel).parent.name)
        result[rel] = content.encode('utf-8')
    return result


def manifest(root, config, desired):
    return (json.dumps({'schema': 2, 'version': VERSION, 'config': config, 'layout': layout(root),
                        'files': {p: digest(v) for p, v in desired.items()}},
                       indent=2, sort_keys=True) + '\n').encode()


def conflicts(root):
    # Old release was unused; never delete unknown legacy configuration.
    for rel in LEGACY:
        # A custom built-in Explore definition alone may be intentional.
        if rel != LEGACY[0] and read(root, rel) is not None:
            raise ValueError(f'Legacy Explore configuration present: {rel}; reconcile manually')
    agents = resolve_path(root, '.claude/agents', directory=True)
    if agents.is_dir():
        for folder, dirs, files in os.walk(agents, followlinks=False):
            for dirname in dirs:
                if (Path(folder) / dirname).is_symlink():
                    raise ValueError('Cannot inspect symlinked agents directory')
            for file in files:
                candidate = Path(folder) / file
                if candidate.suffix.lower() != '.md':
                    continue
                rel = (Path('.claude/agents') / candidate.relative_to(agents)).as_posix()
                if rel == next(iter(FILES)):
                    continue
                text = read(root, rel).decode('utf-8-sig')
                front = re.match(r'\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)', text, re.S)
                if candidate.stem.casefold() == 'investigator' or (front and re.search(
                        r'^[ \t]*["\']?name["\']?\s*:\s*["\']?investigator["\']?\s*(?:#.*)?$',
                        front[1], re.I | re.M)):
                    raise ValueError(f'Competing Investigator definition: {rel}')
    for name in ('investigate-codebase', 'investigate'):
        command = f'.claude/commands/{name}.md'
        if read(root, command) is not None:
            raise ValueError(f'Competing manual command: {command}')


def plan(root, action, config, raw, owned):
    if action == 'uninstall':
        if not owned:
            if any(read(root, p) is not None for p in FILES):
                raise ValueError('Unowned destination file exists; refusing removal')
            return []
        before = {p: read(root, p) for p in owned['files']}
        if any(data is not None and digest(data) != owned['files'][p] for p, data in before.items()):
            raise ValueError('Modified managed file; reconcile manually')
        return [(p, data, None) for p, data in before.items()] + [(STATE, raw, None)]
    before = {p: read(root, p) for p in FILES}
    if owned:
        for p, data in before.items():
            if p not in owned['files'] and data is not None:
                raise ValueError(f'Unowned destination file: {p}; refusing overwrite')
            if p in owned['files'] and data is not None and digest(data) != owned['files'][p]:
                raise ValueError(f'Modified managed file: {p}; reconcile manually')
    elif any(v is not None for v in before.values()):
        raise ValueError('Unowned destination file exists; refusing adoption or overwrite')
    conflicts(root)
    desired = render(config)
    return [(p, before[p], desired[p]) for p in FILES] + [(STATE, raw, manifest(root, config, desired))]


def put(root, rel, data, mode=None):
    path = safe(root, rel)
    if data is None:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    if safe(root, rel) != path:
        raise ValueError(f'Directory layout changed: {rel}')
    fd, temp = tempfile.mkstemp(prefix='.investigator-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if mode is not None:
            os.chmod(temp, mode)
        if safe(root, rel) != path:
            raise ValueError(f'Directory layout changed: {rel}')
        os.replace(temp, path)
    finally:
        Path(temp).unlink(missing_ok=True)


def apply(root, changes, expected_layout=None):
    expected_layout = layout(root) if expected_layout is None else expected_layout
    def check_layout():
        if layout(root) != expected_layout:
            raise ValueError('Managed directory layout changed during installation')
    check_layout()
    pending = [(p, a, b) for p, a, b in changes if a != b]
    modes = {}
    for p, old, _ in pending:
        if read(root, p) != old:
            raise ValueError(f'Concurrent change: {p}')
        modes[p] = stat.S_IMODE(safe(root, p).stat().st_mode) if old is not None else None
    applied = []
    # Track initially absent directories, only remove if empty after rollback.
    absent = {parent for p, _, _ in pending for parent in safe(root, p).parents
              if parent != root and root in parent.parents and not parent.exists()}
    try:
        for p, old, new in pending:
            check_layout()
            if read(root, p) != old:
                raise ValueError(f'Concurrent change: {p}')
            put(root, p, new, modes[p])
            applied.append((p, old, new))
    except (OSError, ValueError, KeyboardInterrupt) as exc:
        failures = []
        for p, old, new in reversed(applied):
            try:
                check_layout()
                if read(root, p) != new:
                    raise ValueError('Changed after installer write')
                put(root, p, old, modes[p])
            except (OSError, ValueError) as rollback:
                failures.append(f'{p}: {rollback}')
        for directory in sorted(absent, key=lambda p: len(p.parts), reverse=True):
            try:
                check_layout()
                directory.rmdir()
            except (OSError, ValueError):
                pass
        if failures:
            raise ValueError(f'{exc}; rollback incomplete: {failures}') from exc
        raise
    return len(pending)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('install', 'check', 'uninstall', 'permissions'), nargs='?', default='install')
    parser.add_argument('--target', type=Path, default=Path.cwd())
    parser.add_argument('--mcp-server')
    parser.add_argument('--max-turns', type=int)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--native-only', action='store_true')
    group.add_argument('--mcp-tools', nargs='+', choices=MCP)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--version', action='version', version=VERSION)
    args = parser.parse_args(argv)
    try:
        # An explicitly symlinked target is rejected; canonical parent aliases are resolved.
        if args.target.is_symlink():
            raise ValueError('Symlink target refused')
        root = args.target.resolve(strict=True)
        if not root.is_dir() or root in (Path.home().resolve(), Path(root.anchor)):
            raise ValueError('Target must be an existing harness directory, not home or filesystem root')
        current_layout = layout(root)
        raw, owned = state(root)
        config = dict(owned['config']) if owned else {'server': 'codebase-memory-mcp', 'turns': 30, 'tools': list(MCP)}
        if args.action == 'uninstall' and any((args.mcp_server is not None, args.max_turns is not None, args.native_only, args.mcp_tools is not None)):
            raise ValueError('Uninstall does not accept configuration overrides')
        if args.mcp_server is not None:
            config['server'] = args.mcp_server
        if args.max_turns is not None:
            config['turns'] = args.max_turns
        if args.native_only:
            config['tools'] = []
        elif args.mcp_tools is not None:
            config['tools'] = args.mcp_tools
        validate(config)
        if args.action == 'permissions':
            print(json.dumps({'permissions': {'allow': names(config)}}, indent=2))
            return 0
        changes = plan(root, args.action, config, raw, owned)
        for p, old, new in changes:
            print(f'{"OK" if old == new else "REMOVE" if new is None else "CREATE" if old is None else "UPDATE"}: {p}')
        print(f'Target: {root}')
        for logical, physical in current_layout.items():
            if logical != physical:
                print(f'ALIAS: {logical} -> {physical} (shared with other consumers)')
        if args.action == 'check':
            print('Static file check only; runtime behaviour is not verified.')
            return int(any(a != b for _, a, b in changes))
        if args.dry_run:
            print('Dry run: no files changed.')
            return 0
        count = apply(root, changes, current_layout)
        print(f'{args.action}: {count} file(s) changed. Settings and global files untouched. Restart harness session.')
        return 0
    except KeyboardInterrupt:
        print('ERROR: interrupted; inspect installation state', file=sys.stderr)
        return 130
    except (OSError, ValueError, UnicodeError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
