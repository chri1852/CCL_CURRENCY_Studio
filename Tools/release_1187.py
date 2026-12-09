"""Bind reviewed 1.18.7 source, focused checks and standalone release artifacts."""
import argparse,hashlib,json,re,shutil,sys,zipfile
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();write=lambda p,v:p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
p=argparse.ArgumentParser();p.add_argument('--native-proof',required=True,type=Path);p.add_argument('--output',type=Path);m=p.add_mutually_exclusive_group();m.add_argument('--package',action='store_true');m.add_argument('--finalize',action='store_true');a=p.parse_args()
VERSION='1.18.7-beta';RUNTIME='0.11.5-alpha';proof=read(a.native_proof);runtime={f.name:sha(f)for f in(ROOT/'Source/Scripts').glob('*.lua')}
assert proof['result']=='PASS'and proof['native_clean_exits']==2 and proof['independent_frames']==4 and proof['cold_objects']==5 and proof['runtime_sha256']==runtime
v=read(ROOT/'release-provenance.json');sources={f.relative_to(ROOT).as_posix():sha(f)for f in(ROOT/'Source/AuthorTools/Studio').glob('*.py')}
if not a.package and not a.finalize:
 h=ROOT/'Build/History'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-1187');h.mkdir(parents=True)
 for name in('release-provenance.json','NEXUS_REVIEW.md','VALIDATION.md','validation-summary.json','ui-validation-summary.json'):shutil.copy2(ROOT/name,h/name)
 v.update(version=VERSION,runtime_version=RUNTIME,previous_public_release='v1.18.6-beta',release_archive='CurrencyStudio-'+VERSION+'-Standalone.zip',compiled_as_development_snapshot=True,source_sha256=sources,runtime_sha256={'Source/Scripts/'+n:d for n,d in runtime.items()})
 write(ROOT/'release-provenance.json',v);print('Prepared',VERSION);raise SystemExit(0)
build=read(ROOT/'Build/latest-standalone.json');assert build['result']=='PASS'and build['version']==VERSION and build['source_sha256']==sources==v['source_sha256']
assert v['runtime_sha256']=={'Source/Scripts/'+n:d for n,d in runtime.items()}
for name in('latest-source-test.json','latest-currency-series.json','latest-currency-series-exe.json','latest-coin-editor-test.json','latest-coin-relief-test.json','latest-coin-roll-artwork-test.json','latest-coin-editor-exe.json','latest-coin-roll-artwork-exe.json'):assert read(ROOT/'Build'/name)['result']=='PASS',name
assert read(ROOT/'Build/latest-source-test.json')['exact_release_sources']
for name in('latest-currency-series-exe.json','latest-coin-editor-exe.json','latest-coin-roll-artwork-exe.json'):assert read(ROOT/'Build'/name)['exe_sha256']==build['sha256']
if a.package:
 assert a.output;sys.path.insert(0,str(ROOT/'Tools'));from studio_folder_layout import overlay_bytes
 output=a.output.resolve();output.mkdir(parents=True,exist_ok=True);folder=output/('CurrencyStudio-'+VERSION);assert not folder.exists()
 app=Path(build['exe']).parent;assert sha(app/'CurrencyStudio.exe')==build['sha256']and overlay_bytes(app/'CurrencyStudio.exe')==0
 folder.mkdir()
 for f in app.iterdir():
  if f.is_file()and(f.name=='CurrencyStudio.exe'or f.suffix.lower()=='.dll'):shutil.copy2(f,folder/f.name)
 shutil.copytree(app/'CashStudioData/App',folder/'CashStudioData/App');shutil.copytree(app/'Documents',folder/'Documents')
 for source in(ROOT/'Source/AuthorTools/START-EN.md',ROOT/'RELEASE_NOTES.md',ROOT/'docs/COINS.md',ROOT/'docs/CURRENCY-SERIES.md'):shutil.copy2(source,folder/'Documents'/source.name)
 assert not list(folder.rglob('*.zip'))and not list(folder.rglob('Settings.json'))and len(list(folder.rglob('*.exe')))==3
 files={f.relative_to(folder).as_posix():sha(f)for f in folder.rglob('*')if f.is_file()};archive=output/(folder.name+'-Standalone.zip');assert not archive.exists()
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name in sorted(files):z.write(folder/name,folder.name+'/'+name)
 with zipfile.ZipFile(archive)as z:
  assert z.testzip()is None
  for n,d in files.items():assert hashlib.sha256(z.read(folder.name+'/'+n)).hexdigest()==d
 report=dict(result='PASS',development=True,version=VERSION,folder=str(folder),zip=str(archive),zip_sha256=sha(archive),exe_sha256=build['sha256'],one_main_exe=True,overlay_bytes=0,coin_editor=True,series_native=True,runtime_sha256=runtime,files=files,checks=['exact-source','case-insensitive-identities','two-series-build-import','independent-regular-collectible-frames','minimum-window-scroll','compiled-CLI','15-coin-shapes-and-wrappers','two-focused-native-clean-exits','five-object-cold-reload'])
 write(ROOT/'Build/latest-auto-reserve-export.json',report);print('Packaged',archive);raise SystemExit(0)
export=read(ROOT/'Build/latest-auto-reserve-export.json');archive=Path(export['zip']);exe=Path(export['folder'])/'CurrencyStudio.exe';assert sha(archive)==export['zip_sha256']and sha(exe)==build['sha256']
v.update(release_archive_sha256=sha(archive),release_exe_sha256=sha(exe),app_exe_sha256=sha(exe),release_archive_bytes=archive.stat().st_size,release_exe_bytes=exe.stat().st_size,release_core_sha256=build['core_sha256']);write(ROOT/'release-provenance.json',v)
f=ROOT/'NEXUS_REVIEW.md';s=f.read_text(encoding='utf-8').replace('1.18.6','1.18.7').replace('0.11.4-alpha',RUNTIME)
s=re.sub(r'- Archive: .*',f'- Archive: `{archive.name}` ({archive.stat().st_size:,} bytes).',s);s=re.sub(r'- ZIP SHA-256: .*',f'- ZIP SHA-256: `{sha(archive)}`.',s);s=re.sub(r'- EXE SHA-256: .*',f'- EXE SHA-256: `{sha(exe)}`.',s)
s=s.replace('.\\.venv\\Scripts\\python.exe -B Tools/test_review_source.py','.\\.venv\\Scripts\\python.exe -B Tools/test_currency_series.py\n.\\.venv\\Scripts\\python.exe -B Tools/test_review_source.py')
s=s.replace('.\\.venv\\Scripts\\python.exe -B Tools/test_coin_editor_exe.py','.\\.venv\\Scripts\\python.exe -B Tools/test_currency_series_exe.py\n.\\.venv\\Scripts\\python.exe -B Tools/test_coin_editor_exe.py')
start=s.index('## New in 1.18.7');end=s.index('## Changes and behavior',start)
s=s[:start]+'''## New in 1.18.7

Optional Series gives newly authored currency sets distinct gameplay tags while
keeping their display code. Several series can be built/imported in one package.
Final currency IDs and Pack IDs are checked case-insensitively. Regular and
collectible frame assets are separate per series, with legacy class paths retained.
The currency form scrolls; series labels and minimum-window controls stay usable.
See [CURRENCY-SERIES.md](docs/CURRENCY-SERIES.md) for identity and save behavior.

The exact Lua passed focused native checks with two UAH series and third-party
NewCurrencyCore 1.3.6 enabled: currency/rate separation, native 100-bill packs,
four distinct frame classes with insertion and cross-series rejection, bill/coin
objectives, generic coin selection and story coin supplies. Five native objects
retained their GUID/tag/currency after cold reload; both runs exited cleanly.
No full automated game release or performance suite was run. Existing conflicting
plain-UAH IDs are not silently migrated. No external mod is required.

'''+s[end:];f.write_text(s,encoding='utf-8')
validation='''# Validation — Currency Studio 1.18.7 Beta

Focused generated-fixture source/UI checks cover full-ID and Pack-ID collisions
including letter case, two same-code series with notes/coins/collectibles, separate
regular/collectible frames, ZIP merge/rebuild, portable projects, imported identity
locking and the 1120x790 scrollable currency form. Legacy tags/frame paths remain.
Fresh compiled CLI checks cover two series, coin-only, legacy, import/rebuild and
rejected collisions with external Python blocked and exact emitted Lua hashes.
Existing source and compiled coin checks passed for 15 shapes, optional relief,
stock-banknote regressions, perfect/mixed wrappers and independent rare artwork.

The exact 15 Lua files passed two private native clean-menu/exit-0 runs with
NewCurrencyCore 1.3.6 enabled: two UAH series plus foreign plain UAH, separate
currency/rates and bill/coin objective validation, native 100-bill packs, four
frame classes with native insertion and cross-series rejection, generic coin
selection and story coin supplies. Cold reload restored five saved object GUIDs,
tags and currencies. The previous private save was restored afterward.

No full game release/stress suite or statistical rare-drop test was run. Older
sorter/large-pile/broader quest results remain historical. No automatic migration
of old plain-UAH identities is performed. Independent builds need not be byte
identical; no antivirus certification or Nexus approval guarantee is claimed.

Standalone packaging verifies one top-level application EXE, zero appended
payload, no nested ZIPs/private projects/diagnostics, archive CRC and file hashes.
'''
(ROOT/'VALIDATION.md').write_text(validation,encoding='utf-8')
write(ROOT/'validation-summary.json',dict(result='PASS',version=VERSION,runtime_version=RUNTIME,validation_date='2026-12-09',source_modules=32,runtime_files=15,source_sha256=sources,runtime_sha256=runtime,release_archive_sha256=sha(archive),release_exe_sha256=sha(exe),focused_native_clean_exits=2,two_series=True,independent_frames=4,private_cold_objects=5,full_game_suite=False,antivirus_certification=False))
write(ROOT/'ui-validation-summary.json',dict(result='PASS',version=VERSION,currency_form_scroll=True,minimum_size='1120x790',series_labels=True,coin_editor=True,optional_relief=True,coin_wrappers=True))
print('Finalized',VERSION)
