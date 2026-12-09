"""Focused optional roll wrappers: UI, portable paths, import/rebuild and reset.

No real game installation or saves. All fixtures/results are retained in Build.
"""
import ast,copy,hashlib,json,shutil,sys,traceback
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'Source/AuthorTools/Studio'),str(ROOT/'Tools')]
from PIL import Image,ImageDraw
import builder,coin_assets,coin_roll_artwork as art,coin_artwork,package_io
from build_tools import core_template
from project_files import load_project
run=ROOT/'Build/Tests'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-coin-roll-artwork');run.mkdir(parents=True);shutil.copy2(__file__,run/Path(__file__).name)
for file in(ROOT/'Source/AuthorTools/Studio').glob('*.py'):ast.parse(file.read_text(encoding='utf-8'))
art.guide().save(run/'Guide-512.png');art.guide(blank=True).save(run/'Blank-512.png');assert art.band()==(0,37,512,352)
for name,color,label in(('front','#d7bd45','FRONT'),('back','#4193df','BACK'),('perfect','#9b3e19','PERFECT 0.25'),('mixed','#176743','MIXED CRV')):
 im=Image.new('RGB',(512,512),color);ImageDraw.Draw(im).text((256,180),label,fill='white',anchor='mt',font_size=40);im.save(run/(name+'.png'))
im=Image.new('RGBA',(512,512),(255,0,0,0));im.save(run/'Transparent.png');assert art.load(run/'Transparent.png').getpixel((1,1))==(255,255,255)
Image.new('RGB',(500,200)).save(run/'Wrong.png')
try:art.load(run/'Wrong.png')
except ValueError:pass
else:raise AssertionError('Nonsquare wrapper accepted')
base_coin=dict(value='0.25',shape='SM_10cCoin',front=str(run/'front.png'),back=str(run/'back.png'),rim='',roll_image=str(run/'perfect.png'))
p=dict(id='CoinRollReview',code='CRV',name='Roll review',symbol='C',usd_rate=1,notes=[],coins=[base_coin,dict(base_coin,value='0.5',roll_image='')],coin_roll_image=str(run/'mixed.png'))
model=dict(schema_version=1,currencies=[p]);portable=copy.deepcopy(model);assets=run/'Portable/Review.assets';assets.mkdir(parents=True)
coin_artwork.copy_project_images(portable,assets.parent,assets);file=assets.parent/'Review.json';file.write_text(json.dumps(portable,indent=2));loaded=load_project(file)
assert not Path(portable['currencies'][0]['coin_roll_image']).is_absolute()
for key,owner in(('coin_roll_image',loaded['currencies'][0]),('roll_image',loaded['currencies'][0]['coins'][0])):assert Path(owner[key]).read_bytes()==(run/('mixed.png'if key=='coin_roll_image'else'perfect.png')).read_bytes()
first=builder.build(loaded,core_template(),run,'CoinRollArt',print);info=builder.base_info(first['zip']);pack=info['packs'][0]
with package_io.open_package(first['zip'])as z:
 prefix=builder.MOD+'/CurrencyPacks/'+pack['id']+'/'
 assert z.read(prefix+pack['source_coin_roll_image'])==(run/'mixed.png').read_bytes()
 assert z.read(prefix+pack['coins'][0]['source_roll_image'])==(run/'perfect.png').read_bytes()
 assert 'source_roll_image'not in pack['coins'][1]
 drafts=coin_assets.import_sources(pack,z,builder.MOD,run/'Imported');edit={k:pack[k]for k in('id','code','name','symbol','usd_rate')};edit.update(notes=[],coins=drafts)
 art.import_currency(edit,pack,z,builder.MOD,run/'Imported')
edit_model=dict(schema_version=1,currencies=[],base_edits={pack['id']:edit})
again=builder.build(edit_model,first['zip'],run,'CoinRollRebuilt',print)
with package_io.open_package(first['zip'])as a,package_io.open_package(again['zip'])as b:
 for name in[pack['coin_roll_markings'],pack['coins'][0]['roll_markings'],pack['coins'][1]['roll_markings']]:assert a.read(prefix+name)==b.read(prefix+name)
edit['coin_roll_image']='';edit['coins'][0]['roll_image']=''
cleared=builder.build(edit_model,first['zip'],run,'CoinRollAutomatic',print);clearpack=builder.base_info(cleared['zip'])['packs'][0]
assert not clearpack.get('source_coin_roll_image')and not any(c.get('source_roll_image')for c in clearpack['coins'])
with package_io.open_package(cleared['zip'])as z:
 assert prefix+pack['source_coin_roll_image']not in z.namelist()
 assert prefix+pack['coins'][0]['source_roll_image']not in z.namelist()
 import io
 assert Image.open(io.BytesIO(z.read(prefix+clearpack['coin_roll_markings']))).tobytes()==coin_assets.markings('CRV','').tobytes()
import CurrencyStudio as ui
ui.workspace=lambda:run/'UIWorkspace';app=ui.Studio();errors=[];app.report_callback_exception=lambda t,v,tb:errors.append(''.join(traceback.format_exception(t,v,tb)))
try:
 app.currencies=copy.deepcopy(model['currencies']);app.show_currency(0);editor=app.coin_editor;app.tabs.select(editor.tab);app.geometry('1320x1000+20+20');app.update()
 wrappers=editor.roll_wrappers;assert wrappers.paths['coin'].get()==str(run/'perfect.png')and wrappers.paths['currency'].get()==str(run/'mixed.png')
 editor.show(1);app.update();assert wrappers.paths['coin'].get()==''and wrappers.paths['currency'].get()==str(run/'mixed.png')
 assert wrappers.status['coin'].get().startswith('Automatic');wrappers.paths['coin'].set(str(run/'perfect.png'));assert editor.current()['roll_image']==str(run/'perfect.png')
 wrappers.paths['coin'].set('');assert editor.current()['roll_image']==''and wrappers.status['coin'].get().startswith('Automatic')
 viewer=wrappers.template();app.update();viewer.destroy()
 editor.canvas.yview_moveto(1);app.update()
 from capture_tk_window import capture
 capture(app,run/'roll-wrapper-UI.png')
 assert editor.canvas.yview()[1]>.99 and not errors,errors
finally:app.destroy()
report=dict(result='PASS',run=str(run),project=str(file),fixture=first,template_band=list(art.band()),template_and_preview=True,portable=True,import_rebuild=True,clear_to_automatic=True,per_denomination=True,shared_currency=True,callback_errors=errors,game_modified=False)
(run/'result.json').write_text(json.dumps(report,indent=2));(ROOT/'Build/latest-coin-roll-artwork-test.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
