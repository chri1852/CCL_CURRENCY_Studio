"""Universal prebuilt library; individual packages never choose/cook a reserve."""
import hashlib,json,shutil
from functools import lru_cache
from pathlib import Path,PurePosixPath
from currency_data import DataError
PREFIX='CurrencyFrameworkVisuals_1000_P'
LIBRARY=Path(__file__).resolve().parent/'AdaptivePileTemplate'
@lru_cache(maxsize=1)
def library():
    data=json.loads((LIBRARY/'library.json').read_text())
    expected={str(n)for n in range(4,129,4)}
    if data.get('step')!=4 or data.get('maximum')!=128 or any(set(data['variants'].get(k,{}))!=expected for k in ('Bill','Pack','Dryer','Coin')):
        raise DataError('Incomplete adaptive pile library')
    return data
def prepare_inputs(destination):
    destination=Path(destination)
    for row in library()['files']:
        relative=PurePosixPath(row['path'])
        if relative.is_absolute()or '..'in relative.parts:raise DataError('Unsafe adaptive input path')
        source=LIBRARY/'Assets'/str(relative)
        if hashlib.sha256(source.read_bytes()).hexdigest()!=row['sha256']:raise DataError('Damaged pile template: '+source.name)
        target=destination/str(relative);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
    seeds=[]
    for row in library()['mesh_seed']:
        source=LIBRARY/'MeshSeed'/row['name'];raw=source.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=row['sha256']:raise DataError('Damaged bill mesh seed')
        seeds.append((source.name,raw))
    folder=destination/'CashCleanerSimulator/Content/Art/Money';folder.mkdir(parents=True,exist_ok=True)
    for i in range(128):
        name='SM_CFB'+str(i).zfill(6)
        for source,raw in seeds:(folder/source.replace('SM_CFB000000',name)).write_bytes(raw.replace(b'SM_CFB000000',name.encode()))
    return destination
def build(capacity,work,retoc,progress=lambda text:None):
    # Kept signature for existing builder callers; selection belongs to startup.
    from build_tools import core_template
    import package_io
    work=Path(work);package=work/'Package';package.mkdir(parents=True)
    with package_io.open_package(core_template())as z:
        manifest=json.loads(z.read('CurrencyFramework-manifest.json'))
        if manifest.get('pile_reserve_mode')!='runtime-library':raise DataError('Rebuild the clean core with the adaptive library first.')
        listed={r['path']:r for r in manifest['files']};result=[]
        for suffix in('.pak','.utoc','.ucas'):
            name='Content/Paks/~mods/'+PREFIX+suffix;raw=z.read(name)
            if hashlib.sha256(raw).hexdigest()!=listed[name]['sha256']:raise DataError('Damaged universal pile library')
            target=package/(PREFIX+suffix);target.write_bytes(raw);result.append(target)
    progress('Including universal pile library: startup selects 4–128 bill and coin positions')
    (work/'reserve.json').write_text(json.dumps(dict(mode='runtime-library',maximum=128,step=4,independent_bill_coin_palettes=True),indent=2))
    return result
