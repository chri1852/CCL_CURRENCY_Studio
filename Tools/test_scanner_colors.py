"""Focused regression checks for shared scanner colors, early validation and real Tk fields."""
from pathlib import Path
from datetime import datetime
import sys,json,copy,shutil,subprocess,ast
W=Path(__file__).resolve().parents[1];R=W;S=W/'Source/AuthorTools/Studio'
run=W/'Build/Tests'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-editor');run.mkdir(parents=True)
shutil.copy2(__file__,run/Path(__file__).name);sys.path.insert(0,str(S));sys.dont_write_bytecode=True
from PIL import Image
import scanner_colors as colors,builder,build_tools,currency_data
core=build_tools.core_template()
for side in('front','back'):Image.new('RGB',(1008,430),'#729e98').save(run/(side+'.png'))
notes=[dict(value=5,front=str(run/'front.png'),back=str(run/'back.png'),no_uv=True,scanner_colors={'background':'#FF0000'}),dict(value=5,collectible=True,front=str(run/'front.png'),back=str(run/'back.png'),no_uv=True,scanner_colors={'background':'#0000FF','border':'#123456'})]
model=dict(schema_version=1,currencies=[dict(id='ScannerShared',code='SCS',name='Shared scanner',symbol='S',usd_rate=1,notes=notes)])
selected=builder.selected_new(model);assert all(n['scanner_colors']=={'background':'#FF0000','border':'#123456'}for n in selected[0]['notes'])
assert model['currencies'][0]['notes'][1]['scanner_colors']['background']=='#0000FF','Validation mutated user data'
base=builder.base_info(core);bad=copy.deepcopy(model);bad['currencies'][0]['notes'][1]['scanner_colors']['border']='NOTHEX'
try:builder.validate_project(bad,base)
except currency_data.DataError:pass
else:raise AssertionError('Bad selected rare color passed preflight')
try:builder.build(bad,core,run/'InvalidOutput','BadScanner',export_zip=False)
except currency_data.DataError:assert not(run/'InvalidOutput').exists(),'Bad color was rejected after staging started'
else:raise AssertionError('Bad color built')
result=builder.build(model,core,run/'Output','SharedScanner',export_zip=False)
pack=builder.base_info(result['folder'])['packs'][0]
assert pack['denominations'][0]['scanner_colors']==pack['denominations'][1]['scanner_colors']=={'background':'#FF0000','border':'#123456'}
import CurrencyStudio
app=CurrencyStudio.Studio();errors=[];app.report_callback_exception=lambda typ,value,tb:errors.append(str(value))
try:
 app.withdraw();app.currencies=copy.deepcopy(model['currencies']);app.show_currency(0);app.show_note(1);app.update()
 assert app.vars['scanner_background'].get()=='#FF0000'
 assert 'Shared by regular and collectible'in app.scanner_default_hint.get()
 app.vars['scanner_background'].set('#0000FF');app.store_note()
 assert all(n['scanner_colors']['background']=='#0000FF'for n in app.currencies[0]['notes'])
 app.show_note(0);assert app.vars['scanner_background'].get()=='#0000FF'
 app.vars['scanner_background'].set('');app.vars['scanner_band'].set('');app.store_note();assert all('scanner_colors'not in n for n in app.currencies[0]['notes'])
finally:app.destroy()
assert not errors,errors
for f in S.glob('*.py'):ast.parse(f.read_text(encoding='utf-8-sig'))
proof=dict(result='PASS',worktree=str(W),shared_variant_color=True,edit_either_variant=True,clear_shared=True,legacy_conflicting_colors_deterministic=True,preflight_rejects_invalid_rare_color=True,no_output_created_for_bad_color=True,model_not_mutated=True,package_reload_shared=True,tk_callback_errors=errors,game_modified=False)
(run/'result.json').write_text(json.dumps(proof,indent=2));(W/'Build/latest-scanner-colors-test.json').write_text(json.dumps(proof,indent=2));print(json.dumps(proof,indent=2))
