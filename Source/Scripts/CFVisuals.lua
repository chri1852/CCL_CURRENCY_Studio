local U=require('CFUtil');local A=require('CFAssets');local R=require('CFRegistry')
local V={cache={}};local lib,packClass,stackClass;local resolving=0
-- Older UE4SS builds retain references to property-name strings (issue #1270).
-- Keep these keys alive for the life of the hooks instead of concatenating them.
local topFields={denomination='TopDenomination',rare='TopRare',material='TopMaterial',fake='TopFake'}
local bottomFields={denomination='BottomDenomination',rare='BottomRare',material='BottomMaterial',fake='BottomFake'}
local billFields={denomination='BillDenomination',rare='BillRare',material='TopMaterial',fake='BillFake'}
local packSides={topFields,bottomFields}
-- sRGB #F6EDBB converted to Unreal's linear color space.
local defaultTapeBase={R=0.9215818562772946,G=0.846873231509858,B=0.4969329950608704,A=1}
local function native(world,tag,mode,fake,rare)
 resolving=resolving+1
 local ok,result=pcall(function()
  if mode=='Bill'then return lib['Get Desired Bill Material'](lib,rare==true,fake,false,U.tag(tag),world)end
  return lib['Get Desired Pack Material'](lib,rare==true,fake,U.tag(tag),world)
 end)
 resolving=resolving-1;if not ok then error(result)end;return result
end
local function packParent(world,d,fake)
 return native(world,d.pack_tape_tag or(d.native_existing and d.tag)or'Object.Property.Denomination.USD.10','Pack',fake)
end
function V.material(world,d,mode,fake)
 local key=d.tag..'/'..mode..'/'..tostring(fake)..'/'..tostring(d.collectible==true)
 if U.valid(V.cache[key])then return V.cache[key]end
 local donor
 local donorTag=(mode=='Pack'and d.pack_tape_tag)or(d.native_existing and d.tag)or'Object.Property.Denomination.USD.10'
 donor=native(world,donorTag,mode,fake,d.collectible and d.native_existing)
 assert(U.valid(donor),'Missing currency material donor')
 local m=StaticFindObject('/Script/Engine.Default__KismetMaterialLibrary'):CreateDynamicMaterialInstance(world,donor,FName('CF_'..d.pack.code..'_'..d.index..'_'..mode..'_'..tostring(fake)),0)
 A.retain(m)
 m:SetTextureParameterValue(FName('Money BaseColor'),A.texture(world,d.pack.root..'/'..d.texture))
 if d.keep_native_uv and d.native_existing and not fake then
  if mode~='Bill'then m:SetTextureParameterValue(FName('MoneyFactoryMark'),V.material(world,d,'Bill',false):K2_GetTextureParameterValue(FName('MoneyFactoryMark')))end
 else m:SetTextureParameterValue(FName('MoneyFactoryMark'),A.texture(world,d.pack.root..'/'..(fake and d.pack.fake_uv or d.uv)))end
 if mode=='Pack'then
  m:SetVectorParameterValue(FName('TapeColorA'),d.pack_tape_base_color or defaultTapeBase)
  if d.pack_tape_color then m:SetVectorParameterValue(FName('TapeColorB'),d.pack_tape_color)end
 end
 V.cache[key]=m;return m
end
function V.applyPackTape(world,m,d)
 -- Native pack parents supply both the paper colour and denomination stripe.
 -- Use the same resolved colours for the Niagara pack-pile materials.
 local reference=V.material(world,d,'Pack',false)
 for _,name in ipairs({'TapeColorA','TapeColorB'})do m:SetVectorParameterValue(FName(name),reference:K2_GetVectorParameterValue(FName(name)))end
end
function V.updatePack(a)
 -- Mesh.CreateDynamicMaterialInstance reuses a MID supplied as its parent.
 -- Return a native immutable parent to BP_MoneyPack, then decorate its OWN MIDs.
 -- Otherwise native Mixed handling overwrites the shared palette cache.
 for _,fields in ipairs(packSides)do
  local denomination=a[fields.denomination]
  local tag=U.tagName(denomination)
  local rare=a[fields.rare]
  local d=R.variant(tag,rare)
  local m=a[fields.material]
  if d and U.valid(m)then
   m:SetTextureParameterValue(FName('Money BaseColor'),A.texture(a,d.pack.root..'/'..d.texture))
   local uv
   if d.keep_native_uv and d.native_existing and not a[fields.fake]then uv=V.material(a,d,'Bill',false):K2_GetTextureParameterValue(FName('MoneyFactoryMark'))
   else uv=A.texture(a,d.pack.root..'/'..(a[fields.fake]and d.pack.fake_uv or d.uv))end
   m:SetTextureParameterValue(FName('MoneyFactoryMark'),uv)
   -- Native Mixed handling owns the neutral tape. Custom colours apply only
   -- when the native pack says its contents are homogeneous.
   if not a.GameplayTags:HasTag(U.tag('Object.Property.Mixed'),false)then V.applyPackTape(a,m,d)end
  end
 end
end
function V.install()
 lib=A.load('/Game/Core/Objects/System/FL_Visual.FL_Visual_C'):GetCDO()
 packClass=A.load('/Game/Core/Objects/BP_MoneyPack.BP_MoneyPack_C')
 stackClass=A.load('/Game/Core/Objects/BP_MoneyStack.BP_MoneyStack_C')
 A.hook('/Game/Core/Objects/System/FL_Visual.FL_Visual_C:Get Desired Bill Material',function(_,rare,fake,mark,denom,w)
  if resolving>0 then return end
  local d=R.variant(U.tagName(denom),U.unwrap(rare))
  if d then return V.material(U.unwrap(w),d,'Bill',U.unwrap(fake))end
 end)
 A.hook('/Game/Core/Objects/System/FL_Visual.FL_Visual_C:Get Desired Pack Material',function(_,rare,fake,denom,w)
  if resolving>0 then return end
  local d=R.variant(U.tagName(denom),U.unwrap(rare))
  if d then
   local context=U.unwrap(w)
   if U.valid(context)and(context:IsA(packClass)or context:IsA(stackClass))then return packParent(context,d,U.unwrap(fake))end
   return V.material(context,d,'Pack',U.unwrap(fake))
  end
 end)
 A.hook('/Game/Core/Objects/BP_MoneyPack.BP_MoneyPack_C:UpdateMaterials',function(ctx)
  V.updatePack(U.unwrap(ctx))
 end)
 A.hook('/Game/Core/Objects/BP_MoneyStack.BP_MoneyStack_C:UpdateMaterials',function(ctx,separate)
  local a=U.unwrap(ctx)
  for _,side in ipairs(packSides)do
   local fields=side==topFields and not U.unwrap(separate) and billFields or side
   local d=R.variant(U.tagName(a[fields.denomination]),a[fields.rare])
   local m=a[fields.material]
   if d and U.valid(m)then
    local reference=V.material(a,d,'Bill',a[fields.fake])
    for _,name in ipairs({'Money BaseColor','MoneyFactoryMark'})do m:SetTextureParameterValue(FName(name),reference:K2_GetTextureParameterValue(FName(name)))end
   end
  end
 end)
end
return V
