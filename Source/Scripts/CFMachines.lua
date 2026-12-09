local U=require('CFUtil');local A=require('CFAssets');local R=require('CFRegistry')
local M={};local states={};local base='/Game/Core/Objects/BP_MoneyCounterTier3.BP_MoneyCounterTier3_C:'
-- The stock coin sorter has four physical outlets. Extend its native filter and
-- currency button only; ingestion, timers, money accounting and rolling stay BP.
local function installCoinSorter()
 local coins=require('CFCoins');if #coins.order==0 then return end
 local H=require('UEHelpers');local path='/Game/Core/Objects/BP_CoinSorter.BP_CoinSorter_C:'
 local screenPath='/Game/Core/UI/3D/CoinCounter/W_CoinCounterScreen.W_CoinCounterScreen_C:'
 local libPath='/Game/Core/Objects/System/FL_InteractiveObject.FL_InteractiveObject_C:'
 local idsKey='CoinIds_3_5D4227894387EE3A9B1EC3AE53D74E88'
 local S={actors={},screens={},values={},currencies={}}
 M.coinSorter=S
 local reading,query=false,nil
 A.hook(libPath..'GetDenominations',function(_,world,bills,out)
  if reading then U.unwrap(out):ForEach(function(tag,value)
   local v=U.unwrap(value);local name=U.tagName(tag)
   S.values[name]={tag=name,currency=U.tagName(v.currency),minor=v.Value.Value*100+v.Value.SubValue}
  end)end
 end)
 reading=true;R.lib:GetDenominations(H.GetWorld(),{},{},{});reading=false
 for _,code in ipairs({'USD','EUR','JPY','GBP'})do S.currencies[#S.currencies+1]='Object.Property.Denomination.'..code end
 for _,p in ipairs(R.customPacks)do if #(p.coins or{})>0 then S.currencies[#S.currencies+1]=p.tag end end
 A.hook(libPath..'GetDenominationFromState',function(_,id,world,valid,tag)
  if query then query.valid=U.unwrap(valid);query.tag=U.tagName(tag)end
 end)
 local function state(a)
  local key=a:GetAddress();local s=S.actors[key]
  if not s then s={actor=a,currency=U.tagName(a.ActiveCurrency),slots={}};S.actors[key]=s end
  return s
 end
 local function active(a)
  local p=R.currencies[U.tagName(a.ActiveCurrency)]
  return p and #(p.coins or{})>0 and p or nil
 end
 local function slot(a,index)
  local s=state(a);local ids=a.Slots[index][idsKey];local count=ids:GetArrayNum()
  if count==0 then s.slots[index]=nil;return nil,0 end
  local id=ids[1];local key=string.format('%x:%x:%x:%x',id.A,id.B,id.C,id.D)
  local row=s.slots[index]
  if not row or row.first~=key then
   local previous=query;local request={};query=request
   R.lib:GetDenominationFromState(id,a:GetWorld(),{},{});query=previous
   row={first=key,tag=request.valid and request.tag or''};s.slots[index]=row
  end
  return row.tag,count
 end
 local function text(label,value)
  label:SetText(StaticFindObject('/Script/Engine.Default__KismetTextLibrary'):Conv_StringToText(value))
 end
 local function amount(n)return n%100==0 and tostring(n//100)or string.format('%.2f',n/100)end
 local function labels(a)
  if not active(a)or not U.valid(a.CounterScreenWidget)then return end
  for i=1,math.min(4,a.Slots:GetArrayNum())do
   local tag,count=slot(a,i);local row=tag and S.values[tag];local w=a.CounterScreenWidget['Slot'..i]
   if U.valid(w)then text(w.Denomination,row and amount(row.minor)or'—');w:SetCount(count,20)end
  end
 end
 local function appearance(a,button)
  local s=state(a);local p=R.currencies[U.tagName(a.ActiveCurrency)]
  local screen=a.CounterScreenWidget
  if U.valid(screen)then
   S.screens[screen:GetAddress()]=a;s.screen=screen:GetAddress()
   if p and not p.native then
    screen.CurrencyIcon:SetBrushFromTexture(A.texture(a,p.root..'/'..(p.icon or'CurrencyIcon.png')),false)
    screen.bForceSub=true
    text(screen.Value,p.symbol..' '..string.format('%.2f',a.ValueCounter.Value+a.ValueCounter.SubValue/100))
   end
   labels(a)
  end
  if button and U.valid(a.CurrencyWidget)then
   local cls=A.load('/Game/Core/UI/3D/W_MoneyCounterButton_DenominationSetting.W_MoneyCounterButton_DenominationSetting_C')
   local w=a.CurrencyWidget:GetUserWidgetObject()
   if not U.valid(w)or not w:IsA(cls)then
    w=A.load('/Script/UMG.Default__WidgetBlueprintLibrary'):Create(a,cls,H.GetGameplayStatics():GetPlayerController(a,0))
    a.CurrencyWidget:SetWidget(w)
   end
   w:SetCurency(a.ActiveCurrency)
   if p and not p.native then require('CFUI').setIcon(w,p)end
   a.CurrencyWidget:RequestRenderUpdate()
  end
  if U.valid(a.ScreenWidget)then a.ScreenWidget:RequestRenderUpdate()end
 end
 S.refresh=function(a)appearance(a,true)end
 S.slot=slot
 A.load('/Game/Core/Objects/BP_CoinSorter.BP_CoinSorter_C')
 A.load('/Game/Core/UI/3D/CoinCounter/W_CoinCounterScreen.W_CoinCounterScreen_C')
 A.hook(path..'Initialize',function(context)
  local a=U.unwrap(context);S.actors[a:GetAddress()]=nil;state(a)
  appearance(a,true)
 end)
 A.hook(path..'Deinitialize',function(context)
  local key=U.unwrap(context):GetAddress();local s=S.actors[key]
  if s and s.screen then S.screens[s.screen]=nil end;S.actors[key]=nil
 end)
 A.hook(path..'CycleCurrency',function(context)
  local a=U.unwrap(context);local s=state(a);local index=0
  for i,tag in ipairs(S.currencies)do if tag==s.currency then index=i;break end end
  local tag=S.currencies[index%#S.currencies+1]
  a.ActiveCurrency=U.tag(tag);s.currency=tag;s.slots={}
  a:UpdateScreenWidget();appearance(a,true)
 end)
 A.hook(path..'DenominationToSlot',function(context,denomination,out)
  local a=U.unwrap(context);local p=active(a);if not p then return end
  local name=U.tagName(denomination);local d=S.values[name]
  if not d or d.currency~=p.tag then out:set(-1);return end
  local empty=nil
  for i=1,math.min(4,a.Slots:GetArrayNum())do
   local tag,count=slot(a,i)
   if tag==name then out:set(i-1);return end
   if count==0 and not empty then empty=i end
  end
  if empty then out:set(empty-1);return end
  -- All four outlets are locked by partial rolls. The native reject outlet
  -- returns any other denomination unchanged; never release partial rolls.
  out:set(-1)
 end)
 A.hook(path..'LandCoin',function(context)
  local a=U.unwrap(context);if not active(a)then return end
  local flushed=false
  for i=1,math.min(4,a.Slots:GetArrayNum())do
   local count=a.Slots[i][idsKey]:GetArrayNum()
   if count==20 then
    a:ShootRoll(i-1,true,{});state(a).slots[i]=nil;flushed=true
   end
  end
  if flushed then appearance(a,false)end
 end)
 for _,name in ipairs({'SetSlots','SetCurrency','SetCount'})do A.hook(screenPath..name,function(context)
  local a=S.screens[U.unwrap(context):GetAddress()]
  if U.valid(a)then appearance(a,false)end
 end)end
 U.log('Coin sorter: '..#S.currencies..' currencies, full native rolls only, locked outlets')
end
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
  A.everyFrames(1,function()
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
 installCoinSorter()
 U.log('Tier 3 counter: '..(4+#R.machinePacks)..' currencies, dynamic denominations')
end
return M
