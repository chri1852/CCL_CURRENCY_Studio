"""Bind the tested optional roll-wrapper build to source and Nexus review docs.

Run once before packaging, then with --finalize after packaging. No compilation,
publication, game installation or user-save changes are performed here.
"""
import argparse, hashlib, json, shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CF = ROOT.parents[1]
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
write = lambda p, v: p.write_text(json.dumps(v, indent=2)+'\n', encoding='utf-8')
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--finalize', action='store_true')
a = p.parse_args()
build = read(ROOT/'Build/latest-standalone.json')
export = read(ROOT/'Build/latest-auto-reserve-export.json')
native = read(CF/'Diagnostics/latest-coin-roll-artwork-native.json')
source = read(ROOT/'Build/latest-coin-roll-artwork-test.json')
exe = read(ROOT/'Build/latest-coin-roll-artwork-exe.json')
coin = read(ROOT/'Build/latest-coin-editor-exe.json')
assert all(r['result']=='PASS' for r in (build, export, native, source, exe, coin))
assert build['version']==export['version']==exe['version']=='1.18.4-beta'
assert build['sha256']==export['exe_sha256']==exe['exe_sha256']==coin['exe_sha256']
assert build['source_sha256']=={f.relative_to(ROOT).as_posix():sha(f) for f in (ROOT/'Source/AuthorTools/Studio').glob('*.py')}
assert native['runtime_sha256']=={f.name:sha(f) for f in (ROOT/'Source/Scripts').glob('*.lua')}
history = ROOT/'Build/History'/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-roll-release')
history.mkdir(parents=True)
shutil.copy2(__file__, history/Path(__file__).name)
for name in ('README.md','RELEASE_NOTES.md','NEXUS_REVIEW.md','VALIDATION.md','AGENTS.md','release-provenance.json','validation-summary.json','ui-validation-summary.json','CHANGELOG.md','Source/AuthorTools/START-EN.md'):
    dest=history/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dest)
v = read(ROOT/'release-provenance.json')
version=build['version']
if not a.finalize:
    notes='''# Currency Studio 1.18.4 Beta — custom coin roll wrappers

Changes since **1.18.3 Beta**. Framework **0.11.2-alpha**.

- Add a custom **perfect-roll wrapper for each coin denomination** and a shared **mixed-roll wrapper for the currency** under Coins → Roll wrappers (optional).
- Live previews with click-to-zoom and saving. View/save a **512 × 512 native UV drawing guide** with the paper band, seam and folded regions marked, or a clean blank canvas.
- Square images are resized automatically; transparency is placed on white paper. Coin ends keep their coin artwork. The common wrapper applies to mixed denominations of one currency.
- Empty fields or **Clear** retain the existing automatic wrapper. Existing packages continue to use automatic generation until artwork is assigned.
- Project saving, portable paths, folder/ZIP import and rebuilding preserve the original custom wrapper pictures. Clearing removes obsolete wrapper source files from the newly built package.
- Native monetary accounting, 20-coin rolls and all 15 Lua runtime files are unchanged from 1.18.3.

## Upgrade

Extract the complete new Studio folder and keep CurrencyStudio.exe, DLLs, CashStudioData and Documents together. Open your existing project or package, assign optional wrapper pictures, then rebuild and install the complete mod with the game closed. Updating Studio alone does not change installed artwork. The public distribution contains an empty core, without personal currencies or pictures.

## Focused verification

Checked per-denomination and shared wrappers, automatic fallback, native UV guide, square/alpha handling, previews, currency/coin switching, portable saving, import/rebuild and Clear cleanup. The actual compiled EXE exported guide/blank templates and built matching wrapper resources with external Python blocked. Existing 15-shape, optional-height and banknote compiled regressions passed.

A focused private-game run verified custom perfect, custom mixed and automatic rolls, their actual material textures, 20-coin contents and restoration from the native pool; screenshots were reviewed and the game exited cleanly. The unchanged runtime retains the 1.18.3 native coin/story and saved-phone evidence. A full automated game release suite was not run. See VALIDATION.md and NEXUS_REVIEW.md for scope, build steps and artifact hashes.
'''
    (ROOT/'RELEASE_NOTES.md').write_text(notes,encoding='utf-8')
    f=ROOT/'CHANGELOG.md';s=f.read_text(encoding='utf-8');f.write_text('# Currency Studio changelog\n\n'+notes+'\n'+s.removeprefix('# Currency Studio changelog\n\n'),encoding='utf-8')
    f=ROOT/'README.md';s=f.read_text(encoding='utf-8').replace('1.18.3','1.18.4')
    start=s.index('## Changes in 1.18.4 Beta');end=s.index('See [RELEASE_NOTES.md]',start)
    s=s[:start]+'''## Changes in 1.18.4 Beta

- Optional custom coin-roll wrappers per denomination and a shared wrapper for mixed denominations of one currency.
- Live previews, zoom/save, a 512 × 512 native UV drawing guide and a blank canvas.
- Portable projects and package imports preserve wrapper pictures; empty/Clear keeps automatic generation.
- Existing coin, banknote, frame and quest workflows remain available; the Lua runtime is unchanged.

See [Coins](docs/COINS.md) for the wrapper controls and drawing guide.

'''+s[end:]
    s=s.replace('Height Front/Back adds relief. For banknotes,','Height Front/Back adds relief. Scroll to **Roll wrappers (optional)** for custom\n   perfect/mixed wrappers and saveable drawing templates. For banknotes,')
    s=s.replace('.\\.venv\\Scripts\\python.exe -B Tools/test_auto_reserve.py --ui\n.\\.venv\\Scripts\\python.exe -B Tools/test_auto_reserve_exe.py','.\\.venv\\Scripts\\python.exe -B Tools/test_coin_editor.py\n.\\.venv\\Scripts\\python.exe -B Tools/test_coin_relief.py\n.\\.venv\\Scripts\\python.exe -B Tools/test_coin_roll_artwork.py\n# After compiling the standalone application:\n.\\.venv\\Scripts\\python.exe -B Tools/test_coin_editor_exe.py\n.\\.venv\\Scripts\\python.exe -B Tools/test_coin_roll_artwork_exe.py')
    f.write_text(s,encoding='utf-8')
    f=ROOT/'AGENTS.md';f.write_text(f.read_text(encoding='utf-8').replace('1.18.3-beta',version),encoding='utf-8')
    (ROOT/'Source/AuthorTools/START-EN.md').write_text('''# Currency Studio 1.18.4 Beta

Create/import a project or open an existing package. For coins, select a native
shape and Front/Back/Rim pictures; optional Height Front/Back adds relief.
Under Coins → Roll wrappers (optional), choose a perfect-roll wrapper for the
selected denomination and/or a common same-currency mixed-roll wrapper. Preview,
zoom/save, native 512 × 512 drawing templates and a blank canvas are included.
Leave empty or Clear to use automatic wrappers. See COINS.md for the UV layout.

Review Package contents, build the complete mod, then install with the game closed.
Keep stable currency IDs and chapter numbers. Do not overlay partial framework
containers. Keep the complete application folder together. Project/settings/temp
files stay in CashStudioData beside the EXE. No Python is needed to run this build.
''',encoding='utf-8')
    v.update(version=version,previous_public_release='v1.18.3-beta',release_archive='CurrencyStudio-'+version+'-Standalone.zip',compiled_as_development_snapshot=True)
    v['source_sha256']=build['source_sha256']
    v['runtime_sha256']={'Source/Scripts/'+k:d for k,d in native['runtime_sha256'].items()}
    for name in ('CoinTemplate','CoinPileTemplate','CoinRollTemplate'):
        for f in (ROOT/'Source/AuthorTools/Studio'/name).rglob('*'):
            if f.is_file():v['resource_inputs'][f.relative_to(ROOT).as_posix()]=sha(f)
else:
    assert v['version']==version
    archive=Path(export['zip']);main=Path(export['folder'])/'CurrencyStudio.exe'
    assert sha(archive)==export['zip_sha256'] and sha(main)==build['sha256']
    v.update(release_archive_sha256=sha(archive),release_exe_sha256=sha(main),app_exe_sha256=sha(main),release_archive_bytes=archive.stat().st_size,release_exe_bytes=main.stat().st_size,release_core_sha256=build['core_sha256'])
    f=ROOT/'NEXUS_REVIEW.md';s=f.read_text(encoding='utf-8').replace('1.18.3','1.18.4').replace('Application:30 Python','Application:32 Python')
    import re
    s=re.sub(r'- Archive: .*',f'- Archive: `{archive.name}` ({archive.stat().st_size:,} bytes).',s)
    s=re.sub(r'- ZIP SHA-256: .*',f'- ZIP SHA-256: `{sha(archive)}`.',s)
    s=re.sub(r'- EXE SHA-256: .*',f'- EXE SHA-256: `{sha(main)}`.',s)
    s=s.replace('.\\.venv\\Scripts\\python.exe -B Tools/test_coin_relief.py','.\\.venv\\Scripts\\python.exe -B Tools/test_coin_relief.py\n.\\.venv\\Scripts\\python.exe -B Tools/test_coin_roll_artwork.py')
    s=s.replace('.\\.venv\\Scripts\\python.exe -B Tools/test_coin_editor_exe.py','.\\.venv\\Scripts\\python.exe -B Tools/test_coin_editor_exe.py\n.\\.venv\\Scripts\\python.exe -B Tools/test_coin_roll_artwork_exe.py')
    s=s.replace('## Changes and behavior','''## New in 1.18.4

Optional per-denomination and common same-currency coin-roll pictures, previews,
saveable native UV guides and blank canvases. Original images survive portable
projects and package import/rebuild. Empty/Clear preserves automatic generation.
All image processing is local. The 15 Lua runtime files match 1.18.3 exactly.
Focused native wrapper/material/pool tests and actual compiled wrapper/template
checks passed. Previous coin/story/saved-phone evidence applies to the unchanged
runtime; those complete scenarios were not repeated for this artwork-only update.

## Changes and behavior''')
    f.write_text(s,encoding='utf-8')
    f=ROOT/'VALIDATION.md';old=f.read_text(encoding='utf-8');f.write_text('''# Validation — Currency Studio 1.18.4 Beta

New focused checks: custom perfect/shared mixed wrappers, automatic fallback,
512 × 512 native UV guide/blank, square and alpha normalization, preview switching,
portable relative paths, original source bytes, folder/ZIP import/rebuild and Clear
cleanup. Actual EXE exported exact templates and built matching texture/source
resources with external Python blocked. Existing 15-shape, optional face-height
and banknote compiled regressions passed with the 1.18.4 executable.

A private-game run verified the three wrapper materials, native pool restoration,
20-coin contents and screenshots; clean exit code 0. All 15 Lua files match 1.18.3.
No real user installation or saves were modified for this update. No full game
release suite was run. The following historical native coin/story evidence was
not repeated wholesale for 1.18.4; it applies to the unchanged runtime.

## Retained 1.18.3 evidence

'''+old.split('\n',1)[1],encoding='utf-8')
    summary=read(ROOT/'validation-summary.json')
    summary.update(version=version,source_modules=32,source_sha256=build['source_sha256'],release_archive_sha256=sha(archive),release_exe_sha256=sha(main),custom_perfect_roll_wrapper=True,shared_mixed_roll_wrapper=True,automatic_wrapper_fallback=True,portable_wrapper_roundtrip=True,compiled_wrapper_template_exports=True,native_wrapper_material_pool_restore=True,unchanged_runtime_baseline='v1.18.3-beta',historical_native_quest_evidence=True)
    write(ROOT/'validation-summary.json',summary)
    ui=read(ROOT/'ui-validation-summary.json');ui.update(version=version,wrapper_previews=True,wrapper_template_and_blank=True,per_coin_and_currency_wrapper_switching=True);write(ROOT/'ui-validation-summary.json',ui)
write(ROOT/'release-provenance.json',v)
print('Finalized' if a.finalize else 'Prepared',version)
