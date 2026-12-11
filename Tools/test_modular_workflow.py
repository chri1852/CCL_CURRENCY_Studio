"""Exercise direct builds and scoped installs against a temporary game folder."""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'Source/AuthorTools/Studio'))
import builder
import game_install
import modular_game
from modular_exports import CORE_CONFIG, CORE_ZIP, build_modular


def run(legacy_build, independent_pack):
    tests = ROOT / 'Build/Tests'
    tests.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=tests, prefix='modular-workflow-') as temp:
        work = Path(temp)
        output = work / 'Output'
        draft = {'schema_version': 1, 'currencies': []}
        first = build_modular(draft, legacy_build, output, 'Workflow.Test Pack')
        core = Path(first['core_zip'])
        assert core.name == CORE_ZIP
        assert Path(first['zip']).name == 'Workflow.Test Pack.zip'
        current = core.stat().st_mtime_ns
        second = build_modular(draft, legacy_build, output, 'Workflow.Test Pack')
        assert core.stat().st_mtime_ns == current
        assert sorted(path.name for path in output.glob('*.zip')) == sorted([CORE_ZIP, Path(second['zip']).name])
        core.write_bytes(b'outdated or damaged')
        first = build_modular(draft, legacy_build, output, 'Workflow.Test Pack')
        assert core.read_bytes().startswith(b'PK')

        game = work / 'CashCleanerSimulator'
        executable = game / 'Binaries/Win64/CashCleanerSim-Win64-Shipping.exe'
        executable.parent.mkdir(parents=True)
        executable.touch()
        other = game / 'Content/Paks/~mods/OtherMod.pak'
        other.parent.mkdir(parents=True)
        other.write_bytes(b'keep')
        cache = work / 'Cache'
        # The dummy executable never starts, regardless of the real game's status.
        game_install.require_closed = lambda: None
        assert not modular_game.inspect(game)['core']
        modular_game.deploy(game, (core, first['zip'], independent_pack), cache)
        inventory = modular_game.inspect(game)
        assert inventory['core'] and not inventory['legacy'] and len(inventory['packs']) == 2, inventory
        assert all(pack.get('currencies') for pack in inventory['packs']), inventory

        editable = modular_game.open_project_base(game, 'workflow-test-pack', cache)
        expected = {pack['id'] for pack in builder.base_info(legacy_build)['packs']}
        assert {pack['id'] for pack in builder.base_info(editable)['packs']} == expected
        reopened = build_modular(draft, editable, work / 'Rebuilt', 'Workflow.Test Pack')
        config = game / CORE_CONFIG
        config.write_text('return {banknotes=12, coins=23, priority={}}', encoding='utf-8')
        unrelated = next(pack['id'] for pack in inventory['packs'] if pack['id'] != 'workflow-test-pack')
        marker = game / modular_game.PROJECTS / unrelated / modular_game.PROJECT_RECORD
        before = marker.stat().st_mtime_ns
        modular_game.deploy(game, (reopened['core_zip'], reopened['zip']), cache)
        assert 'banknotes=12' in config.read_text(encoding='utf-8')
        assert marker.stat().st_mtime_ns == before and other.read_bytes() == b'keep'
        assert len(modular_game.inspect(game)['packs']) == 2
        owned = modular_game._existing(game, 'workflow-test-pack')
        assert any(name.endswith('.utoc') for name in owned)
        untouched = game_install.installed_files(game)
        removal = modular_game.remove_project(game, 'workflow-test-pack', cache)
        assert removal['id'] == 'workflow-test-pack'
        assert not (game / modular_game.PROJECTS / 'workflow-test-pack').exists()
        assert game_install.installed_files(game) == {name: digest for name, digest in untouched.items() if name not in owned}
        assert all((Path(removal['backup']) / name).is_file() for name in owned)
        remaining = modular_game.inspect(game)
        assert remaining['core'] and [pack['id'] for pack in remaining['packs']] == [unrelated]
        game_install.clean(game, cache)
        assert not modular_game.inspect(game)['core'] and not modular_game.inspect(game)['packs']
        assert not (game / 'CurrencyFramework-manifest.json').exists()
        assert other.read_bytes() == b'keep'
    print('Direct build, Core refresh, inventory, open/rebuild, isolated installation and single-pack removal passed.')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('Usage: test_modular_workflow.py LEGACY_BUILD.zip INDEPENDENT_PROJECT_PACK.zip')
    run(*sys.argv[1:])
