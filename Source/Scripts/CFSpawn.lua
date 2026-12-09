local U=require('CFUtil');local A=require('CFAssets');local R=require('CFRegistry');local H=require('UEHelpers')
local S={}
function S.pool(world)
 return StaticFindObject('/Script/Engine.Default__SubsystemBlueprintLibrary'):GetWorldSubsystem(world,StaticFindObject('/Script/CashCleanerSim.InteractiveObjectPool'))
end
function S.bill(world,d,position,fake)
 local k=H.GetKismetSystemLibrary();local cls=A.load('/Game/Core/Objects/BP_MoneyBill.BP_MoneyBill_C')
 local pool=S.pool(world);assert(U.valid(pool),'Money pool is not ready; load a game first')
 local a=pool:GetObject(k:Conv_ClassToSoftClassReference(cls),{},position,{Pitch=0,Yaw=0,Roll=0},false)
 assert(U.valid(a),'Bill spawn failed')
 a.GameplayTags:RemoveTag(U.tag('Object.Property.Denomination'),false,true)
 a.GameplayTags:SetTag(U.tag(d.tag),true,true,true)
 a.GameplayTags:RemoveTag(U.tag('Object.Property.Collectible'),false,true)
 if d.collectible then a.GameplayTags:SetTag(U.tag('Object.Property.Collectible'),true,true,true)end
 a.GameplayTags:RemoveTag(U.tag('Object.Property.Mark.Fake'),false,true)
 if fake then a.GameplayTags:SetTag(U.tag('Object.Property.Mark.Fake'),true,true,true)end
 a.GameplayTags:NotifyTagsChange();return a
end
function S.preview(fake)
 assert(R.ready,'Currency Framework has not initialized')
 local world=H.GetGameInstance():GetWorld();local pawn=H.GetGameplayStatics():GetPlayerPawn(world,0)
 assert(U.valid(pawn),'Load a game before spawning currency')
 local pos=pawn:K2_GetActorLocation();local forward=pawn:GetActorForwardVector();local right=pawn:GetActorRightVector()
 for i,d in ipairs(R.order)do
  local x=(i-1-(#R.order-1)/2)*23
  S.bill(world,d,{X=pos.X+forward.X*170+right.X*x,Y=pos.Y+forward.Y*170+right.Y*x,Z=pos.Z+forward.Z*170+20},fake)
 end
 U.log('Spawned '..#R.order..(fake and' fake'or' genuine')..' preview bills')
end
function S.coin(world,d,position)
 local k=H.GetKismetSystemLibrary();local cls=A.load('/Game/Core/Objects/BP_MoneyCoin.BP_MoneyCoin_C')
 local a=S.pool(world):GetObject(k:Conv_ClassToSoftClassReference(cls),{},position,{Pitch=0,Yaw=0,Roll=0},false)
 assert(U.valid(a),'Coin spawn failed')
 a.GameplayTags:RemoveTag(U.tag('Object.Property.Denomination'),false,true)
 a.GameplayTags:SetTag(U.tag(d.tag),true,true,true);a.GameplayTags:NotifyTagsChange();return a
end
function S.previewCoins()
 assert(R.ready,'Currency Framework has not initialized')
 local world=H.GetGameInstance():GetWorld();local pawn=H.GetGameplayStatics():GetPlayerPawn(world,0)
 assert(U.valid(pawn),'Load a game before spawning currency')
 local pos=pawn:K2_GetActorLocation();local forward=pawn:GetActorForwardVector();local right=pawn:GetActorRightVector()
 local coins=require('CFCoins').order
 for i,d in ipairs(coins)do local x=(i-1-(#coins-1)/2)*14
  S.coin(world,d,{X=pos.X+forward.X*150+right.X*x,Y=pos.Y+forward.Y*150+right.Y*x,Z=pos.Z+20})
 end
 U.log('Spawned '..#coins..' preview coins')
end
function S.previewCollectibles()
 assert(R.ready,'Currency Framework has not initialized')
 local bills={}
 for _,p in ipairs(R.packs)do for _,d in ipairs(p.collectible_denominations)do bills[#bills+1]=d end end
 if #bills==0 then U.log('No collectible bills are registered');return end
 local world=H.GetGameInstance():GetWorld();local pawn=H.GetGameplayStatics():GetPlayerPawn(world,0)
 assert(U.valid(pawn),'Load a game before spawning currency')
 local pos=pawn:K2_GetActorLocation();local forward=pawn:GetActorForwardVector();local right=pawn:GetActorRightVector()
 for i,d in ipairs(bills)do
  local x=(i-1-(#bills-1)/2)*23
  S.bill(world,d,{X=pos.X+forward.X*170+right.X*x,Y=pos.Y+forward.Y*170+right.Y*x,Z=pos.Z+forward.Z*170+20},false)
 end
 U.log('Spawned '..#bills..' collectible preview bills')
end
function S.install()
 RegisterKeyBind(Key.F6,{ModifierKey.CONTROL},function()
  ExecuteInGameThread(function()local ok,err=xpcall(S.previewCoins,debug.traceback);if not ok then U.log(err)end end)
 end)
 for _,row in ipairs({{Key.F8,false},{Key.F9,true}})do
  local fake=row[2]
  RegisterKeyBind(row[1],{ModifierKey.CONTROL},function()
   ExecuteInGameThread(function()local ok,err=xpcall(function()S.preview(fake)end,debug.traceback);if not ok then U.log(err)end end)
  end)
 end
   RegisterKeyBind(Key.F7,{ModifierKey.CONTROL},function()
  ExecuteInGameThread(function()local ok,err=xpcall(S.previewCollectibles,debug.traceback);if not ok then U.log(err)end end)
 end)
end
return S
