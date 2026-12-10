"""Offline review checks and a source-only package build; no real game needed."""
import argparse,ast,copy,hashlib,json,shutil,sys,zipfile
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];SOURCE=ROOT/'Source/AuthorTools/Studio';sys.path.insert(0,str(SOURCE))
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--development',action='store_true');args=parser.parse_args()
 provenance=json.loads((ROOT/'release-provenance.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
 changed=[]
 for section in('source_sha256','runtime_sha256','resource_inputs','launcher_source_sha256'):
  for name,digest in provenance.get(section,{}).items():
   if sha(ROOT/name)!=digest:
    assert args.development and section in('source_sha256','runtime_sha256'),('Release input changed',name)
    changed.append(name)
 resources=json.loads((ROOT/'Build/Resources/result.json').read_text())
 if not args.development and all(resources['tools'][name]==value['sha256']for name,value in provenance['original_tools'].items()):assert resources['matches_original_visual_chunks'],'Rebuilt native chunk content changed'
 for file in list(SOURCE.glob('*.py'))+list((ROOT/'Tools').glob('*.py')):ast.parse(file.read_text(encoding='utf-8'),filename=str(file))
 import builder,story_assets,frame_assets
 from PIL import Image
 run=ROOT/'Build/Tests'/datetime.now().strftime('%Y%m%d-%H%M%S-%f');run.mkdir(parents=True)
 for file in(Path(__file__),ROOT/'Tools/native_review_fixture.py'):shutil.copy2(file,run/file.name)
 normal=run/'normal.png';uv=run/'uv.png';Image.new('RGB',(1008,430),'#9ea89b').save(normal);Image.new('RGB',(1008,430),'#006688').save(uv)
 project={'schema_version':1,'currencies':[{'id':'ReviewTest','code':'RVT','name':'Review fixture','symbol':'R','usd_rate':1,'notes':[{'value':5,'front':str(normal),'back':str(normal),'uv_front':str(uv),'uv_back':str(uv),'no_uv':False},{'value':50,'front':str(normal),'back':str(normal),'uv_front':str(uv),'uv_back':str(uv),'no_uv':False}]}],'story_quests':{'ReviewTest':{'enabled':True,'count':1}}}
 from build_tools import core_template
 core=core_template();assert core.is_dir()and not list(core.parent.rglob('*.zip'));assert builder.base_info(core)['packs']==[]
 result=builder.build(project,core,run/'Output','Review-Source')
 with zipfile.ZipFile(result['zip'])as z:
  assert z.testzip()is None and [p['code']for p in builder.base_info(result['zip'])['packs']]==['RVT']
  for prefix in(story_assets.PREFIX,frame_assets.PREFIX):
   for suffix in('.pak','.utoc','.ucas'):assert z.getinfo('Content/Paks/~mods/'+prefix+suffix).file_size>0
 project_path=run/'Project.json';project_path.write_text(json.dumps(project,indent=2))
 import native_review_fixture
 native=native_review_fixture.project(normal,uv);native_path=run/'Native.json';native_path.write_text(json.dumps(native,indent=2))
 native_result=builder.build(native,core,run/'NativeOutput','Review-Native')
 native_review_fixture.verify(native_result['zip'])
 with zipfile.ZipFile(native_result['zip'])as z:
  for name in provenance['runtime_sha256']:assert hashlib.sha256(z.read(builder.MOD+'/Scripts/'+Path(name).name)).hexdigest()==sha(ROOT/name)
 for invalid in('duplicate','mode','uv'):
  candidate=copy.deepcopy(native)
  if invalid=='duplicate':candidate['currencies'].append(copy.deepcopy(candidate['currencies'][0]))
  elif invalid=='mode':candidate['currencies'][0]['native']=False
  else:candidate['currencies'][0]['notes'][1]['keep_native_uv']=True
  try:builder.validate_project(candidate,builder.base_info(core))
  except (ValueError,builder.DataError):pass
  else:raise AssertionError('Invalid native project accepted: '+invalid)
 report={'result':'PASS','run':str(run),'project':str(project_path),'exact_release_sources':not changed,'development':args.development,'changed_from_release':changed,'empty_core':True,'custom_currency':True,'story_and_frame_build':True,'folder_and_zip':True,'game_modified':False}
 report.update(native_project=str(native_path),native_currencies=4,native_changes=8,native_UV=True,native_frames=True,native_validation=True)
 import test_review_collectibles
 report.update(test_review_collectibles.verify(core,run))
 (run/'result.json').write_text(json.dumps(report,indent=2));(ROOT/'Build/latest-source-test.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
