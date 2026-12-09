"""Authoring binaries belong to the editor, never to an installable mod ZIP."""
from pathlib import Path
from currency_data import DataError

def core_template(required=True):
 """Prefer the unpacked core; accept legacy ZIP templates in source/old layouts."""
 here=Path(__file__).resolve().parent;folders=[here/'Template']
 if '__compiled__'not in globals():
  for root in here.parents:
   if(root/'Source/AuthorTools/Studio').resolve()==here:folders.append(root/'Build/Package/CurrencyFrameworkTools/Studio/Template')
 for folder in folders:
  plain=folder/'CurrencyFramework-Core'
  if plain.is_dir()and(plain/'CurrencyFramework-manifest.json').is_file():return plain
  archive=folder/'CurrencyFramework-Core.zip'
  if archive.is_file():return archive
 if required:raise DataError('The clean mod core is missing. Extract the complete Currency Studio folder.')
 return None

def runtime_scripts():
 studio=Path(__file__).resolve().parent
 directory=studio/'FrameRuntime' if '__compiled__'in globals() else studio.parents[1]/'Scripts'
 scripts=sorted(directory.glob('*.lua'))
 if not (directory/'main.lua').is_file():raise DataError('Currency Framework runtime is missing. Rebuild or extract the complete Studio.')
 return scripts

def tool(name):
 if name not in('repak.exe','retoc.exe'):raise DataError('Unknown build tool')
 here=Path(__file__).resolve().parent
 candidates=[here/'Bin'/name]if'__compiled__'in globals()else[here.parent/'Bin'/name]
 # Only the actual source checkout may use developer tools. A portable editor
 # extracted under Diagnostics must prove its own Bin folder is complete.
 for root in here.parents:
  if(root/'Source/AuthorTools/Studio').resolve()==here:candidates.append(root/'Tools/Bin'/name)
 for candidate in candidates:
  if candidate.is_file():return candidate
 raise DataError('The editor is missing '+name+'. Extract the complete Currency Studio ZIP, including its Bin folder.')

def authoring_path(name):
 parts=Path(name).parts
 return bool(parts)and parts[0].casefold()=='currencyframeworktools'
