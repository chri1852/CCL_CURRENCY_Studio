"""Game-currency identities; native drafts contain artwork changes/additions only."""
CATALOG={
 'USD':{'name':'US Dollar','symbol':'$','usd_rate':1.0,'values':[10,20,50,100]},
 'EUR':{'name':'Euro','symbol':'€','usd_rate':1.0,'values':[20,50,100]},
 'JPY':{'name':'Japanese Yen','symbol':'¥','usd_rate':.01,'values':[1000,5000,10000]},
 'GBP':{'name':'British Pound','symbol':'£','usd_rate':1.0,'values':[5,10,20,50]},
}
def draft(code):
 info=CATALOG[code]
 return {'id':'Native'+code,'code':code,'native':True,'name':info['name'],'symbol':info['symbol'],'usd_rate':info['usd_rate'],'notes':[],'credits':''}
def frame_values(pack,collectible=False):
 if collectible:
  from banknotes import design, frame_key
  return [frame_key(d) if design(d) else d['value'] for d in pack['denominations'] if d.get('collectible')]
 values={d['value']for d in pack['denominations']if bool(d.get('collectible',False))==collectible}
 if pack.get('native')and not collectible:values.update(CATALOG[pack['code']]['values'])
 return sorted(values)
