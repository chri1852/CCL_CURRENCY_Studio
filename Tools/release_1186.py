"""Prepare, package and bind the 1.18.6 source-reviewed standalone release."""
import argparse,hashlib,json,re,shutil,sys,zipfile
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,v:p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--native-proof',type=Path,required=True);p.add_argument('--output',type=Path);mode=p.add_mutually_exclusive_group();mode.add_argument('--package',action='store_true');mode.add_argument('--finalize',action='store_true');a=p.parse_args()
proof=read(a.native_proof);runtime={f.name:sha(f)for f in(ROOT/'Source/Scripts').glob('*.lua')}
assert proof['result']=='PASS_WITH_SAME_TAG_UAH_CONFLICT'and proof['native_clean_exits']==4 and proof['runtime_sha256']==runtime
assert proof['actual_CF_files_unchanged']==241 and proof['actual_foreign_files_unchanged']==171
VERSION='1.18.6-beta';RUNTIME='0.11.4-alpha'
h=ROOT/'Build/History'/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-1186');h.mkdir(parents=True);shutil.copy2(__file__,h/Path(__file__).name)
v=read(ROOT/'release-provenance.json')
if not a.package and not a.finalize:
 for name in('README.md','NEXUS_REVIEW.md','RELEASE_NOTES.md','CHANGELOG.md','VALIDATION.md','AGENTS.md','release-provenance.json','Source/AuthorTools/START-EN.md','Source/AuthorTools/Studio/studio_version.py'):
  dest=h/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dest)
 f=ROOT/'Source/AuthorTools/Studio/studio_version.py';s=f.read_text();s=s.replace("RUNTIME_VERSION='0.11.3-alpha'","RUNTIME_VERSION='0.11.4-alpha'").replace("VERSION='1.18.5-beta'","VERSION='1.18.6-beta'");f.write_text(s,encoding='utf-8',newline='\r\n')
 notes='''# Currency Studio 1.18.6 Beta — quest and tag compatibility

Changes since **1.18.5 Beta**. Framework **0.11.4-alpha**. Includes reviewed PRs
#4 and #5 with integration fixes; no external currency mod is required.

- Authored collectible banknotes join the native random quest rare-money pool.
  Existing weights and the game's rare-drop chance are preserved. Pack/stack
  property-name strings stay alive for older UE4SS binding versions.
- Startup tags now use a dedicated `Config/Tags/CurrencyFramework.ini` instead
  of sharing `Config/Windows/WindowsGameplayTags.ini` with other mods. Imports
  still read old packages. Banknote, coin and historical story tags are preserved.
- Both quest currency handlers keep explicit requirements for other registered
  currencies. Codes containing digits/underscores work; an early catalog-read
  failure does not permanently cache an incomplete list.
- Rebuilding an older package refreshes every current runtime Lua module. The
  source CLI entry point now runs directly as documented.
- One driver registered at module load schedules internal tasks. Installers do
  not add engine delayed actions from inside delayed callbacks, avoiding the
  startup hazard observed during joint-mod tests.

## Important: duplicate currency IDs

Two different packs using the same internal currency tag are still one currency
to the game. In testing, More Currencies/NewCurrencyCore **1.3.6** explicitly
restored its UAH rate to 45, overwriting our UAH1992 rate of 1. Disable one of
those conflicting UAH packs. For a new separate series, choose a unique code
such as UAH92; old saved UAH money/quests are not automatically migrated.
This release does not introduce a bridge or transfer our logic to another mod.

## Upgrade

Extract the complete new Studio folder. Open your existing currency project or
package, rebuild the complete mod, and install it with the game closed. Updating
the editor alone does not update an installed game mod. Keep the EXE, DLLs,
CashStudioData and Documents together. Existing artwork need not be recreated.

## Focused validation

Source and actual EXE checks cover mixed notes/coins, coin-only packages, legacy
upgrades, stock-currency changes, independent collectible artwork, coin templates,
relief, wrappers, the source CLI and exact emitted runtime hashes.
Four native runs passed with clean exit: standalone; More Currencies; More
Currencies plus New Banknotes/NewDenoms; and the complete personal 9-currency,
44-note, 7-coin set with only the external conflicting UAH disabled in a copy.
Native shipments retained their currency, and a RUB5000 objective accepted a
5000 note while rejecting a 100 note. User game files and saves were preserved.
No full game release suite or new full-save cold-reload test was run.
'''
 (ROOT/'RELEASE_NOTES.md').write_text(notes,encoding='utf-8')
 f=ROOT/'CHANGELOG.md';s=f.read_text(encoding='utf-8');f.write_text('# Currency Studio changelog\n\n'+notes+'\n'+s.removeprefix('# Currency Studio changelog\n\n'),encoding='utf-8')
 f=ROOT/'README.md';s=f.read_text(encoding='utf-8').replace('1.18.5','1.18.6').replace('0.11.3-alpha',RUNTIME)
 start=s.index('The `main` source branch');end=s.index('## Changes in',start);s=s[:start]+s[end:]
 start=s.index('## Changes in 1.18.6 Beta');end=s.index('See [RELEASE_NOTES.md]',start)
 s=s[:start]+'''## Changes in 1.18.6 Beta

- Native rare-drop registration for authored collectible banknotes.
- Dedicated startup tag file; old ZIP import and coin/story identities preserved.
- Explicit foreign quest currencies stay pinned, including codes with digits/underscores.
- Complete runtime refresh for old packages, a working source CLI and safer task scheduling.
- Checked standalone and jointly with NewCurrencyCore 1.3.6 and New Banknotes/NewDenoms.

**Same-tag currency conflict:** two packs using the same internal ID cannot act
as separate currencies. Our UAH1992 and the external UAH both use
`Object.Property.Denomination.UAH`; the external mod restores its rate to 45.
Disable one conflicting pack, or use a unique code such as UAH92 for a new series.
Changing a code does not migrate previously saved money or quests.

See [compatibility findings](docs/PR5-COMPATIBILITY.md) for validation and limits.

'''+s[end:]
 if '\n## PR #5 development trial' in s:s=s.split('\n## PR #5 development trial')[0]+'\n'
 f.write_text(s.rstrip()+'\n',encoding='utf-8')
 f=ROOT/'AGENTS.md';s=f.read_text().replace('1.18.5-beta',VERSION);f.write_text(s,encoding='utf-8')
 f=ROOT/'Source/AuthorTools/START-EN.md';s=f.read_text(encoding='utf-8').replace('1.18.5','1.18.6');s+='\nCompatibility: rebuild your complete currency package for this runtime update.\nDo not combine different packs with the same currency ID. Existing UAH1992 and\nMore Currencies UAH collide; disable one. New series may use a unique code such\nas UAH92. Saved money/quests are not automatically migrated when codes change.\n';f.write_text(s,encoding='utf-8',newline='\r\n')
 v.update(version=VERSION,runtime_version=RUNTIME,previous_public_release='v1.18.5-beta',release_archive='CurrencyStudio-'+VERSION+'-Standalone.zip',compiled_as_development_snapshot=True)
 v['source_sha256']={f.relative_to(ROOT).as_posix():sha(f)for f in(ROOT/'Source/AuthorTools/Studio').glob('*.py')}
 v['runtime_sha256']={'Source/Scripts/'+n:d for n,d in runtime.items()}
 write(ROOT/'release-provenance.json',v);print('Prepared',VERSION);raise SystemExit(0)
build=read(ROOT/'Build/latest-standalone.json');assert build['result']=='PASS'and build['version']==VERSION and build['source_sha256']==v['source_sha256']
assert v['runtime_sha256']=={'Source/Scripts/'+n:d for n,d in runtime.items()}
coin=read(ROOT/'Build/latest-coin-editor-exe.json');roll=read(ROOT/'Build/latest-coin-roll-artwork-exe.json');source=read(ROOT/'Build/latest-source-test.json')
assert coin['result']==roll['result']==source['result']=='PASS'and source['exact_release_sources']
assert coin['exe_sha256']==roll['exe_sha256']==build['sha256']and coin['templates']==15 and coin['banknote_regression']
for name in('latest-coin-editor-test.json','latest-coin-relief-test.json','latest-coin-roll-artwork-test.json'):assert read(ROOT/'Build'/name)['result']=='PASS'
if a.package:
 assert a.output;sys.path.insert(0,str(ROOT/'Tools'));from studio_folder_layout import overlay_bytes
 output=a.output.resolve();output.mkdir(parents=True,exist_ok=True);folder=output/('CurrencyStudio-'+VERSION);assert not folder.exists(),'Preserve existing export first'
 app=Path(build['exe']).parent;assert sha(app/'CurrencyStudio.exe')==build['sha256']and overlay_bytes(app/'CurrencyStudio.exe')==0
 folder.mkdir()
 for f in app.iterdir():
  if f.is_file()and(f.name=='CurrencyStudio.exe'or f.suffix.lower()=='.dll'):shutil.copy2(f,folder/f.name)
 shutil.copytree(app/'CashStudioData/App',folder/'CashStudioData/App');shutil.copytree(app/'Documents',folder/'Documents')
 for name in('START-EN.md',):shutil.copy2(ROOT/'Source/AuthorTools'/name,folder/'Documents'/name)
 for name in('RELEASE_NOTES.md',):shutil.copy2(ROOT/name,folder/'Documents'/name)
 for name in('COINS.md','PR5-COMPATIBILITY.md'):shutil.copy2(ROOT/'docs'/name,folder/'Documents'/name)
 assert not list(folder.rglob('*.zip'))and not list(folder.rglob('Settings.json'))and len(list(folder.rglob('*.exe')))==3
 files={f.relative_to(folder).as_posix():sha(f)for f in folder.rglob('*')if f.is_file()}
 archive=output/(folder.name+'-Standalone.zip');assert not archive.exists()
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name in sorted(files):z.write(folder/name,folder.name+'/'+name)
 with zipfile.ZipFile(archive)as z:
  assert z.testzip()is None
  for n,d in files.items():assert hashlib.sha256(z.read(folder.name+'/'+n)).hexdigest()==d
 report=dict(result='PASS',development=True,version=VERSION,folder=str(folder),zip=str(archive),zip_sha256=sha(archive),exe_sha256=build['sha256'],one_main_exe=True,overlay_bytes=0,coin_editor=True,compatibility_native=True,runtime_sha256=runtime,files=files,checks=['exact-release-source-build','compiled-15-coin-shapes-relief-and-banknotes','compiled-coin-wrappers','four-focused-native-clean-exits','old-new-tag-import-and-coin-selection','same-tag-UAH-conflict-documented'])
 write(ROOT/'Build/latest-auto-reserve-export.json',report);print(json.dumps({k:v for k,v in report.items()if k not in('files','runtime_sha256')},indent=2));raise SystemExit(0)
export=read(ROOT/'Build/latest-auto-reserve-export.json');archive=Path(export['zip']);exe=Path(export['folder'])/'CurrencyStudio.exe'
assert export['result']=='PASS'and export['version']==VERSION and sha(archive)==export['zip_sha256']and sha(exe)==build['sha256']
v.update(release_archive_sha256=sha(archive),release_exe_sha256=sha(exe),app_exe_sha256=sha(exe),release_archive_bytes=archive.stat().st_size,release_exe_bytes=exe.stat().st_size,release_core_sha256=build['core_sha256'])
write(ROOT/'release-provenance.json',v)
f=ROOT/'NEXUS_REVIEW.md';s=f.read_text(encoding='utf-8').replace('1.18.5','1.18.6').replace('0.11.3-alpha',RUNTIME)
s=re.sub(r'- Archive: .*',f'- Archive: `{archive.name}` ({archive.stat().st_size:,} bytes).',s);s=re.sub(r'- ZIP SHA-256: .*',f'- ZIP SHA-256: `{sha(archive)}`.',s);s=re.sub(r'- EXE SHA-256: .*',f'- EXE SHA-256: `{sha(exe)}`.',s)
start=s.index('## New in 1.18.6');end=s.index('## Changes and behavior',start)
s=s[:start]+'''## New in 1.18.6

Native collectible-drop pool registration, dedicated startup tag file with legacy
ZIP import, coin-aware tag preservation, complete core runtime refresh, source CLI
entry point and explicit foreign-currency quest pinning. Internal delayed tasks
share a driver registered at module load rather than registering engine actions
inside callbacks. No bridge, external-mod requirement, runtime downloader or
updater is introduced. Native generation still creates shipments.

Four focused native configurations passed with clean exit, using the installed
NewCurrencyCore 1.3.6 for joint checks. Same-tag UAH ownership conflict was also
reproduced and documented: it requires disabling one conflicting pack or choosing
a unique identity for a new series, not a runtime fight or silent save migration.
Fresh compiled-editor checks cover 15 shapes/optional relief, coin wrappers,
stock-currency banknotes and exact emitted runtime. Earlier broader saved-phone,
material and stress evidence remains historical; no full game suite or new full
save-file cold reload is claimed for this release.

'''+s[end:];f.write_text(s,encoding='utf-8')
validation='''# Validation — Currency Studio 1.18.6 Beta

Fresh source build and compiled editor checks passed: mixed banknote/coin,
coin-only and old-package upgrade, 15 coin templates and optional relief modes,
stock-currency changes, independent collectible artwork, frames, story plans and
coin wrappers. External Python was blocked for compiled checks, with source coin
templates hidden. Exact output Lua hashes match this release; one main EXE,
zero appended payload, no nested ZIP, archive CRC and per-file SHA256 verified.

The exact runtime passed four retained private native runs: standalone; with
NewCurrencyCore 1.3.6; with it plus New Banknotes/NewDenoms; and the full personal
9-currency, 44-note, 7-coin set with only the conflicting external UAH disabled in
a diagnostic snapshot. Cold tags and native supplies worked; explicit foreign
currencies were retained and a RUB5000 objective accepted 5000, rejecting 100.
All four runs returned to menu and exited cleanly. User files/saves were unchanged.

Same-tag conflict is confirmed, not fixed by this release: external UAH rewrites
the common UAH conversion rate to 45. Keeping our UAH rate 1 requires disabling
that external pack or using distinct identities for newly authored series.

Native contract checks cover scheduler intervals, stop/nested-add/error behavior,
collectible pool weights/chance and both currency handlers including late catalog
registration and read failure. Older stock sorter 500-coin, saved-phone cold-load,
large-pile and material results are historical, not newly rerun here. No full game
release suite, new full-save cold reload or statistical drop-rate test was run.
Independent builds need not be byte-identical. No antivirus certification or
Nexus approval guarantee is claimed.
''';(ROOT/'VALIDATION.md').write_text(validation,encoding='utf-8')
write(ROOT/'validation-summary.json',dict(result='PASS',version=VERSION,runtime_version=RUNTIME,validation_date='2026-12-09',source_modules=32,runtime_files=15,coin_shapes=15,source_sha256=build['source_sha256'],runtime_sha256=runtime,release_archive_sha256=sha(archive),release_exe_sha256=sha(exe),focused_native_clean_exits=4,compatibility_external_version='1.3.6',same_tag_UAH_conflict_documented=True,full_game_suite=False,new_full_save_cold_reload=False,historical_native_evidence=True,antivirus_certification=False))
write(ROOT/'ui-validation-summary.json',dict(result='PASS',version=VERSION,coin_editor=True,optional_relief=True,coin_wrappers=True,source_UI_checks=True,earlier_sorter_widget_review_historical=True))
print('Finalized',VERSION)
