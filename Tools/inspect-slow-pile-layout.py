"""Describe the separate slow-spawn visual before changing startup templates."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
run=Path((ROOT/'Diagnostics/latest-issue-review-static.txt').read_text(encoding='utf-8-sig').strip())
d=json.loads((run/'Json/NS_MoneyPileSlowSpawning.json').read_text(encoding='utf-8-sig'))
out={'imports':[(i+1,r['ObjectName'])for i,r in enumerate(d['Imports'])if any(x in r['ObjectName']for x in('MoneyPile','Emitter','Mesh'))],
'renderers':[(e['ObjectName'],e['$type'])for e in d['Exports']if'Renderer'in e['ObjectName']],
'roots':[(e['ObjectName'],e['$type'])for e in d['Exports']if e['OuterIndex']==0]}
print(json.dumps(out,indent=2))
(ROOT/'Diagnostics/AdaptivePiles/slow-layout.json').write_text(json.dumps(out,indent=2))
