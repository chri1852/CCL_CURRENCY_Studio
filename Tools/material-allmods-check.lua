local A=require('CFAssets');local U=require('CFUtil');local R=require('CFRegistry');local H=require('UEHelpers')
local T={};local base;local paths={};local world,log,gameplay,pc,pawn,cameraClock,captured,folder
local function name(o)return U.valid(o)and tostring(o:GetFullName())or'<invalid>'end
function T.start(w,write,folder)
 world,log=w,write;T.folder=folder
 local visual=A.load('/Game/Core/Objects/System/FL_Visual.FL_Visual_C'):GetCDO()
 local hooked=visual['Get Desired Bill Material'](visual,false,false,false,U.tag('Object.Property.Denomination.USD.10'),world)
 log('DONOR_HOOKED '..name(hooked)..' parent='..name(hooked.Parent))
 local donor=A.load('/Game/Art/Money/MI_MoneyBill_EUR20.MI_MoneyBill_EUR20')
 log('DONOR_IMMUTABLE '..name(donor)..' parent='..name(donor.Parent))
 local P=require('CFPiles');local dynamic=A.load('/Script/Engine.MaterialInstanceDynamic')
 for _,d in ipairs({R.order[1],R.order[#R.order]})do
  local index=P.palette[d.tag];local s=P.systems.Bill;local e=s.EmitterHandles[1].VersionedInstance.Emitter
  local m=e.VersionData[1].RendererProperties[1].meshes[index+1].Mesh.StaticMaterials[1].MaterialInterface
  log('MATERIAL_PARENT '..d.tag..' '..name(m)..' parent='..name(m.Parent)..' parentIsDynamic='..tostring(U.valid(m.Parent)and m.Parent:IsA(dynamic)))
 end
 local validParents=0;local invalidParents=0
 for _,d in ipairs(R.order)do
  local index=P.palette[d.tag];local e=P.systems.Bill.EmitterHandles[1].VersionedInstance.Emitter
  local m=e.VersionData[1].RendererProperties[1].meshes[index+1].Mesh.StaticMaterials[1].MaterialInterface
  if U.valid(m.Parent)and not m.Parent:IsA(dynamic)then validParents=validParents+1 else invalidParents=invalidParents+1 end
 end
 log('ALL_AUTHORED_MATERIAL_PARENTS valid='..validParents..' invalid='..invalidParents)
 local project=assert(H.GetKismetSystemLibrary():GetCommandLine():ToString():match('%-CurrencyFrameworkProject="([^"]+)"'))
 gameplay=H.GetGameplayStatics();pc=gameplay:GetPlayerController(world,0)
 local eye=pc.PlayerCameraManager:GetCameraLocation();local aim=pc.PlayerCameraManager:GetCameraRotation()
 local yaw=math.rad(aim.Yaw);local pitch=math.rad(aim.Pitch)
 local center={X=eye.X+math.cos(yaw)*math.cos(pitch)*180,Y=eye.Y+math.sin(yaw)*math.cos(pitch)*180,Z=eye.Z+math.sin(pitch)*180}
 local f=assert(io.open(project..'/Tools/mesh-array-visual-check.lua'));local code=f:read('*a');f:close()
 code=code:gsub('local center={X=500000,Y=500000,Z=100000}',string.format('local center={X=%.12f,Y=%.12f,Z=%.12f}',center.X,center.Y,center.Z))
 code=code:gsub('{R.order%[1%],R.order%[#R.order%]}',"{R.variant('Object.Property.Denomination.USD.10',false),R.order[1],R.order[#R.order]}")
 local original='local pos={X=center.X+(i==1 and -60 or 60),Y=center.Y,Z=center.Z}'
 local replacement=string.format('local pos={X=center.X+(i-2)*55*%.12f,Y=center.Y+(i-2)*55*%.12f,Z=center.Z}',-math.sin(yaw),math.cos(yaw))
 local begin,finish=assert(code:find(original,1,true));code=code:sub(1,begin-1)..replacement..code:sub(finish+1)
 code=code:gsub('piles%[i%]=pile','piles[i]=pile;_G.CFMaterialTestPiles=piles')
 base=assert(load(code,'@material-real-view.lua'))();base.start(world,log,folder)
 -- Lock exposure and soften the two test lights: artwork must be legible,
 -- rather than accepting overexposed white silhouettes as proof of textures.
 local k=H.GetKismetSystemLibrary();gameplay=H.GetGameplayStatics();pc=gameplay:GetPlayerController(world,0);pawn=gameplay:GetPlayerPawn(world,0)
 pc:SetIgnoreLookInput(true);pc:SetIgnoreMoveInput(true)
 T.aim={Pitch=-45,Yaw=-140,Roll=0};pc:SetControlRotation(T.aim)
 for _,cmd in ipairs({'r.EyeAdaptationQuality 0','r.DefaultFeature.AutoExposure 0','r.ExposureOffset 0'})do k:ExecuteConsoleCommand(world,cmd,pc)end
 log('REAL_VIEW_PILES_CENTER '..center.X..','..center.Y..','..center.Z)
 cameraClock=gameplay:GetRealTimeSeconds(world)
end
function T.tick()
 -- Use the real player view too: installed camera mods may override an external
 -- camera actor. Reposition only the isolated test pawn, never the real save.
 pc:SetViewTargetWithBlend(pawn,0,0,0,false)
 pc:SetControlRotation(T.aim)
 local elapsed=gameplay:GetRealTimeSeconds(world)-cameraClock
 if elapsed>=12 and not T.positioned then
  local eye=pc.PlayerCameraManager:GetCameraLocation();local aim=pc.PlayerCameraManager:GetCameraRotation()
  local yaw=math.rad(aim.Yaw);local pitch=math.rad(aim.Pitch)
  for i,pile in ipairs(assert(_G.CFMaterialTestPiles))do
   local side=(i-2)*42
   local position={X=eye.X+math.cos(yaw)*math.cos(pitch)*110-math.sin(yaw)*side,Y=eye.Y+math.sin(yaw)*math.cos(pitch)*110+math.cos(yaw)*side,Z=eye.Z+math.sin(pitch)*110}
   pile:K2_SetActorLocationAndRotation(position,{Pitch=0,Yaw=0,Roll=0},false,{},true);pile.Niagara:ReinitializeSystem()
   log('POSITIONED_CONTROL_PILE '..i..' '..position.X..','..position.Y..','..position.Z)
  end
  T.positioned=true
 end
 if elapsed>=12.5 and not captured then
  local loc=pc.PlayerCameraManager:GetCameraLocation();local rot=pc.PlayerCameraManager:GetCameraRotation()
  log('ACTUAL_CAMERA '..loc.X..','..loc.Y..','..loc.Z..' rotation='..rot.Pitch..','..rot.Yaw)
  H.GetKismetSystemLibrary():ExecuteConsoleCommand(world,'HighResShot 1 filename="'..T.folder..'/VisualPair.png"',pc);captured=true
 elseif elapsed>=14 then log('MESH_MATERIAL_VISUAL_CAPTURED');return true end
 return false
end
return T
