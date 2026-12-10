"""Focused syntax/opt-in checks for the experimental checkout; no game launch."""
import argparse,ast,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--checkout',required=True,type=Path);p.add_argument('--run',required=True,type=Path);p.add_argument('--lua',required=True,type=Path);a=p.parse_args()
files=[a.checkout/'Tools'/name for name in ('prepare-mesh-array-experiment.py','stage-mesh-array-benchmark.py','run-mesh-array-benchmark.py','stage-mesh-array-packs.py','trim-mesh-array-experiment.py','record-mesh-array-benchmark.py')]
for file in files:ast.parse(file.read_text(encoding='utf-8-sig'))
source=a.checkout/'Source/Scripts';assert "rawget(_G,'CFMeshArrayExperiment')"in(source/'CFPiles.lua').read_text()
lua=a.run/'source-syntax.lua';lua.write_text('\n'.join('assert(loadfile('+json.dumps(str(source/name).replace('\\','/'))+'))'for name in ('CFPiles.lua','CFMeshArray.lua')))
result=subprocess.run([str(a.lua),str(lua)],capture_output=True);(a.run/'source-syntax.log').write_bytes(result.stdout+result.stderr);assert result.returncode==0
files+=[source/'CFPiles.lua',source/'CFMeshArray.lua']
(a.run/'source-check.json').write_text(json.dumps(dict(result='PASS',checks='6 Python modules AST, 2 Lua modules syntax, opt-in guard',files={str(f.relative_to(a.checkout)):hashlib.sha256(f.read_bytes()).hexdigest()for f in files}),indent=2))
print('SOURCE_CHECK_PASS')
