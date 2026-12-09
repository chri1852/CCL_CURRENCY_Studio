local U=require('CFUtil');local A=require('CFAssets');local R=require('CFRegistry')
local M={};local states={};local base='/Game/Core/Objects/BP_MoneyCounterTier3.BP_MoneyCounterTier3_C:'
local function notes(p)return p.counter_denominations or p.denominations end
local function state(a)
 local key=a:GetAddress();local s=states[key]
 if not s then s={currency={},denomination={}};states[key]=s end
 return s
end
local function pack(a,slot)
 local i=slot+1;if i<1 or i>a.CurrencySettingsIndex:GetArrayNum()then return end
 local n=a.CurrencySettingsIndex[i]%(4+#R.machinePacks)
 return n>=4 and R.machinePacks[n-3]or R.nativeByCode[({'USD','EUR','JPY','GBP'})[n+1]]
end
local function refresh(a,slot)
 local component={};local widget=a:GetScreenWidgetBySlotIndex(slot,component)
 if U.valid(widget)then
  local p=pack(a,slot)
  local currency={};a:GetCurrencySetting(slot,currency)
  if p and not p.native then
   -- SetCurrencySettings has a fixed four-currency switch in the original UI.
   require('CFUI').setCurrency(widget,p)
  else
   local names={'USD','EUR','JPY','GBP'}
   widget:SetCurrencySettings(U.tag('Object.Property.Denomination.'..names[a.CurrencySettingsIndex[slot+1]%4+1]))
  end
  local amount={};a:GetDenominationSetting(slot,amount);widget:SetValueSetting(amount.DenominationSetting)
 end
 if U.valid(component.Component)then component.Component:RequestRenderUpdate()end
 local button=({a.BtnWidget_NOM,a.BtnWidget_NOM2,a.ButtonWidget_NOM3})[slot+1]
 if U.valid(button)then
  local widget=button:GetUserWidgetObject();local p=pack(a,slot)
  if U.valid(widget)then
   if p and not p.native then require('CFUI').setIcon(widget,p)
   else widget:SetCurency(U.tag('Object.Property.Denomination.'..({'USD','EUR','JPY','GBP'})[a.CurrencySettingsIndex[slot+1]%4+1]))end
  end
  button:RequestRenderUpdate()
 end
end
function M.install()
 A.load('/Game/Core/Objects/BP_MoneyCounterTier3.BP_MoneyCounterTier3_C')
 A.hook(base..'Initialize',function(context)
  local a=U.unwrap(context);local s={currency={},denomination={}};states[a:GetAddress()]=s
  for i=1,a.CurrencySettingsIndex:GetArrayNum()do s.currency[i]=a.CurrencySettingsIndex[i];s.denomination[i]=a.DenominationSettingIndex[i]end
  LoopInGameThreadAfterFrames(1,function()
   if U.valid(a)and a.bInitialized then for i=1,a.CurrencySettingsIndex:GetArrayNum()do if pack(a,i-1)then refresh(a,i-1)end end end
   return true
  end)
 end)
 A.hook(base..'Deinitialize',function(context)states[U.unwrap(context):GetAddress()]=nil end)
 A.hook(base..'GetCurrencySetting',function(context,slot,out)
  local a=U.unwrap(context);local p=pack(a,U.unwrap(slot))
  if p then out:set(U.tag(p.tag))end
 end)
 A.hook(base..'GetDenominationSetting',function(context,slot,out)
  local a=U.unwrap(context);local n=U.unwrap(slot);local p=pack(a,n)
  if p then
   local ds=notes(p);local i=a.DenominationSettingIndex[n+1]%(#ds+1)
   out:set(i==#ds and 0 or ds[#ds-i].value)
  end
 end)
 A.hook(base..'MatchesMoneyFilter',function(context,id,slot,out)
  local a=U.unwrap(context);local n=U.unwrap(slot);local p=pack(a,n)
  if p then
   local d=R.fromState(U.unwrap(id),a:GetWorld())
   local ds=notes(p);local index=a.DenominationSettingIndex[n+1]%(#ds+1)
   out:set(d~=nil and d.pack==p and(index==#ds or d.value==ds[#ds-index].value))
  end
 end)
 A.hook(base..'HandleCurrencySetting',function(context,slot)
  local a=U.unwrap(context);local n=U.unwrap(slot)+1;local s=state(a)
  local previous=s.currency[n]
  if previous==nil then previous=(a.CurrencySettingsIndex[n]+3)%4 end
  a.CurrencySettingsIndex[n]=(previous+1)%(4+#R.machinePacks);s.currency[n]=a.CurrencySettingsIndex[n]
  a.DenominationSettingIndex[n]=0;s.denomination[n]=0
  refresh(a,n-1)
 end)
 A.hook(base..'HandleDenominationSetting',function(context,slot,reset)
  local a=U.unwrap(context);local n=U.unwrap(slot)+1;local s=state(a);local p=pack(a,n-1)
  if p then
   local index=U.unwrap(reset)and 0 or((s.denomination[n]or 0)+1)%(#notes(p)+1)
   a.DenominationSettingIndex[n]=index
  end
  s.denomination[n]=a.DenominationSettingIndex[n]
  if p then refresh(a,n-1)end
 end)
 U.log('Tier 3 counter: '..(4+#R.machinePacks)..' currencies, dynamic denominations')
end
return M
