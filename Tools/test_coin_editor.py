"""Focused coin artwork/template and GUI/project regressions; never runs the game."""
import ast,copy,hashlib,json,shutil,sys,time,traceback
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'Source/AuthorTools/Studio'),str(ROOT/'Tools')]
from PIL import Image,ImageChops
import coin_artwork as coins
from project_files import load_project
run=ROOT/'Build/Tests'/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-coin-editor');run.mkdir(parents=True);shutil.copy2(__file__,run/Path(__file__).name)
for p in(ROOT/'Source/AuthorTools/Studio').glob('*.py'):ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
manifest=json.loads((coins.LIBRARY/'library-manifest.json').read_text())
for name,digest in manifest['files'].items():assert hashlib.sha256((coins.LIBRARY/name).read_bytes()).hexdigest()==digest
assert len(coins.catalogue())==15
for name,color,size in [('front',(240,30,50,255),(1024,1024)),('back',(20,50,230,255),(1024,1024)),('rim',(245,200,35,255),(2048,2048))]:Image.new('RGBA',size,color).save(run/(name+'.png'))
coin=dict(value='0.25',shape='SM_50YenCoin',**{p:str(run/(p+'.png'))for p in coins.SIDES})
atlas=coins.compose(coin,run/'atlas.png');assert atlas.size==(2048,2048)
mapping=json.loads((coins.template(coin['shape'])/'mapping.json').read_text())
for part,color in [('front',(240,30,50)),('back',(20,50,230))]:
 tri=next(t for t in mapping['triangles']if t['part']==part)
 x,y=[sum(p[k]for p in tri['uv'])*2048/3 for k in range(2)]
 assert atlas.getpixel((int(x),int(y)))[:3]==color
assert coins.preview(coin,'front').getpixel((512,512))[3]==0
assert coins.preview(coin,'back').getpixel((512,512))[3]==0
assert coins.value('0,25')=='0.25'
for invalid in ['0','-1','nan','inf','0.001','abc']:
 try:coins.value(invalid)
 except coins.DataError:pass
 else:raise AssertionError('Invalid value accepted: '+invalid)
project=dict(schema_version=1,currencies=[dict(id='CoinTest',code='CTC',name='Coin fixture',symbol='C',usd_rate=1,notes=[],coins=[copy.deepcopy(coin)])])
assets=run/'Portable/Project.assets';assets.mkdir(parents=True);portable=copy.deepcopy(project)
coins.copy_project_images(portable,assets.parent,assets)
file=assets.parent/'Project.json';file.write_text(json.dumps(portable,indent=2));loaded=load_project(file)
for part in coins.SIDES:
 assert not Path(portable['currencies'][0]['coins'][0][part]).is_absolute()
 assert Path(loaded['currencies'][0]['coins'][0][part]).read_bytes()==Path(coin[part]).read_bytes()
import builder
from build_tools import core_template
summary=builder.validate_project(project,builder.base_info(core_template()));assert summary['coins']==1 and summary['slots']==0 and summary['pile_capacity']==1

import CurrencyStudio as ui
from coin_ui import CoinExamples
ui.workspace=lambda:run/'Workspace'
app=ui.Studio();errors=[];app.report_callback_exception=lambda t,v,tb:errors.append(''.join(traceback.format_exception(t,v,tb)))
saved={}
try:
 app.currencies=copy.deepcopy(project['currencies']);app.show_currency(0);app.tabs.select(app.coin_editor.tab)
 editor=app.coin_editor
 for _ in range(3):app.update();time.sleep(.05)
 assert editor.current()['shape']=='SM_50YenCoin'
 assert len(editor.picker['values'])==15
 editor.shape.set(coins.catalogue()['SM_RareCoin_RetroPixel']['title']);assert editor.current()['shape']=='SM_RareCoin_RetroPixel'
 editor.shape.set(coins.catalogue()['SM_50YenCoin']['title'])
 examples=CoinExamples(app,'SM_50YenCoin');app.update()
 for label,filename in coins.EXAMPLES.items():
  examples.kind.set(label);examples.draw();out=run/('Saved-'+filename);examples.save(out)
  assert out.read_bytes()==(coins.template('SM_50YenCoin')/filename).read_bytes();saved[label]=str(out)
 viewer=app.artwork_viewer(examples.image,'Test template',save_name='template.png');app.update();viewer.set_zoom(.75);viewer.fit();viewer.destroy();examples.window.destroy()
 other=dict(project['currencies'][0],id='Other',code='OTH',coins=[]);app.currencies.append(other);app.show_currency(1)
 assert editor.current()is None
 editor.add();editor.value.set('2');assert other['coins'][0]['value']=='2'
 app.show_currency(0);assert editor.current()['value']=='0.25'
 windows=[]
 for width,height in [(1280,900),(1120,790)]:
  app.geometry(f'{width}x{height}+20+20');app.update();editor.canvas.yview_moveto(1);app.update()
  assert editor.canvas.yview()[1]>.99
  if '--capture'in sys.argv:
   from PIL import ImageGrab
   editor.canvas.yview_moveto(0);app.lift();app.update();time.sleep(.2)
   box=(app.winfo_rootx(),app.winfo_rooty(),app.winfo_rootx()+app.winfo_width(),app.winfo_rooty()+app.winfo_height())
   ImageGrab.grab(bbox=box).save(run/f'Coins-{width}x{height}.png')
  windows.append([width,height])
 app.new_package();app.update();assert editor.currency is None and editor.current()is None
 assert not errors,errors
finally:app.destroy()
report=dict(result='PASS',run=str(run),project=str(file),source_project=project,templates=15,template_files=len(manifest['files']),template_save_original=True,template_examples=len(saved),holes=True,uv_front_back=True,portable_project=True,currency_switch=True,new_project_clears=True,windows=windows,callback_errors=errors,game_modified=False)
(run/'result.json').write_text(json.dumps(report,indent=2));(ROOT/'Build/latest-coin-editor-test.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items()if k!='source_project'},indent=2))
