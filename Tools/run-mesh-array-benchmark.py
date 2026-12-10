"""Sequential A/B/B/A runs using existing private-game reserve harness."""
import argparse,hashlib,json,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];GAME=ROOT.parents[1]
p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--project',type=Path);p.add_argument('--series',default='benchmark');p.add_argument('--variants',nargs='+',default=['baseline','array','array','baseline']);a=p.parse_args();run=a.run.resolve()
if a.project:ROOT=a.project.resolve();GAME=ROOT.parents[1]
sys.path.insert(0,str(ROOT/'Build/StandaloneDev/Source/AuthorTools/Studio'));from currency_data import load_lua
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
actual=GAME/'Binaries/Win64/ue4ss/Mods/CurrencyFramework'
before={str(p.relative_to(actual)):sha(p)for p in actual.rglob('*')if p.is_file()}
outputs=[]
assert a.series.replace('-','').isalnum()
index=run/(a.series+'-index.json')
if index.exists():
 shutil.copy2(index,run/'benchmark-index-previous.json')
outputs_dir=run/('Executions'if a.series=='benchmark'else'Executions-'+a.series);outputs_dir.mkdir(exist_ok=True);shutil.copy2(__file__,outputs_dir/Path(__file__).name)
for seq,variant in enumerate(a.variants,1):
 assert variant in ('baseline','array','exact')
 folder=outputs_dir/f'{seq:02}-{variant}';folder.mkdir(exist_ok=True)
 mod=run/'Fixture/Binaries/Win64/ue4ss/Mods/CurrencyFramework'
 shutil.copy2(run/('CFPiles-'+('baseline'if variant=='baseline'else'array')+'.lua'),mod/'Scripts/CFPiles.lua')
 if variant!='baseline':
  spec=json.loads((run/'prepared.json').read_text());n=json.loads((run/'ExactArray/config.json').read_text())['mesh_count']if variant=='exact'else 128
  (mod/'mesh-array-materials.lua').write_text('return {mesh_count='+str(n)+',native={'+','.join('['+k+']='+json.dumps(v)for k,v in spec['native_materials'].items())+'}}')
 config=folder/'config.lua';count=171 if variant=='baseline'else 3
 config.write_text('return {capacity=57,bill_renderers='+str(count)+',repetition='+str(seq)+',variant="'+variant+'"}\n')
 visuals=run/({'baseline':'Baseline','array':'MeshArray','exact':'ExactArray'}[variant])
 command=['pwsh','-NoProfile','-File',str(ROOT/'Tools/Test-MeshArrayBenchmark.ps1'),'-ReserveFixture',str(run/'Fixture'),'-ReserveVisuals',str(visuals),'-ReserveConfig',str(config),'-QuestCheck','-ExitVariant','NoStory','-GracefulExit','-NoNewBanknotes','-Probe','mesh-array-probe.lua','-TimeoutSeconds','600']
 (folder/'command.json').write_text(json.dumps(command,indent=2));print('BENCHMARK_START',seq,variant,flush=True)
 result=subprocess.run(command,capture_output=True)
 (folder/'stdout.log').write_bytes(result.stdout);(folder/'stderr.log').write_bytes(result.stderr)
 native=Path((ROOT/'Diagnostics/latest-runtime.txt').read_text(encoding='utf-8-sig').strip())
 entry=dict(sequence=seq,variant=variant,run=str(native),runner_exit=result.returncode)
 if result.returncode:
  outputs.append(entry);index.write_text(json.dumps(outputs,indent=2));print(result.stdout[-2500:].decode(errors='replace'),result.stderr[-2500:].decode(errors='replace'));raise RuntimeError(entry)
 log=(native/'UE4SS.log').read_text(encoding='utf-8-sig',errors='replace')
 assert '[CurrencyFramework] DISABLED:'not in log,'Runtime disabled; invalidate timings'
 exit_info=json.loads((native/'process-exit.json').read_text(encoding='utf-8-sig'));assert exit_info['Clean']and exit_info['ExitCode']==0
 measurements=load_lua((native/'reserve-results.lua').read_text())
 assert measurements['config']['piles']==16 and measurements['config']['denominations']==57
 assert 'RESERVE_BENCHMARK_PASS capacity=57 piles=16 totalBills=480000'in(native/'result.txt').read_text()
 entry.update(measurements=measurements,clean_exit=True);outputs.append(entry);index.write_text(json.dumps(outputs,indent=2))
 print('BENCHMARK_DONE',seq,variant,'fps',measurements['visible']['fps'],flush=True)
after={str(p.relative_to(actual)):sha(p)for p in actual.rglob('*')if p.is_file()};assert before==after,'Actual installation changed'
(run/('actual-install-preserved'+(''if a.series=='benchmark'else'-'+a.series)+'.json')).write_text(json.dumps(dict(result='PASS',files=len(before),sha256=before),indent=2))
print('BENCHMARK_ALL_DONE',index,flush=True)
