"""Summarize native component templates and Niagara references without giant dumps."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
run=Path((ROOT/'Diagnostics/latest-adaptive-blueprints.txt').read_text(encoding='utf-8-sig').strip())
out={}
def props(e):return e['Data']if isinstance(e.get('Data'),list)else[]
for p in(run/'Json').glob('*.json'):
 d=json.loads(p.read_text(encoding='utf-8-sig'))
 out[p.stem]={'imports':[(i+1,x['ObjectName'])for i,x in enumerate(d['Imports'])if any(s in x['ObjectName']for s in('Niagara','NS_','Dryer'))],
 'exports':[(i+1,e['ObjectName'],e['OuterIndex'],[{k:v for k,v in prop.items()if k in('Name','Value','AssetPathName')}for prop in props(e)if prop.get('Name')in('Asset','Niagara','NiagaraComponent','AttachParent')])for i,e in enumerate(d['Exports'])if'Niagara'in e['ObjectName']or any(p.get('Name')=='Asset'for p in props(e))]}
(run/'summary.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
