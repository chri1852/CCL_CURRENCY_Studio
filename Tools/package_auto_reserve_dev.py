"""Export a verified standalone editor, excluding settings/caches/test data."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Source/AuthorTools/Studio'))
from studio_version import VERSION
from studio_folder_layout import overlay_bytes
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True,type=Path);p.add_argument('--story-reload-proof',type=Path);p.add_argument('--collectible-spawn-proof',type=Path);p.add_argument('--custom-frames-proof',type=Path);p.add_argument('--coin-editor-proof',type=Path);p.add_argument('--coin-integration-proof',type=Path);p.add_argument('--coin-roll-artwork-proof',type=Path);p.add_argument('--coin-sorter-proof',type=Path);a=p.parse_args()
current_runtime={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in(ROOT/'Source/Scripts').glob('*.lua')}
sorter=None
if a.coin_sorter_proof:
 sorter=json.loads(a.coin_sorter_proof.read_text());assert sorter['result']=='PASS'and sorter['random_pile']==500 and sorter['clean_exit']and sorter['widget_render_targets_reviewed']
 assert sorter['runtime_sha256']==current_runtime and sorter['no_partial_rolls']and sorter['locked_outlets']and sorter['money_and_ids']and sorter['pool_restore']
 assert sorter['accepted']==sorter['full_rolls']*20+sorter['remaining_in_slots']and sorter['accepted']+sorter['returned']==500
def compatible_historical_runtime(previous):
 if previous==current_runtime:return True
 # Reuse coin art/story evidence only with the exact new native-tested adapter;
 # none of their runtime implementations may otherwise differ.
 return sorter is not None and set(previous)==set(current_runtime)and all(previous[n]==h for n,h in current_runtime.items()if n!='CFMachines.lua')
if a.coin_integration_proof:
 integration=json.loads(a.coin_integration_proof.read_text());assert integration['result']=='PASS'and integration['cold_reload']and integration['native_readable_artwork']
 assert compatible_historical_runtime(integration['runtime_sha256'])
if a.coin_editor_proof:
 proof=json.loads(a.coin_editor_proof.read_text());assert proof['result']=='PASS'and proof['backend']=='studio'and proof['templates']==15
 for name in ['latest-coin-editor-test.json','latest-coin-editor-exe.json']:
  coin_test=json.loads((ROOT/'Build'/name).read_text());assert coin_test['result']=='PASS'
 baseline=json.loads((ROOT/'release-provenance.json').read_text())
 if not a.coin_integration_proof:assert baseline['runtime_sha256']=={f.relative_to(ROOT).as_posix():hashlib.sha256(f.read_bytes()).hexdigest()for f in(ROOT/'Source/Scripts').glob('*.lua')}
if a.custom_frames_proof:
 path=a.custom_frames_proof
 if path.suffix=='.txt':path=Path(path.read_text(encoding='utf-8-sig').strip())/'validation.json'
 proof=json.loads(path.read_text(encoding='utf-8-sig'))
 assert proof['result']=='PASS'and not proof['real_game_modified']
 assert proof['runtime_sha256']=={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in(ROOT/'Source/Scripts').glob('*.lua')}
 custom=json.loads((ROOT/'Build/latest-pr3-exe.json').read_text());assert custom['result']=='PASS'
if a.story_reload_proof:
 proof=json.loads(a.story_reload_proof.read_text())
 assert proof['result']=='PASS'and proof['original_unchanged']
 assert proof['fixed_runtime_sha256']=={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in(ROOT/'Source/Scripts').glob('*.lua')}
if a.collectible_spawn_proof:
 path=a.collectible_spawn_proof
 if path.suffix=='.txt':path=Path(path.read_text(encoding='utf-8-sig').strip())/'validation.json'
 proof=json.loads(path.read_text(encoding='utf-8-sig'))
 assert proof['result']=='PASS'and not proof['real_game_modified']
 assert proof['runtime_sha256']=={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in(ROOT/'Source/Scripts').glob('*.lua')}
output=a.output.resolve();output.mkdir(parents=True,exist_ok=True)
build=json.loads((ROOT/'Build/latest-standalone.json').read_text())
proofs=[json.loads((ROOT/'Build'/name).read_text())for name in('latest-auto-reserve-test.json','latest-auto-reserve-native.json','latest-auto-reserve-exe.json')]
assert all(proof['result']=='PASS'for proof in proofs)
source=Path(build['exe']).parent
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
assert build['version']==VERSION
assert build['source_sha256']=={p.relative_to(ROOT).as_posix():sha(p)for p in (ROOT/'Source/AuthorTools/Studio').glob('*.py')}
compiled=json.loads((ROOT/'Build/latest-coin-editor-exe.json').read_text())if a.coin_editor_proof else proofs[2]
assert sha(source/'CurrencyStudio.exe')==compiled['exe_sha256']==build['sha256']
name='CurrencyStudio-'+VERSION
target=(output/name).resolve();assert target.parent==output
history=ROOT/'Build/History'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-dev-export');history.mkdir(parents=True)
shutil.copy2(__file__,history/Path(__file__).name)
if target.exists():
 assert target.is_relative_to(output)and history.resolve().is_relative_to(ROOT.resolve())
 shutil.move(str(target),str(history/'previous-folder'))
target.mkdir()
for file in source.iterdir():
 if file.is_file()and(file.name=='CurrencyStudio.exe'or file.suffix.lower()=='.dll'):
  shutil.copy2(file,target/file.name)
shutil.copytree(source/'CashStudioData/App',target/'CashStudioData/App')
shutil.copytree(source/'Documents',target/'Documents')
shutil.copy2(ROOT/'Source/AuthorTools/START-EN.md',target/'Documents/START-EN.md')
shutil.copy2(ROOT/'RELEASE_NOTES.md',target/'Documents/RELEASE_NOTES.md')
if(ROOT/'docs/COLLECTIBLE-PREVIEW.md').is_file():shutil.copy2(ROOT/'docs/COLLECTIBLE-PREVIEW.md',target/'Documents/COLLECTIBLE-PREVIEW.md')
if(ROOT/'docs/CUSTOM-FRAMES.md').is_file():shutil.copy2(ROOT/'docs/CUSTOM-FRAMES.md',target/'Documents/CUSTOM-FRAMES.md')
if a.coin_editor_proof:shutil.copy2(ROOT/'docs/COINS.md',target/'Documents/COINS.md')
shutil.copy2(ROOT/'docs/AUTO-RESERVE.md',target/'Documents/AUTO-RESERVE.md')
shutil.copy2(ROOT/'docs/RESERVE-BENCHMARK-RESULTS.md',target/'Documents/PILE-BENCHMARK.md')
assert overlay_bytes(target/'CurrencyStudio.exe')==0
assert {path.name for path in target.iterdir()if path.is_dir()}=={'CashStudioData','Documents'}
assert not list(target.rglob('*.zip'))
assert not list(target.rglob('Settings.json'))
assert len(list(target.rglob('*.exe')))==3
files={file.relative_to(target).as_posix():sha(file)for file in target.rglob('*')if file.is_file()}
archive=output/(name+'-Standalone.zip')
if archive.exists():shutil.copy2(archive,history/'previous.zip')
pending=history/archive.name
with zipfile.ZipFile(pending,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for relative in sorted(files):z.write(target/relative,name+'/'+relative)
with zipfile.ZipFile(pending)as z:
 assert z.testzip()is None
 for relative,digest in files.items():assert hashlib.sha256(z.read(name+'/'+relative)).hexdigest()==digest
shutil.copy2(pending,archive)
# Keep existing local working data/installation backups usable at their recorded
# paths. Restore only after the clean release ZIP has been verified and written;
# these files are deliberately absent from the public archive/file manifest.
previous_data=history/'previous-folder/CashStudioData'
if previous_data.is_dir():
 for child in previous_data.iterdir():
  if child.name in('App','Temp','Runtime'):continue
  dest=target/'CashStudioData'/child.name
  assert child.resolve().is_relative_to(history.resolve())and dest.resolve().is_relative_to(target.resolve())and not dest.exists()
  if child.is_dir():shutil.copytree(child,dest)
  elif child.is_file():shutil.copy2(child,dest)
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
report=dict(result='PASS',development=build['development'],version=VERSION,source_commit=commit,
 folder=str(target),zip=str(archive),zip_sha256=sha(archive),exe_sha256=sha(target/'CurrencyStudio.exe'),
 one_main_exe=True,overlay_bytes=0,variant_count=64,checks=['source-and-UI','native-12-slot','compiled-hermetic-build'],
 files=files)
if a.story_reload_proof:
 report['checks']=['source-and-UI','historical-native-reserve-assets','saved-story-cold-reload-and-accept','compiled-runtime-payload-hashes']
 report['story_reload_native']=True
if a.collectible_spawn_proof:
 report['checks']=['source-and-UI','collectible-spawn-unit','collectible-spawn-native-tags-and-textures','compiled-runtime-payload-hashes','historical-native-reserve-assets']
 report['collectible_spawn_native']=True
if a.custom_frames_proof:
 report['checks']=['custom-frame-source-and-UI','custom-frame-native-combinations-and-artwork','compiled-custom-frames-hermetic','compiled-runtime-payload-hashes','historical-native-reserve-assets']
 report['custom_frames_native']=True
if a.coin_editor_proof:
 report['checks']=['coin-editor-source-and-UI','original-template-save','studio-compositor-15-native-shapes','compiled-coin-templates-and-atlas','historical-native-reserve-assets']
 report['coin_editor']=True;report['coin_game_integration']=False
if a.coin_integration_proof:
 assert compiled['coin_game_build']['coins']==15 and compiled['banknote_regression']
 report['coin_game_integration']=True;report['coin_native_proof']=str(a.coin_integration_proof)
 report['checks']=['coin-editor-source-and-UI','original-15-template-save','native-15-shape-values-and-materials','native-450-coin-pile-and-20-coin-rolls','native-cold-reload-and-clean-exit','native-readable-front-back-artwork','compiled-15-coin-package-hermetic','compiled-banknote-regression','historical-banknote-reserve-assets']
 if integration.get('coin_quests'):
  if not a.coin_roll_artwork_proof:
   source=json.loads((ROOT/'../../Diagnostics/latest-coin-quests-source.json').resolve().read_text())
   quest_exe=json.loads((ROOT/'../../Diagnostics/latest-coin-quests-exe.json').resolve().read_text())
   assert source['result']=='PASS'and quest_exe['result']=='PASS'and quest_exe['exe_sha256']==build['sha256']
   assert source['source_sha256']=={**build['source_sha256'],**{'Source/Scripts/'+name:digest for name,digest in integration['runtime_sha256'].items()}}
   report['checks']+=['coin-package-checklist-and-preview','compiled-coin-selection-and-story-plans']
  report['coin_quests']=True;report['checks']+=['native-story-coins-200-and-2000','native-random-cash-coin-filler','native-random-coin-activity','saved-phone-offer-acceptance-with-money']
 if integration.get('optional_relief'):
  assert compiled.get('optional_coin_relief')
  relief=json.loads((ROOT/'Build/latest-coin-relief-test.json').read_text());assert relief['result']=='PASS'
  report['optional_coin_relief']=True;report['checks']+=['optional-height-normal-scan-source-and-UI','native-relief-on-coins-piles-rolls','flat-default-unchanged']
  if relief.get('face_heights'):
   assert relief['no_type_selector']and relief['one_side_allowed']and relief['generate_button_on_editor']and compiled['face_height_images']
   report['simple_face_heights']=True;report['checks']+=['separate-face-heights-and-direct-generation-button','compiled-automatic-height-atlas-and-normal']
if a.coin_roll_artwork_proof:
 native=json.loads(a.coin_roll_artwork_proof.read_text());source=json.loads((ROOT/'Build/latest-coin-roll-artwork-test.json').read_text());compiled_roll=json.loads((ROOT/'Build/latest-coin-roll-artwork-exe.json').read_text())
 assert native['result']==source['result']==compiled_roll['result']=='PASS'
 assert native['unchanged_runtime']and native['clean_exit']and native['runtime_sha256']==integration['runtime_sha256']
 assert native['custom_perfect']and native['custom_mixed']and native['automatic_fallback']and source['clear_to_automatic']and source['portable']and source['import_rebuild']
 assert compiled_roll['exe_sha256']==build['sha256']and compiled_roll['compiled_templates']
 report['coin_roll_artwork']=True;report['coin_roll_native_proof']=str(a.coin_roll_artwork_proof)
 report['checks']+=['custom-perfect-and-common-roll-artwork','native-roll-wrapper-materials-and-pool-restore','automatic-wrapper-fallback','portable-custom-wrapper-import-rebuild','compiled-native-roll-guide-and-blank-template']
if sorter:
 report.update(coin_sorter=True,coin_sorter_native_proof=str(a.coin_sorter_proof),runtime_sha256=current_runtime)
 report['checks']+=['native-500-random-coins-accounted','locked-four-outlets-full20-only','native-USD-control-and-foreign-reject','coin-sorter-button-and-screen-icons','coin-sorter-pool-restore-and-GC','coin-sorter-widget-render-review']
(output/(name+'-SHA256SUMS.txt')).write_text(sha(archive)+'  '+archive.name+'\n'+sha(target/'CurrencyStudio.exe')+'  '+name+'/CurrencyStudio.exe\n')
(ROOT/'Build/latest-auto-reserve-export.json').write_text(json.dumps(report,indent=2))
print(json.dumps({k:v for k,v in report.items()if k!='files'},indent=2))
