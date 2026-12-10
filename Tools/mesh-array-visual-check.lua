-- Native two-pile visual control, deliberately outside performance samples.
local H=require('UEHelpers');local U=require('CFUtil');local A=require('CFAssets');local R=require('CFRegistry')
local C={};local world,log,folder,k,g,pc,camera,started,shot;local piles={}
local center={X=500000,Y=500000,Z=100000}
local function command(s)k:ExecuteConsoleCommand(world,s,pc)end
function C.start(w,write,f)
 world,log,folder=w,write,f;k=H.GetKismetSystemLibrary();g=H.GetGameplayStatics();pc=g:GetPlayerController(world,0)
 assert(require('CFPiles').ready and #R.order==57)
 local pool=require('CFSpawn').pool(world)
 local bank=A.load('/Script/Engine.Default__SubsystemBlueprintLibrary'):GetWorldSubsystem(world,A.load('/Script/CashCleanerSim.InteractiveObjectBank'))
 for i,d in ipairs({R.order[1],R.order[#R.order]})do
  local pos={X=center.X+(i==1 and -60 or 60),Y=center.Y,Z=center.Z}
  local soft=k:Conv_ClassToSoftClassReference(A.load('/Game/Core/Objects/BP_MoneyPile.BP_MoneyPile_C'))
  local pile=pool:GetObject(soft,{},pos,{Pitch=0,Yaw=0,Roll=0},false);pile.CompositionComponent:ResetMaxInnerStatesCount()
  local generator=StaticConstructObject(A.load('/Script/CashCleanerSim.CompositionGenerator_Universal'),pile)
  generator:SetupObjects(k:Conv_ClassToSoftClassReference(A.load('/Game/Core/Objects/BP_MoneyBill.BP_MoneyBill_C')),{Min=400,Max=400})
  generator.Tags[1]={Selector=0,Count=1};generator.Tags[1].Tags.GameplayTags[1]=U.tag(d.tag)
  generator:Generate(pile.CompositionComponent,pool,bank)
  local id=pile:SerializeStateToBank();pile:ReturnToPool(0);pile=pool:GetObjectFromId(id,pos,{Pitch=0,Yaw=0,Roll=0},false)
  assert(pile.CompositionComponent.AtomicStatesCount==400)
  pile:SetFrozen(false);pile.Sphere:SetSimulatePhysics(false);pile.Sphere:SetEnableGravity(false);piles[i]=pile
  local nd=A.load('/Script/Niagara.Default__NiagaraDataInterfaceArrayFunctionLibrary')
  local arr=U.unwrap(nd:GetNiagaraArrayInt32(pile.Niagara,FName('denomination')))
  local index=require('CFPiles').palette[d.tag]
  for j=1,require('LineUtil').count(arr)do assert(U.unwrap(arr[j])==index,'Visual-control input index mismatch')end
  local P=require('CFPiles');local checks=0
  if package.loaded.CFPileLibrary then
   log('ACTUAL_PILE_SYSTEM '..pile.Niagara.Asset:GetFullName())
   assert(pile.Niagara.Asset:GetAddress()==P.systems.Bill:GetAddress(),'Actual pile did not inherit selected system')
   log('ACTUAL_PILE_SYSTEM '..pile.Niagara.Asset:GetFullName())
  end
  for n=1,P.systems.Bill.EmitterHandles:GetArrayNum()do local e=P.systems.Bill.EmitterHandles[n].VersionedInstance.Emitter
   if U.valid(e)then for v=1,e.VersionData:GetArrayNum()do local list=e.VersionData[v].RendererProperties
    for j=1,list:GetArrayNum()do local r=list[j]
     if r:GetFName():ToString():match('^CF_MeshArray')then
      local mat=r.meshes[index+1].Mesh.StaticMaterials[1].MaterialInterface
      assert(mat:K2_GetTextureParameterValue(FName('Money BaseColor')):GetAddress()==A.texture(world,d.pack.root..'/'..d.texture):GetAddress(),'Array material does not match denomination')
      checks=checks+1
     end
    end
   end end
  end
  log('VISUAL_CONTROL_MATERIAL_CHECKS '..checks)
  log('VISUAL_CONTROL_PILE '..i..' '..d.tag..' nativeIndex='..index..' count=400')
 end
 local view={X=center.X,Y=center.Y-240,Z=center.Z+240}
 local rotation={Pitch=-45,Yaw=90,Roll=0}
 camera=world:SpawnActor(A.load('/Script/Engine.CameraActor'),view,rotation);camera.CameraComponent.FieldOfView=35
 camera:K2_SetActorLocationAndRotation(view,rotation,false,{},true)
 local pawn=g:GetPlayerPawn(world,0);pawn.CharacterMovement:DisableMovement();pawn:SetActorEnableCollision(false);pawn:SetActorHiddenInGame(true)
 pc:SetViewTargetWithBlend(camera,0,0,0,false)
 for _,x in ipairs({-120,120})do
  local light=world:SpawnActor(A.load('/Script/Engine.PointLight'),{X=center.X+x,Y=center.Y-100,Z=center.Z+160},{Pitch=0,Yaw=0,Roll=0})
  light.PointLightComponent:SetIntensity(1500);light.PointLightComponent:SetAttenuationRadius(1000);light.PointLightComponent:SetCastShadows(false)
 end
 started=g:GetRealTimeSeconds(world)
end
function C.tick()
 local elapsed=g:GetRealTimeSeconds(world)-started
 if elapsed>=5 and not shot then
  local view={X=center.X,Y=center.Y-240,Z=center.Z+240};local rotation={Pitch=-45,Yaw=90,Roll=0}
  camera:K2_SetActorLocationAndRotation(view,rotation,false,{},true)
  pc:SetViewTargetWithBlend(camera,0,0,0,false)
  local rot=camera:K2_GetActorRotation();log('VISUAL_CAMERA '..rot.Pitch..','..rot.Yaw..','..rot.Roll)
  command('HighResShot 1 filename="'..folder..'/VisualPair.png"');shot=true
 elseif elapsed>=8 then log('MESH_ARRAY_VISUAL_CONTROL_CAPTURED');return true end
 return false
end
return C
