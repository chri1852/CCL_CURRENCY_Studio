local H=require('UEHelpers');local U=require('CFUtil');local A=require('CFAssets');local R=require('CFRegistry')
local UI={}
function UI.setIcon(widget,p)
 local path=p.root..'/'..(p.icon or 'CurrencyIcon.png')
 assert(not(p.icon or ''):find('..',1,true)and not(p.icon or ''):find(':',1,true)and not(p.icon or ''):match('^[/\\]'),'Unsafe currency icon path')
 local file=io.open(path,'rb')
 if file then file:close();widget.CurrencyImg:SetBrushFromTexture(A.texture(widget,path),false)end
end
function UI.setCurrency(widget,p)
 widget.CurrencySymbol=p.symbol
 widget.CurrencySymbolLabel:SetText(StaticFindObject('/Script/Engine.Default__KismetTextLibrary'):Conv_StringToText(p.symbol))
 -- Keep the native 55x55 layout and blue tint; the PNG supplies RGBA artwork.
 UI.setIcon(widget,p)
end
local function setScannerIcon(row,isBill)
 local switcher=row.Switcher
 local child=row[isBill and 'BillBack' or 'CoinBack']
 if not U.valid(switcher)then return end
 while U.valid(child)do
  local parent=child:GetParent()
  if not U.valid(parent)then return end
  if parent:GetAddress()==switcher:GetAddress()then
   switcher:SetActiveWidget(child)
   return
  end
  child=parent
 end
end

local function scannerTint(row,isBill,tag)
 local denomination
 local regular
 if isBill then
  regular=R.variant(tag,false)
  denomination=R.denominations[tag]
 else
  denomination=require('CFCoins').find(tag)
 end
 local colors=denomination and denomination.scanner_colors or {}
 local inherited=denomination and denomination.collectible and regular and regular.scanner_colors or {}
 local pack=(denomination and denomination.pack)or R.currencies[tag:match('^(.*)%.[^.]+$')]
 local function tint(widget,hex)
  if not U.valid(widget)or not hex then return end
  local function linear(index)
   local v=tonumber(hex:sub(index,index+1),16)/255
   return v<=.04045 and v/12.92 or ((v+.055)/1.055)^2.4
  end
  widget:SetColorAndOpacity({R=linear(2),G=linear(4),B=linear(6),A=1})
 end
 tint(row[isBill and 'BillBack' or 'CoinBack'],colors.background or inherited.background or (pack and pack.scanner_background))
 tint(row[isBill and 'BillBorder' or 'CoinBorder'],colors.border or inherited.border)
end

local function scannerSortKey(tag,isBill)
 if not tag or isBill==nil then return '',2,0 end
 local currency,suffix=tag:lower():match('^(.*)%.([^%.]+)$')
 if not currency then return '',2,0 end
 local denomination=isBill and R.denominations[tag] or nil
 local amount=denomination and denomination.value or tonumber(suffix)
 if not isBill then
  local coin=require('CFCoins').find(tag)
  amount=coin and coin.minor_units or (amount and amount*100)
      or tonumber(suffix:match('^c(%d+)$')or suffix:match('^coin_(%d+)$'))
 end
 return currency,isBill and 0 or 1,amount or 0
end

local function sortScannerRows(container,rows,hasNewRows)
 table.sort(rows,function(a,b)
  if a.currency~=b.currency then return a.currency<b.currency end
  if a.kind~=b.kind then return a.kind<b.kind end
  if a.amount~=b.amount then return a.amount>b.amount end
  return a.index<b.index
 end)
 if not hasNewRows then
  local changed=false
  for i,entry in ipairs(rows)do if entry.index~=i then changed=true;break end end
  if not changed then return end
 end
 container:ClearChildren()
 for _,entry in ipairs(rows)do container:AddChildToWrapBox(entry.widget)end
end

local function installScannerIcons()
 local base='/Game/Core/UI/HUD/ScanObjects/'
 local icon=base..'W_ScanCurrencyIcon.W_ScanCurrencyIcon_C'
 local result=base..'W_ScanObjectsResultWindow.W_ScanObjectsResultWindow_C'
 local iconClass=A.load(icon)
 A.load(result)
 local widgets=A.load('/Script/UMG.Default__WidgetBlueprintLibrary')
 local displayed={}
 local function counts(map)
  local values={}
  map:ForEach(function(tag,value)values[U.tagName(tag):lower()]=U.unwrap(value)end)
  return values
 end
 A.hook(icon..':Setup',function(context,denomination)
  local row=U.unwrap(context)
  if U.valid(row)then displayed[row:GetAddress()]=U.tagName(denomination)end
 end)
 A.hook(result..':FillScanResult',function(context,scan)
  local tags=displayed;displayed={}
  if not next(tags)then return end
  local data=U.unwrap(scan)
  local bills=counts(data.DenominationToBillNum_7_F75BD55B4FD905D5E374B8BA6266A61D)
  local coins=counts(data.DenominationToCoinNum_43_4619D5FD4DE67A3845BE5A87D56D42F6)
  local screen=U.unwrap(context)
  local container=screen.DenominationCounters.Container
  local originalCount=container:GetChildrenCount()
  local rows,newCount={},0
  local function add(row,tag,isBill,index)
   local currency,kind,amount=scannerSortKey(tag,isBill)
   rows[#rows+1]={widget=row,currency=currency,kind=kind,amount=amount,index=index}
  end
  for i=0,originalCount-1 do
   local row=container:GetChildAt(i)
   local tag=U.valid(row)and tags[row:GetAddress()]
   local isBill
   if tag then
    local key=tag:lower()
    local billCount,coinCount=bills[key]or 0,coins[key]or 0
    if billCount>0 and coinCount>0 then
     -- The native result combines both counts by denomination tag.
     local coin=widgets:Create(screen,iconClass,H.GetGameplayStatics():GetPlayerController(screen,0))
     if U.valid(coin)then
      row:Setup(U.tag(tag),billCount)
      coin:Setup(U.tag(tag),coinCount)
      setScannerIcon(coin,false)
      scannerTint(coin,false,tag)
      newCount=newCount+1
      add(coin,tag,false,originalCount+newCount)
     end
    end
    if billCount>0 or coinCount>0 then
     isBill=billCount>0
     setScannerIcon(row,isBill)
     scannerTint(row,isBill,tag)
    end
   end
   if U.valid(row)then add(row,tag,isBill,i+1)end
  end
  sortScannerRows(container,rows,newCount>0)
  displayed={}
 end)
end

function UI.install()
 installScannerIcons()
 local screen='/Game/Core/UI/3D/W_MoneyCounterScreen.W_MoneyCounterScreen_C'
 A.load(screen)
 A.hook(screen..':SetCurrencySettings',function(context,currency)
  local p=R.currencies[U.tagName(currency)]
  if p and not p.native then
   UI.setCurrency(U.unwrap(context),p)
  end
 end)
 local button='/Game/Core/UI/3D/W_MoneyCounterButton_DenominationSetting.W_MoneyCounterButton_DenominationSetting_C'
 A.load(button)
 A.hook(button..':SetCurency',function(context,currency)
  local p=R.currencies[U.tagName(currency)]
  if p and not p.native then UI.setIcon(U.unwrap(context),p)end
 end)
 local path='/Game/Core/UI/HUD/ScanObjects/W_ScanCurrencyList.W_ScanCurrencyList_C'
 A.load(path)
 A.hook(path..':GetDenominationOrder',function(context,out)
  local array=U.unwrap(out);local seen={}
  for i=1,array:GetArrayNum()do seen[U.tagName(array[i])]=true end
  for _,p in ipairs(R.packs)do
   for i=#(p.coins or{}),1,-1 do local d=p.coins[i];if not seen[d.tag]then array[array:GetArrayNum()+1]=U.tag(d.tag);seen[d.tag]=true end end
   for i=#p.denominations,1,-1 do
    local d=p.denominations[i]
    if not seen[d.tag]then array[array:GetArrayNum()+1]=U.tag(d.tag);seen[d.tag]=true end
   end
  end
 end)
end
return UI
