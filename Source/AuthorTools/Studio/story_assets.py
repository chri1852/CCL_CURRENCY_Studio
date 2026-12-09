"""Relocate a fixed-width native preset seed and build its shared Zen container."""
import hashlib,json,shutil,struct,subprocess
from pathlib import Path
import story_data,quest_chat
PREFIX='CurrencyFrameworkStories_1002_P'
SEED='0'*32

def build(packs,work,retoc,progress=lambda text:None):
 work=Path(work);assets=work/'Assets/CashCleanerSimulator/Content/Core/Quests/Presets/Story/CurrencyFramework'
 assets.mkdir(parents=True,exist_ok=True);seed=Path(__file__).resolve().parent/'StoryTemplate';count=0
 for p in packs:
  for chapter in story_data.plan(p):
   name=chapter['asset'].split('.')[-1];key=chapter['asset_key'];number=str(chapter['chapter']).zfill(3)
   header=bytearray((seed/'Seed.uasset').read_bytes());body=(seed/'Seed.uexp').read_bytes()
   for marker,size,value in(('ЖCF_TITLE',128,chapter['title']),('ЖCF_DESCRIPTION',1024,chapter['description'])):
    placeholder=struct.pack('<i',-(size+1))+(marker+' '*(size-len(marker))).encode('utf-16-le')+b'\0\0'
    assert body.count(placeholder)==1,'Native story text placeholder missing'
    text=value.encode('utf-16-le');body=body.replace(placeholder,struct.pack('<i',-(len(text)//2+1))+text+b'\0\0')
   delta=len(body)-(seed/'Seed.uexp').stat().st_size;layout=json.loads((seed/'Seed.uasset.layout.json').read_text())
   target=next(row for row in layout if row['name']=='Quest_0')
   for row in layout:
    size=row['size']+(delta if row==target else 0);offset=row['offset']+(delta if row['offset']>target['offset']else 0)
    struct.pack_into('<qq',header,row['position'],size,offset)
   for suffix in('.uasset','.uexp'):
    raw=bytes(header)if suffix=='.uasset'else body
    if suffix=='.uasset':assert SEED.encode()in raw,'Native seed identifier missing'
    raw=raw.replace(SEED.encode(),key.encode()).replace(('DA_CFStory_'+key+'_C000').encode(),name.encode()).replace(b'Chapter000',('Chapter'+number).encode())
    raw=raw.replace(b'F'*32,hashlib.sha256(chapter['reference'].encode()).hexdigest()[:32].encode())
    raw=raw.replace(b'D'*32,hashlib.sha256((chapter['reference']+'-brief').encode()).hexdigest()[:32].encode())
    (assets/(name+suffix)).write_bytes(raw)
   if 'chat_asset'in chapter:
    quest_chat.write_assets(work/'Assets/CashCleanerSimulator/Content',chapter)
   count+=1
 if not count:return []
 package=work/'Package';package.mkdir(exist_ok=True);utoc=package/(PREFIX+'.utoc')
 progress('Building native story quest resources: '+str(count))
 for args in(('to-zen',str(work/'Assets'),str(utoc),'--version','UE5_4'),('verify',str(utoc))):
  result=subprocess.run([str(retoc),*args],capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
  (work/('retoc-'+args[0]+'.txt')).write_bytes(result.stdout+result.stderr)
  if result.returncode:raise RuntimeError('Story resource build failed: '+result.stderr.decode(errors='replace'))
 return[package/(PREFIX+suffix)for suffix in('.pak','.utoc','.ucas')]
