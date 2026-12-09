"""Bind reviewed 1.19.0 source, focused checks and standalone release artifacts."""
import argparse,hashlib,json,re,shutil,sys,zipfile
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();write=lambda p,v:p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
p=argparse.ArgumentParser();p.add_argument('--native-proof',required=True,type=Path);p.add_argument('--output',type=Path);m=p.add_mutually_exclusive_group();m.add_argument('--package',action='store_true');m.add_argument('--finalize',action='store_true');a=p.parse_args()
VERSION='1.19.0-beta';RUNTIME='0.12.0-alpha';proof=read(a.native_proof);runtime={f.name:sha(f)for f in(ROOT/'Source/Scripts').glob('*.lua')}
assert proof['result']=='PASS'and proof['native_clean_exits']==3 and proof['story_delivery_cases']==5 and proof['pending_chat_cold']and proof['runtime_sha256']==runtime
v=read(ROOT/'release-provenance.json');sources={f.relative_to(ROOT).as_posix():sha(f)for f in(ROOT/'Source/AuthorTools/Studio').glob('*.py')}
if not a.package and not a.finalize:
 h=ROOT/'Build/History'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-1187');h.mkdir(parents=True)
 for name in('release-provenance.json','NEXUS_REVIEW.md','VALIDATION.md','validation-summary.json','ui-validation-summary.json'):shutil.copy2(ROOT/name,h/name)
 v.update(version=VERSION,runtime_version=RUNTIME,previous_public_release='v1.18.7-beta',release_archive='CurrencyStudio-'+VERSION+'-Standalone.zip',compiled_as_development_snapshot=True,source_sha256=sources,runtime_sha256={'Source/Scripts/'+n:d for n,d in runtime.items()})
 write(ROOT/'release-provenance.json',v);print('Prepared',VERSION);raise SystemExit(0)
build=read(ROOT/'Build/latest-standalone.json');assert build['result']=='PASS'and build['version']==VERSION and build['source_sha256']==sources==v['source_sha256']
assert v['runtime_sha256']=={'Source/Scripts/'+n:d for n,d in runtime.items()}
for name in('latest-quest-authoring.json','latest-quest-authoring-exe.json','latest-source-test.json','latest-currency-series.json','latest-currency-series-exe.json','latest-coin-editor-test.json','latest-coin-relief-test.json','latest-coin-roll-artwork-test.json','latest-coin-editor-exe.json','latest-coin-roll-artwork-exe.json'):assert read(ROOT/'Build'/name)['result']=='PASS',name
assert read(ROOT/'Build/latest-source-test.json')['exact_release_sources']
for name in('latest-quest-authoring-exe.json','latest-currency-series-exe.json','latest-coin-editor-exe.json','latest-coin-roll-artwork-exe.json'):assert read(ROOT/'Build'/name)['exe_sha256']==build['sha256']
if a.package:
 assert a.output;sys.path.insert(0,str(ROOT/'Tools'));from studio_folder_layout import overlay_bytes
 output=a.output.resolve();output.mkdir(parents=True,exist_ok=True);folder=output/('CurrencyStudio-'+VERSION);assert not folder.exists()
 app=Path(build['exe']).parent;assert sha(app/'CurrencyStudio.exe')==build['sha256']and overlay_bytes(app/'CurrencyStudio.exe')==0
 folder.mkdir()
 for f in app.iterdir():
  if f.is_file()and(f.name=='CurrencyStudio.exe'or f.suffix.lower()=='.dll'):shutil.copy2(f,folder/f.name)
 shutil.copytree(app/'CashStudioData/App',folder/'CashStudioData/App');shutil.copytree(app/'Documents',folder/'Documents')
 for source in(ROOT/'Source/AuthorTools/START-EN.md',ROOT/'RELEASE_NOTES.md',ROOT/'docs/COINS.md',ROOT/'docs/CURRENCY-SERIES.md',ROOT/'docs/QUEST-EDITOR.md'):shutil.copy2(source,folder/'Documents'/source.name)
 assert not list(folder.rglob('*.zip'))and not list(folder.rglob('Settings.json'))and len(list(folder.rglob('*.exe')))==3
 files={f.relative_to(folder).as_posix():sha(f)for f in folder.rglob('*')if f.is_file()};archive=output/(folder.name+'-Standalone.zip');assert not archive.exists()
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name in sorted(files):z.write(folder/name,folder.name+'/'+name)
 with zipfile.ZipFile(archive)as z:
  assert z.testzip()is None
  for n,d in files.items():assert hashlib.sha256(z.read(folder.name+'/'+n)).hexdigest()==d
 report=dict(result='PASS',development=True,version=VERSION,folder=str(folder),zip=str(archive),zip_sha256=sha(archive),exe_sha256=build['sha256'],one_main_exe=True,overlay_bytes=0,coin_editor=True,quest_editor_native=True,runtime_sha256=runtime,files=files,checks=['exact-source','case-insensitive-identities','two-series-build-import','independent-regular-collectible-frames','minimum-window-scroll','compiled-CLI','15-coin-shapes-and-wrappers','custom-darknet-clients-and-portrait','native-random-client','branching-phone-chats','five-story-deliveries','three-focused-native-clean-exits','active-and-available-quest-cold-reload'])
 write(ROOT/'Build/latest-auto-reserve-export.json',report);print('Packaged',archive);raise SystemExit(0)
export=read(ROOT/'Build/latest-auto-reserve-export.json');archive=Path(export['zip']);exe=Path(export['folder'])/'CurrencyStudio.exe';assert sha(archive)==export['zip_sha256']and sha(exe)==build['sha256']
v.update(release_archive_sha256=sha(archive),release_exe_sha256=sha(exe),app_exe_sha256=sha(exe),release_archive_bytes=archive.stat().st_size,release_exe_bytes=exe.stat().st_size,release_core_sha256=build['core_sha256']);write(ROOT/'release-provenance.json',v)
f=ROOT/'NEXUS_REVIEW.md';s=f.read_text(encoding='utf-8').replace('1.18.7','1.19.0').replace('0.11.5-alpha',RUNTIME).replace('32 Python modules','36 Python modules').replace(';15 Lua runtime files',';17 Lua runtime files')
s=re.sub(r'- Archive: .*',f'- Archive: `{archive.name}` ({archive.stat().st_size:,} bytes).',s);s=re.sub(r'- ZIP SHA-256: .*',f'- ZIP SHA-256: `{sha(archive)}`.',s);s=re.sub(r'- EXE SHA-256: .*',f'- EXE SHA-256: `{sha(exe)}`.',s)
s=s.replace('.\\.venv\\Scripts\\python.exe -B Tools/test_review_source.py','.\\.venv\\Scripts\\python.exe -B Tools/test_quest_authoring.py\n.\\.venv\\Scripts\\python.exe -B Tools/test_review_source.py')
s=s.replace('.\\.venv\\Scripts\\python.exe -B Tools/test_coin_editor_exe.py','.\\.venv\\Scripts\\python.exe -B Tools/test_quest_authoring_exe.py\n.\\.venv\\Scripts\\python.exe -B Tools/test_coin_editor_exe.py')
start=s.index('## New in 1.19.0');end=s.index('## Changes and behavior',start)
s=s[:start]+'''## New in 1.19.0

The reviewed Quest Editor PR adds custom Darknet clients with optional PNG
portraits, optional use of those clients for random jobs, branching conversations
in the native phone Messenger, custom chapter titles/rewards and several specific
banknote amount requirements in one chapter. Integration fixes preserve titles
and conversations for coin chapters and remove overlapping currency controls.
The editor bundles/refreshed all 17 Lua files together when rebuilding old packs.
See [quest editor](docs/QUEST-EDITOR.md) for use and save compatibility.

Generated-fixture source/editor and actual compiled CLI checks passed, including
portable portraits, branching data, Lua keyword serialization and imported packs
missing the two new runtime modules. Three focused native clean-exit runs used
NewCurrencyCore 1.3.6: five shipment variants with genuine 5-15% buffers, objective
validation, clients/portrait, a native generated random job, native phone replies
and cold reload of active multi-objective progress, a pending conversation and a
saved coin offer with pre-acceptance shipment repair. The previous private save
was restored. No full game/stress suite was run; no external mod is required.

'''+s[end:];f.write_text(s,encoding='utf-8')
validation='''# Validation — Currency Studio 1.19.0 Beta

Source/editor smoke checks use generated note/coin/portrait fixtures: custom
clients, rewards/titles, multi-denomination requirements, coin-title/chat support,
branching chat settings, Lua reserved-word keys, portable project save/reopen,
portrait ZIP import/rebuild and complete refresh of an older package missing the
two new Lua modules. Dialog save controls were exercised. Series identities,
legacy frames, stock-currency/collectible and coin/relief/wrapper regressions pass.
Fresh compiled CLI checks build custom story, imported and random-client-only
packages with external Python blocked. Output scripts match all 17 source files.

The exact runtime passed three focused native private runs with clean menu/exit0,
including NewCurrencyCore 1.3.6. Five deliveries cover multiple requirements,
100-note packs, plastic blocks, cleaning and coins, with genuine goal +5-15% and
required denomination quantities. Native validation accepts a clean mixed return
case for both objectives and rejects a wrong denomination in pure cases. Custom
clients and portrait load; an actual generated random job uses the selected
client. Accepting the authored story starts its phone chart; the first reply
opens the nested branch with the same sender. After a cold reload, two active
objectives retain partial progress100/0, the client and pending reply remain, and
an available coin quest repairs empty starting objects immediately before
acceptance. The previous private Slot2 was restored; actual game files unchanged.

Native generator shipments are inspected, not replaced with MoneyPile. No full
game/performance suite, statistical generation study or complete play-through of
every authored dialogue route is claimed. Probe syntax/introspection/fast-forward
experiments and disk-pressure failures remain in diagnostic history. One probe
crashed during an invalid reflection cast; it was removed from the probe, with no
production-runtime change. No antivirus certification or Nexus approval guarantee.

Standalone packaging checks one top-level application EXE, zero appended payload,
no nested ZIPs/private projects/diagnostics, archive CRC and per-file hashes.
'''
(ROOT/'VALIDATION.md').write_text(validation,encoding='utf-8')
write(ROOT/'validation-summary.json',dict(result='PASS',version=VERSION,runtime_version=RUNTIME,validation_date='2026-12-10',source_modules=len(sources),runtime_files=len(runtime),source_sha256=sources,runtime_sha256=runtime,release_archive_sha256=sha(archive),release_exe_sha256=sha(exe),focused_native_clean_exits=3,story_delivery_cases=5,custom_clients=True,branching_chats=True,pending_chat_cold=True,active_objectives_cold=2,full_game_suite=False,antivirus_certification=False))
write(ROOT/'ui-validation-summary.json',dict(result='PASS',version=VERSION,quest_editor=True,client_dialog=True,phone_chat_dialog=True,portable_portraits=True,series_labels=True,coin_editor=True,optional_relief=True,coin_wrappers=True))
print('Finalized',VERSION)
