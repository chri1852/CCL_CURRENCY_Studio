-- Experimental startup-only material/model binding. No per-pile callbacks.
local U=require('CFUtil');local A=require('CFAssets')
local X={}
function X.install(world,system,R,material)
 local root=debug.getinfo(1,'S').source:gsub('^@',''):gsub('\\','/'):match('^(.*)/Scripts/')
 local loader=loadfile(root..'/Scripts/CFMeshArrayConfig.lua')or loadfile(root..'/mesh-array-materials.lua')
 local spec=assert(loader,'Missing mesh-array configuration')()
 local meshCount=spec.mesh_count or 128
 local byIndex={};for _,d in ipairs(R.order)do assert(d.pileIndex<meshCount,'Mesh lookup too small');byIndex[d.pileIndex]=d end
 local fallback=A.load(spec.native[4]or spec.native[0]);assert(U.valid(fallback))
 for i=0,meshCount-1 do
  local mesh=A.load('/Game/Art/Money/SM_CFB'..string.format('%06d',i)..'.SM_CFB'..string.format('%06d',i))
  assert(U.valid(mesh),'Missing experimental mesh '..i)
  local d=byIndex[i];local mat
  if d and not(d.collectible and d.native_existing)then mat=material(world,d,fallback,'Bill')
  else mat=spec.native[i]and A.load(spec.native[i])or fallback end
  assert(U.valid(mat));mesh.StaticMaterials[1].MaterialInterface=mat;A.retain(mesh)
 end
 local seen={};local count=0
 for i=1,system.EmitterHandles:GetArrayNum()do local e=system.EmitterHandles[i].VersionedInstance.Emitter
  if U.valid(e)then for v=1,e.VersionData:GetArrayNum()do local list=e.VersionData[v].RendererProperties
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
 assert(count==3,'Expected three bill renderers');U.log('MESH_ARRAY_READY billRenderers=3 palette='..#R.order)
end
return X

