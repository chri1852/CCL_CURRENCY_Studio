"""Adapt the retained reserve benchmark for the actual 57-tag package."""
import argparse,json,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--run',required=True,type=Path);p.add_argument('--project',type=Path);p.add_argument('--piles',type=int,default=16);a=p.parse_args();run=a.run.resolve()
if a.project:ROOT=a.project.resolve()
spec=json.loads((run/'prepared.json').read_text());mod=run/'Fixture/Binaries/Win64/ue4ss/Mods/CurrencyFramework'
history=run/'ScriptHistory';history.mkdir(exist_ok=True)
for name in ('stage-mesh-array-benchmark.py','mesh-array-runtime.lua','pile-reserve-check.lua','pile-reserve-probe.lua'):
 shutil.copy2(ROOT/'Tools'/name,history/name)
baseline=run/'CFPiles-baseline.lua'
original=baseline.read_text()if baseline.exists()else(mod/'Scripts/CFPiles.lua').read_text()
if not baseline.exists():baseline.write_text(original)
alternative=original.replace('local system=A.load(path);local count=0;local visited={}',"local system=A.load(path);local count=0;local visited={}\n if mode=='Bill'then require('CFMeshArray').install(world,system,R,material);P.systems[mode]=system;return end",1)
(run/'CFPiles-array.lua').write_text(alternative)
shutil.copy2(ROOT/'Tools/mesh-array-runtime.lua',mod/'Scripts/CFMeshArray.lua')
# Keep the manifest literal, no executable metadata generated from user strings.
(mod/'mesh-array-materials.lua').write_text('return {native={'+','.join('['+k+']='+json.dumps(v)for k,v in spec['native_materials'].items())+'}}',encoding='utf-8')
code=(ROOT/'Tools/pile-reserve-check.lua').read_text()
code=code.replace("config=assert(loadfile", "assert(require('CFPiles').ready,'Runtime initialization failed')\n config=assert(loadfile",1)
code=code.replace("generator:SetupObjects(k:Conv_ClassToSoftClassReference(A.load('/Game/Core/Objects/BP_MoneyBill.BP_MoneyBill_C')),{Min=3750,Max=3750})","local amount=math.floor(30000/#R.order)+(d==R.order[1]and 30000%#R.order or 0)\n  generator:SetupObjects(k:Conv_ClassToSoftClassReference(A.load('/Game/Core/Objects/BP_MoneyBill.BP_MoneyBill_C')),{Min=amount,Max=amount})")
code=code.replace("assert(count==8,'Not all 8 denominations present')","assert(count==#R.order,'Not all authored denominations present')")
code=code.replace("assert(#R.order==8 and #R.packs==1 and R.packs[1].code=='RBT','Fixture must contain only 8 generated denominations')","assert(#R.order==57 and #R.packs==10,'Fixture must match installed 57 tags / 10 currencies')")
code=code.replace('local count=0;local visited={};local system=require',"local paletteMax=-1;for _,d in ipairs(R.order)do paletteMax=math.max(paletteMax,require('CFPiles').palette[d.tag])end;log('MESH_ARRAY_PALETTE_REQUIRED '..(paletteMax+1))\n local count=0;local visited={};local system=require")
code=code.replace("and r:GetFName():ToString():match('^CF_ReservedSlot')","and (r:GetFName():ToString():match('^CF_ReservedSlot')or r:GetFName():ToString():match('^CF_MeshArray'))")
code=code.replace('denominations=8,piles=16','denominations=#R.order,piles='+str(a.piles))
code=code.replace('if #piles==16 then','if #piles=='+str(a.piles)+' then')
if a.piles==1:
 code=code.replace('local view={X=center.X,Y=center.Y-1800,Z=center.Z+2400}','local view={X=center.X-570,Y=center.Y-570-350,Z=center.Z+450}')
 code=code.replace('math.atan(-2400,1800)','math.atan(-450,350)')
 code=code.replace('elapsed>=10','elapsed>=2').replace('elapsed>=8','elapsed>=2').replace('elapsed>=15','elapsed>=3').replace('elapsed>=20','elapsed>=4')
code=code.replace("piles=16 totalBills=480000","piles="+str(a.piles)+" totalBills="+str(a.piles*30000))
code=code.replace('generatedDenominations=8 targetBills=480000','generatedDenominations=57 targetBills='+str(a.piles*30000))
# Serialized seeded setup ensures matching composition and permutation in A/B.
code=code.replace('config=assert(loadfile',"math.randomseed(20261210)\n config=assert(loadfile",1)
code=code.replace('repetition=config.repetition,seed=20261203','repetition=config.repetition,variant=config.variant,seed=20261210')
code=code.replace("reserved_bill_renderers=count,denominations", "reserved_bill_renderers=count,denominations")
(ROOT/'Tools/mesh-array-check.lua').write_text(code)
probe=(ROOT/'Tools/pile-reserve-probe.lua').read_text().replace('/Tools/pile-reserve-check.lua','/Tools/mesh-array-check.lua')
(ROOT/'Tools/mesh-array-probe.lua').write_text(probe)
for name in ('mesh-array-check.lua','mesh-array-probe.lua'):shutil.copy2(ROOT/'Tools'/name,run/name)
for variant,count in [('baseline',171),('array',3)]:
 (run/(variant+'-config.lua')).write_text('return {capacity=57,bill_renderers='+str(count)+',repetition=1,variant="'+variant+'"}\n')
runner=(ROOT/'Tools/Test-ReserveBenchmark.ps1').read_text(encoding='utf-8-sig')
runner=runner.replace("$Probe -eq 'pile-reserve-probe.lua' -or", "$Probe -eq 'mesh-array-probe.lua' -or $Probe -eq 'pile-reserve-probe.lua' -or")
runner=runner.replace(' Copy-Item -LiteralPath "$fixtureRuntime/CurrencyPacks" -Destination "$mods/CurrencyProbe" -Recurse -Force',
 ' & "'+str(ROOT/'Build/CCL_CURRENCY_Studio-1.11-review/.venv/Scripts/python.exe')+'" -B "'+str(ROOT/'Tools/stage-mesh-array-packs.py')+'" "$fixtureRuntime/CurrencyPacks" "$mods/CurrencyProbe/CurrencyPacks"\n if($LASTEXITCODE){throw "Pack hardlink staging failed"}\n Copy-Item -LiteralPath "$fixtureRuntime/mesh-array-materials.lua" -Destination "$mods/CurrencyProbe/mesh-array-materials.lua"',1)
(ROOT/'Tools/Test-MeshArrayBenchmark.ps1').write_text(runner,encoding='utf-8-sig');shutil.copy2(ROOT/'Tools/Test-MeshArrayBenchmark.ps1',run/'Test-MeshArrayBenchmark.ps1')
print('STAGED',run,'piles',a.piles)
