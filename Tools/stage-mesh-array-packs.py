"""Copy scripts, hardlink immutable diagnostic art on D; never edit linked art."""
import os,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'Diagnostics'
src,dst=map(lambda s:Path(s).resolve(),sys.argv[1:])
assert src.is_relative_to(ROOT) and dst.is_relative_to(ROOT)
for file in src.rglob('*'):
 if not file.is_file():continue
 target=dst/file.relative_to(src);target.parent.mkdir(parents=True,exist_ok=True)
 assert not target.exists()
 if file.suffix.lower()in('.png','.jpg','.jpeg','.hdr','.dds','.tga','.bmp'):os.link(file,target)
 else:shutil.copy2(file,target)
