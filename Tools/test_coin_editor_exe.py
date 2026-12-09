"""Verify the actual coin editor EXE with external Python blocked and templates hidden."""
import argparse,hashlib,json,os,shutil,subprocess,sys
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Source/AuthorTools/Studio'))
p=argparse.ArgumentParser();p.add_argument('--native-fixture',type=Path,help='Optional retained native fixture report; defaults to generated public review art');args=p.parse_args()
import coin_artwork as coins
from project_files import load_project
from studio_folder_layout import overlay_bytes
build=json.loads((ROOT/'Build/latest-standalone.json').read_text());proof=json.loads((ROOT/'Build/latest-coin-editor-test.json').read_text());assert build['result']==proof['result']=='PASS'
exe=Path(build['exe']);run=ROOT/'Build/ExeTests'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-coin-editor');run.mkdir(parents=True);shutil.copy2(__file__,run/Path(__file__).name)
rows=list(coins.catalogue().values());digests={r['id']:hashlib.sha256((coins.template(r['id'])/'atlas-contours.png').read_bytes()).hexdigest()for r in rows}
if args.native_fixture:
 game_fixture=json.loads(args.native_fixture.read_text())
else:
 # Self-contained reviewer fixture: no personal project, game install or private
 # diagnostics are needed to exercise all meshes and four optional relief modes.
 from PIL import Image,ImageDraw
 for face,color in(('front','#c69c47'),('back','#327c9a')):
  im=Image.new('RGB',(1024,1024),color);ImageDraw.Draw(im).ellipse((180,180,840,840),outline='white',width=24);im.save(run/(face+'.png'))
 Image.linear_gradient('L').resize((2048,2048)).save(run/'height.png')
 Image.new('RGB',(2048,2048),(128,128,255)).save(run/'normal.png')
 generated=[]
 for index,row in enumerate(rows):
  c=dict(value=str(index+1),shape=row['id'],front=str(run/'front.png'),back=str(run/'back.png'))
  if index==0:c['relief']=dict(mode='normal',normal_map=str(run/'normal.png'),strength=1)
  elif index==1:c['relief']=dict(mode='height',height_map=str(run/'height.png'),strength=2)
  elif index==2:c['relief']=dict(mode='scan',strength=2)
  elif index==3:c['relief']=dict(mode='faces',height_front=str(run/'front.png'),height_back=str(run/'back.png'),strength=2)
  generated.append(c)
 game_path=run/'GeneratedCoins.json';game_path.write_text(json.dumps(dict(schema_version=1,currencies=[dict(id='ReviewCoins',code='RVC',name='Generated review coins',symbol='R',usd_rate=1,notes=[],coins=generated)]),indent=2))
 game_fixture={'project':str(game_path)}
project=load_project(proof['project']);coin=project['currencies'][0]['coins'][0];coins.compose(coin,run/'expected.png')
temp=run/'SystemTemp';temp.mkdir();env=os.environ.copy();env.update(PATH=str(Path(os.environ['SystemRoot'])/'System32'),PYTHONHOME=str(run/'NoPython'),PYTHONPATH='',TEMP=str(temp),TMP=str(temp))
for key in ['TCL_LIBRARY','TK_LIBRARY']:env.pop(key,None)
source=coins.LIBRARY.resolve();hidden=(run/'HiddenCoinTemplate').resolve();assert source.is_relative_to(ROOT.resolve())and not hidden.exists()
pile_source=ROOT/'Source/AuthorTools/Studio/CoinPileTemplate';pile_hidden=run/'HiddenCoinPileTemplate'
shutil.move(str(source),str(hidden));shutil.move(str(pile_source),str(pile_hidden));cases=[]
try:
 for r in rows:
  out=run/(r['id']+'.png');report=run/(r['id']+'.json')
  command=[str(exe),'--coin-template',r['id'],'--output',str(out),'--report',str(report)]
  p=subprocess.run(command,cwd=run,env=env,capture_output=True,timeout=45)
  result=json.loads(report.read_text())if report.exists()else{}
  assert p.returncode==0 and result.get('result')=='PASS'and result['compiled'],(r['id'],result)
  assert hashlib.sha256(out.read_bytes()).hexdigest()==digests[r['id']]
  cases.append(r['id'])
 report=run/'atlas-report.json';out=run/'actual-atlas.png'
 command=[str(exe),'--export-coin',proof['project'],'--currency','CTC','--output',str(out),'--report',str(report)]
 p=subprocess.run(command,cwd=run,env=env,capture_output=True,timeout=60);result=json.loads(report.read_text())if report.exists()else{}
 assert p.returncode==0 and result.get('result')=='PASS'and result['compiled'],result
 assert out.read_bytes()==(run/'expected.png').read_bytes()
 game_report=run/'coin-game-build.json'
 p=subprocess.run([str(exe),'--build-project',game_fixture['project'],'--output',str(run/'CoinGame'),'--report',str(game_report)],cwd=run,env=env,capture_output=True,timeout=180)
 game=json.loads(game_report.read_text())if game_report.exists()else{}
 assert p.returncode==0 and game.get('compiled')and game.get('coins')==15,game
 import builder
 info=builder.base_info(game['zip']);assert len(info['packs'][0]['coins'])==15
 for row in info['packs'][0]['coins'][:3]:
  assert row.get('normal')and row.get('relief',{}).get('mode')in ['normal','height','scan']
 assert info['packs'][0]['coins'][3].get('normal')and info['packs'][0]['coins'][3]['relief']['mode']=='faces'
 assert not info['packs'][0]['coins'][4].get('normal')
 runtime=Path(game['folder'])/builder.MOD/'Scripts'
 for src in(ROOT/'Source/Scripts').glob('*.lua'):assert (runtime/src.name).read_bytes()==src.read_bytes()
 assert {p.name for p in runtime.glob('*.lua')}=={p.name for p in(ROOT/'Source/Scripts').glob('*.lua')}
 assert len(list((Path(game['folder'])/'Content/Paks/~mods').glob('CurrencyFrameworkCoins_*')))==3
 native_project=json.loads((ROOT/'Build/latest-source-test.json').read_text())['native_project'];native_report=run/'banknote-regression.json'
 p=subprocess.run([str(exe),'--build-project',native_project,'--output',str(run/'Banknotes'),'--report',str(native_report)],cwd=run,env=env,capture_output=True,timeout=180)
 native=json.loads(native_report.read_text())if native_report.exists()else{};assert p.returncode==0 and native.get('compiled'),native
 sys.path.insert(0,str(ROOT/'Tools'));import native_review_fixture;native_review_fixture.verify(native['folder'])
finally:
 assert hidden.is_dir()and not source.exists();shutil.move(str(hidden),str(source))
 assert pile_hidden.is_dir()and not pile_source.exists();shutil.move(str(pile_hidden),str(pile_source))
assert overlay_bytes(exe)==0 and not list(exe.parent.rglob('*.zip'))
assert not list(temp.iterdir())
report=dict(result='PASS',version=build['version'],exe_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),templates=len(cases),original_template_bytes=True,atlas_exact=True,external_python_blocked=True,source_templates_hidden=True,source_coin_reserves_hidden=True,coin_game_build=game,banknote_regression=True,overlay_bytes=0,game_modified=False,run=str(run))
report['optional_coin_relief']=True
report['face_height_images']=True
(run/'result.json').write_text(json.dumps(report,indent=2));(ROOT/'Build/latest-coin-editor-exe.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
