-- Hand accepted story quests to the game's native phone Messenger.
local U=require('CFUtil');local A=require('CFAssets');local H=require('UEHelpers')
local clients=require('CFDarknetClients')
local C={};local chats,pending,branches,replies={},{},{},{}
local dialogueClass='/Game/Core/Dialogue/BP_DialogueSubsystem.BP_DialogueSubsystem_C'

function C.add(pack,chapters)
 for _,chapter in ipairs(chapters)do
  if chapter.chat_asset then chats[chapter.tag]={pack=pack,chapter=chapter}end
  for _,route in ipairs(chapter.chat_routes or {})do branches[route.asset:lower()]=route end
 end
end

function C.enabled()return next(chats)~=nil end

local function softRef(k,path)
 return k:Conv_SoftObjPathToSoftObjRef(k:MakeSoftObjectPath(path))
end

local function sameGuid(left,right)
 return left.A~=nil and left.A==right.A and left.B==right.B and left.C==right.C and left.D==right.D
end

function C.installBranches()
 if not next(branches)then return end
 A.hook('/Script/CashCleanerSim.DialogueSubsystem:CommitPlayerCue',function(context,dialogueId,choiceIndex)
  local dialogue=U.unwrap(context)
  local ok,err=pcall(function()
   local id=U.unwrap(dialogueId)
   local choice=U.unwrap(choiceIndex)
   local k=H.GetKismetSystemLibrary()
   dialogue.ChartStates:ForEach(function(key,value)
    if not sameGuid(U.unwrap(key),id)then return end
    local state=U.unwrap(value)
    local path=k:Conv_SoftObjectReferenceToString(state.Chart):ToString():lower()
    local route=branches[path]
    local followUp=route and state.CueIndex==route.cue and route.replies[choice+1]
    if followUp and followUp~='' and dialogue:IsPendingForPlayerChoice(id)then
     local client=k:Conv_SoftObjectReferenceToString(dialogue:GetClientForDialogue(id)):ToString()
     replies[dialogue:GetAddress()]={id={A=id.A,B=id.B,C=id.C,D=id.D},path=followUp,client=client}
    end
    return true
   end)
  end)
  if not ok then U.log('Quest phone reply lookup failed: '..tostring(err))end
 end,function(context)
  local dialogue=U.unwrap(context)
  local address=dialogue:GetAddress()
  local reply=replies[address];replies[address]=nil
  if not reply then return end
  local ok,err=pcall(function()
   if dialogue:IsPendingForPlayerChoice(reply.id)then return end
   local k=H.GetKismetSystemLibrary()
   dialogue:StartDialogue(softRef(k,reply.path),softRef(k,reply.client))
  end)
  if not ok then U.log('Quest phone follow-up failed: '..tostring(err))end
 end)
end

local function findQuest(list,address)
 for i=1,list:GetArrayNum()do
  local q=U.unwrap(list[i])
  if U.valid(q) and q:GetAddress()==address then return q end
 end
end

function C.beforeStart(subsystem,quest,tag)
 local chat=chats[tag]
 if not chat then return end
 local address=quest:GetAddress()
 if findQuest(subsystem.AvailableQuests,address)then pending[subsystem:GetAddress()]={address=address,chat=chat}end
end

function C.afterStart(subsystem)
 local key=subsystem:GetAddress()
 local started=pending[key];pending[key]=nil
 if not started then return end
 local quest=findQuest(subsystem.ActiveQuests,started.address)
 if not quest then return end
 local chat=started.chat
 local ok,err=pcall(function()
  local world=subsystem:GetWorld()
  local library=A.load('/Script/Engine.Default__SubsystemBlueprintLibrary')
  local dialogue=library:GetWorldSubsystem(world,A.load(dialogueClass))
  assert(U.valid(dialogue),'Phone dialogue subsystem is unavailable')
  clients.bind(chat.pack,quest,world)
  local k=H.GetKismetSystemLibrary()
  dialogue:StartDialogue(softRef(k,chat.chapter.chat_asset),quest.Info.Client)
  U.log('Quest phone chat submitted: '..chat.chapter.reference)
 end)
 if not ok then U.log('Quest phone chat failed for '..chat.chapter.reference..': '..tostring(err))end
end

return C
