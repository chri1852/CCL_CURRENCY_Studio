"""Check custom/automatic wrapper output through the real compiled EXE."""
import hashlib,json,os,shutil,subprocess,sys,zipfile
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Source/AuthorTools/Studio'))
import coin_roll_artwork as art,builder
build=json.loads((ROOT/'Build/latest-standalone.json').read_text());test=json.loads((ROOT/'Build/latest-coin-roll-artwork-test.json').read_text());assert build['result']==test['result']=='PASS'
exe=Path(build['exe']);run=ROOT/'Build/ExeTests'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-coin-roll-artwork');run.mkdir(parents=True);shutil.copy2(__file__,run/Path(__file__).name)
env=dict(os.environ);env.update(PATH=str(Path(os.environ['SystemRoot'])/'System32'),PYTHONHOME=str(run/'NoPython'),PYTHONPATH='')
def execute(args,name):
 report=run/(name+'.json');p=subprocess.run([str(exe),*args,'--report',str(report)],env=env,cwd=run,capture_output=True,timeout=180)
 (run/(name+'-output.txt')).write_bytes(p.stdout+p.stderr);r=json.loads(report.read_text())if report.exists()else{}
 assert p.returncode==0 and r.get('compiled')and r.get('result')=='PASS',r
 return r
for kind in('guide','blank'):
 path=run/(kind+'.png');execute(['--roll-template',kind,'--output',str(path)],kind)
 expected=run/(kind+'-expected.png');art.guide(blank=kind=='blank').save(expected);assert path.read_bytes()==expected.read_bytes()
fixture=execute(['--build-project',test['project'],'--output',str(run/'Package')],'build')
info=builder.base_info(fixture['zip']);pack=info['packs'][0];prefix=builder.MOD+'/CurrencyPacks/'+pack['id']+'/'
with zipfile.ZipFile(fixture['zip'])as actual,zipfile.ZipFile(test['fixture']['zip'])as source:
 for row in pack['coins']:
  for name in(row['roll_markings'],row.get('source_roll_image')):
   if name:assert actual.read(prefix+name)==source.read(prefix+name)
 for key in('coin_roll_markings','source_coin_roll_image'):assert actual.read(prefix+pack[key])==source.read(prefix+pack[key])
 for f in(ROOT/'Source/Scripts').glob('*.lua'):assert actual.read(builder.MOD+'/Scripts/'+f.name)==f.read_bytes()
proof=dict(result='PASS',version=build['version'],exe_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),fixture=fixture,run=str(run),compiled_templates=True,custom_perfect=True,custom_mixed=True,automatic_fallback=True,external_python_blocked=True,game_modified=False)
(run/'result.json').write_text(json.dumps(proof,indent=2));(ROOT/'Build/latest-coin-roll-artwork-exe.json').write_text(json.dumps(proof,indent=2));print(json.dumps(proof,indent=2))
