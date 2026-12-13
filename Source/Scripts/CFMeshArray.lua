-- Experimental startup-only material/model binding. No per-pile callbacks.
local U=require('CFUtil');local A=require('CFAssets')
local X={}
function X.install(world,system,R,material,palette)
 local meshCount
 for i=1,system.EmitterHandles:GetArrayNum()do local e=system.EmitterHandles[i].VersionedInstance.Emitter
  if U.valid(e)then for v=1,e.VersionData:GetArrayNum()do local r=e.VersionData[v].RendererProperties
   for j=1,r:GetArrayNum()do meshCount=meshCount or r[j].meshes:GetArrayNum();assert(meshCount==r[j].meshes:GetArrayNum())end
  end end
 end
 assert(meshCount,'Missing selected mesh lookup')
 local tags={};for tag,index in pairs(palette or R.billPalette(world))do assert(index<meshCount,'Full native palette exceeds mesh lookup');tags[index]=tag end
 local visual=A.load('/Game/Core/Objects/System/FL_Visual.FL_Visual_C'):GetCDO()
 local byIndex={};for _,d in ipairs(R.order)do assert(d.pileIndex<meshCount,'Mesh lookup too small');byIndex[d.pileIndex]=d end
 -- The visual function is hooked by CFVisuals. A reskinned USD10 returns a
 -- MID there; a MID cannot parent another MID and produces the checkerboard.
 -- Reuse the immutable material from the native Niagara bill renderer.
 local fallback=A.load('/Game/Art/Money/MI_MoneyBill_EUR20.MI_MoneyBill_EUR20')
 local dynamicClass=A.load('/Script/Engine.MaterialInstanceDynamic')
 assert(not fallback:IsA(dynamicClass),'Pile donor must be immutable')
 for i=0,meshCount-1 do
  local mesh=A.load('/Game/Art/Money/SM_CFB'..string.format('%06d',i)..'.SM_CFB'..string.format('%06d',i))
  assert(U.valid(mesh),'Missing experimental mesh '..i)
  local d=byIndex[i];local mat
  if d and not(d.collectible and d.native_existing)then mat=material(world,d,fallback,'Bill')
  else
   local tag=tags[i]
   mat=tag and visual['Get Desired Bill Material'](visual,false,false,false,U.tag(tag),world)or fallback
  end
  assert(U.valid(mat),'Missing mesh material at '..i)
  if d and not(d.collectible and d.native_existing)then assert(U.valid(mat.Parent)and not mat.Parent:IsA(dynamicClass),'Invalid dynamic pile parent at '..i)end
  A.retain(mat);mesh.StaticMaterials[1].MaterialInterface=mat;A.retain(mesh)
 end
 local seen={};local count=0;local emptyInner=0
 for i=1,system.EmitterHandles:GetArrayNum()do local handle=system.EmitterHandles[i];local e=handle.VersionedInstance.Emitter
  if U.valid(e)then for v=1,e.VersionData:GetArrayNum()do local list=e.VersionData[v].RendererProperties
   if handle.Name:ToString():lower():match('^insides')then assert(list:GetArrayNum()==0,'Insides renderer must be removed in the template');emptyInner=emptyInner+1 end
   for n=1,list:GetArrayNum()do local r=list[n];local address=r:GetAddress()
    if not seen[address]then
     seen[address]=true;assert(r:GetFName():ToString():match('^CF_MeshArray'),'Unexpected renderer')
     assert(r.meshes:GetArrayNum()==meshCount,'Wrong mesh array length')
     r.MeshIndexBinding.RootVariable.Name=FName('Particles.VisibilityTag')
     r.MeshIndexBinding.ParamMapVariable.Name=FName('Particles.VisibilityTag')
     r.MeshIndexBinding.DataSetName=FName('VisibilityTag')
     r.MeshIndexBinding.bBindingExistsOnSource=true
     r.MeshIndexBinding.bIsCachedParticleValue=true
     U.log('MESH_ARRAY_BINDING '..r:GetFName():ToString()..' index='..r.MeshIndexBinding.DataSetName:ToString()..' visibility='..tostring(r.RendererVisibilityTagBinding.bBindingExistsOnSource))
     A.retain(r);count=count+1
    end
   end
  end end
 end
 assert(count==2,'Expected exactly two bill renderers');assert(emptyInner==1,'Expected one renderer-free Insides emitter')
 U.log('MESH_ARRAY_READY billRenderers=2 storedRenderers=2 disabledLayer=Insides palette='..#R.order)
end
return X

