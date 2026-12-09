"""Create exact-size drawing contour guides from the retained native UV masks.

Native mappings/masks are checked-in inputs, not recovered from screenshots.
This runner does not need the game and does not touch installed mods.
"""
import hashlib,json,shutil
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageFilter
ROOT=Path(__file__).resolve().parents[1];library=ROOT/'Source/AuthorTools/Studio/CoinTemplate'
history=ROOT/'Build/History'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-coin-template-guides');history.mkdir(parents=True);shutil.copy2(__file__,history/Path(__file__).name)
data=json.loads((library/'catalogue.json').read_text());assert len(data['templates'])==15
for row in data['templates']:
 folder=library/row['category']/row['id'];out=folder/'atlas-contours.png'
 readme=folder/'README.md'
 if readme.exists():readme.write_text(readme.read_text().replace('Normal/AOC/ID material conversion and registration in Studio are a later implementation step. A PNG alone does not add a coin to the game.','Studio1.18 builds the native monetary coin, colour material, loose-pile renderer and roll artwork from these drawing inputs. Rebuild the complete mod to apply changes.'))
 if out.exists():shutil.copy2(out,history/(row['id']+'-previous.png'))
 canvas=Image.new('RGB',(2048,2048),(224,230,233))
 for part,color in [('rim',(153,111,197)),('front',(16,138,153)),('back',(192,128,20))]:
  with Image.open(folder/f'atlas-{part}-mask.png')as source:mask=source.convert('L')
  canvas.paste((255,255,255),mask=mask)
  edge=mask.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))
  canvas.paste(color,mask=edge)
 canvas.save(out)
(library/'README.md').write_text('''# Native coin drawing templates

15 native shapes (7 ordinary, 8 collectible). Choose a shape in Coins, then
View template / Save. Front/back source canvases:1024 x1024, native atlas/rim:2048
x2048. Keep contours/holes clear; both sides are drawn viewed from outside.
The composer handles the back orientation. Side pictures may be larger and are
fitted to the1024 canvas. Rim images use the square native UV atlas layout.

atlas-contours.png is the exact-size2048 drawing reference: white areas are used,
grey is unused; teal is front, gold back, purple rim/bevel. atlas-wireframe.png is
an exact-size transparent triangle overlay. atlas-guide.png includes an extra200px
heading and is a labelled reference, not an importable texture.

Studio1.18 builds native monetary coins from these templates. RGB artwork is
mapped through the native coin shader with neutral Normal/AOC inputs. Individual
coins, loose native piles and roll ends use the same design. Projection was
verified with readable text in the native left-handed camera (+Z front).
''')
manifest={p.relative_to(library).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()for p in sorted(library.rglob('*'))if p.is_file()and p.name!='library-manifest.json'}
(library/'library-manifest.json').write_text(json.dumps(dict(schema=1,shapes=15,files=manifest),indent=2))
print(json.dumps(dict(result='PASS',shapes=15,files=len(manifest))))
