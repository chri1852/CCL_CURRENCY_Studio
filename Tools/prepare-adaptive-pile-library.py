"""Bake reusable4..128 templates from retained verified native inputs, no install."""
import argparse,base64,copy,hashlib,json,shutil,subprocess,sys
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parents[1];GAME=ROOT.parents[1]
p=argparse.ArgumentParser();p.add_argument('--sizes',nargs='+',type=int,default=list(range(4,129,4)));a=p.parse_args()
run=ROOT/'Diagnostics/AdaptivePiles'/datetime.now().strftime('%Y%m%d-%H%M%S');run.mkdir(parents=True)
shutil.copy2(__file__,run/Path(__file__).name)
seed=ROOT/'Tools/build-coin-bridge.py';code=seed.read_text(encoding='utf-8-sig')
code=code.replace('ROOT=Path(__file__).resolve().parents[1];GAME=ROOT.parents[1]',f'ROOT=Path({str(ROOT)!r});GAME=ROOT.parents[1]')
code=code.replace('assert 1<=a.capacity<=64','assert 1<=a.capacity<=128')
code=code.replace("library=ROOT/'Build/StandaloneDev/Source/AuthorTools/Studio/CoinPileTemplate'",f'library=Path({str(run/"CoinSeedLibrary")!r})')
saved=run/'bake-coin128.py';saved.write_text(code)
pointer=ROOT/'Diagnostics/latest-coin-bridge.txt';previous=pointer.read_bytes()if pointer.exists()else None
try:
 result=subprocess.run([sys.executable,'-B',str(saved),'--capacity','128'],capture_output=True);(run/'coin-seed.log').write_bytes(result.stdout+result.stderr);assert result.returncode==0
 coinrun=Path(pointer.read_text(encoding='utf-8-sig').strip())
 coin=json.loads((coinrun/'128/NS_CoinPile.json').read_text())
finally:
 if previous is not None:pointer.write_bytes(previous)
old=ROOT/'Diagnostics/ReserveBenchmark/20261203-171223/Reserve-128/Json'
bill=json.loads((ROOT/'Diagnostics/MeshArray/20261210-030308/NS_MoneyPile-array.json').read_text())
inputs={'Bill':bill,'Pack':json.loads((old/'NS_MoneyPacksPile.json').read_text()),'Dryer':json.loads((old/'NS_MoneyDryer.json').read_text()),'Coin':coin}
canonical={'Bill':'NS_MoneyPile','Pack':'NS_MoneyPacksPile','Dryer':'NS_MoneyDryer','Coin':'NS_CoinPile'}
jobs=[];manifest=dict(schema=1,step=4,maximum=128,variants={k:{}for k in inputs},files=[])
assets=run/'Assets/CashCleanerSimulator/Content/Art/FX';assets.mkdir(parents=True)
def fields(e):return{v['Name']:v for v in e.get('Data',[])if isinstance(v,dict)}
for family,base in inputs.items():
 for size in sorted(set(a.sizes+[128])):
  for common in([False,True]if size==128 else[False]):
   data=copy.deepcopy(base);oldname=canonical[family];name=oldname if common else f'NS_CF_{family}{size:03}'
   data['FolderName']='/Game/Art/FX/'+name
   if not common:
    data['NameMap']=[name if s==oldname else s.replace('/Game/Art/FX/'+oldname,'/Game/Art/FX/'+name)for s in data['NameMap']]
    for e in data['Exports']:
     if e['ObjectName']==oldname:e['ObjectName']=name
   if family=='Bill':
    data['Imports']=data['Imports'][:-256]+data['Imports'][-256:][:size*2]
    for e in data['Exports']:
     if e['ObjectName'].startswith('CF_MeshArray'):fields(e)['meshes']['Value']=fields(e)['meshes']['Value'][:size]
   else:
    threshold=30000 if family=='Coin'else 10000
    def trim(node):
     if isinstance(node,list):
      for v in node:trim(v)
     elif isinstance(node,dict):
      if node.get('Name')=='RendererProperties'and 'ArrayPropertyData'in node.get('$type',''):
       keep=[]
       for ref in node['Value']:
        vis=fields(data['Exports'][ref['Value']-1]).get('RendererVisibility',{}).get('Value',0)
        if vis<=threshold+size:ref['Name']=str(len(keep));keep.append(ref)
       node['Value']=keep;return
      for value in node.values():trim(value)
    for e in data['Exports']:
     if isinstance(e.get('Data'),list):trim(e['Data'])
   src=run/'Json'/(name+'.json');src.parent.mkdir(exist_ok=True);src.write_text(json.dumps(data))
   dest=assets/(name+'.uasset');jobs.append(dict(source=str(src),destination=str(dest)))
   if not common:manifest['variants'][family][str(size)]='/Game/Art/FX/'+name+'.'+name
batch=run/'jobs.json';batch.write_text(json.dumps(jobs))
ps=run/'Bake-Library.ps1'
libs=GAME/'ModdingWork/ModularCashLine/Tools/Libraries';mapping=GAME/'ModdingWork/ModularCashLine/Reference/Mappings.usmap'
ps.write_text("$ErrorActionPreference='Stop'\n"+''.join("[Reflection.Assembly]::LoadFrom('"+str(libs/f)+"')|Out-Null\n"for f in('Newtonsoft.Json.dll','ZstdSharp.dll','UAssetAPI.dll'))+"$m=[UAssetAPI.Unversioned.Usmap]::new('"+str(mapping)+"')\nforeach($job in (Get-Content -LiteralPath '"+str(batch)+"' -Raw|ConvertFrom-Json)){\n$a=[UAssetAPI.UAsset]::DeserializeJson([IO.File]::ReadAllText($job.source));$a.Mappings=$m;$a.PackageFlags=$a.PackageFlags -bor [UAssetAPI.UnrealTypes.EPackageFlags]::PKG_UnversionedProperties;$a.IsUnversioned=$true;$a.Write($job.destination)\n$v=[UAssetAPI.UAsset]::new($job.destination,[UAssetAPI.UnrealTypes.EngineVersion]::VER_UE5_4,$m);if($v.Exports.Count -ne $a.Exports.Count){throw 'Roundtrip export count mismatch'}\n}\n")
result=subprocess.run(['pwsh','-NoProfile','-File',str(ps)],capture_output=True);(run/'bake.log').write_bytes(result.stdout+result.stderr);assert result.returncode==0
for f in assets.iterdir():manifest['files'].append(dict(path='CashCleanerSimulator/Content/Art/FX/'+f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),bytes=f.stat().st_size))
seedout=run/'MeshSeed';seedout.mkdir()
for suffix in('.uasset','.uexp','.ubulk'):shutil.copy2(ROOT/'Diagnostics/MeshArray/20261210-030308/Assets/CashCleanerSimulator/Content/Art/Money'/('SM_CFB000000'+suffix),seedout/('SM_CFB000000'+suffix))
meshassets=run/'Assets/CashCleanerSimulator/Content/Art/Money';meshassets.mkdir(parents=True)
for i in range(128):
 for f in seedout.iterdir():(meshassets/f.name.replace('000000',str(i).zfill(6))).write_bytes(f.read_bytes().replace(b'SM_CFB000000',('SM_CFB'+str(i).zfill(6)).encode()))
(run/'library.json').write_text(json.dumps(manifest,indent=2));(ROOT/'Diagnostics/latest-adaptive-pile-library.txt').write_text(str(run))
package=run/'Package';package.mkdir();retoc=ROOT/'Tools/Bin/retoc.exe'
for label,cmd in [('cook',['to-zen',str(run/'Assets'),str(package/'CurrencyFrameworkVisuals_1000_P.utoc'),'--version','UE5_4']),('verify',['verify',str(package/'CurrencyFrameworkVisuals_1000_P.utoc')])]:
 result=subprocess.run([str(retoc),*cmd],capture_output=True);(run/(label+'.log')).write_bytes(result.stdout+result.stderr);assert result.returncode==0
print(json.dumps(dict(run=str(run),sizes=a.sizes,systems=len(jobs),maximum=128),indent=2))
