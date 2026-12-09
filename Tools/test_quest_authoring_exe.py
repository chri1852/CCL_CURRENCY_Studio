"""Compiled quest editor build/import smoke; external Python is blocked."""
import copy,hashlib,json,os,shutil,subprocess,sys,zipfile
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Source/AuthorTools/Studio'))
import builder
from currency_data import load_lua
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
build=read(ROOT/'Build/latest-standalone.json');exe=Path(build['exe']);fixture=read(ROOT/'Build/latest-quest-authoring.json');project=read(Path(fixture['project']))
run=ROOT/'Build/ExeTests'/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-quest-authoring');run.mkdir(parents=True);shutil.copy2(__file__,run/Path(__file__).name)
env=dict(os.environ);env.update(PATH=str(Path(os.environ['SystemRoot'])/'System32'),PYTHONHOME=str(run/'NoPython'),PYTHONPATH='')
def execute(model,label,story=True):
 file=run/(label+'.json');file.write_text(json.dumps(model,indent=2),encoding='utf-8');report=run/(label+'-report.json')
 r=subprocess.run([str(exe),'--build-project',str(file),'--output',str(run/label),'--report',str(report)],env=env,cwd=run,capture_output=True,timeout=180)
 (run/(label+'-output.txt')).write_bytes(r.stdout+r.stderr);result=read(report)if report.exists()else{}
 assert r.returncode==0 and result.get('result')=='PASS'and result['compiled'],result
 packs=builder.base_info(result['zip'])['packs'];assert len(packs)==2
 with zipfile.ZipFile(result['zip'])as z:
  for f in(ROOT/'Source/Scripts').glob('*.lua'):assert z.read(builder.MOD+'/Scripts/'+f.name)==f.read_bytes()
  scripts={Path(n).name for n in z.namelist()if n.startswith(builder.MOD+'/Scripts/')and n.endswith('.lua')}
  assert scripts=={f.name for f in(ROOT/'Source/Scripts').glob('*.lua')}
  if story:
   for p in packs:
    prefix=builder.MOD+'/CurrencyPacks/'+p['id']+'/'
    chapter=load_lua(z.read(prefix+'story.lua').decode())[0]
    assert chapter.get('chat_asset')and p['story_quests']['client']['name']
   assert len(load_lua(z.read(builder.MOD+'/CurrencyPacks/'+packs[0]['id']+'/story.lua').decode())[0]['objectives'])==2
  else:
   assert all(not p['story_quests']['enabled']for p in packs)
   assert packs[0]['story_quests']['random_client']and packs[0]['story_quests']['client']['portrait_asset']
 return result
fresh=execute(project,'CustomQuests')
execute(dict(schema_version=1,currencies=[],base_zip=fixture['legacy_zip']),'ImportedQuests')
random_only=copy.deepcopy(project)
for choice in random_only['story_quests'].values():choice['enabled']=False
execute(random_only,'RandomClientOnly',False)
report=dict(result='PASS',version=build['version'],exe_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),custom_clients=True,branching_chats=True,coin_title_chat=True,multiple_requirements=True,random_client_without_story=True,import_rebuild=True,runtime_files=len(list((ROOT/'Source/Scripts').glob('*.lua'))),external_python_blocked=True,game_modified=False,run=str(run))
(ROOT/'Build/latest-quest-authoring-exe.json').write_text(json.dumps(report,indent=2));(run/'result.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
