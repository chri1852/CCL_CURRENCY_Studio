"""Focused PR6 quest authoring, package, portable assets and editor smoke checks.
Run test_currency_series.py first to reuse its generated banknote/coin fixtures.
No installed game or saves are accessed. Failed runs remain under Build/Tests.
"""
import copy,hashlib,json,shutil,sys,zipfile
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'Source/AuthorTools/Studio'),str(ROOT/'Tools')]
import builder,story_data,quest_chat,darknet_clients,package_io,zip_import
from currency_data import load_lua,DataError
from project_files import load_project
from build_tools import core_template
from PIL import Image
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
run=ROOT/'Build/Tests'/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-quest-authoring');run.mkdir(parents=True);shutil.copy2(__file__,run/Path(__file__).name)
project=read(Path(read(ROOT/'Build/latest-currency-series.json')['project']));first,second=project['currencies'];checks={}
portrait=run/'client.png';Image.new('RGBA',(640,480),'#217677').save(portrait)
chat={'messages':[{'speaker':'client','text':'The ledger is ready. Привет!'}, {'choices':[{'text':'Continue','messages':[{'speaker':'client','text':'Choose a route.'},{'choices':[{'text':'Left','messages':[{'speaker':'client','text':'Left branch.'}]},{'text':'Right','messages':[{'end':True}]}]}]},{'text':'Stop','messages':[{'end':True}]}]}, {'speaker':'client','text':'Goodbye.'}]}
choice=dict(enabled=True,count=4,seed=4,client=dict(name='Review Quartermaster',portrait=str(portrait)),random_client=True,chapters=[dict(kind='sort',requirements=[dict(denomination=10,amount=1000),dict(denomination=50,amount=2000)],title='Custom ledger',crypto=321,reputation=27,phone_chat=chat,container='case',delivery_container='case',fake_percent=0,marked_percent=0),dict(kind='packs',denomination=50,amount=5000,title='Pack delivery',container='case',delivery_container='case',fake_percent=0,marked_percent=0),dict(kind='sort',plastic_block=True,requirements=[dict(denomination=10,amount=10000),dict(denomination=50,amount=50000)],container='case',delivery_container='case',fake_percent=0,marked_percent=0),dict(kind='clean',amount=1750,denomination='any',crypto=0,reputation=0,container='case',delivery_container='case',fake_percent=0,marked_percent=0)])
coin_choice=dict(enabled=True,count=1,seed=8,client=dict(name='Review Coin Client'),random_client=False,chapters=[dict(kind='coins',amount=200,denomination='coin:25',title='Pocket change',phone_chat=chat,crypto=123,reputation=17,container='case',delivery_container='case')])
project['story_quests']={first['id']:choice,second['id']:coin_choice}
(run/'Project.json').write_text(json.dumps(project,indent=2),encoding='utf-8')
chapters=story_data.plan(first,choice);coin_chapter=story_data.plan(second,coin_choice)[0]
assert coin_chapter['title']=='Pocket change'and coin_chapter.get('chat_asset'),'Coin chapter lost its custom title/chat'
assert len(chapters[0]['objectives'])==2 and chapters[0]['value']==3000 and chapters[0]['crypto']==321 and chapters[0]['reputation']==27
assert chapters[3]['value']==1750 and chapters[3]['crypto']==chapters[3]['reputation']==0
assert chapters[1]['primary'][0]['count']>=100
assert all(story_data.settings(c)==story_data.settings(story_data.settings(c))for c in(choice,coin_choice))
assert load_lua('return '+story_data.lua(choice))==choice
checks['titles_rewards_multi_requirements_coin_chat']=True
for change in(dict(title='a'*129),dict(crypto=-1),dict(reputation=True),dict(requirements=[dict(denomination=10,amount=100),dict(denomination=10,amount=100)]),dict(requirements=[dict(denomination=10,amount=999)])):
 bad=copy.deepcopy(choice);bad['chapters'][0]=dict(bad['chapters'][0],**change)
 try:story_data.plan(first,bad)
 except DataError:pass
 else:raise AssertionError('Invalid chapter accepted '+str(change))
assert quest_chat.routes(chat,chapters[0]['chat_asset'])
checks['settings_and_lua_validation']=True
# Portable portrait path resolves after moving the whole project and its assets.
portable=copy.deepcopy(project);assets=run/'Portable/Review.assets';assets.mkdir(parents=True)
darknet_clients.copy_project_images(portable,assets.parent,assets);file=assets.parent/'Review.json';file.write_text(json.dumps(portable,indent=2),encoding='utf-8')
loaded=load_project(file);assert Path(loaded['story_quests'][first['id']]['client']['portrait']).read_bytes()==portrait.read_bytes()
fresh=builder.build(loaded,core_template(),run/'Output','Quest-Authoring');packs=builder.base_info(fresh['zip'])['packs']
with package_io.open_package(fresh['zip'])as z:
 assert z.testzip()is None
 for f in(ROOT/'Source/Scripts').glob('*.lua'):assert z.read(builder.MOD+'/Scripts/'+f.name)==f.read_bytes()
 profile=packs[0]['story_quests']['client'];assert profile['name']=='Review Quartermaster'and profile['portrait_asset']==darknet_clients.PORTRAIT
 assert z.getinfo(builder.MOD+'/CurrencyPacks/'+first['id']+'/'+darknet_clients.PORTRAIT).file_size>0
 for p in packs:
  plans=load_lua(z.read(builder.MOD+'/CurrencyPacks/'+p['id']+'/story.lua').decode());assert plans[0]['chat_asset']
  assert 'phone_chat'not in plans[0]
# Simulate an older complete package whose manifest has no new chat/client modules.
legacy_zip=run/'Legacy-without-chat-modules.zip'
with zipfile.ZipFile(fresh['zip'])as old,zipfile.ZipFile(legacy_zip,'w',zipfile.ZIP_DEFLATED)as out:
 manifest=json.loads(old.read('CurrencyFramework-manifest.json'));removed={builder.MOD+'/Scripts/'+n for n in('CFDarknetClients.lua','CFQuestChat.lua')}
 manifest['files']=[r for r in manifest['files']if r['path']not in removed];manifest['version']='0.11.5-alpha'
 for name in old.namelist():
  if name not in removed and name!='CurrencyFramework-manifest.json':out.writestr(name,old.read(name))
 out.writestr('CurrencyFramework-manifest.json',json.dumps(manifest))
merged=zip_import.merge(core_template(),[legacy_zip],run/'Merged');rebuilt=builder.build(dict(schema_version=1,currencies=[]),merged['zip'],run/'Rebuild','Quest-Rebuilt')
with package_io.open_package(rebuilt['zip'])as z, package_io.open_package(fresh['zip'])as original:
 assert z.read(builder.MOD+'/CurrencyPacks/'+first['id']+'/'+darknet_clients.PORTRAIT)==original.read(builder.MOD+'/CurrencyPacks/'+first['id']+'/'+darknet_clients.PORTRAIT)
with zipfile.ZipFile(rebuilt['zip'])as z:
 for f in(ROOT/'Source/Scripts').glob('*.lua'):assert z.read(builder.MOD+'/Scripts/'+f.name)==f.read_bytes()
checks['portable_portrait_package_import_rebuild_runtime']=True
import CurrencyStudio as ui
ui.workspace=lambda:run/'Workspace';app=ui.Studio();errors=[];app.report_callback_exception=lambda t,v,tb:errors.append(str(v))
try:
 app.currencies=copy.deepcopy(project['currencies']);app.show_currency(0);app.story_choices=copy.deepcopy(project['story_quests']);app.refresh_quests();app.tabs.select(app.quests_tab);app.geometry('1280x900+10+10');app.update()
 iid='quest:'+first['id']+':1';app.quest_preview.selection_set(iid);app.select_quest_chapter();app.update()
 assert len(app.quest_requirements.rows)==2
 app.quest_title.set('Editor ledger');app.apply_quest_title();assert app.story_choices[first['id']]['chapters'][0]['title']=='Editor ledger'
 app.quest_reward_values['crypto'].set('456');app.apply_quest_rewards();assert app.story_choices[first['id']]['chapters'][0]['crypto']==456
 app.save_quest_requirements({'requirements':[dict(denomination=10,amount=2000),dict(denomination=50,amount=3000)]});assert app.quest_chapters[iid][1]['value']==5000
 # Dialog controls use native Tk widgets; exercise save without screenshots of other windows.
 saved=[];darknet_clients.edit(app,choice['client'],saved.append);app.update();dialog=[w for w in app.winfo_children()if isinstance(w,ui.tk.Toplevel)][0]
 def widgets(w):
  yield w
  for c in w.winfo_children():yield from widgets(c)
 next(w for w in widgets(dialog)if isinstance(w,ui.ttk.Button)and w.cget('text')=='Save client').invoke();app.update();assert saved and saved[0]['name']=='Review Quartermaster'
 saved=[];quest_chat.edit(app,chat,saved.append);app.update();dialog=[w for w in app.winfo_children()if isinstance(w,ui.tk.Toplevel)][0]
 next(w for w in widgets(dialog)if isinstance(w,ui.ttk.Button)and w.cget('text')=='Save chat').invoke();app.update();assert saved[0]==quest_chat.settings(chat)
 # Save/reopen through real project UI preserves the custom client and chapter settings.
 ui.filedialog.asksaveasfilename=lambda **kwargs:str(run/'GUI.json');app.save_project();ui.filedialog.askopenfilename=lambda **kwargs:str(run/'GUI.json');app.open_project();app.update()
 assert app.story_choices[first['id']]['client']['name']=='Review Quartermaster'
 app.tabs.select(app.quests_tab);app.update()
 from capture_tk_window import capture
 capture(app,run/'Quest-editor-top.png')
 # Locate the outer quest canvas and scroll the selected chapter controls into view.
 canvases=[w for w in app.quests_tab.winfo_children()if isinstance(w,ui.tk.Canvas)]
 assert canvases;canvases[0].yview_moveto(1);app.update();capture(app,run/'Quest-editor-bottom.png')
 assert not errors,errors
finally:app.destroy()
checks['editor_controls_dialogs_save_reopen']=True
(run/'reserve-config.lua').write_text('return {}\n')
report=dict(result='PASS',run=str(run),project=str(run/'Project.json'),legacy_zip=str(legacy_zip),fixture=fresh,checks=checks,config=str(run/'reserve-config.lua'),runtime_files=len(list((ROOT/'Source/Scripts').glob('*.lua'))),game_modified=False)
(ROOT/'Build/latest-quest-authoring.json').write_text(json.dumps(report,indent=2));(run/'result.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
