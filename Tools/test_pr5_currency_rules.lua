-- Reuses PR4 native API fixtures. No game, downloads or user files.
local script=arg[0];local runtime=assert(arg[1]);local directory=script:match('^(.*)[/\\]')or'.'
local original=arg;arg={runtime,'fixture'}
local f=assert(loadfile(directory..'/test_pr4_collectibles.lua'))();arg=original
local registry,hooks=f.registry,f.hooks;registry.collectibles={}
local codes={['Object.Property.Denomination.USD']='USD',['Object.Property.Denomination.RUB']='RUB',['Object.Property.Denomination.ABC_2']='ABC_2',['Object.Property.Denomination.ABC2']='ABC2'}
local unavailable=false;local reads=0
registry.lib={GetCurrencies=function(_,w,out)reads=reads+1;assert(not unavailable,'catalog not ready');out.Currencies=codes end,
 GetCoinDenominationsByCurrency=function(_,tag,w,out)out.Denomination=tag=='Object.Property.Denomination.USD'and{USD10=10}or{}end}
local Q=assert(loadfile(runtime))();Q.install()
local prefix='/Game/Core/Quests/Generation/BP_QuestGenerator.BP_QuestGenerator_C:'
local context={GetWorld=function()return{}end}
local function array(value)return{value,GetArrayNum=function()return 1 end}end
local function out()return{set=function(self,v)self.value=v end}end
local pick=assert(hooks[prefix..'PickMoneyCurrency']);local convert=assert(hooks[prefix..'ValidationRulesToDenomination'])
for _,rule in ipairs({'bills-rub5000','coins-rub100','rolls-rub','bills-abc_2','bills-abc_210','bills-abc2','bills-abc250','coins-usd10'})do
 assert(pick(context,{},array(rule))==nil,'Explicit requirement randomized: '..rule)
 local c,d=out(),out();convert(context,array(rule),c,d)
 assert(c.value==nil and d.value==nil,'Explicit requirement replaced: '..rule)
end
unavailable=true;assert(pick(context,{},array('bills-new25'))==nil)
unavailable=false;codes['Object.Property.Denomination.NEW']='NEW';assert(pick(context,{},array('bills-new25'))==nil)
codes['Object.Property.Denomination.LATE']='LATE';assert(pick(context,{},array('coins-late20'))==nil)
local before=reads;assert(pick(context,{},array('bills'))~=nil);assert(reads==before,'Generic rule unnecessarily reads catalog')
assert(pick(context,{},array('coins'))=='Object.Property.Denomination.USD')
local c,d=out(),out();convert(context,array('coins'),c,d);assert(c.value=='Object.Property.Denomination.USD'and d.value=='None')
Q.rules['cf-explicit-coins']={p={tag='Object.Property.Denomination.TST'},kind='coins'}
assert(pick(context,{},array('cf-explicit-coins'))=='Object.Property.Denomination.TST')
print('PR5_RULES_PASS foreign-bills foreign-coins rolls native underscore digits failure-recovery late-registration generic own-rules')
