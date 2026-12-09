"""Compiled series builds, legacy upgrade and identity rejection; no external Python.
Run test_currency_series.py and build.py first. No game is installed.
"""
import copy,hashlib,json,os,shutil,subprocess,sys
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Source/AuthorTools/Studio'))
import builder
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
fixture=read(ROOT/'Build/latest-currency-series.json');project=read(Path(fixture['project']));build=read(ROOT/'Build/latest-standalone.json');exe=Path(build['exe'])
run=ROOT/'Build/ExeTests'/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-series');run.mkdir(parents=True);shutil.copy2(__file__,run/Path(__file__).name)
env=dict(os.environ);env.update(PATH=str(Path(os.environ['SystemRoot'])/'System32'),PYTHONHOME=str(run/'NoPython'),PYTHONPATH='')
def execute(model,label,expected):
 file=run/(label+'.json');file.write_text(json.dumps(model,indent=2));report=run/(label+'-report.json')
 r=subprocess.run([str(exe),'--build-project',str(file),'--output',str(run/label),'--report',str(report)],env=env,cwd=run,capture_output=True,timeout=180)
 (run/(label+'-output.txt')).write_bytes(r.stdout+r.stderr);result=read(report)if report.exists()else{}
 if expected is None:assert r.returncode!=0 and result.get('result')=='FAIL',result;return
 assert r.returncode==0 and result.get('result')=='PASS'and result['compiled'],result
 assert [p['tag']for p in builder.base_info(result['zip'])['packs']]==expected
 import zipfile
 with zipfile.ZipFile(result['zip'])as z:
  for f in(ROOT/'Source/Scripts').glob('*.lua'):assert z.read(builder.MOD+'/Scripts/'+f.name)==f.read_bytes()
 return result
roots=['Object.Property.Denomination.UAH_1992','Object.Property.Denomination.UAH_2004']
mixed=execute(project,'TwoSeries',roots)
coin=copy.deepcopy(project);coin['story_quests']={}
for c in coin['currencies']:c['notes']=[]
execute(coin,'CoinOnly',roots)
legacy=copy.deepcopy(project);legacy['currencies']=legacy['currencies'][:1];legacy['currencies'][0].pop('series');legacy['story_quests']={}
execute(legacy,'Legacy',['Object.Property.Denomination.UAH'])
execute(dict(schema_version=1,currencies=[],base_zip=mixed['zip']),'Imported',roots)
invalid=copy.deepcopy(project);invalid['currencies'][1].update(code='UAH_1992',series='');execute(invalid,'Collision',None)
result=dict(result='PASS',version=build['version'],exe_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),two_series=True,coin_only=True,legacy=True,import_rebuild=True,collision_rejected=True,exact_runtime=True,external_python_blocked=True,game_modified=False,run=str(run))
(ROOT/'Build/latest-currency-series-exe.json').write_text(json.dumps(result,indent=2));(run/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
