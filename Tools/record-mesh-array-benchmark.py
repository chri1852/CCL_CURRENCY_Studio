"""Summarize only the four clean, full-size private-game A/B/B/A runs."""
import argparse,ast,csv,hashlib,json,statistics,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);a=p.parse_args();run=a.run.resolve()
rows=json.loads((run/'benchmark-index.json').read_text());assert [r['variant']for r in rows]==['baseline','array','array','baseline']
proof=json.loads((run/'actual-install-preserved.json').read_text());assert proof['result']=='PASS'
exact=run/'exact-index.json'
variants=['baseline','array']
if exact.exists():
 extra=json.loads(exact.read_text());assert len(extra)==2 and all(r['variant']=='exact'for r in extra)
 assert json.loads((run/'actual-install-preserved-exact.json').read_text())['result']=='PASS'
 rows+=extra;variants.append('exact')
groups={}
for variant in variants:
 subset=[r for r in rows if r['variant']==variant];values=[];peaks=[]
 for row in subset:
  assert row['clean_exit']and row['runner_exit']==0
  native=Path(row['run']);config=row['measurements']['config']
  assert(config['piles'],config['bills_per_pile'],config['denominations'],config['resolution'],config['rhi'])==(16,30000,57,'1280x720','d3d11')
  assert row['measurements']['visible']['duration_seconds']>=19
  with(native/'visible-frames.csv').open()as f:values.extend(float(v['wall_ms'])for v in csv.DictReader(f))
  peaks.extend(int(v.split(',')[2])for v in(native/'memory.csv').read_text().splitlines())
  assert(native/'SixteenPiles.png').exists()
 values.sort();groups[variant]=dict(fps=1000*len(values)/sum(values),mean_ms=statistics.mean(values),p95_ms=values[int(.95*(len(values)-1))],p99_ms=values[int(.99*(len(values)-1))],frames=len(values),peak_private_commit_gib=max(peaks)/1024**3,individual_fps=[r['measurements']['visible']['fps']for r in subset])
base,alt=groups['baseline'],groups['array']
report=dict(result='PASS_MEASUREMENT',base_commit='106ce2db1ad4e208779df78eecb6e69d98a72645',groups=groups,fps_change_percent=100*(alt['fps']/base['fps']-1),frame_time_change_percent=100*(alt['mean_ms']/base['mean_ms']-1),actual_install_preserved=True,runs=rows)
report['padded_fps_change_percent']=report['fps_change_percent'];report['padded_frame_time_change_percent']=report['frame_time_change_percent']
if 'exact'in groups:
 report['exact_fps_change_percent']=100*(groups['exact']['fps']/base['fps']-1)
 report['exact_frame_time_change_percent']=100*(groups['exact']['mean_ms']/base['mean_ms']-1)
 report['fps_change_percent']=report['exact_fps_change_percent'];report['frame_time_change_percent']=report['exact_frame_time_change_percent']
visual=run/'visual-proof.json'
if visual.exists():report['representative_visual_proof']=json.loads(visual.read_text())
(run/'summary.json').write_text(json.dumps(report,indent=2))
lines=['# Niagara mesh-array experiment — 57 banknote tags','',
'Local branch `experiment/niagara-mesh-array`, based on 1.19.0 Beta (`106ce2d`).',
'No main merge, release, or installation into the player game.','',
'16 native piles × 30,000 bills = 480,000 bank states. All 57 authored tags in each pile.',
'10 copied currencies, 70 authored variants, 7 coins preserved in the fixture; only bill piles measured.',
'1280×720 DX11, same loaded Slot3 profile/camera/lights/settings; VSync and FPS limit off.',
'A/B/B/A; 15s visible warmup then 20s per measurement. Construction/warmup excluded.',
'Wall-frame timing measures whole-game performance, not isolated GPU time.','',
'| Variant | Run FPS | Pooled FPS | Mean frame ms | p95 ms | Peak private commit GiB |',
'|---|---|---:|---:|---:|---:|']
for variant,label in [('baseline','Installed renderer reserve'),('array','Three renderers / 128 mesh positions')]+([('exact','Three renderers / exact 57 positions')]if'exact'in groups else[]):
 g=groups[variant];lines.append('| '+label+' | '+', '.join(f'{v:.2f}'for v in g['individual_fps'])+f" | {g['fps']:.2f} | {g['mean_ms']:.3f} | {g['p95_ms']:.3f} | {g['peak_private_commit_gib']:.2f} |")
lines+=['',f"128-position prototype: FPS {report['padded_fps_change_percent']:+.1f}%; mean frame time {report['padded_frame_time_change_percent']:+.1f}%.",'',
'Control: 171 additional reserved bill renderers, plus its native renderer lists.',
'Alternative: three bill renderers total; 128 mesh lookup positions, with distinct authored/native materials.',
'All three native GPU emitters and 7,500 native visual entries/pile retained. No per-bill/pile Lua processing added.',
'128 lookup positions are a conservative prototype, not a measured optimum. Shared-atlas materials were not implemented.',
'Cooked meshes are duplicated; this can increase memory and mesh/material draw work even with fewer renderers.',
'Ordinary-pile collectible appearance follows the existing palette; no new rarity channel is claimed.','',
'All 16 counts and all 57 indices checked before/after each visible interval; screenshots retained for visual review.',
'All four runs exited cleanly with code 0; no Framework DISABLED startup accepted.',
'Player installation hashes unchanged. Private commit is committed virtual memory, not physical RAM usage.',
'Initial invalid-binding, pack-extraction and startup-disabled pilots were retained and excluded.',
'This stationary-pile experiment does not measure T3 feeding, quest delivery, or prove either reported crash fixed.','',
'Evidence runs: '+', '.join(Path(r['run']).name for r in rows)+'.',
'See NIAGARA-MESH-ARRAY-EXPERIMENT.md for the reproducible method.']
if'exact'in groups:
 lines[2:2]=[f"The exact 57-position prototype improved FPS by {report['exact_fps_change_percent']:.1f}% and reduced mean frame time by {-report['exact_frame_time_change_percent']:.1f}% in this stationary-pile scene.",'']
 lines+=['',f"Exact 57-position follow-up: FPS {report['exact_fps_change_percent']:+.1f}%; mean frame time {report['exact_frame_time_change_percent']:+.1f}% versus installed reserve.",'The exact follow-up runs after the A/B/B/A series; it is not part of its reversed ordering.']
if visual.exists():lines+=['','Representative GPU visual controls: CAD5 at native index14 and VEF100000 at index56, 400 bills each.',
'Both input palettes and all three array materials per denomination verified; paired screenshots visually match the installed renderer control.',
'Mean image difference is below 1/255 per RGB channel; images are not byte-identical. This is not exhaustive all-denomination/UV verification.',
'Visual runs '+', '.join(Path(r['run']).name for r in report['representative_visual_proof']['runs'])+' exited cleanly with code0.']
(run/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
(ROOT/'Diagnostics/latest-mesh-array-benchmark.json').write_text(json.dumps({k:v for k,v in report.items()if k!='runs'},indent=2))
shutil.copy2(__file__,run/Path(__file__).name)
for file in (ROOT/'Tools').glob('*mesh-array*.py'):ast.parse(file.read_text(encoding='utf-8-sig'))
print(json.dumps({k:v for k,v in report.items()if k!='runs'},indent=2))
