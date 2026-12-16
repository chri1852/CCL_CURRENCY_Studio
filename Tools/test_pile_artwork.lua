-- Run from the repository root with Lua. Renderers and materials are mocked.
local function array(rows)
 function rows:GetArrayNum()return #self end
 function rows:Add(value)self[#self+1]=value end
 return rows
end
local function name(text)return {ToString=function()return text end}end
local function material(asset)
 return {GetFName=function()return name(asset)end,GetFullName=function()return asset end}
end
local function renderer(visibility,asset,meshOnly)
 local donor=material(asset)
 return {
  MaterialParameters={TextureParameters=array({}),VectorParameters=array({}),AttributeBindings=array({{
   MaterialParameterName=name('Dirtiness'),
   NiagaraVariable={Name=name(visibility<10000 and 'User.Dirtiness' or 'CORRUPT_BAKED_NAME'),TypeDefHandle=17},
   ResolvedNiagaraVariable={Name=name(visibility<10000 and 'User.Dirtiness' or 'CORRUPT_BAKED_NAME'),TypeDefHandle=17},
   NiagaraChildVariable={Name=name('None'),TypeDefHandle=0},
  }})},
  RendererVisibility=visibility,
  GetAddress=function(self)return self end,
  GetClass=function()return {GetFName=function()return name('NiagaraMeshRendererProperties')end}end,
  OverrideMaterials=array(meshOnly and {} or {{ExplicitMat=donor}}),
  meshes=array({{Mesh={StaticMaterials=array({{MaterialInterface=donor}})}}})
 }
end
local function system(renderers)
 return {EmitterHandles=array({{VersionedInstance={Emitter={VersionData=array({
  {RendererProperties=array(renderers)}
 })}}}})}
end
local prefix='Object.Property.Denomination.USD.'
local packStock=renderer(1,'MI_MoneyPack_USD10')
local dryerStock=renderer(1,'MI_MoneyBill_USD10',true)
local replacedStock=renderer(2,'MI_MoneyPack_USD20')
local addon=renderer(10001,'MI_MoneyPack_USD10')
local reskin=renderer(10002,'MI_MoneyPack_USD20')
local systems={Pack=system({packStock,replacedStock,addon,reskin}),Dryer=system({dryerStock})}
local palette={[prefix..'1']=1,[prefix..'10']=3,[prefix..'20']=4}
local pileMaterial={
 SetTextureParameterValue=function(self,key,value)self[key]=value end
}
FName=function(value)return value end
StaticFindObject=function()
 return {CreateDynamicMaterialInstance=function()return setmetatable({}, {__index=pileMaterial})end}
end
package.loaded.CFUtil={valid=function(value)return value~=nil end,log=function()end}
package.loaded.CFAssets={retain=function()end,texture=function(_,path)return path end}
package.loaded.CFRegistry={order={
 {tag=prefix..'1',index=0,texture='one.png',uv='uv.png',pack={code='USD',root='pack'}},
 {tag=prefix..'20',index=1,texture='twenty.png',uv='uv.png',native_existing=true,pack={code='USD',root='pack'}}
}}
package.loaded.CFVisuals={applyPackTape=function()end,material=function(_,d)return {K2_GetTextureParameterValue=function(_,name)return d.pack.root..'/'..(name=='Money BaseColor'and d.texture or d.uv)end,K2_GetVectorParameterValue=function()return {R=1,G=1,B=1,A=1}end}end}
package.loaded.CFMeshArray={install=function(_,_,_,_,snapshot)assert(snapshot==palette)end}
package.loaded.CFPileLibrary={select=function(mode,snapshot)
 assert(snapshot==palette)
 return systems[mode]
end}
-- The dryer also has a reserve renderer for the custom note.
table.insert(systems.Dryer.EmitterHandles[1].VersionedInstance.Emitter.VersionData[1].RendererProperties,
             renderer(10001,'MI_MoneyBill_USD10'))
assert(loadfile('Source/Scripts/CFPiles.lua'))().install({},palette)
assert(packStock.RendererVisibility==3 and dryerStock.RendererVisibility==3)
assert(replacedStock.RendererVisibility>=20000 and reskin.RendererVisibility==4)
assert(addon.RendererVisibility==1 and addon.MaterialParameters.TextureParameters[1].Texture=='pack/one.png')
assert(addon.OverrideMaterials[1].ExplicitMat:GetFullName()=='MI_MoneyPack_USD10','Keep native immutable donor for Niagara-owned MIDs')
assert(#addon.MaterialParameters.VectorParameters==2)
print('PILE_ARTWORK_PASS stock USD10 and authored USD1 map to separate visibility slots')

assert(addon.MaterialParameters.AttributeBindings[1].NiagaraVariable.Name:ToString()=='User.Dirtiness')
assert(addon.MaterialParameters.AttributeBindings[1].NiagaraVariable.TypeDefHandle==17)
print('PACK_PILE_BINDINGS_PASS restored native name and type handle')
