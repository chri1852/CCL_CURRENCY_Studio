-- Select once from complete native palettes; never inspect individual piles.
local A=require('CFAssets');local U=require('CFUtil')
local L={maximum=128,step=4,selected={}}
local names={Bill='NS_MoneyPile',Pack='NS_MoneyPacksPile',Dryer='NS_MoneyDryer',Coin='NS_CoinPile'}
function L.capacity(palette)
 local required=0
 for _,index in pairs(palette)do assert(math.type(index)=='integer'and index>=0,'Invalid palette index');required=math.max(required,index+1)end
 assert(required<=L.maximum,'Complete money palette exceeds128 entries: '..required)
 return math.max(L.step,math.ceil(required/L.step)*L.step),required
end
function L.select(family,palette)
 if L.selected[family]then return L.selected[family].system end
 local size,required=L.capacity(palette)
 local name=assert(names[family]);local chosen='NS_CF_'..family..string.format('%03d',size)
 local system=A.load('/Game/Art/FX/'..name..'.'..name)
 -- UE4SS LoadAsset may consult the game's original registry, which has no
 -- entries for newly named cooked variants. Resolve their soft path directly.
 local k=require('UEHelpers').GetKismetSystemLibrary()
 local path='/Game/Art/FX/'..chosen..'.'..chosen
 local source=k:LoadAsset_Blocking(k:Conv_SoftObjPathToSoftObjRef(k:MakeSoftObjectPath(path)))
 assert(U.valid(source),'Pile template unavailable: '..path);A.retain(source)
 assert(system:GetAddress()~=source:GetAddress())
 assert(system.EmitterHandles:GetArrayNum()==source.EmitterHandles:GetArrayNum())
 -- Select the complete cooked system. Copying renderer/emitter internals leaves
 -- the canonical system's compiled data pointing at a different layout.
 local classes={Bill='BP_MoneyPile',Pack='BP_MoneyPackPile',Coin='BP_CoinPile',Dryer='BP_Dryer'}
 local c=assert(classes[family]);local classPath='/Game/Core/Objects/'..c..'.'..c..'_C'
 A.load(classPath)
 local template=StaticFindObject(classPath..':Niagara_GEN_VARIABLE')
 assert(U.valid(template),'Missing native Niagara component template: '..classPath)
 template:SetAsset(source,false);A.retain(template)
 U.log('PILE_LIBRARY_ARCHETYPE '..family..' '..template:GetFullName())
 for _,component in ipairs(FindAllOf('NiagaraComponent')or{})do
  if U.valid(component)and U.valid(component.Asset)and component.Asset:GetAddress()==system:GetAddress()then
   U.log('PILE_LIBRARY_COMPONENT '..family..' '..component:GetFullName())
   component:SetAsset(source,false)
  end
 end
 A.retain(source);A.retain(system)
 L.selected[family]={system=source,original=system,capacity=size,required=required}
 U.log('PILE_LIBRARY_SELECTED '..family..' required='..required..' capacity='..size..' maximum=128')
 return source
end
return L
