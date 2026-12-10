"""Isolated installed-package A/B fixture; cooked bill mesh array, no per-pile Lua."""
import argparse,base64,copy,hashlib,json,shutil,subprocess,sys
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parents[1];GAME=ROOT.parents[1]
p=argparse.ArgumentParser();p.add_argument('--checkout',type=Path,required=True);p.add_argument('--project',type=Path);p.add_argument('--mesh-source',type=Path);p.add_argument('--run',type=Path);a=p.parse_args()
if a.project:ROOT=a.project.resolve();GAME=ROOT.parents[1]
run=(a.run or ROOT/'Diagnostics/MeshArray'/datetime.now().strftime('%Y%m%d-%H%M%S')).resolve();run.mkdir(parents=True,exist_ok=True)
shutil.copy2(__file__,run/Path(__file__).name)
def command(args,label):
 r=subprocess.run([str(v)for v in args],capture_output=True)
 (run/(label+'.log')).write_bytes(r.stdout+r.stderr)
 assert r.returncode==0,(label,r.stderr[-1000:])
retoc=ROOT/'Tools/Bin/retoc.exe';asset=GAME/'ModdingWork/MarkPrinter/Tools/Asset.ps1'
source=GAME/'Binaries/Win64/ue4ss/Mods/CurrencyFramework'
fixture=run/'Fixture';mod=fixture/'Binaries/Win64/ue4ss/Mods/CurrencyFramework'
if not mod.exists():shutil.copytree(source,mod)
for f in (mod/'CurrencyPacks').glob('*/story.lua'):f.write_text('return {}\n')
for f in (mod/'CurrencyPacks').glob('*/currency.lua'):
 text=f.read_text(encoding='utf-8-sig').replace('story_quests = true','story_quests = false');f.write_text(text,encoding='utf-8')
packs=fixture/'Content/Paks/~mods';packs.mkdir(parents=True,exist_ok=True)
baseline=run/'Baseline';baseline.mkdir(exist_ok=True)
for f in (GAME/'Content/Paks/~mods').glob('CurrencyFramework*'):
 shutil.copy2(f,(baseline if f.name.startswith('CurrencyFrameworkVisuals_')else packs)/f.name)
sys.path.insert(0,str(a.checkout/'Source/AuthorTools/Studio'));from currency_data import load_lua
rows=[load_lua(f.read_text(encoding='utf-8-sig')) for f in (mod/'CurrencyPacks').glob('*/currency.lua')]
tags={d['tag']for row in rows for d in row['denominations']}
inventory=dict(currencies=len(rows),authored_variants=sum(len(row['denominations'])for row in rows),distinct_tags=len(tags),coins=sum(len(row.get('coins',[]))for row in rows))
command([retoc,'to-legacy',GAME/'Content/Paks',run/'Legacy','--filter','NS_Money','--no-shaders'],'extract-installed')
bill=next((run/'Legacy').rglob('NS_MoneyPile.uasset'))
command(['pwsh','-NoProfile','-File',asset,'dump',bill,run/'NS_MoneyPile.json'],'dump-bill')
data=json.loads((run/'NS_MoneyPile.json').read_text(encoding='utf-8-sig'))
def fields(e):return {v['Name']:v for v in e.get('Data',[])}
def prop(kind,name,value,**extra):return {'$type':'UAssetAPI.PropertyTypes.Objects.'+kind+'PropertyData, UAssetAPI','Name':name,'ArrayIndex':0,'PropertyGuid':None,'IsZero':False,'PropertyTagFlags':'None','PropertyTypeName':None,'PropertyTagExtensions':'NoExtension','Value':value,**extra}
def objpath(index):
 imp=data['Imports'][-index-1];outer=data['Imports'][-imp['OuterIndex']-1]
 return outer['ObjectName']+'.'+imp['ObjectName']
native={};donor=None
for e in data['Exports']:
 f=fields(e)
 if 'MeshRenderer'not in e.get('ObjectName',''):continue
 idx=f.get('RendererVisibility',{}).get('Value',0)
 if idx<10000:
  mat=next(v['Value']for v in f['OverrideMaterials']['Value'][0]['Value']if v['Name']=='ExplicitMat')
  native[idx]=objpath(mat);donor=donor or e
assert donor and native
# Palette indices are assigned natively at startup. 128 mesh positions cover the
# unchanged native palette + 57 authored tags; this is NOT 128 renderers.
mesh_count=128
mesh_paths=[]
if not a.mesh_source:
 command([retoc,'to-legacy',GAME/'Content/Paks',run/'MeshSource','--filter','SM_MoneyBill','--no-shaders'],'extract-mesh')
meshsource=a.mesh_source or next((run/'MeshSource').rglob('SM_MoneyBill.uasset'))
assert meshsource.exists()
assets=run/'Assets';shutil.copytree(run/'Legacy',assets,dirs_exist_ok=True)
# Retoc's merged extraction may select the base copy of another system. Keep
# untouched Pack/Dryer exact from the checked 57-slot source library.
for name in ('NS_MoneyPacksPile','NS_MoneyDryer'):
 for suffix in ('.uasset','.uexp'):
  src=a.checkout/'Source/AuthorTools/Studio/PileTemplate/57'/(name+suffix)
  shutil.copy2(src,assets/'CashCleanerSimulator/Content/Art/FX'/src.name)
for i in range(mesh_count):
 name='SM_CFB'+str(i).zfill(6);assert len(name)==len('SM_MoneyBill')
 dest=assets/'CashCleanerSimulator/Content/Art/Money'/name;dest.parent.mkdir(parents=True,exist_ok=True)
 for suffix in ('.uasset','.uexp','.ubulk'):
  f=meshsource.with_suffix(suffix)
  if f.exists():dest.with_suffix(suffix).write_bytes(f.read_bytes().replace(b'SM_MoneyBill',name.encode()))
 package='/Game/Art/Money/'+name
 parent=copy.deepcopy(data['Imports'][0]);parent.update(ObjectName=package,OuterIndex=0,ClassPackage='/Script/CoreUObject',ClassName='Package');data['Imports'].append(parent)
 imp=copy.deepcopy(data['Imports'][0]);imp.update(ObjectName=name,OuterIndex=-len(data['Imports']),ClassPackage='/Script/Engine',ClassName='StaticMesh');data['Imports'].append(imp)
 mesh_paths.append((package+'.'+name,-len(data['Imports'])))
added=[];original_count=len(data['Exports'])
def edit(node):
 if isinstance(node,list):
  for v in list(node):edit(v)
 elif isinstance(node,dict):
  if node.get('Name')=='RendererProperties'and 'ArrayPropertyData'in node.get('$type',''):
   refs=node['Value'];template=next((data['Exports'][r['Value']-1]for r in refs if 'MeshRenderer'in data['Exports'][r['Value']-1].get('ObjectName','')),None)
   if template:
    clone=copy.deepcopy(template);clone['ObjectName']='CF_MeshArray'+str(len(added));f=fields(clone)
    meshes=[]
    for i,(_,ref) in enumerate(mesh_paths):
     mesh=copy.deepcopy(f['meshes']['Value'][0]);mesh['Name']=str(i)
     next(v for v in mesh['Value']if v['Name']=='Mesh')['Value']=ref;meshes.append(mesh)
    f['meshes']['Value']=meshes
    f['bOverrideMaterials']['Value']=False;f['bOverrideMaterials']['IsZero']=False
    binding=copy.deepcopy(f['RendererVisibilityTagBinding']);binding['Name']='MeshIndexBinding'
    binding['Value']+=[prop('Name','DataSetName','VisibilityTag'),prop('Bool','bIsCachedParticleValue',True)]
    clone['Data']=[v for v in clone['Data']if v['Name']not in ('RendererVisibilityTagBinding','MeshIndexBinding')]
    clone['Data'].append(binding)
    disabled=copy.deepcopy(f['RendererEnabledBinding']);disabled['Name']='RendererVisibilityTagBinding'
    disabled['Value'].append(prop('Bool','bBindingExistsOnSource',False));clone['Data'].append(disabled)
    data['Exports'].append(clone);ref=copy.deepcopy(refs[0]);ref['Name']='0';ref['Value']=len(data['Exports']);node['Value']=[ref];added.append(clone['ObjectName'])
   return
  for v in list(node.values()):edit(v)
for e in list(data['Exports']):
 if e.get('ClassIndex',0)<0 and data['Imports'][-e['ClassIndex']-1]['ObjectName']=='NiagaraEmitter':edit(e.get('Data',[]))
assert len(added)==3,added
raw=bill.read_bytes()+bill.with_suffix('.uexp').read_bytes()
for e in data['Exports'][:original_count]:
 cls=data['Imports'][-e['ClassIndex']-1]['ObjectName']if e['ClassIndex']<0 else None
 if cls=='NiagaraEmitter':continue
 e['$type']='UAssetAPI.ExportTypes.RawExport, UAssetAPI';e['Data']=base64.b64encode(raw[e['SerialOffset']:e['SerialOffset']+e['SerialSize']]).decode();e['Extras']=''
 for key in ('ObjectGuid','SerializationControl','Operation','HasLeadingFourNullBytes'):e.pop(key,None)
def names(node):
 if isinstance(node,dict):
  for key,value in node.items():
   if isinstance(value,str) and key in ('Name','ObjectName','ClassPackage','ClassName','Value','StructType','EnumType','ArrayType') and value not in data['NameMap']:data['NameMap'].append(value)
   else:names(value)
 elif isinstance(node,list):
  for value in node:names(value)
names(data['Imports']);names(data['Exports'][original_count:]);data['NamesReferencedFromExportDataCount']=len(data['NameMap']);data['DependsMap']=[[]for _ in data['Exports']]
target=run/'NS_MoneyPile-array.json';target.write_text(json.dumps(data),encoding='utf-8')
command(['pwsh','-NoProfile','-File',asset,'write',target,assets/'CashCleanerSimulator/Content/Art/FX/NS_MoneyPile.uasset'],'write-bill')
experimental=run/'MeshArray';experimental.mkdir(exist_ok=True)
command([retoc,'to-zen',assets,experimental/'CurrencyFrameworkVisuals_1000_P.utoc','--version','UE5_4'],'cook-array')
command([retoc,'verify',experimental/'CurrencyFrameworkVisuals_1000_P.utoc'],'verify-array')
manifest=dict(run=str(run),fixture=str(fixture),baseline=str(baseline),experimental=str(experimental),inventory=inventory,mesh_count=mesh_count,bill_renderers=3,native_materials=native,mesh_paths=[p for p,_ in mesh_paths])
(run/'prepared.json').write_text(json.dumps(manifest,indent=2));(ROOT/'Diagnostics/latest-mesh-array.txt').write_text(str(run))
print(json.dumps({k:v for k,v in manifest.items()if k not in ('native_materials','mesh_paths')},indent=2))
