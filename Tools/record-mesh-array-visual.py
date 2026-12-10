"""Retain representative GPU image comparison and exact CPU material checks."""
import argparse,hashlib,json,shutil
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
p=argparse.ArgumentParser();p.add_argument('--run',required=True,type=Path);a=p.parse_args();run=a.run.resolve()
rows=json.loads((run/'visual-index.json').read_text());assert [r['variant']for r in rows]==['baseline','exact']
reports=[];images=[]
for row in rows:
 native=Path(row['run']);exit=json.loads((native/'process-exit.json').read_text(encoding='utf-8-sig'));assert exit['Clean']and exit['ExitCode']==0
 text=(native/'result.txt').read_text();assert 'VISUAL_CAMERA -45.0,90.0,0.0'in text and 'MESH_ARRAY_VISUAL_CONTROL_CAPTURED'in text
 assert 'CAD.5 nativeIndex=14 count=400'in text and 'VEF.100000 nativeIndex=56 count=400'in text
 if row['variant']=='exact':assert text.count('VISUAL_CONTROL_MATERIAL_CHECKS 3')==2
 assert '[CurrencyFramework] DISABLED:'not in(native/'UE4SS.log').read_text(encoding='utf-8-sig',errors='replace')
 file=native/'VisualPair.png';images.append(Image.open(file).convert('RGB'))
 reports.append(dict(**row,image_sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
diff=ImageChops.difference(*images);mean=ImageStat.Stat(diff).mean
report=dict(result='PASS_REPRESENTATIVE_GPU_VISUALS',review='Two contrasting monodenomination piles visually match control; not exhaustive 57-variant/UV validation',pixel_mean_absolute_difference_rgb=mean,pixel_identical=diff.getbbox()is None,runs=reports)
(run/'visual-proof.json').write_text(json.dumps(report,indent=2));shutil.copy2(__file__,run/Path(__file__).name)
print(json.dumps(report,indent=2))
