"""Focused series identity, ZIP composition, frames and small-window UI checks.
Uses only generated artwork. No game installation or saves are touched.
Run after prepare_resources.py; results retained under Build/Tests.
"""
import copy,json,shutil,sys,subprocess
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'Source/AuthorTools/Studio'),str(ROOT/'Tools')]
from PIL import Image
import builder,zip_import,frame_assets,story_data
from currency_data import currency_tag,currency_label,DataError
from build_tools import core_template
from project_files import load_project
run=ROOT/'Build/Tests'/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-currency-series');run.mkdir(parents=True);shutil.copy2(__file__,run/Path(__file__).name)
image=run/'note.png';Image.new('RGB',(1008,430),'#b48b43').save(image)
coin_image=run/'coin.png';Image.new('RGB',(512,512),'#b2b248').save(coin_image)
notes=[dict(value=n,front=str(image),back=str(image),no_uv=True)for n in(10,50)]
rare=copy.deepcopy(notes[0]);rare['collectible']=True;notes.insert(1,rare)
coins=[dict(value=n,shape='SM_10cCoin',front=str(coin_image),back=str(coin_image),rim='')for n in('0.25','0.5')]
first=dict(id='Series1992',code='UAH',series='1992',name='UAH 1992 test',symbol='UAH',usd_rate=1,notes=notes,coins=coins)
second=copy.deepcopy(first);second.update(id='Series2004',series='2004',name='UAH 2004 test',usd_rate=2)
project=dict(schema_version=1,currencies=[first,second],story_quests={first['id']:dict(enabled=True,count=1,seed=1),second['id']:dict(enabled=True,count=1,seed=2)})
core=core_template();base=builder.base_info(core);checks={}
def reject(model,base=base):
 try:builder.validate_project(model,base)
 except DataError as e:return str(e)
 raise AssertionError('Colliding identities accepted')
for changes in(dict(id='Other',code='UAH_1992',series=''),dict(id='Other',series='1992'),dict(id='Other',code='UAH',series='1992'.lower()),dict(id='series1992',series='2004')):
 other=copy.deepcopy(first);other.update(changes);reject(dict(schema_version=1,currencies=[first,other]))
other=copy.deepcopy(first);other.update(id='CaseVariant',series='aBC');c=copy.deepcopy(other);c.update(id='OtherCase',series='Abc');reject(dict(schema_version=1,currencies=[other,c]))
checks['new_identity_and_case_collisions']=True
for series in('has space','too_long_series','A'*13,'../1992'):
 bad=copy.deepcopy(first);bad['series']=series;reject(dict(schema_version=1,currencies=[bad]))
legacy=copy.deepcopy(first);legacy.update(id='Legacy',series='');legacy_project=dict(schema_version=1,currencies=[legacy]);old=builder.build(legacy_project,core,run/'Legacy','Series-Legacy')
assert builder.base_info(old['zip'])['packs'][0]['tag']=='Object.Property.Denomination.UAH'
assert frame_assets.class_path(builder.base_info(old['zip'])['packs'][0]).endswith('BP_CFFrame_UAH_____________.BP_CFFrame_UAH______________C')
checks['legacy_tags_and_frame_paths']=True
built=builder.build(project,core,run/'Output','Two-UAH-Series');packs=builder.base_info(built['zip'])['packs'];assert len(packs)==2
for pack in packs:
 root=pack['tag'];assert all(d['tag'].startswith(root+'.')for d in pack['denominations']+pack['coins'])
 assert currency_label(pack).startswith('UAH · ')
frames=json.loads((Path(built['history'])/'FrameAssets/frames.json').read_text());assert len(frames)==4 and len({f['class']for f in frames})==4
for pack in packs:
 for rare in(False,True):assert frame_assets.class_path(dict(pack,frame_collectible=rare))in {f['class']for f in frames}
checks['two_series_banknotes_coins_frames']=True
reject(dict(schema_version=1,currencies=[dict(second,id='Third',series='1992')]),builder.base_info(built['zip']))
reject(dict(schema_version=1,currencies=[dict(second,id='series1992',series='2005')]),builder.base_info(built['zip']))
checks['base_new_collisions']=True
single=builder.build(dict(schema_version=1,currencies=[first]),core,run/'First','One-Series')
other=builder.build(dict(schema_version=1,currencies=[second]),core,run/'Second','Other-Series')
merged=zip_import.merge(single['zip'],[other['zip']],run/'Merged',reserved=[dict(second,id='ReservedThird',series='2005')])
assert len(builder.base_info(merged['zip'])['packs'])==2
again=builder.build(dict(schema_version=1,currencies=[]),merged['zip'],run/'Rebuilt','Rebuilt-Series');assert [p['tag']for p in builder.base_info(again['zip'])['packs']]==[p['tag']for p in packs]
try:zip_import.merge(core,[other['zip']],run/'Rejected',reserved=[second])
except DataError:pass
else:raise AssertionError('Reserved imported identity accepted')
checks['zip_merge_and_import_rebuild']=True
import CurrencyStudio as ui
ui.workspace=lambda:run/'Workspace';app=ui.Studio();errors=[];app.report_callback_exception=lambda t,v,tb:errors.append(str(v))
try:
 app.currencies=copy.deepcopy(project['currencies']);app.show_currency(0);app.geometry('1120x790+20+20');app.tabs.select(app.currency_tab);app.update()
 assert app.vars['series'].get()=='1992';app.store_currency();assert app.currencies[0]['series']=='1992'
 labels=[app.list.item(i,'text')for i in app.list.get_children()];assert any('1992'in s for s in labels)and any('2004'in s for s in labels)
 ui.filedialog.asksaveasfilename=lambda **kwargs:str(run/'Portable.json');app.save_project();assert load_project(run/'Portable.json')['currencies'][0]['series']=='1992'
 app.currency_canvas.yview_moveto(1);app.update();assert app.currency_canvas.yview()[1]>.99
 footer=[w for w in app.currency_content.winfo_children()if w.grid_info().get('row')==17][0]
 assert footer.winfo_rooty()+footer.winfo_height()<=app.currency_canvas.winfo_rooty()+app.currency_canvas.winfo_height()
 assert app.currency_content.winfo_width()<=app.currency_canvas.winfo_width()
 from capture_tk_window import capture
 capture(app,run/'Currency-small-bottom.png');app.currency_canvas.yview_moveto(0);app.update();capture(app,run/'Currency-small-top.png')
 app.base=builder.base_info(built['zip']);app.loaded_base_path=Path(built['zip']);app.base_selection={};app.base_edits={};app.current=None
 app.refresh_composition();app.composition.selection_set('base:0');app.edit_base_currency();app.update();assert app.identity_entries['series'].instate(['disabled'])
 assert not errors,errors
finally:app.destroy()
checks['UI_small_window_scroll_and_series_labels']=True
(run/'Project.json').write_text(json.dumps(project,indent=2));(run/'reserve-config.lua').write_text('return {}\n')
report=dict(result='PASS',run=str(run),checks=checks,project=str(run/'Project.json'),folder=built['folder'],zip=built['zip'],config=str(run/'reserve-config.lua'),game_modified=False)
(ROOT/'Build/latest-currency-series.json').write_text(json.dumps(report,indent=2));(run/'result.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
