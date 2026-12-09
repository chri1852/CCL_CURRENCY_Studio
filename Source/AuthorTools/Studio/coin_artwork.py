"""Coin artwork drafts, native UV templates and exact front/back atlas placement.

The build service uses these atlases for native coin materials and composition.
The affine compositor is reused from the retained coin_uv_templates probe.
"""
import hashlib,json,math,shutil
from decimal import Decimal,InvalidOperation
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageChops
from currency_data import DataError

LIBRARY=Path(__file__).resolve().parent/'CoinTemplate'
SIDES=('front','back','rim')
EXAMPLES={
 'Native atlas contours (2048 x 2048)':'atlas-contours.png',
 'Native atlas wireframe (2048 x 2048)':'atlas-wireframe.png',
 'Atlas colour guide (with heading)':'atlas-guide.png',
 'Front drawing guide (1024 x 1024)':'front-guide.png',
 'Back drawing guide (1024 x 1024)':'back-guide.png',
 'Front mask (1024 x 1024)':'front-mask.png',
 'Back mask (1024 x 1024)':'back-mask.png',
 'Rim mask (2048 x 2048)':'atlas-rim-mask.png',
}

@lru_cache(maxsize=1)
def catalogue():
 data=json.loads((LIBRARY/'catalogue.json').read_text(encoding='utf-8'))
 return {r['id']:r for r in data['templates']}

def template(shape):
 row=catalogue().get(shape)
 if row is None:raise DataError('Choose a valid coin shape.')
 return LIBRARY/row['category']/row['id']

def value(text):
 try:n=Decimal(str(text).strip().replace(',','.'))
 except InvalidOperation as e:raise DataError('Enter a positive coin value, for example 0.25 or 2.')from e
 if not n.is_finite()or n<=0 or n>999999999 or n.as_tuple().exponent < -2:
  raise DataError('Coin value must be positive, with at most two decimal places.')
 return format(n.normalize(),'f')

def rows(currency):
 coins=currency.get('coins',[])
 if not isinstance(coins,list)or any(not isinstance(c,dict)for c in coins):raise DataError('Invalid coin artwork list.')
 return coins

def drafts(project):
 for currency in project.get('currencies',[])+list(project.get('base_edits',{}).values()):
  for coin in rows(currency):yield currency,coin

def resolve_paths(project,directory):
 import coin_roll_artwork
 coin_roll_artwork.resolve_paths(project,directory)
 for currency,coin in drafts(project):
  if coin.get('shape')not in catalogue():raise DataError('Unknown coin shape in '+currency.get('code','currency'))
  for side in SIDES:
   p=coin.get(side,'')
   if not isinstance(p,str):raise DataError('Invalid coin image path.')
   if p and not Path(p).is_absolute():coin[side]=str((directory/p).resolve())
  import coin_relief
  if 'relief'in coin:
   r=coin_relief.settings(coin)
   for key in coin_relief.PATHS:
    if r[key]and not Path(r[key]).is_absolute():r[key]=str((directory/r[key]).resolve())
   coin['relief']=r

def copy_project_images(project,directory,assets):
 import coin_roll_artwork
 coin_roll_artwork.copy_project_images(project,directory,assets)
 for currency,coin in drafts(project):
  for side in SIDES:
   if not coin.get(side):continue
   source=Path(coin[side])
   if not source.is_file():raise DataError(f"{currency.get('code','')}: {side} coin image was not found.")
   name='coin-'+hashlib.sha256(source.read_bytes()).hexdigest()[:20]+source.suffix.lower()
   dest=assets/name
   if source.resolve()!=dest.resolve():shutil.copy2(source,dest)
   coin[side]=dest.relative_to(directory).as_posix()
  import coin_relief
  if 'relief'in coin:
   r=coin_relief.settings(coin)
   for key in coin_relief.PATHS:
    if not r[key]:continue
    source=Path(r[key]);name='coin-relief-'+hashlib.sha256(source.read_bytes()).hexdigest()[:20]+source.suffix.lower();dest=assets/name
    if source.resolve()!=dest.resolve():shutil.copy2(source,dest)
    r[key]=dest.relative_to(directory).as_posix()
   coin['relief']=r

def image(path,size):
 try:
  with Image.open(path)as im:result=ImageOps.exif_transpose(im).convert('RGBA')
 except (OSError,ValueError,Image.DecompressionBombError)as e:raise DataError('Cannot read coin image: '+str(path))from e
 if size==2048 and result.width!=result.height:raise DataError('Rim artwork must use a square native atlas template, recommended 2048 x 2048.')
 result=ImageOps.contain(result,(size,size),Image.Resampling.LANCZOS)
 out=Image.new('RGBA',(size,size));out.alpha_composite(result,((size-result.width)//2,(size-result.height)//2));return out

def preview(coin,side):
 size=2048 if side=='rim'else 1024
 out=image(coin[side],size)
 mask=Image.open(template(coin['shape'])/('atlas-rim-mask.png'if side=='rim'else side+'-mask.png')).convert('L')
 out.putalpha(ImageChops.multiply(out.getchannel('A'),mask));return out

def determinant(t):return(t[1][0]-t[0][0])*(t[2][1]-t[0][1])-(t[2][0]-t[0][0])*(t[1][1]-t[0][1])

def affine(dst,src):
 x0,y0=dst[0];x1,y1=dst[1];x2,y2=dst[2];d=determinant(dst)
 if abs(d)<1e-10:return None
 def component(k):
  q0,q1,q2=[p[k]for p in src]
  a=((q1-q0)*(y2-y0)-(q2-q0)*(y1-y0))/d;b=((x1-x0)*(q2-q0)-(x2-x0)*(q1-q0))/d
  return a,b,q0-a*x0-b*y0
 return component(0)+component(1)

def warp_triangle(canvas,source,dst,src):
 x0=max(0,int(math.floor(min(p[0]for p in dst))));y0=max(0,int(math.floor(min(p[1]for p in dst))))
 x1=min(canvas.width,int(math.ceil(max(p[0]for p in dst)))+1);y1=min(canvas.height,int(math.ceil(max(p[1]for p in dst)))+1)
 if x1<=x0 or y1<=y0:return
 local=[(x-x0,y-y0)for x,y in dst];coeff=affine(local,src)
 if coeff is None:return
 tile=source.transform((x1-x0,y1-y0),Image.Transform.AFFINE,coeff,Image.Resampling.BICUBIC)
 mask=Image.new('L',tile.size);ImageDraw.Draw(mask).polygon(local,fill=255)
 if tile.mode=='RGBA':mask=ImageChops.multiply(mask,tile.getchannel('A'))
 canvas.paste(tile,(x0,y0),mask)

def compose(coin,output):
 value(coin.get('value',''))
 folder=template(coin.get('shape'));mapping=json.loads((folder/'mapping.json').read_text())
 if not mapping['independent_faces']:raise DataError('This shape shares front/back UVs; independent artwork is unavailable.')
 images={}
 for side in ['front','back']:
  if not coin.get(side):raise DataError('Choose both Front and Back coin images before exporting.')
  images[side]=image(coin[side],1024)
 canvas=Image.new('RGBA',(2048,2048))
 if coin.get('rim'):canvas.alpha_composite(preview(coin,'rim'))
 for part in ['front','back']:
  for tri in mapping['triangles']:
   if tri['part']==part:warp_triangle(canvas,images[part],[(u*2048,v*2048)for u,v in tri['uv']],tri['artwork_px'])
 output=Path(output);output.parent.mkdir(parents=True,exist_ok=True);canvas.save(output,format='PNG');return canvas
