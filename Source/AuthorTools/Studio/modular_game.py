"""Inventory, open and deploy modular Currency Framework installs."""
import hashlib
import json
import re
import shutil
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path, PurePosixPath

import game_install
import package_io
from build_tools import core_template
from currency_data import DataError, load_lua, quote
from modular_exports import (CORE_CONFIG, CORE_KIND, MOD, NATIVE, PROJECT_KIND,
                             _write_zip, project_id)
from builder import TAGPAK
from pile_assets import PREFIX as VISUALS

PROJECTS = MOD + 'Projects/'
CORE_NATIVE = {TAGPAK, *(NATIVE + VISUALS + suffix for suffix in ('.pak', '.utoc', '.ucas'))}
CORE_REQUIRED = {MOD + 'enabled.txt', MOD + 'Scripts/main.lua', CORE_CONFIG, *CORE_NATIVE}
PROJECT_RECORD = 'project-manifest.json'


def _root(identifier):
    return PROJECTS + identifier + '/'


def _project_prefixes(identifier):
    historical = hashlib.sha256(identifier.encode()).hexdigest()[:16]
    return tuple(f'CurrencyFrameworkProject_{name}_' for name in (identifier, historical))


def _project_asset(name, identifier):
    for prefix in _project_prefixes(identifier):
        if name.startswith(prefix):
            return bool(re.fullmatch(r'(?:Frames_1003_P|Stories_1002_P)\.(?:pak|utoc|ucas)|Tags_999_P\.pak',
                                     name[len(prefix):]))
    return False


def _core_file(name):
    return name in CORE_REQUIRED or name.startswith(MOD + 'Scripts/')


def _project_file(name, identifier):
    return name.startswith(_root(identifier)) or (name.startswith(NATIVE) and
                                                   _project_asset(name[len(NATIVE):], identifier))


def _safe_path(game, name):
    path = game / name
    if any(package_io.linked(part) for part in (path, *path.parents) if part.is_relative_to(game)):
        raise DataError(f'Linked installation path: {name}')
    return path


def _currencies(game, identifier, record):
    root = _root(identifier)
    definition = load_lua(_safe_path(game, root + 'project.lua').read_text(encoding='utf-8-sig'))
    if definition.get('schema_version') != 1 or definition.get('id') != identifier:
        raise DataError('Invalid project definition.')
    files = {entry['path'] for entry in record['files']}
    rows = []
    for item in definition['currencies']:
        if not isinstance(item, str) or not re.fullmatch(r'[A-Za-z0-9_-]+', item):
            raise DataError('Invalid currency folder.')
        name = root + 'CurrencyPacks/' + item + '/currency.lua'
        if name not in files:
            raise DataError(f'Missing currency in manifest: {item}')
        data = load_lua(_safe_path(game, name).read_text(encoding='utf-8-sig'))
        rows.append({'id': item, 'code': data['code'], 'name': data['name'],
                     'banknotes': len({note['tag'] for note in data['denominations']}),
                     'coins': len(data.get('coins', []))})
    return rows


def _validate_record(record, kind, identifier=None):
    if record.get('kind') != kind or record.get('schema_version') != 1:
        raise DataError('Unsupported Core or Project Pack manifest.')
    if identifier is not None and record.get('id') != identifier:
        raise DataError('The Project Pack name and manifest disagree.')
    rows = {}
    for entry in record['files']:
        name = entry['path']
        path = PurePosixPath(name)
        if (path.is_absolute() or '..' in path.parts or path.as_posix() != name
                or '\\' in name or ':' in name or name.casefold() in rows):
            raise DataError('Unsafe or duplicate package path.')
        basename = path.name
        if (identifier is None and not _core_file(name)
                or identifier is not None and (not _project_file(name, identifier) or basename == PROJECT_RECORD)):
            raise DataError(f'File belongs to a different package: {name}')
        rows[name.casefold()] = entry
    names = {entry['path'] for entry in rows.values()}
    if identifier is None:
        if not CORE_REQUIRED <= names:
            raise DataError('Core ZIP is incomplete.')
    elif (_root(identifier) + 'project.lua' not in names
          or not any(name.startswith(NATIVE) and name.endswith('_Tags_999_P.pak') for name in names)):
        raise DataError('Project Pack is incomplete.')
    return rows


def inspect(game):
    game = game_install.game_folder(game)
    core = all(_safe_path(game, name).is_file() for name in CORE_REQUIRED)
    legacy = (game / MOD / 'CurrencyPacks/packs.lua').is_file()
    partial = not core and _safe_path(game, CORE_CONFIG).is_file()
    root = _safe_path(game, PROJECTS)
    packs = []
    if root.is_dir():
        for folder in sorted(root.iterdir(), key=lambda path: path.name.casefold()):
            if not folder.is_dir():
                continue
            identifier = folder.name
            try:
                if project_id(identifier) != identifier:
                    raise DataError('Invalid Project Pack name.')
                marker = _safe_path(game, _root(identifier) + PROJECT_RECORD)
                record = json.loads(marker.read_text(encoding='utf-8'))
                _validate_record(record, PROJECT_KIND, identifier)
                missing = [row['path'] for row in record['files'] if not _safe_path(game, row['path']).is_file()]
                if missing:
                    raise DataError(f'{len(missing)} installed files missing.')
                packs.append({'id': identifier, 'currencies': _currencies(game, identifier, record)})
            except (OSError, ValueError, TypeError, KeyError, DataError) as error:
                packs.append({'id': identifier, 'error': str(error)})
    return {'game': str(game), 'core': core, 'partial': partial, 'legacy': legacy, 'packs': packs}


def open_project_base(game, identifier, cache):
    """Snapshot one installed pack for the editor's existing currency editing views."""
    game = game_install.game_folder(game)
    identifier = project_id(identifier)
    root = _root(identifier)
    record = json.loads(_safe_path(game, root + PROJECT_RECORD).read_text(encoding='utf-8'))
    _validate_record(record, PROJECT_KIND, identifier)
    rows = _currencies(game, identifier, record)
    with package_io.open_package(core_template()) as core:
        manifest = json.loads(core.read(package_io.MANIFEST))
        payload = {name: core.read(name) for name in core.namelist()
                   if name != package_io.MANIFEST and not name.endswith('/')}
    for entry in record['files']:
        name = entry['path']
        if not name.startswith((root + 'CurrencyPacks/', root + 'CollectionFrames/')):
            continue
        data = _safe_path(game, name).read_bytes()
        if hashlib.sha256(data).hexdigest() != entry['sha256']:
            raise DataError(f'Installed Project Pack file changed: {name}')
        payload[MOD + name[len(root):]] = data
    payload[MOD + 'CurrencyPacks/packs.lua'] = ('return {' +
        ','.join(quote(row['id']) for row in rows) + '}\n').encode()
    revision = hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()[:16]
    return _write_zip(Path(cache) / 'InstalledProjects' / f'{identifier}-{revision}.zip',
                      payload, package_io.MANIFEST, manifest)


def _archive_payload(source):
    with zipfile.ZipFile(source) as archive:
        names = [name for name in archive.namelist() if not name.endswith('/')]
        markers = [name for name in names if name == package_io.MANIFEST or name.endswith('/' + PROJECT_RECORD)]
        if len(markers) != 1:
            raise DataError('Choose a Core ZIP or a Project Pack ZIP.')
        marker, = markers
        record = json.loads(archive.read(marker))
        identifier = None
        if marker != package_io.MANIFEST:
            identifier = project_id(record['id'])
            if marker != _root(identifier) + PROJECT_RECORD:
                raise DataError('Invalid Project Pack manifest location.')
        rows = _validate_record(record, CORE_KIND if identifier is None else PROJECT_KIND, identifier)
        if len(names) != len(rows) + 1 or set(names) != {marker, *(row['path'] for row in rows.values())}:
            raise DataError('Package content does not match its manifest.')
        items = {}
        for row in rows.values():
            name = row['path']
            data = archive.read(name)
            if len(data) != row['bytes'] or hashlib.sha256(data).hexdigest() != row['sha256']:
                raise DataError(f'Package checksum failed: {name}')
            items[name] = data
        items[marker] = archive.read(marker)
    return identifier, items


def _existing(game, identifier):
    if identifier is None:
        names = {*CORE_REQUIRED, package_io.MANIFEST}
        scripts = _safe_path(game, MOD + 'Scripts')
        names.update(path.relative_to(game).as_posix() for path in scripts.rglob('*') if path.is_file())
    else:
        names = {path.relative_to(game).as_posix()
                 for path in _safe_path(game, _root(identifier)).rglob('*') if path.is_file()}
        names.update(path.relative_to(game).as_posix() for path in game_install.native_files(game)
                     if _project_asset(path.name, identifier))
    return {name for name in names if _safe_path(game, name).is_file()}


def deploy(game, sources, cache, progress=lambda _: None):
    game = game_install.game_folder(game)
    game_install.require_closed()
    if (game / MOD / 'CurrencyPacks/packs.lua').is_file():
        raise DataError('Remove the combined Currency Framework using Clean framework before installing modular ZIPs.')
    items, previous, seen = {}, set(), set()
    for source in sources:
        identifier, payload = _archive_payload(source)
        if identifier in seen:
            raise DataError('More than one ZIP was selected for the same package.')
        seen.add(identifier)
        previous.update(_existing(game, identifier))
        items.update(payload)
    if CORE_CONFIG in previous and CORE_CONFIG in items:
        items[CORE_CONFIG] = _safe_path(game, CORE_CONFIG).read_bytes()
    return _replace(game, items, previous, cache, progress, 'install',
                    'Installing Core and Project Pack files' if None in seen and len(seen) > 1 else 'Installing package files')


def remove_project(game, identifier, cache, progress=lambda _: None):
    game = game_install.game_folder(game)
    game_install.require_closed()
    if project_id(identifier) != identifier:
        raise DataError('Invalid installed Project Pack ID.')
    root = _safe_path(game, _root(identifier))
    if not root.is_dir():
        raise DataError(f'Project Pack {identifier} is no longer installed.')
    previous = _existing(game, identifier)
    directories = [_safe_path(game, path.relative_to(game)) for path in root.rglob('*') if path.is_dir()]
    directories.sort(key=lambda path: len(path.parts), reverse=True)
    result = _replace(game, {}, previous, cache, progress, 'remove-project',
                      f'Removing Project Pack {identifier}', [*directories, root])
    return {**result, 'id': identifier}


def _replace(game, items, previous, cache, progress, operation, message, directories=()):
    cache = Path(cache).resolve()
    if cache.is_relative_to(game / 'Content/Paks') or cache.is_relative_to(game / 'Binaries/Win64/ue4ss/Mods'):
        raise DataError('The backup folder must be outside game-loaded mod folders.')
    touched = {*previous, *items}
    for name in touched:
        path = _safe_path(game, name)
        if path.exists() and not path.is_file():
            raise DataError(f'Expected a file at {name}.')
    backup = cache / 'Backups' / (datetime.now().strftime('%Y%m%d-%H%M%S-%f') + '-' + operation)
    backup.mkdir(parents=True)
    progress('Backing up the packages being updated')
    for name in previous:
        saved = backup / name
        saved.parent.mkdir(parents=True, exist_ok=True)
        source = game / name
        shutil.copy2(source, saved)
        if saved.read_bytes() != source.read_bytes():
            raise DataError(f'Backup verification failed: {name}')
    with tempfile.TemporaryDirectory(dir=cache, prefix='modular-install-') as temp:
        stage = Path(temp)
        for name, data in items.items():
            target = stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        game_install.require_closed()
        progress(message)
        removed_directories = []
        try:
            for name in previous - items.keys():
                (game / name).unlink()
            for name, data in items.items():
                target = game / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(stage / name, target)
                if target.read_bytes() != data:
                    raise DataError(f'Installed file verification failed: {name}')
            for directory in directories:
                directory.rmdir()
                removed_directories.append(directory)
        except Exception:
            for directory in reversed(removed_directories):
                directory.mkdir(parents=True, exist_ok=True)
            for name in touched:
                target = game / name
                if name in previous:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(backup / name, target)
                else:
                    target.unlink(missing_ok=True)
            raise
    return {'operation': operation, 'backup': str(backup)}
