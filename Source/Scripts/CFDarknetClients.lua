-- One retained ClientData object per currency story chain.
local U=require('CFUtil');local A=require('CFAssets');local H=require('UEHelpers')
local C={};local clients,portraits={},{}
local donorPath='/Game/Core/Clients/DA_Client_SpickAndSteal.DA_Client_SpickAndSteal'

function C.bind(pack,quest,world)
 local profile=pack.story_quests.client
 if not profile then return end
 local k=H.GetKismetSystemLibrary()
 local client=clients[pack.id]
 if not U.valid(client)then
  local donor=A.load(donorPath)
  client=A.retain(StaticConstructObject(donor:GetClass(),donor:GetOuter(),FName('CFStoryClient_'..pack.id),1,0x40000000,false,false,donor))
  k:SetTextPropertyByName(client,FName('Name'),FText(profile.name))
  clients[pack.id]=client
 end
 if U.valid(world) and profile.portrait_asset and not portraits[pack.id]then
  local icon=A.texture(world,pack.root..'/'..profile.portrait_asset)
  client.Icon=k:Conv_ObjectToSoftObjectReference(icon)
  portraits[pack.id]=true
 end
 local info=quest.Info
 local previous=k:Conv_SoftObjectReferenceToObject(info.Client)
 if not U.valid(previous)or previous:GetAddress()~=client:GetAddress()then
  info.Client=k:Conv_ObjectToSoftObjectReference(client)
 end
end

return C
