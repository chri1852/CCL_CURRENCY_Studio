"""Check the staged/committed source snapshot before publishing; no secret output."""
import argparse,hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def git(*args):return subprocess.run(['git','-c','safe.directory='+str(ROOT),*args],cwd=ROOT,capture_output=True,check=True).stdout
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--development',action='store_true');args=parser.parse_args()
 names=[n.decode('utf-8')for n in git('ls-files','-z').split(b'\0')if n]
 assert names,'Stage the source files before auditing.'
 forbidden={'.exe','.dll','.zip','.pak','.utoc','.ucas','.pdb','.pyc','.pyo','.sav','.dmp','.whl'}
 blocked={'Build','ThirdParty','Diagnostics','.venv','CacheStudioFiles','__pycache__'}
 patterns=[re.compile(r'-----BEGIN'+' (?:OPENSSH|RSA|EC|DSA) PRIVATE KEY-----'),re.compile(r'gh[pousr]_[A-Za-z0-9]{20,}'),re.compile(r'AKIA[0-9A-Z]{16}'),re.compile(r'[CD]:[/\\]Users[/\\]crazy',re.I),re.compile(r'conciliolabs\.com',re.I)]
 total=0
 for name in names:
  path=Path(name);assert path.suffix.lower()not in forbidden and not(blocked&set(path.parts)),name
  raw=git('show',':'+name);total+=len(raw);assert not raw.startswith(b'MZ'),'PE executable in source snapshot: '+name
  if path.suffix.lower()=='.pdn':
   assert raw.startswith((b'PDN3',b'<?xml',b'<')),'Unexpected Paint.NET source format: '+name
  if path.suffix.lower()=='.png':
   import io
   from PIL import Image
   with Image.open(io.BytesIO(raw))as picture:assert picture.format=='PNG';picture.verify()
  elif path.suffix.lower()=='.ubulk':
   assert path.parent.as_posix()=='Source/AuthorTools/Studio/AdaptivePileTemplate/MeshSeed','Unexpected bulk-data input: '+name
  elif path.suffix.lower()not in('.uasset','.uexp','.pdn'):
   text=raw.decode('utf-8-sig')
   assert not any(p.search(text)for p in patterns),'Potential private data; inspect '+name
 provenance=json.loads(git('show',':release-provenance.json'))
 for section in('source_sha256','runtime_sha256','resource_inputs','launcher_source_sha256'):
  if args.development and section=='source_sha256':continue
  for name,digest in provenance.get(section,{}).items():assert hashlib.sha256(git('show',':'+name)).hexdigest()==digest,('Release source hash changed in Git',name)
 report={'result':'PASS','tracked_files':len(names),'bytes':total,'no_application_or_helper_binaries':True,'no_builds_caches_or_saves':True,'exact_release_source_bytes_in_git':not args.development,'development':args.development,'private_data_scan':True}
 out=ROOT/'Build/Tests';out.mkdir(parents=True,exist_ok=True);(out/'repository-audit.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
