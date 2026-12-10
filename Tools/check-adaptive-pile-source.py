"""Focused structural/limit checks; no game installation or private save writes."""
import json,hashlib,subprocess,sys
from pathlib import Path
W=Path(__file__).resolve().parents[1];ROOT=W/'Build/Tests/AdaptivePiles';ROOT.mkdir(parents=True,exist_ok=True)
S=W/'Source/AuthorTools/Studio';sys.path.insert(0,str(S))
import pile_assets,pile_budget
data=pile_assets.library();rows=[]
for r in data['files']:
 p=pile_assets.LIBRARY/'Assets'/r['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'];rows.append(p)
for p in(W/'Source/Scripts').glob('*.lua'):
 subprocess.run(['lua','-e','assert(loadfile([['+str(p)+']]))'],capture_output=True,check=True)
driver=W/'Tools/check-adaptive-capacity.lua'
subprocess.run(['lua',str(driver),str(W/'Source/Scripts/CFPileLibrary.lua')],capture_output=True,check=True)
for count in (0,7,57,64):assert 'startup'in pile_budget.preview(count)[0]
for count in (7,57):
 out=ROOT/'Diagnostics/AdaptivePiles'/('PackageSelection'+str(count))
 result=pile_assets.build(count,out,None)
 digest={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in result}
 if count==7:first=digest
 else:assert first==digest,'Project selection changed native library'
report=dict(result='PASS',sizes=list(range(4,129,4)),independent_bill_coin_capacity=128,families=list(data['variants']),inputs_verified=len(rows),lua_parse=True,capacity_boundary_check=True,project_selection_independent=True,native_sha256=digest)
(ROOT/'Diagnostics/latest-adaptive-source-check.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
