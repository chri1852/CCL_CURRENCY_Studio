local U=require('CFUtil');local A=require('CFAssets');local H=require('UEHelpers')
local root=assert(H.GetKismetSystemLibrary():GetCommandLine():ToString():match('%-CurrencyFrameworkProject="([^"]+)"'))
local base=assert(loadfile(root..'/Tools/mesh-array-visual-check.lua'))()
local start=base.start
function base.start(world,log,folder)
 start(world,log,folder)
 local C=require('CFCoins');assert(C.pilesReady and #C.order==7)
 local L=require('CFPileLibrary');assert(L.selected.Bill.capacity==64 and L.selected.Coin.capacity==32)
 local k=H.GetKismetSystemLibrary();local pool=require('CFSpawn').pool(world)
 local bank=A.load('/Script/Engine.Default__SubsystemBlueprintLibrary'):GetWorldSubsystem(world,A.load('/Script/CashCleanerSim.InteractiveObjectBank'))
 local pos={X=510000,Y=500000,Z=100000}
 local soft=k:Conv_ClassToSoftClassReference(A.load('/Game/Core/Objects/BP_CoinPile.BP_CoinPile_C'))
 local pile=pool:GetObject(soft,{},pos,{Pitch=0,Yaw=0,Roll=0},false);pile.CompositionObject:ResetMaxInnerStatesCount()
 local d=C.order[#C.order];local generator=StaticConstructObject(A.load('/Script/CashCleanerSim.CompositionGenerator_Universal'),pile)
 generator:SetupObjects(k:Conv_ClassToSoftClassReference(A.load('/Game/Core/Objects/BP_MoneyCoin.BP_MoneyCoin_C')),{Min=60,Max=60})
 generator.Tags[1]={Selector=0,Count=1};generator.Tags[1].Tags.GameplayTags[1]=U.tag(d.tag)
 generator:Generate(pile.CompositionObject,pool,bank)
 local id=pile:SerializeStateToBank();pile:ReturnToPool(0);pile=pool:GetObjectFromId(id,pos,{Pitch=0,Yaw=0,Roll=0},false)
 assert(pile.CompositionObject.AtomicStatesCount==60)
 assert(pile.Niagara.Asset:GetAddress()==C.system:GetAddress(),'Coin pile did not inherit selected system')
 log('ADAPTIVE_COIN_RESTORE_PASS '..pile.Niagara.Asset:GetFullName()..' count=60 tag='..d.tag)
 for _,entry in ipairs(C.renderers)do assert(entry.renderer.OverrideMaterials[1].ExplicitMat:GetAddress()==C.material(world,entry.denomination):GetAddress())end
 log('ADAPTIVE_COIN_MATERIALS_PASS '..#C.renderers)
 for _,family in ipairs({'Pack','Dryer'})do
  local row=assert(L.selected[family]);assert(row.capacity==64)
  log('ADAPTIVE_FAMILY_PASS '..family..' capacity='..row.capacity)
 end
end
return base
