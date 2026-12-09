"""Optional native-UV relief maps. All conversion is offline, never per coin."""
import json,math,struct
from pathlib import Path
from PIL import Image,ImageOps,ImageFilter,ImageChops
from currency_data import DataError
import coin_artwork as art
MODES={'flat':'No height images (flat)','faces':'Front / Back height images','height':'Existing height map','normal':'Existing relief','scan':'Existing scan estimate'}
FACE_PATHS=('height_front','height_back')
PATHS=('height_map','normal_map',*FACE_PATHS)
SIZE=2048

def settings(coin):
 r=coin.get('relief',{})
 if not isinstance(r,dict):raise DataError('Invalid coin relief settings.')
 mode=r.get('mode','flat')
 if mode not in MODES:raise DataError('Unknown coin relief mode.')
 def number(k,default,lo,hi):
  try:v=float(r.get(k,default))
  except(TypeError,ValueError):raise DataError('Invalid relief '+k)
  if not math.isfinite(v)or not lo<=v<=hi:raise DataError(f'Relief {k} must be {lo}–{hi}.')
  return v
 result=dict(mode=mode,strength=number('strength',2,0,16),smooth=number('smooth',1,0,8),contrast=number('contrast',1,0.1,4))
 for k in ['invert','flip_green']:
  if type(r.get(k,False))is not bool:raise DataError('Invalid relief '+k)
  result[k]=r.get(k,False)
 for k in PATHS:
  path=r.get(k,'')
  if not isinstance(path,str):raise DataError('Invalid relief image path.')
  result[k]=path
 # New projects need only side images, with no user-facing type selector.
 if any(result[k]for k in FACE_PATHS):result['mode']='faces'
 elif result['mode']=='faces':result['mode']='flat'
 return result

def load_face(path):
 try:
  with Image.open(path)as source:
   source=ImageOps.exif_transpose(source)
   if source.mode in('I','I;16','I;16B','F'):
    source=source.point(lambda x:x/(1 if source.mode=='F'else 257)).convert('L')
   source=source.convert('RGBA')
   source=ImageOps.contain(source,(1024,1024),Image.Resampling.LANCZOS)
   canvas=Image.new('RGBA',(1024,1024),(128,128,128,255));canvas.alpha_composite(source,((1024-source.width)//2,(1024-source.height)//2))
   return canvas.convert('L')
 except(OSError,ValueError)as e:raise DataError('Cannot read height image: '+str(path))from e

def load_atlas(path,normal=False):
 try:
  with Image.open(path)as source:
   source=ImageOps.exif_transpose(source)
   if source.width!=source.height:raise DataError('Relief maps must be square native UV atlases (2048 × 2048 recommended).')
   if not normal and source.mode in('I','I;16','I;16B','F'):
    # Preserve relative 16-bit heights before the derivative stage.
    divisor=257 if source.mode!='F'else 1
    source=source.point(lambda x:x/divisor).convert('L')
   else:source=source.convert('RGB'if normal else'L')
   return source.resize((SIZE,SIZE),Image.Resampling.BICUBIC)
 except(OSError,ValueError)as e:raise DataError('Cannot read relief map: '+str(path))from e

def validate(coin):
 s=settings(coin)
 if s['mode']=='faces':
  for key in FACE_PATHS:
   if s[key]:load_face(s[key])
 if s['mode']in('normal','height'):
  key=s['mode']+'_map'
  if not s[key]:raise DataError('Choose the optional '+s['mode']+' atlas, or select None (flat).')
  load_atlas(s[key],s['mode']=='normal')
 return s

def estimate(source,smooth=1,contrast=1,invert=False):
 """A controllable luminance approximation, not recovered measured geometry."""
 im=source.convert('L').filter(ImageFilter.GaussianBlur(smooth))
 # Remove broad illumination gradients; keep medium/small engraved details.
 broad=im.filter(ImageFilter.GaussianBlur(24))
 detail=ImageChops.subtract(im,broad,scale=1,offset=128)
 detail=detail.point([max(0,min(255,round(128+(v-128)*contrast)))for v in range(256)])
 return ImageOps.invert(detail)if invert else detail

def height(coin,s):
 if s['mode']=='height':
  im=load_atlas(s['height_map']).filter(ImageFilter.GaussianBlur(s['smooth']))
  return ImageOps.invert(im)if s['invert']else im
 canvas=Image.new('L',(SIZE,SIZE),128)
 mapping=json.loads((art.template(coin['shape'])/'mapping.json').read_text())
 for side in ['front','back']:
  if s['mode']=='faces':
   path=s['height_'+side]
   if not path:continue
   im=load_face(path).filter(ImageFilter.GaussianBlur(s['smooth']))
   if s['invert']:im=ImageOps.invert(im)
  else:im=estimate(art.image(coin[side],1024),s['smooth'],s['contrast'],s['invert'])
  for tri in mapping['triangles']:
   if tri['part']==side:art.warp_triangle(canvas,im,[(u*SIZE,v*SIZE)for u,v in tri['uv']],tri['artwork_px'])
 return canvas

def normal_from_height(im,strength):
 """DirectX tangent normal: U increases right; green follows atlas V down."""
 w,h=im.size;src=im.tobytes();out=bytearray(w*h*3);scale=strength/510
 for y in range(h):
  above=max(0,y-1)*w;below=min(h-1,y+1)*w;row=y*w
  for x in range(w):
   dx=(src[row+min(w-1,x+1)]-src[row+max(0,x-1)])*scale
   dy=(src[below+x]-src[above+x])*scale
   inv=1/math.sqrt(dx*dx+dy*dy+1);i=(row+x)*3
   out[i]=round(127.5*(1-dx*inv));out[i+1]=round(127.5*(1-dy*inv));out[i+2]=round(127.5*(1+inv))
 return Image.frombytes('RGB',(w,h),bytes(out))

def adjust_normal(im,strength,flip_green):
 out=bytearray(im.width*im.height*3);source=im.tobytes()
 for i in range(0,len(source),3):
  x=(source[i]/127.5-1)*strength;y=(source[i+1]/127.5-1)*strength*(-1 if flip_green else 1);z=max(.0001,source[i+2]/127.5-1)
  f=1/math.sqrt(x*x+y*y+z*z)
  out[i]=round(127.5*(x*f+1));out[i+1]=round(127.5*(y*f+1));out[i+2]=round(127.5*(z*f+1))
 return Image.frombytes('RGB',im.size,bytes(out))

def maps(coin):
 s=validate(coin)
 if s['mode']=='flat':return None,None
 if s['mode']=='normal':return None,adjust_normal(load_atlas(s['normal_map'],True),s['strength'],s['flip_green'])
 h=height(coin,s);return h,normal_from_height(h,s['strength'])

def write_linear_hdr(im,path):
 """RGBE normal data forces a linear floating-point UE runtime import.

PNG is retained for viewing/editing; HDR avoids sRGB gamma on data vectors.
RLE literal blocks keep this writer self-contained in the compiled application.
"""
 w,h=im.size;source=im.tobytes()
 with Path(path).open('wb')as f:
  f.write(f'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y {h} +X {w}\n'.encode('ascii'))
  for y in range(h):
   channels=[bytearray(w)for _ in range(4)]
   for x in range(w):
    i=(y*w+x)*3;maximum=max(source[i:i+3])/255
    if maximum==0:continue
    mantissa,exp=math.frexp(maximum);scale=mantissa*256/maximum/255
    for k in range(3):channels[k][x]=min(255,round(source[i+k]*scale))
    channels[3][x]=exp+128
   f.write(bytes([2,2,w>>8,w&255]))
   for channel in channels:
    for start in range(0,w,128):block=channel[start:start+128];f.write(bytes([len(block)]));f.write(block)

def shade(normal,size=420):
 """CPU tangent-light preview; does not claim to reproduce the game renderer."""
 im=normal.resize((size,size));out=bytearray(size*size*3);data=im.tobytes();light=(-.45,-.55,.7)
 for i in range(0,len(data),3):
  n=[data[i+j]/127.5-1 for j in range(3)];v=max(0,sum(n[j]*light[j]for j in range(3)))
  b=round(35+190*v);out[i:i+3]=bytes((b,min(255,b+6),min(255,b+12)))
 return Image.frombytes('RGB',(size,size),bytes(out))
