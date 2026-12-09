"""Optional roll-paper pictures and a guide derived from the native mesh UVs."""
import hashlib,json,shutil
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
from currency_data import DataError,safe_relative
SIZE=512
LIBRARY=Path(__file__).resolve().parent/'CoinRollTemplate'

def load(path):
 try:
  with Image.open(path)as raw:
   im=ImageOps.exif_transpose(raw).convert('RGBA')
 except (OSError,ValueError,Image.DecompressionBombError)as e:raise DataError('Cannot read roll wrapper: '+str(path))from e
 if im.width!=im.height:raise DataError('Roll wrapper must be square. Use the 512 x 512 template.')
 im=im.resize((SIZE,SIZE),Image.Resampling.LANCZOS)
 out=Image.new('RGBA',im.size,'white');out.alpha_composite(im);return out.convert('RGB')

def band():
 data=json.loads((LIBRARY/'mapping.json').read_text(encoding='utf-8'))
 rows=[t for t in data['triangles']if t['part']=='rim'and max(p[1]for p in t['uv'])-min(p[1]for p in t['uv'])>.3]
 return (0,round(min(p[1]for t in rows for p in t['uv'])*SIZE),SIZE,round(max(p[1]for t in rows for p in t['uv'])*SIZE))

def guide(blank=False):
 im=Image.new('RGB',(SIZE,SIZE),'white')
 if blank:return im
 d=ImageDraw.Draw(im);left,top,right,bottom=band()
 d.rectangle((0,0,SIZE,top-1),fill='#e3e8eb');d.rectangle((0,bottom,SIZE,SIZE),fill='#e3e8eb')
 d.rectangle((1,top,SIZE-2,bottom),outline='#108a99',width=3)
 d.rectangle((12,top+16,SIZE-13,bottom-16),outline='#78bdc5',width=2)
 font=ImageFont.load_default(size=19);small=ImageFont.load_default(size=14)
 for y in range(top,bottom,16):d.line((2,y,2,min(y+8,bottom)),fill='#ba4b32',width=3);d.line((SIZE-3,y,SIZE-3,min(y+8,bottom)),fill='#ba4b32',width=3)
 d.text((SIZE//2,12),'FOLD / EDGE',font=small,fill='#465967',anchor='mt')
 d.text((SIZE//2,top+90),'DRAW THE WRAPPER HERE',font=font,fill='#075d69',anchor='mt')
 d.text((SIZE//2,top+123),'Left / right edges meet around the roll.',font=small,fill='#075d69',anchor='mt')
 d.text((SIZE//2,top+151),'Keep text inside the inset rectangle.',font=small,fill='#075d69',anchor='mt')
 d.text((SIZE//2,bottom+20),'FOLDS / ENDS - avoid important text',font=small,fill='#465967',anchor='mt')
 d.text((SIZE//2,SIZE-46),'512 x 512 px - native UV guide',font=small,fill='#465967',anchor='mt')
 d.text((SIZE//2,SIZE-24),'Erase guide labels before using your picture.',font=small,fill='#465967',anchor='mt')
 return im

def stage_picture(path,dest,stem):
 folder=dest/'CoinTextures';folder.mkdir(exist_ok=True)
 source=Path(path);copy=folder/(stem+'-source'+source.suffix.lower());output=folder/(stem+'.png')
 load(source).save(output)
 if source.resolve()!=copy.resolve():shutil.copy2(source,copy)
 return output.relative_to(dest).as_posix(),copy.relative_to(dest).as_posix()

def stage_currency(pack,draft,dest):
 if not pack.get('coins'):pack.pop('source_coin_roll_image',None);pack.pop('coin_roll_markings',None);return
 if draft is not None and 'coin_roll_image'in draft:
  path=draft.get('coin_roll_image','')
  if path:pack['coin_roll_markings'],pack['source_coin_roll_image']=stage_picture(path,dest,'CurrencyRoll');return
  pack.pop('source_coin_roll_image',None)
 elif pack.get('source_coin_roll_image'):return
 from coin_assets import markings
 pack['coin_roll_markings']='CoinTextures/CurrencyRoll.png';markings(pack['code'],'',dest/pack['coin_roll_markings'])

def import_currency(target,pack,package,mod,cache):
 source=pack.get('source_coin_roll_image')
 if source:
  safe_relative(source);out=cache/Path(source).name;out.parent.mkdir(parents=True,exist_ok=True)
  out.write_bytes(package.read(mod+'/CurrencyPacks/'+pack['id']+'/'+source));target['coin_roll_image']=str(out)
 else:target['coin_roll_image']=''

def drafts(project):return project.get('currencies',[])+list(project.get('base_edits',{}).values())
def fields(currency):
 yield currency,'coin_roll_image'
 for coin in currency.get('coins',[]):yield coin,'roll_image'
def resolve_paths(project,directory):
 for c in drafts(project):
  for owner,key in fields(c):
   path=owner.get(key,'')
   if not isinstance(path,str):raise DataError('Invalid roll wrapper image path.')
   if path and not Path(path).is_absolute():owner[key]=str((directory/path).resolve())
def copy_project_images(project,directory,assets):
 for c in drafts(project):
  for owner,key in fields(c):
   if not owner.get(key):continue
   source=Path(owner[key]);load(source)
   target=assets/('roll-'+hashlib.sha256(source.read_bytes()).hexdigest()[:20]+source.suffix.lower())
   if source.resolve()!=target.resolve():shutil.copy2(source,target)
   owner[key]=target.relative_to(directory).as_posix()
