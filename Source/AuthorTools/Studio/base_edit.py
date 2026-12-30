"""Edit a base currency while preserving its original identity and banknote tags."""
import copy
import banknotes,scanner_colors
from currency_data import DataError,validate_pack

def ribbon_hex(color):
 def channel(v):return round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055))
 return '#'+''.join(format(channel(color[k]),'02x')for k in('R','G','B'))

def expanded(original,edit):
 if edit is None:return copy.deepcopy(original)
 if not isinstance(edit,dict)or any(edit.get(k)!=original[k]for k in('id','code')):raise DataError('Base pack ID and currency code must stay unchanged')
 pack=copy.deepcopy(original)
 for key in('name','symbol','usd_rate'):pack[key]=edit.get(key,pack[key])
 source={banknotes.key(d):d for d in original['denominations']};seen=set();rows=[];tapes={}
 notes=edit.get('notes',[])
 if not isinstance(notes,list):raise DataError('Invalid edited base banknotes')
 for n in notes:
  if not isinstance(n,dict)or not isinstance(n.get('enabled',True),bool):raise DataError('Invalid edited banknote')
  tag=n.get('base_tag')
  if tag:
   variant=banknotes.key(n)
   if variant not in source or variant in seen or n.get('value')!=source[variant]['value']:raise DataError('Existing banknote identities must stay unchanged; add a new banknote instead')
   seen.add(variant);row=copy.deepcopy(source[variant])
  else:
   value=n.get('value');name='Studio_'+banknotes.stem(value,n.get('collectible',False),banknotes.design(n))
   row={'value':value,'tag':banknotes.tag(n,pack['tag']),'texture':'Textures/'+name+'_BC.png','uv':'Textures/'+name+'_UV.png'}
   if n.get('collectible'):row['collectible']=True
   if banknotes.design(n):row['collectible_design_id']=banknotes.design(n)
  if n.get('collectible_label'):
   row['collectible_label']=n['collectible_label']
  else:
   row.pop('collectible_label',None)
  scanner_colors.copy(n,row)
  rows.append(row)
  row.pop('custom_ribbon',None)
  row.pop('use_base_game_strap',None)
  if n.get('use_base_game_strap'):row['use_base_game_strap']=True
  elif n.get('ribbon_image')or n.get('custom_ribbon'):row['custom_ribbon']=True
  if pack.get('native'):row['keep_native_uv']=bool(n.get('keep_native_uv',row.get('keep_native_uv',False)))
  old=row.get('tape')if n.get('collectible')else original.get('pack_tapes',{}).get(n.get('value'))
  from builder import DONORS,tape_settings
  from native_currencies import CATALOG
  value=n.get('value')
  native_donor=pack['code']+'.'+str(value) if (pack.get('native') and n.get('tape_base_color')
      and not n.get('tape_color') and value in CATALOG[pack['code']]['values']) else None
  donor=n.get('tape_donor')or native_donor or DONORS.get(value,'USD.10')
  colors=(('tape_color','color'),('tape_base_color','base_color'))
  if old and donor==old['tag'].split('Denomination.')[-1]and all(
      (n.get(field)or'').lower()==(ribbon_hex(old[key])if key in old else'') for field,key in colors):
   if n.get('collectible'):row['tape']=copy.deepcopy(old)
   else:tapes[row['value']]=copy.deepcopy(old)
  elif not pack.get('native') or n.get('tape_donor') or any(n.get(field) for field,_ in colors):
   tape=tape_settings(n,donor)
   if n.get('collectible'):row['tape']=tape
   else:tapes[row['value']]=tape
 if seen!=set(source):raise DataError('Keep existing base banknotes in the project; use Include to exclude them')
 pack['denominations']=sorted(rows,key=banknotes.identity);pack['pack_tapes']=tapes
 scanner_colors.normalize_notes(pack['denominations'])
 return validate_pack(pack)
