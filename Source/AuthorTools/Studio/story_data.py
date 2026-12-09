"""Stable story identities with reproducible, editable randomized shipments."""
import hashlib,heapq,math,random
import coin_data
from functools import lru_cache
from itertools import chain
from currency_data import DataError,quote,currency_tag
import darknet_clients,quest_chat
LUA_KEYWORDS=frozenset('and break do else elseif end false for function goto if in local nil not or repeat return then true until while'.split())
MAX_STORY_QUESTS=100
DEFAULT_ENTRY_LEVEL=14
AMOUNTS=tuple(range(5000,350001,5000))
# A native money amount and its 15% genuine shipment buffer must fit int32.
MAX_MANUAL_AMOUNT=2147483647*100//115
TASK_LABELS={'sort':'Denomination sorting','clean':'Clean and dry','packs':'Bound packs','no_fake':'No counterfeit bills','no_marked':'No marked bills','no_goo':'No goo','no_ink':'No ink','coins':'Coin collection'}
COIN_AMOUNTS=tuple(range(200,2001,100))
CLIENT_NAMES={'DA_Client_BillWhisperer':'Bill Whisperer','DA_Client_KermitGreen':'Kermit Green','DA_Client_SIR9000':'SIR 9000'}
PATTERNS=(('sort','A New Ledger','',300,150,15,2,'DA_Client_BillWhisperer'),('clean','After the Rain','',400,230,25,4,'DA_Client_KermitGreen'),('packs','Ready for the Vault','',500,300,35,6,'DA_Client_SIR9000'),('no_fake','Spot the Counterfeit','',300,230,25,3,'DA_Client_BillWhisperer'),('no_marked','No Loose Ends','',400,270,30,5,'DA_Client_SIR9000'),('no_goo','Sticky Business','',400,280,30,5,'DA_Client_KermitGreen'),('no_ink','Ink Trouble','',400,260,30,4,'DA_Client_KermitGreen'))
CONTAINERS={
 'small_box':('Small box','in-a-small-box','BP_SmallBox'),
 'medium_box':('Medium box','in-a-medium-box','BP_Stash'),
 'large_box':('Large box','in-a-large-box','BP_LargeBox'),
 'xxl_box':('XXL box','in-a-extra-large-box','BP_XXLBox'),
 'barrel_l':('Barrel L','in-a-l-clean-dry-barrel','BP_Barrel_L'),
 'barrel_xxl':('Barrel XXL','in-a-xxl-clean-dry-barrel','BP_Barrel_XXL'),
 'backpack':('Backpack','cf-in-backpack','BP_Backpack'),
 'case':('Case','in-a-case','BP_Case'),
 'suitcase':('Suitcase','in-a-suitcase','BP_Suitcase'),
 'pallet':('On a pallet','on-a-pallet','BP_Pallet')}

def settings(value=None):
 if value is None:return {'enabled':False,'count':3}
 if not isinstance(value,dict)or not isinstance(value.get('enabled',False),bool):raise DataError('Invalid story quest settings')
 count=value.get('count',3)
 if type(count)is not int or not 1<=count<=MAX_STORY_QUESTS:raise DataError('Story quest count must be between 1 and '+str(MAX_STORY_QUESTS))
 chapters=value.get('chapters',[])
 if not isinstance(chapters,list)or len(chapters)>MAX_STORY_QUESTS:raise DataError('Invalid story chapter settings')
 normalized=[];level_floor=DEFAULT_ENTRY_LEVEL
 for index,chapter in enumerate(chapters):
  if not isinstance(chapter,dict)or set(chapter)-{'amount','kind','reputation_level','denomination','container','delivery_container','trash','marked_percent','fake_percent','seed','plastic_block','title','phone_chat','requirements','crypto','reputation'}:raise DataError('Invalid story chapter settings')
  row=dict(chapter)
  if 'requirements'in row:
   entries=row['requirements']
   if not isinstance(entries,list)or not entries:raise DataError('Add at least one specific denomination amount')
   seen=set()
   for entry in entries:
    if not isinstance(entry,dict)or set(entry)!={'denomination','amount'} or any(type(n)is not int or n<1 for n in entry.values()):
     raise DataError('Enter a positive whole amount for each denomination')
    if entry['denomination']in seen:raise DataError('Each required denomination can appear once')
    seen.add(entry['denomination'])
   if sum(entry['amount']for entry in entries)>max(AMOUNTS):raise DataError('Total denomination requirements cannot exceed 350,000')
   row.pop('denomination',None);row.pop('amount',None)
  if 'phone_chat'in row:row['phone_chat']=quest_chat.settings(row['phone_chat'])
  if 'title'in row:
   title=row.pop('title')
   if not isinstance(title,str):raise DataError('Quest title must be text')
   title=title.strip()
   if title:
    if not title.isprintable() or len(title.encode('utf-16-le'))//2>128:
     raise DataError('Enter a single-line quest title of up to 128 characters.')
    row['title']=title
  for key,label in (('crypto','Crypto reward'),('reputation','Reputation reward')):
   if key in row and (type(row[key])is not int or not 0<=row[key]<=2147483647):
    raise DataError(label+' must be a whole number from 0 to 2,147,483,647')
  if 'seed'in row and(type(row['seed'])is not int or not 0<=row['seed']<=2147483647):raise DataError('Invalid chapter random seed')
  if 'plastic_block'in row and type(row['plastic_block'])is not bool:raise DataError('Invalid plastic block requirement')
  if 'amount'in row and(type(row['amount'])is not int or not 1<=row['amount']<=MAX_MANUAL_AMOUNT):raise DataError(f'Enter a quest amount from 1 to {MAX_MANUAL_AMOUNT:,}')
  if 'kind'in row and row['kind']not in TASK_LABELS:raise DataError('Unknown story quest type')
  if 'reputation_level'in row and(type(row['reputation_level'])is not int or not 0<=row['reputation_level']<=100):raise DataError('Minimum reputation level must be between 0 and 100')
  if 'reputation_level'in row:
   level_floor=row['reputation_level']if index==0 else max(level_floor,row['reputation_level'])
   row['reputation_level']=level_floor
  if 'denomination'in row and not(row['denomination']in('random','any')or isinstance(row['denomination'],str)and row['denomination'].startswith('coin:')and row['denomination'][5:].isdigit()and int(row['denomination'][5:])>0 or type(row['denomination'])is int and row['denomination']>0):raise DataError('Invalid required denomination')
  if row.get('container','random')not in ('random',*CONTAINERS):raise DataError('Unknown story container')
  if row.get('delivery_container','random')not in ('random',*CONTAINERS):raise DataError('Unknown delivery container')
  if 'trash'in row and type(row['trash'])is not bool:raise DataError('Invalid extra trash setting')
  for key in('marked_percent','fake_percent'):
   if key in row and(type(row[key])is not int or not 0<=row[key]<=200):raise DataError('Extra marked/fake bills must be 0–200 percent')
  normalized.append(row)
 result={'enabled':value.get('enabled',False),'count':count}
 random_client=value.get('random_client',False)
 if type(random_client)is not bool:raise DataError('Invalid random quest client setting')
 if 'client'in value:
  result['client']=darknet_clients.settings(value['client'])
  if random_client:result['random_client']=True
 if 'seed'in value:
  if type(value['seed'])is not int or not 0<=value['seed']<=2147483647:raise DataError('Invalid story random seed')
  result['seed']=value['seed']
 if normalized:result['chapters']=normalized
 return result

@lru_cache(maxsize=256)
def _residues(values):
 unit=values[0];dist={0:0};previous={};queue=[(0,0)]
 while queue:
  cost,residue=heapq.heappop(queue)
  if cost!=dist[residue]:continue
  for n in values[1:]:
   total=cost+n;r=total%unit
   if total<dist.get(r,math.inf):dist[r]=total;previous[r]=(residue,n);heapq.heappush(queue,(total,r))
 return dist,previous

def _solution(amount,values):
 values=tuple(sorted(n for n in values if n<=amount))
 if amount==0:return {}
 if not values:return None
 divisor=math.gcd(*values)
 if amount%divisor:return None
 numbers=tuple(n//divisor for n in values);target=amount//divisor
 dist,previous=_residues(numbers);residue=target%numbers[0];base=dist.get(residue,math.inf)
 if base>target:return None
 counts={values[0]:(target-base)//numbers[0]}
 while residue:
  residue,n=previous[residue];counts[n*divisor]=counts.get(n*divisor,0)+1
 return {n:c for n,c in counts.items()if c}

def _mixed_weights(rows,rng):
 # Shares are by NOTE COUNT, not equal face-value budgets. The lowest third
 # stays a small accent; mid/high notes carry the shipment. A short currency
 # with only two values uses a medium/high split instead.
 size=len(rows)
 if size==1:return [1.0]
 if size==2:
  medium=rng.uniform(.30,.42);return [medium,1-medium]
 cut=(size+2)//3;middle=size//3
 small=rng.uniform(.03,.08);medium=rng.uniform(.30,.42)
 result=[]
 for group,share in((rows[:cut],small),(rows[cut:cut+middle],medium),(rows[cut+middle:],1-small-medium)):
  weights=[rng.uniform(.7,1.3)for _ in group];total=sum(weights)
  result.extend(share*w/total for w in weights)
 return result

def _large_solution(amount,values):
 # Keep the exact-sum feasibility solver, but spend the remainder on larger
 # values first. Its original reconstruction fills with the smallest value.
 values=tuple(sorted(n for n in values if n<=amount));remaining=amount;counts={}
 if _solution(amount,values)is None:return None
 for i in range(len(values)-1,-1,-1):
  n=values[i];count=remaining//n
  while count and _solution(remaining-count*n,values[:i])is None:count-=1
  if count:counts[n]=count;remaining-=count*n
 assert remaining==0
 return counts

def _allocate(amount,rows,rng,mixed=True,balanced=False):
 if balanced and mixed:
  weighted=[(d,w)for d,w in zip(rows,_mixed_weights(rows,rng))if d['value']<=amount]
  affordable=[d for d,w in weighted]
  if not affordable:return None
  values=tuple(d['value']for d in affordable)
  if _solution(amount,values)is None:return None
  cut=(len(rows)+2)//3 if len(rows)>=3 else 0
  major_values=tuple(d['value']for d in rows[cut:]if d['value']<=amount)
  completion=major_values if _solution(amount,major_values)is not None else values
  weight_sum=sum(w for d,w in weighted);weights=[w/weight_sum for d,w in weighted]
  target=.85*amount/sum(d['value']*w for d,w in zip(affordable,weights))
  counts={};remaining=amount
  for d,w in zip(affordable,weights):
   desired=target*w;count=min(remaining//d['value'],int(desired)+(rng.random()<desired%1))
   while count and _solution(remaining-count*d['value'],completion)is None:count-=1
   if count:counts[d['value']]=count;remaining-=count*d['value']
  rest=_large_solution(remaining,completion)
  for n,c in rest.items():counts[n]=counts.get(n,0)+c
  return [{'denomination':d['tag'],'value':d['value'],'count':counts[d['value']]}for d in rows if counts.get(d['value'])]
 values=tuple(d['value']for d in rows);counts={};remaining=amount
 if mixed and len(rows)>1:
  shuffled=list(rows);rng.shuffle(shuffled)
  for d in shuffled:
   n=d['value'];count=min(remaining//n,int(amount/(len(rows)+1)*rng.uniform(.6,1.4))//n)
   while count and _solution(remaining-count*n,values)is None:count-=1
   if count:counts[n]=count;remaining-=count*n
 rest=_solution(remaining,values)
 if rest is None:return None
 for n,c in rest.items():counts[n]=counts.get(n,0)+c
 return [{'denomination':d['tag'],'value':d['value'],'count':counts[d['value']]}for d in rows if counts.get(d['value'])]

def _bonus(value,rows,rng,balanced=False):
 low=math.ceil(value*.05);high=math.floor(value*.15);values=tuple(d['value']for d in rows);step=math.gcd(*values)
 if value>AMOUNTS[-1]:
  cut=(len(rows)+2)//3 if balanced and len(rows)>=3 else 0
  major_step=math.gcd(*(d['value']for d in rows[cut:]))
  for stride in dict.fromkeys((major_step,step)):
   options=range(math.ceil(low/stride)*stride,high+1,stride)
   if options:
    for amount in chain((rng.choice(options),),options):
     entries=_allocate(amount,rows,rng,balanced=balanced)
     if entries:return amount,entries
  return None
 options=list(range(math.ceil(low/step)*step,high+1,step));rng.shuffle(options)
 if balanced:
  # Prefer a buffer divisible by the mid/high denominations' common unit;
  # arbitrary last digits otherwise create a disproportionate pile of change.
  cut=(len(rows)+2)//3 if len(rows)>=3 else 0
  major_step=math.gcd(*(d['value']for d in rows[cut:]))
  options.sort(key=lambda amount:amount%major_step!=0)
 for amount in options:
  entries=_allocate(amount,rows,rng,balanced=balanced)
  if entries:return amount,entries
 return None

def automatic_amounts(count,index,pool=AMOUNTS):
 """Ascending bands of the existing 5k-step pool; a lone quest uses its top half."""
 if not 1<=count<=MAX_STORY_QUESTS or not 0<=index<count:raise DataError('Invalid story chapter index')
 parts=max(2,count);size=len(pool)
 start=size//2 if count==1 else index*size//parts
 stop=size if count==1 else(index+1)*size//parts
 # More chapters than discrete amount steps necessarily share boundary values.
 return pool[start:max(start+1,stop)]

@lru_cache(maxsize=4096)
def _bonus_possible(amount,values):
 low=math.ceil(amount*.05);high=math.floor(amount*.15)
 values=tuple(n for n in values if n<=high)
 if not values:return False
 step=math.gcd(*values)
 return any(_solution(n,values)is not None for n in range(math.ceil(low/step)*step,high+1,step))

def _amount_choices(amounts,rows,mode,single,unit,index,seed):
 target=next((d for d in rows if d['value']==mode),None)if type(mode)is int else None
 values=tuple(d['value']for d in rows);choices=[]
 for amount in amounts:
  available=[d for d in rows if amount%(unit*d['value'])==0]
  d=target or(available[(index+seed)%len(available)]if single and available else None)
  if single and d is None:continue
  scaled=tuple(r['value']*unit for r in([d]if single else rows))
  if _solution(amount,scaled)is not None and _bonus_possible(amount,values):choices.append((amount,d,single))
 return choices

def coin_rows(pack):
 return [dict(c,tag=c.get('tag')or coin_data.tag(pack['code'],c,currency_tag(pack)),minor_units=coin_data.minor(c))for c in pack.get('_coin_drafts',pack.get('coins',[]))if c.get('enabled',True)]

def _coin_chapter(pack,config,override,i,seed,rng,coins,level_floor):
 band=automatic_amounts(config['count'],i,COIN_AMOUNTS)
 if 'amount'in override and override['amount']not in COIN_AMOUNTS:raise DataError('Coin collection amount must be 200–2,000 in steps of 100')
 mode=override.get('denomination','any');d=None
 if isinstance(mode,str)and mode.startswith('coin:'):
  d=next((c for c in coins if c['minor_units']==int(mode[5:])),None)
  if d is None:raise DataError('Required coin denomination is not included')
 elif mode=='random'and rng.random()<.4:d=rng.choice(coins)
 elif mode not in('random','any'):raise DataError('Select a coin denomination for Coin collection')
 def feasible(amount):
  values=tuple(c['minor_units']for c in([d]if d else coins));step=math.gcd(*values)
  low=math.ceil(amount*105/step)*step;high=amount*115
  return any(_solution(n,values)is not None for n in range(low,high+1,step))
 amounts=(override['amount'],)if 'amount'in override else band
 options=[n for n in amounts if feasible(n)]
 if not options and mode=='random':d=None;options=[n for n in amounts if feasible(n)]
 if not options and 'amount'not in override:
  band=COIN_AMOUNTS;options=[n for n in band if feasible(n)]
 if not options:raise DataError('No coin amount can cover the goal plus 5–15% with these denominations. Choose another amount or coin denomination.')
 value=rng.choice(options)
 container=override.get('container','random');container=rng.choice(('small_box','case','backpack'))if container=='random'else container
 delivery=override.get('delivery_container','random');delivery=rng.choice(('small_box','case','backpack'))if delivery=='random'else delivery
 key=hashlib.sha256(pack['id'].casefold().encode()).hexdigest()[:32];number=str(i+1).zfill(3);asset_name='DA_CFStory_'+key+'_C'+number
 return dict(tag='Quest.Specific.Side.CurrencyFramework.P'+key+'.Chapter'+number,reference='CF-'+pack['id']+'-'+number,asset_key=key,asset='/Game/Core/Quests/Presets/Story/CurrencyFramework/'+asset_name+'.'+asset_name,chapter=i+1,kind='coins',title='Small Change',description='',denomination=d['tag']if d else'',value=value,bill_count=0,wet=False,rule='cf-'+pack['id'].lower()+'-coins'+('-'+str(d['minor_units'])if d else''),primary=[],extra=[],noise=[],extra_value=0,container=container,container_rule=CONTAINERS[container][1],container_label=CONTAINERS[container][0],marked_percent=0,fake_percent=0,plastic_block=False,shipment=[],delivery_container=CONTAINERS[delivery][2],delivery_container_key=delivery,delivery_container_label=CONTAINERS[delivery][0],generation='native',trash=False,contaminant='',amount_min=band[0],amount_max=band[-1],difficulty=2,reputation_level=level_floor,reputation_level_required=i==0 or'reputation_level'in override,crypto=override.get('crypto',100),reputation=override.get('reputation',15),client='/Game/Core/Clients/DA_Client_BillWhisperer.DA_Client_BillWhisperer')

def _customize_chapter(chapter,override):
 chapter['title']=override.get('title',chapter['title'])
 if 'phone_chat'in override:
  chat=override['phone_chat'];chat_asset=quest_chat.asset_path(chapter['asset_key'],str(chapter['chapter']).zfill(3))
  chapter.update(phone_chat=chat,chat_asset=chat_asset)
  routes=quest_chat.routes(chat,chat_asset)
  if routes:chapter['chat_routes']=routes

def plan(pack,choice=None):
 config=settings(choice if choice is not None else pack.get('story_quests'))
 if not config['enabled']:return []
 rows=[dict(d)for d in sorted(pack.get('denominations',pack.get('notes',[])),key=lambda d:d['value'])if not d.get('collectible',False)]
 coins=coin_rows(pack)
 if not rows and not coins:raise DataError('Story quests need at least one included banknote or coin')
 for d in rows:d.setdefault('tag',currency_tag(pack)+'.'+str(d['value']))
 seed=config.get('seed',int(hashlib.sha256(pack['id'].casefold().encode()).hexdigest()[:8],16)&2147483647)
 result=[];level_floor=DEFAULT_ENTRY_LEVEL
 for i in range(config['count']):
  override=config.get('chapters',[])[i]if i<len(config.get('chapters',[]))else{};chapter_seed=override.get('seed',seed);rng=random.Random(str(chapter_seed)+':'+str(i))
  if i==0:level_floor=override.get('reputation_level',DEFAULT_ENTRY_LEVEL)
  elif 'reputation_level'in override:level_floor=max(level_floor,override['reputation_level'])
  requirements=override.get('requirements')
  coin_kind=override.get('kind')=='coins'or(not rows and not override.get('kind'))or(coins and not override.get('kind')and not override.get('plastic_block')and not requirements and type(override.get('denomination'))is not int and(i+chapter_seed)%8==7)
  if coin_kind:
   if requirements:raise DataError('Clear the specific banknote requirements before selecting Coin collection')
   if not coins:raise DataError('Coin collection requires at least one included coin')
   if override.get('plastic_block'):raise DataError('Plastic-wrapped blocks are only available for banknote quests')
   result.append(_coin_chapter(pack,config,override,i,chapter_seed,rng,coins,level_floor));_customize_chapter(result[-1],override);continue
  if not rows:raise DataError('This quest type requires an included banknote; select Coin collection')
  pattern=next((p for p in PATTERNS if p[0]==override.get('kind')),PATTERNS[(i+chapter_seed)%len(PATTERNS)])
  cycle=i//len(PATTERNS)
  mode=override.get('denomination','any')
  single=type(mode)is int or(mode=='random'and(i+chapter_seed//3)%3==0)or len(rows)==1
  target=next((d for d in rows if d['value']==mode),None)if type(mode)is int else None
  if type(mode)is int and target is None:raise DataError('Required denomination is not included: '+str(mode))
  if mode=='any' and 'amount'in override:
   amount=override['amount']
   if _solution(amount,tuple(d['value']for d in rows))is None:
    raise DataError(f"{amount:,} cannot be made exactly with the included {pack['code']} banknotes.")
  plastic=override.get('plastic_block',False);band=automatic_amounts(config['count'],i)
  amounts=(override['amount'],)if 'amount'in override else band
  unit=1000 if plastic else 100 if pattern[0]=='packs'else 1
  objectives=[];primary=None
  if requirements:
   by_value={d['value']:d for d in rows}
   if unit>1 and not plastic and 'kind'not in override and any(r['amount']%(r['denomination']*unit)for r in requirements):
    pattern=PATTERNS[0];unit=1
   rule_kind='blocks'if plastic else'packs'if unit==100 else'bills'
   primary=[]
   for row in requirements:
    face=row['denomination'];amount=row['amount'];note=by_value.get(face)
    if not note:raise DataError(f'Required denomination {face:,} is not included')
    if amount%(face*unit):raise DataError(f'Amount for {face:,} must be a multiple of {face*unit:,} for the selected packaging')
    primary.append(dict(denomination=note['tag'],value=face,count=amount//face))
    objectives.append(dict(value=amount,rule=f"cf-{pack['id'].lower()}-{rule_kind}-{face}",denomination=note['tag']))
   choices=[(sum(r['amount']for r in requirements),None,False)]
  else:
   choices=_amount_choices(amounts,rows,mode,single,unit,i,chapter_seed)
  if not choices and mode=='random'and len(rows)>1:
   choices=_amount_choices(amounts,rows,mode,False,unit,i,chapter_seed)
  if not choices and 'kind'not in override and not plastic:
   alternatives=[p for p in PATTERNS if p[0]!='packs'];rng.shuffle(alternatives)
   for candidate in alternatives:
    choices=_amount_choices(amounts,rows,mode,single,1,i,chapter_seed)
    if not choices and mode=='random'and len(rows)>1:choices=_amount_choices(amounts,rows,mode,False,1,i,chapter_seed)
    if choices:pattern=candidate;unit=1;break
  if not choices:
   interval=str(amounts[0])+'–'+str(amounts[-1])
   raise DataError(pack['code']+' chapter '+str(i+1)+': no valid amount in '+interval+' for these banknotes and packaging plus 5–15% extra. Choose a manual amount, another task/denomination, or include smaller banknotes.')
  value,d,single=choices[0]if len(choices)==1 else rng.choice(choices)
  kind,title,_,_,crypto,rep,_,client=pattern
  title=override.get('title',title)
  primary_rows=[d]if single else rows
  if primary is None:
   primary=_allocate(value,[{**r,'value':r['value']*unit}for r in primary_rows],rng,not single,balanced=not single)
   for entry in primary:entry['value']//=unit;entry['count']*=unit
  bonus=_bonus(value,rows,rng,balanced=not single)
  if bonus is None:raise DataError('The included banknotes cannot supply a buffer of 5–15% for this amount')
  if i==0:level_floor=override.get('reputation_level',DEFAULT_ENTRY_LEVEL)
  elif 'reputation_level'in override:level_floor=max(level_floor,override['reputation_level'])
  extra_value,extra=bonus;bill_count=sum(e['count']for e in primary)
  noise=[];percentages={};mark_tag=rng.choice(('Object.Property.Mark.Police','Object.Property.Mark.BanditCorpA','Object.Property.Mark.BanditCorpB','Object.Property.Mark.Bandits'))
  for noise_kind in('marked','fake'):
   percent=override.get(noise_kind+'_percent',rng.randint(50,100)if kind==('no_fake'if noise_kind=='fake'else'no_marked')else 3);percentages[noise_kind]=percent;count=math.ceil(bill_count*percent/100);counts={}
   weights=None if single else _mixed_weights(rows,rng)
   if value>AMOUNTS[-1]:
    if single:
     if count:counts[rng.choice(rows)['value']]=count
    else:
     remaining_weight=sum(weights)
     for note,weight in zip(rows[:-1],weights[:-1]):
      sampled=rng.binomialvariate(count,min(1,weight/remaining_weight))
      counts[note['value']]=sampled;count-=sampled;remaining_weight-=weight
     counts[rows[-1]['value']]=count
   else:
    for _ in range(count):
     note=rng.choice(rows)if single else rng.choices(rows,weights=weights,k=1)[0];counts[note['value']]=counts.get(note['value'],0)+1
   for note in rows:
    if counts.get(note['value']):noise.append({'denomination':note['tag'],'value':note['value'],'count':counts[note['value']],'mark':'Object.Property.Mark.Fake'if noise_kind=='fake'else mark_tag})
  container=override.get('container','random')
  if container=='random':container=tuple(CONTAINERS)[(i+chapter_seed)%len(CONTAINERS)]
  container_label,container_rule,_=CONTAINERS[container]
  asset_key=hashlib.sha256(pack['id'].casefold().encode()).hexdigest()[:32];number=str(i+1).zfill(3)
  asset_name='DA_CFStory_'+asset_key+'_C'+number;reference='CF-'+pack['id']+'-'+number
  denomination=d['tag']if single else ''
  rule='cf-'+pack['id'].lower()+'-'+('blocks'if plastic else'packs'if kind=='packs'else'bills')+('-'+str(d['value'])if single else'')
  shipment=[];loose=[]
  for entry in primary+extra+noise:
   packed=rng.randint(0,entry['count']//200)if kind=='packs'or plastic else 0
   if packed:shipment.append({'form':'pack','count':packed,'entries':[{**entry,'count':100}]})
   remaining=entry['count']-packed*100
   if remaining:loose.append({**entry,'count':remaining})
  if (kind=='packs'or plastic)and not shipment:
   entry=next((e for e in loose if e['count']>=100),None)
   if entry:
    shipment.append({'form':'pack','count':1,'entries':[{**entry,'count':100}]});entry['count']-=100;loose=[e for e in loose if e['count']]
  shipment.insert(0,{'form':'bills','count':1,'entries':loose})
  delivery=override.get('delivery_container','random')
  if delivery=='random':delivery='barrel_l'if kind=='no_goo'else tuple(CONTAINERS)[(i+chapter_seed//7)%len(CONTAINERS)]
  result.append({'tag':'Quest.Specific.Side.CurrencyFramework.P'+asset_key+'.Chapter'+number,'reference':reference,'asset_key':asset_key,'asset':'/Game/Core/Quests/Presets/Story/CurrencyFramework/'+asset_name+'.'+asset_name,'chapter':i+1,'kind':kind,'title':title,'description':'',
   'denomination':denomination,'value':value,'bill_count':bill_count,'coin_filler':rng.randint(4,16)if coins else 0,'wet':kind=='clean','rule':rule,'primary':primary,'extra':extra,'noise':noise,'extra_value':extra_value,'container':container,'container_rule':container_rule,'container_label':container_label,'marked_percent':percentages['marked'],'fake_percent':percentages['fake'],'plastic_block':plastic,'shipment':shipment,'delivery_container':CONTAINERS[delivery][2],'delivery_container_key':delivery,'delivery_container_label':CONTAINERS[delivery][0],'generation':'native','trash':override.get('trash',False),'contaminant':'Object.Modifier.Goo'if kind=='no_goo'else'Object.Modifier.Splatted'if kind=='no_ink'else'',
   'amount_min':band[0],'amount_max':band[-1],'difficulty':min(8,2+i%3+cycle),'reputation_level':level_floor,'reputation_level_required':i==0 or'reputation_level'in override,'crypto':override.get('crypto',min(600,crypto+cycle*50)),'reputation':override.get('reputation',min(60,rep+cycle*5)),'client':'/Game/Core/Clients/'+client+'.'+client})
  if objectives:result[-1]['objectives']=objectives
  _customize_chapter(result[-1],override)
 return result

def lua(value):
 if isinstance(value,str):return quote(value)
 if type(value)is bool:return 'true'if value else'false'
 if isinstance(value,(int,float)):return repr(value)
 if isinstance(value,list):return '{'+','.join(lua(x)for x in value)+'}'
 if isinstance(value,dict):
  fields=[]
  for key,item in value.items():
   name=key if isinstance(key,str)and key.isascii()and key.isidentifier()and key not in LUA_KEYWORDS else '['+lua(key)+']'
   fields.append(name+'='+lua(item))
  return '{'+','.join(fields)+'}'
 raise DataError('Unsupported story data')

def dump_plan(rows):return '-- Stable story identities: keep pack ID and chapter numbers unchanged.\nreturn '+lua([{k:v for k,v in row.items()if k!='phone_chat'}for row in rows])+'\n'
