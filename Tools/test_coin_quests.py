"""Portable coin monetary-plan/selection regression; no game or private fixtures."""
import copy,json,sys
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Source/AuthorTools/Studio'))
import coin_data,story_data
from currency_data import DataError
coins=[dict(value=v,shape='SM_10cCoin')for v in('0.25','0.5','1')]
pack=dict(id='CoinReview',code='CRV',coins=coins,notes=[])
assert [coin_data.key(c)for c in coins]==['25','50','100']
assert coin_data.selected(coins,['25'])==coins[:1]
coins[0]['enabled']=False;assert coin_data.selected(coins,['25'])==[];coins[0]['enabled']=True
for seed in range(80):
 config=dict(enabled=True,count=8,seed=seed);rows=story_data.plan(pack,config)
 assert rows==story_data.plan(pack,config)
 assert len(rows)==8 and all(r['kind']=='coins'and 200<=r['value']<=2000 for r in rows)
 assert rows[0]['reputation_level_required']and all(not r['reputation_level_required']for r in rows[1:])
 for row in rows:assert row['rule'].startswith('cf-coinreview-coins')and row['generation']=='native'
config=dict(enabled=True,count=2,chapters=[dict(kind='coins',amount=200,denomination='any'),dict(kind='coins',amount=2000,denomination='coin:50')])
rows=story_data.plan(pack,config);assert [r['value']for r in rows]==[200,2000]
assert rows[0]['denomination']==''and rows[1]['denomination'].endswith('Coin_50')
assert rows[1]['rule'].endswith('-coins-50')
mixed=copy.deepcopy(pack);mixed['notes']=[dict(value=10),dict(value=100)]
rows=story_data.plan(mixed,dict(enabled=True,count=1,chapters=[dict(kind='sort',amount=5000,denomination='any')]))
assert 4<=rows[0]['coin_filler']<=16
mixed['coins']=[];assert story_data.plan(mixed,dict(enabled=True,count=1,chapters=[dict(kind='sort',amount=5000,denomination='any')]))[0]['coin_filler']==0
for amount,denom in((100,'any'),(5000,'any'),(200,'coin:999')):
 try:story_data.plan(pack,dict(enabled=True,count=1,chapters=[dict(kind='coins',amount=amount,denomination=denom)]))
 except DataError:pass
 else:raise AssertionError('Invalid coin requirement accepted')
report=dict(result='PASS',coin_amounts=[200,2000],manual_denomination=True,selection=True,plan_seeds=80,story_filler=True,game_modified=False)
out=ROOT/'Build/Tests'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-coin-quests');out.mkdir(parents=True)
(out/'result.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))
