local U=require('CFUtil');local A=require('CFAssets');local R=require('CFRegistry')
local P={systems={},renderers={},suppressed=0};local materialCache={}
local function material(world,d,donor,mode)
 local key=donor:GetFullName()..'/'..d.tag..'/'..mode
 if U.valid(materialCache[key])then return materialCache[key]end
 local m=StaticFindObject('/Script/Engine.Default__KismetMaterialLibrary'):CreateDynamicMaterialInstance(world,donor,FName('CFPile_'..d.pack.code..'_'..d.index..'_'..mode),0)
 A.retain(m)
 m:SetTextureParameterValue(FName('Money BaseColor'),A.texture(world,d.pack.root..'/'..d.texture))
 local uv=d.keep_native_uv and d.native_existing and require('CFVisuals').material(world,d,'Bill',false):K2_GetTextureParameterValue(FName('MoneyFactoryMark'))or A.texture(world,d.pack.root..'/'..d.uv)
 m:SetTextureParameterValue(FName('MoneyFactoryMark'),uv)
 if mode=='Pack'then require('CFVisuals').applyPackTape(world,m,d)end
 materialCache[key]=m;return m
end
local function extend(world,path,mode)
 local system=require('CFPileLibrary').select(mode,P.palette);local count=0;local visited={}
 if mode=='Bill'then
  require('CFMeshArray').install(world,system,R,material);P.systems[mode]=system;return
 end
 for i=1,system.EmitterHandles:GetArrayNum()do
  local emitter=system.EmitterHandles[i].VersionedInstance.Emitter
  if U.valid(emitter)then
   for v=1,emitter.VersionData:GetArrayNum()do
    local renderers=emitter.VersionData[v].RendererProperties
    for j=1,renderers:GetArrayNum()do
     local renderer=renderers[j]
     local address=renderer:GetAddress()
     if not visited[address]then
     visited[address]=true
     local slot=renderer.RendererVisibility-10000
     local d=R.order[slot]
     -- A rare-only stock reskin must leave the native ordinary pile renderer
     -- intact. Native pile palettes are per denomination, not per rarity.
     if d and d.collectible and d.native_existing then d=nil end
     local mesh=renderer:GetClass():GetFName():ToString()=='NiagaraMeshRendererProperties'
     if mesh and slot<=0 and P.replaced[renderer.RendererVisibility]then
      -- A stock reskin shares its native tag/index. Only its decorated renderer
      -- may draw; leaving the original enabled renders the same bills twice.
      -- Leave renderer topology/enabled flags intact: this cooked system's
      -- compiled layout assumes them. An unused visibility ID suppresses only
      -- this donor draw, also avoiding collisions with baked New Banknotes slots.
      renderer.RendererVisibility=20000+renderer.RendererVisibility;P.suppressed=P.suppressed+1
     end
     if d and mesh then
      renderer.RendererVisibility=d.pileIndex
      A.retain(renderer)
      for slot=1,renderer.OverrideMaterials:GetArrayNum()do
       local donor=renderer.OverrideMaterials[slot].ExplicitMat
       assert(U.valid(donor),'Pile renderer has no material donor')
       renderer.OverrideMaterials[slot].ExplicitMat=material(world,d,donor,mode)
      end
      count=count+1
      P.renderers[#P.renderers+1]={renderer=renderer,denomination=d,mode=mode,system=system}
     end
     end
    end
   end
  end
 end
 assert(count>0 or P.activeCount==0,'No extendable Niagara pile renderers: '..path)
 P.systems[mode]=system;U.log('Extended '..mode..' pile: '..count..' Niagara renderers')
end
function P.install(world,capturedPalette)
 -- Resolve the game's actual bill palette once. Native CollectTagIndices then
 -- handles an entire pile in C++, instead of marshalling every bill through Lua
 -- again on each removal/top-up. Machine/UI denomination indices stay separate.
 local seen=0;local palette=capturedPalette or R.billPalette(world);P.replaced={};P.palette=palette;P.activeCount=0
 for _,d in ipairs(R.order)do
  local index=assert(palette[d.tag],'Custom bill missing from native palette: '..d.tag)
  d.pileIndex=index
  if not(d.collectible and d.native_existing)then P.replaced[index]=true;P.activeCount=P.activeCount+1 end
  seen=seen+1
 end
 extend(world,'/Game/Art/FX/NS_MoneyPile.NS_MoneyPile','Bill')
 extend(world,'/Game/Art/FX/NS_MoneyPacksPile.NS_MoneyPacksPile','Pack')
 extend(world,'/Game/Art/FX/NS_MoneyDryer.NS_MoneyDryer','Dryer')
 P.ready=true;U.log('Native pile palette: '..seen..' denominations; conflicting donor renderers remapped: '..P.suppressed)
end
return P
