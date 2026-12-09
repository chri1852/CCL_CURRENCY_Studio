"""Focused optional relief, 16-bit maps, polarity and project portability checks."""
import copy,hashlib,json,math,shutil,sys,time
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Source/AuthorTools/Studio'))
from PIL import Image,ImageDraw,ImageChops,ImageFilter
import coin_relief as r,coin_artwork as a
run=ROOT/'Build/Tests'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-coin-relief');run.mkdir(parents=True);shutil.copy2(__file__,run/Path(__file__).name)
flat=Image.new('L',(64,64),128);normal=r.normal_from_height(flat,2);assert normal.getpixel((20,20))==(128,128,255)
ramp=Image.linear_gradient('L').resize((64,64)).transpose(Image.Transpose.TRANSPOSE)
n=r.normal_from_height(ramp,8);assert n.getpixel((32,32))[0]<128 and n.getpixel((32,32))[1]==128
inv=r.normal_from_height(ImageChops.invert(ramp),8);assert inv.getpixel((32,32))[0]>128
assert r.adjust_normal(n,0,False).getpixel((32,32))==(128,128,255)
for part in ['front','back','rim']:
 im=Image.new('RGB',(1024,1024),(145,145,145));d=ImageDraw.Draw(im);d.ellipse((220,220,800,800),fill='white');d.text((512,460),part,anchor='mt',fill='black',font_size=80);im.save(run/(part+'.png'))
height=Image.new('L',(2048,2048),128);d=ImageDraw.Draw(height);d.ellipse((200,200,900,900),fill=240);height.save(run/'height.png')
u16=Image.new('I',(128,128),32768);u16.save(run/'height16.tif');assert abs(r.load_atlas(run/'height16.tif').getpixel((40,40))-128)<=1
coin=dict(value='0.25',shape='SM_10cCoin',**{s:str(run/(s+'.png'))for s in a.SIDES})
assert r.maps(coin)==(None,None)
coin['relief']=dict(mode='height',height_map=str(run/'height.png'),strength=3,smooth=1)
h,n=r.maps(coin);assert h.size==n.size==(2048,2048);assert n.getextrema()[0][0]<128 and n.getextrema()[0][1]>128
n.save(run/'normal.png');r.write_linear_hdr(n,run/'normal.hdr');assert(run/'normal.hdr').read_bytes().startswith(b'#?RADIANCE')
coin['relief']=dict(mode='normal',normal_map=str(run/'normal.png'),strength=1)
_,direct=r.maps(coin);assert abs(direct.getpixel((1200,1200))[0]-128)<=1
coin['relief']=dict(mode='scan',strength=3,smooth=1,contrast=2)
h,n=r.maps(coin);h.save(run/'scan-height.png');n.save(run/'scan-normal.png');assert max(h.getextrema())>128 and min(h.getextrema())<128
coin['relief']=dict(mode='normal',normal_map=str(run/'normal.png'),strength=1,flip_green=True)
coin['relief'].update(height_front=str(run/'front.png'),height_back=str(run/'back.png'))
assert r.settings(coin)['mode']=='faces'
height,normal=r.maps(coin);assert height.size==(2048,2048)
front_only=copy.deepcopy(coin);front_only['relief']['height_back']='';assert r.settings(front_only)['mode']=='faces'
only_height=r.height(front_only,r.settings(front_only))
with Image.open(a.template(coin['shape'])/'atlas-back-mask.png')as source:back_mask=source.convert('L').filter(ImageFilter.MinFilter(5))
assert ImageChops.multiply(ImageChops.difference(only_height,Image.new('L',(2048,2048),128)),back_mask).getbbox()is None,'Missing back must stay flat'
front_only['relief']['height_front']='';front_only['relief']['mode']='faces';assert r.maps(front_only)==(None,None)
project=dict(currencies=[dict(code='CTC',coins=[coin])]);portable=copy.deepcopy(project);assets=run/'Portable/assets';assets.mkdir(parents=True)
a.copy_project_images(portable,assets.parent,assets);assert not Path(portable['currencies'][0]['coins'][0]['relief']['normal_map']).is_absolute();a.resolve_paths(portable,assets.parent)
assert Path(portable['currencies'][0]['coins'][0]['relief']['normal_map']).read_bytes()==(run/'normal.png').read_bytes()
for settings in [dict(mode='height'),dict(mode='normal'),dict(mode='oops'),dict(mode='flat',strength=float('nan'))]:
 try:r.validate(dict(coin,relief=settings))
 except r.DataError:pass
 else:raise AssertionError(settings)
import CurrencyStudio as ui
from coin_relief_ui import ReliefEditor
ui.workspace=lambda:run/'Workspace';app=ui.Studio();errors=[];app.report_callback_exception=lambda t,v,tb:errors.append(str(v))
try:
 app.currencies=[dict(id='CoinTest',code='CTC',name='Coin test',symbol='C',usd_rate=1,notes=[],coins=[copy.deepcopy(coin)])];app.show_currency(0);app.tabs.select(app.coin_editor.tab);app.update()
 editor=app.coin_editor;assert len(editor.height_paths)==2 and not hasattr(ReliefEditor(editor),'picker')
 for child in app.winfo_children():
  if child.winfo_class()=='Toplevel':child.destroy()
 editor.height_paths['front'].set(str(run/'front.png'));editor.height_paths['back'].set(str(run/'back.png'));app.update();assert editor.current()['relief']['mode']=='faces'
 dialog=ReliefEditor(editor);dialog.generate();app.update();assert set(dialog.images)=={'front','back'}
 dialog.apply();assert editor.current()['relief']['mode']=='faces'
 before=copy.deepcopy(editor.current()['relief']);dialog=ReliefEditor(editor);dialog.strength.set('7');dialog.window.destroy();assert editor.current()['relief']==before
 editor.height_paths['front'].set('');app.update();assert r.settings(editor.current())['mode']=='faces'
 editor.height_paths['back'].set('');app.update();assert r.settings(editor.current())['mode']=='flat'
 editor.generate_height_button.invoke();app.update();assert r.settings(editor.current())['mode']=='faces'
 for key in r.FACE_PATHS:assert Path(editor.current()['relief'][key]).is_file()
 if '--capture'in sys.argv:
  from capture_tk_window import capture
  editor.canvas.yview_moveto(0);app.geometry('1280x1000+10+10');app.update();time.sleep(.25)
  capture(app,run/'FaceHeights-Editor.png')
 assert not errors,errors
finally:app.destroy()
result=dict(result='PASS',run=str(run),default_flat=True,height_normal_scan=True,flat_and_gradient=True,polarity=True,normal16bit=True,portable=True,gui_apply_cancel=True,callback_errors=errors)
result.update(face_heights=True,no_type_selector=True,one_side_allowed=True,estimate_to_face_images=True,generate_button_on_editor=True)
(run/'result.json').write_text(json.dumps(result,indent=2));(ROOT/'Build/latest-coin-relief-test.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
