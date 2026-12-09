"""Portable standalone/onefile compiler. Does not read or install a local game."""
import argparse,hashlib,json,os,shutil,subprocess,sys
from datetime import datetime
from pathlib import Path
from prepare_resources import prepare
ROOT=Path(__file__).resolve().parents[1];SOURCE=ROOT/'Source/AuthorTools/Studio'
def main():
 p=argparse.ArgumentParser();p.add_argument('--tools-dir',required=True,type=Path);p.add_argument('--mode',choices=('standalone','onefile'),default='standalone');p.add_argument('--jobs',type=int,default=6);p.add_argument('--development',action='store_true',help='Build a separately recorded development snapshot; keep released provenance unchanged');args=p.parse_args()
 core=prepare(args.tools_dir);sys.path.insert(0,str(SOURCE));from studio_version import VERSION
 from package_io import fingerprint
 sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
 sources={p.relative_to(ROOT).as_posix():sha(p)for p in SOURCE.glob('*.py')}
 provenance=json.loads((ROOT/'release-provenance.json').read_text())
 if not args.development and sources!=provenance['source_sha256']:raise RuntimeError('The application source differs from the reviewed release. Use --development for an unreleased snapshot.')
 stamp=datetime.now().strftime('%Y%m%d-%H%M%S');run=ROOT/'Build/Logs'/stamp;run.mkdir(parents=True)
 (run/'source-snapshot.json').write_text(json.dumps({'development':args.development,'version':VERSION,'baseline_release':provenance['version'],'source_sha256':sources,'pile_template_manifest_sha256':sha(SOURCE/'PileTemplate/reserves.json')},indent=2))
 if args.mode=='onefile':
  from patch_nuitka import patch
  (run/'nuitka-path-patch.json').write_text(json.dumps({'file':patch(),'reason':'Keep extraction anchored to EXE/CashStudioData'},indent=2))
 else:
  from patch_nuitka_layout import patch
  (run/'nuitka-layout-patch.json').write_text(json.dumps(patch(run/'CompilerPatch'),indent=2))
 out=ROOT/'Build'/args.mode;out.mkdir(parents=True,exist_ok=True)
 # Nuitka's DLL configuration requires a module-relative path without '..'.
 bundled=SOURCE/'Bin';bundled.mkdir(exist_ok=True)
 for binary in('repak.exe','retoc.exe'):shutil.copy2(SOURCE.parent/'Bin'/binary,bundled/binary)
 config=run/'nuitka-package.config.yml';relative='Bin'
 config.write_text("- module-name: 'build_tools'\n  dlls:\n    - from_filenames:\n        relative_path: '"+relative+"'\n        prefixes: ['repak', 'retoc']\n        suffixes: ['exe']\n        executable: 'yes'\n      dest_path: 'Bin'\n      when: 'win32'\n")
 version=VERSION.split('-')[0]+'.0'
 command=[sys.executable,'-m','nuitka','--mode='+args.mode,'--msvc=latest','--enable-plugin=tk-inter','--windows-console-mode=disable','--assume-yes-for-downloads','--jobs='+str(args.jobs),'--output-filename=CurrencyStudio.exe','--output-dir='+str(out),'--report='+str(run/'compilation-report.xml'),'--user-package-configuration-file='+str(config),'--include-data-dir='+str(SOURCE/'Template')+'=Template','--include-data-dir='+str(SOURCE/'StoryTemplate')+'=StoryTemplate','--include-data-dir='+str(SOURCE/'FrameTemplate')+'=FrameTemplate','--include-data-dir='+str(SOURCE/'PileTemplate')+'=PileTemplate','--include-data-files='+str(SOURCE.parent/'Bin/*LICENSE*')+'=Bin/','--nofollow-import-to=numpy,pandas,IPython,pytest,matplotlib','--company-name=Crazy Metal','--product-name=Currency Studio','--file-version='+version,'--product-version='+version]
 for name in ('CFFrames.lua','CFCustomFrames.lua','CFQuests.lua','CFVisuals.lua','CFStory.lua','CFDarknetClients.lua','CFQuestChat.lua','CFStoryNative.lua'):
  command.append('--include-data-files='+str(ROOT/'Source/Scripts'/name)+'=FrameRuntime/'+name)
 if (SOURCE/'CoinTemplate').is_dir():command.append('--include-data-dir='+str(SOURCE/'CoinTemplate')+'=CoinTemplate')
 if (SOURCE/'CoinPileTemplate').is_dir():command.append('--include-data-dir='+str(SOURCE/'CoinPileTemplate')+'=CoinPileTemplate')
 if (SOURCE/'CoinRollTemplate').is_dir():command.append('--include-data-dir='+str(SOURCE/'CoinRollTemplate')+'=CoinRollTemplate')
 if args.mode=='onefile':command.append('--onefile-tempdir-spec={PROGRAM_DIR}/CashStudioData/Runtime/{PID}_{RANDOM}')
 else:command.append('--user-plugin='+str(ROOT/'Tools/cash_studio_layout_plugin.py'))
 command.append(str(SOURCE/'CurrencyStudio.py'));(run/'command.json').write_text(json.dumps(command,indent=2))
 env=os.environ.copy();cache=ROOT/'Build/NuitkaCache';temp=ROOT/'Build/Temp';cache.mkdir(parents=True,exist_ok=True);temp.mkdir(exist_ok=True)
 env.update(NUITKA_CACHE_DIR=str(cache),TEMP=str(temp),TMP=str(temp))
 with(run/'stdout.log').open('w')as stdout,(run/'stderr.log').open('w')as stderr:
  result=subprocess.run(command,cwd=SOURCE,env=env,stdout=stdout,stderr=stderr)
 if result.returncode:raise RuntimeError('Compilation failed; logs: '+str(run))
 if sources!={p.relative_to(ROOT).as_posix():sha(p)for p in SOURCE.glob('*.py')}:raise RuntimeError('Sources changed during compilation.')
 exe=out/('CurrencyStudio.exe'if args.mode=='onefile'else'CurrencyStudio.dist/CurrencyStudio.exe')
 application_sha=sha(exe)
 if args.mode=='standalone':
  from studio_folder_layout import assemble
  target=out/'CurrencyStudio'
  if target.exists():
   history=ROOT/'Build/History'/(stamp+'-previous-folder');history.parent.mkdir(exist_ok=True)
   assert target.resolve().is_relative_to((ROOT/'Build').resolve())and history.resolve().is_relative_to((ROOT/'Build').resolve())
   shutil.move(str(target),str(history))
  exe=assemble(exe.parent,target,{'START-EN.md':ROOT/'Source/AuthorTools/START-EN.md','AUTHORING-RU.md':ROOT/'Source/AuthorTools/AUTHORING-RU.md','THIRD_PARTY_NOTICES.md':ROOT/'THIRD_PARTY_NOTICES.md'})
 if args.mode=='onefile':assert '{PROGRAM_DIR}'in(out/'CurrencyStudio.onefile-build/onefile_definitions.h').read_text()
 report={'result':'PASS','development':args.development,'mode':args.mode,'version':VERSION,'exe':str(exe),'sha256':sha(exe),'application_sha256':application_sha,'layout':'single-main-exe'if args.mode=='standalone'else'onefile','core_sha256':fingerprint(core),'source_sha256':sources,'pile_template_manifest_sha256':sha(SOURCE/'PileTemplate/reserves.json'),'log':str(run)}
 (run/'result.json').write_text(json.dumps(report,indent=2));(ROOT/'Build'/('latest-'+args.mode+'.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
