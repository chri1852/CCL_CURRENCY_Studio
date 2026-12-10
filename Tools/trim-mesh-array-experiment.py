"""Reuse the baked prototype; trim only mesh lookup arrays to observed palette."""
import argparse,json,shutil,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];GAME=ROOT.parents[1]
p=argparse.ArgumentParser();p.add_argument('--run',required=True,type=Path);p.add_argument('--meshes',required=True,type=int);a=p.parse_args();run=a.run.resolve()
assert 1<a.meshes<128
out=run/'ExactArray';out.mkdir(exist_ok=True);shutil.copy2(__file__,out/Path(__file__).name)
data=json.loads((run/'NS_MoneyPile-array.json').read_text())
changed=0
for export in data['Exports']:
 if export.get('ObjectName','').startswith('CF_MeshArray'):
  meshes=next(v for v in export['Data']if v['Name']=='meshes');assert len(meshes['Value'])==128
  meshes['Value']=meshes['Value'][:a.meshes];changed+=1
assert changed==3
source=out/'NS_MoneyPile-exact.json';source.write_text(json.dumps(data))
# Small edited Niagara files are private copies; unchanged mesh payloads remain
# in the existing Assets directory. Retain the prior cooked Niagara bytes first.
dest=run/'Assets/CashCleanerSimulator/Content/Art/FX/NS_MoneyPile.uasset'
for suffix in('.uasset','.uexp'):shutil.copy2(dest.with_suffix(suffix),out/('prior-NS_MoneyPile'+suffix))
commands=[['pwsh','-NoProfile','-File',str(GAME/'ModdingWork/MarkPrinter/Tools/Asset.ps1'),'write',str(source),str(dest)],
 [str(ROOT/'Tools/Bin/retoc.exe'),'to-zen',str(run/'Assets'),str(out/'CurrencyFrameworkVisuals_1000_P.utoc'),'--version','UE5_4'],
 [str(ROOT/'Tools/Bin/retoc.exe'),'verify',str(out/'CurrencyFrameworkVisuals_1000_P.utoc')]]
for i,cmd in enumerate(commands):
 result=subprocess.run(cmd,capture_output=True);(out/f'command-{i}.log').write_bytes(result.stdout+result.stderr);assert result.returncode==0
(out/'config.json').write_text(json.dumps(dict(mesh_count=a.meshes,renderers=3)))
print('EXACT_ARRAY_READY',a.meshes)
