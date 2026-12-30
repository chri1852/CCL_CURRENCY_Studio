"""Keep the original denomination tag and give additional collectible designs their own tags."""
from uuid import uuid4

def design(note):
 return note.get('collectible_design_id', '') if note.get('collectible') else ''

def identity(note):return note['value'],bool(note.get('collectible',False)),design(note)

def tag(note,root):
 suffix=design(note)
 return note.get('base_tag') or note.get('tag') or root+'.'+str(note['value'])+('_CF_'+suffix if suffix else '')

def key(note,root=''):
 return tag(note,root)+('#Collectible'if note.get('collectible',False)else'')

def frame_key(note):
 suffix=design(note)
 return str(note['value']) if not suffix else suffix

def assign_design(note,peers):
 if note.get('collectible') and not note.get('base_tag') and not design(note):
  if any(other is not note and identity(other)==identity(note) for other in peers):
   note['collectible_design_id']=uuid4().hex

def label(note):return str(note['value'])+(' · Collectible'if note.get('collectible',False)else'')
def stem(value,collectible=False,design_id=''):
 return str(value)+('_Collectible'if collectible else'')+('_'+design_id if design_id else '')
def slot_count(notes):return len({(n['value'],design(n))for n in notes})
def frame_marker(code,collectible=False):
 if not collectible:return code.ljust(16,'_')
 n=2166136261
 for b in ('collectible:'+code).encode():n=((n^b)*16777619)&0xffffffff
 return ('R'+format(n,'08X')).ljust(16,'_')
