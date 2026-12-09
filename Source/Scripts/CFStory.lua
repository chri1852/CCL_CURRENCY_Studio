-- Finite authored chains backed by real cooked QuestPreset assets.
local U=require('CFUtil');local A=require('CFAssets');local R=require('CFRegistry');local H=require('UEHelpers')
local clients=require('CFDarknetClients')
local phone=require('CFQuestChat')
local S={chains={},ready=false,references={},byReference={},presets={}};local busy=false
local function each(array,fn)for i=1,array:GetArrayNum()do fn(U.unwrap(array[i]))end end
local function reference(info)return info.Description:ToString():match('Contract reference: ([%w_%-]+)%.')end
local function savedTag(info)
 local found;each(info.GameplayTags.GameplayTags,function(tag)local name=U.tagName(tag);if S.references[name]then found=name end end);return found
end
function S.owned(q)return savedTag(q.Info)~=nil end
function S.title(info)
 local tag=savedTag(info);local preset=tag and S.presets[tag]
 return preset and preset.questTemplate.Info.Name
end
function S.status(subsystem,tag)
 local ref=assert(S.references[tag]);local found
 for _,array in ipairs({subsystem.ActiveQuests,subsystem.AvailableQuests})do
  each(array,function(q)if U.valid(q)and savedTag(q.Info)==tag then found=q end end)
 end
 if found then return 'existing',found end
 local finished=false;subsystem.FinishedQuests:ForEach(function(_,v)if savedTag(U.unwrap(v).QuestInfo)==tag then finished=true end end)
 return finished and'finished'or'missing'
end
local function generator(q,d,count,wet,mark,contaminant)
 local g=A.retain(StaticConstructObject(A.load('/Script/CashCleanerSim.CompositionGenerator_Universal'),q))
 g:SetupObjects(H.GetKismetSystemLibrary():Conv_ClassToSoftClassReference(A.load('/Game/Core/Objects/BP_MoneyBill.BP_MoneyBill_C')),{Min=count,Max=count})
 g.Tags[1]={Selector=0,Count=1};g.Tags[1].Tags.GameplayTags[1]=U.tag(d.tag)
 if mark then g.Tags[2]={Selector=0,Count=1};g.Tags[2].Tags.GameplayTags[1]=U.tag(mark)end
 if wet then g.Modifiers:Add(U.tag('Object.Modifier.Wet'),{Min=1,Max=1});g.Modifiers:Add(U.tag('Object.Modifier.Dirty'),{Min=.5,Max=.5})end
 if contaminant and contaminant~=''then g.Modifiers:Add(U.tag(contaminant),{Min=1,Max=1})end
 return g
end
local function groupedGenerator(q,chapter,group)
 local children={}
 for _,entry in ipairs(group.entries)do children[#children+1]=generator(q,assert(R.denominations[entry.denomination]),entry.count,chapter.wet,entry.mark,chapter.contaminant)end
 -- Old Studio plans called this group "pile". Native story quests put these
 -- loose bill generators directly in the outer container, never in MoneyPile.
 if group.form=='bills'or group.form=='pile'then return children end
 assert(group.form=='pack','Unknown story shipment form')
 local g=StaticConstructObject(A.load('/Script/CashCleanerSim.CompositionGenerator_Universal'),q)
 g:SetupObjects(H.GetKismetSystemLibrary():Conv_ClassToSoftClassReference(A.load('/Game/Core/Objects/BP_MoneyPack.BP_MoneyPack_C')),{Min=group.count,Max=group.count})
 g:SetupComposition(children,true)
 return{g}
end
local function configureObjective(o,p,chapter,goal)
 o.DesiredMoneyCurrency.TagName=FName(p.tag);o.DesiredMoneyValueV2.Value=goal.value;o.DesiredMoneyValueV2.SubValue=goal.sub_value or 0
 o.ValidationRules:Empty();o.ValidationRules[1]=FName(goal.rule)
 -- Both stock rules explicitly require MoneyBill and reject every coin.
 if chapter.kind~='coins'then o.ValidationRules[o.ValidationRules:GetArrayNum()+1]=FName('money-clean-dry')end
 if chapter.container_rule then
  o.ValidationRules[o.ValidationRules:GetArrayNum()+1]=FName(chapter.container_rule)
  if chapter.kind~='coins'then o.ValidationRules[o.ValidationRules:GetArrayNum()+1]=FName('no-fake')end
 end
 local special=({no_marked='no-mark',no_goo='no-chemical-stained',no_ink='not-ink-stained'})[chapter.kind]
 if special then o.ValidationRules[o.ValidationRules:GetArrayNum()+1]=FName(special)end
 if chapter.trash then o.ValidationRules[o.ValidationRules:GetArrayNum()+1]=FName('no-trash')end
 o.bCustomDescriptionSet=false;o.bConsumeObjects=true;o.bCustomZoneTagSet=false;o.ActivationRule=0
end
local function configure(p,chapter)
 local loader=H.GetKismetSystemLibrary()
 local preset=A.retain(loader:LoadAsset_Blocking(loader:Conv_SoftObjPathToSoftObjRef(loader:MakeSoftObjectPath(chapter.asset))));local q=preset.questTemplate
 assert(U.valid(q)and q.Objectives:GetArrayNum()==1,'Invalid native story preset')
 clients.bind(p,q)
 local text=A.load('/Script/Engine.Default__KismetTextLibrary');local k=H.GetKismetSystemLibrary()
 q.Info.Difficulty=chapter.difficulty;q.Info.bReputationLevelRequirementSet=chapter.reputation_level_required~=false;q.Info.ReputationLevelRequirement=chapter.reputation_level
 q.Info.bLimitedAvailability=false;q.Info.bLimitedTime=false;q.Info.StartingObjectsDeliveryDuration=0;q.Info.bCustomRewardsDescriptionSet=false
 q.StartActions:Empty();q.FinishActions:Empty();q.Info.FinishDialogues:Empty()
 q.Info.StartingObjects:Empty();local outer=chapter.delivery_container or'BP_MoneyBag'
 if chapter.generation~='native'then
 q.Info.StartingObjects[1]={objectClass=k:Conv_ClassToSoftClassReference(A.load('/Game/Core/Objects/'..outer..'.'..outer..'_C')),ObjectsCount={Min=1,Max=1},bShuffleComposition=true}
 local request=q.Info.StartingObjects[1];local index=0
 if chapter.shipment then
  for _,group in ipairs(chapter.shipment)do for _,g in ipairs(groupedGenerator(q,chapter,group))do index=index+1;request.CompositionGenerators[index]=g end end
 elseif chapter.primary then
  for _,group in ipairs({chapter.primary,chapter.extra,chapter.noise})do for _,entry in ipairs(group)do
   index=index+1;request.CompositionGenerators[index]=generator(q,assert(R.denominations[entry.denomination]),entry.count,chapter.wet,entry.mark)
  end end
 else request.CompositionGenerators[1]=generator(q,assert(R.denominations[chapter.denomination]),chapter.bill_count,chapter.wet)end
 end
 local template=U.unwrap(q.Objectives[1])
 if chapter.objectives then
  for i,goal in ipairs(chapter.objectives)do
   local objective=template
   if i>1 then
    objective=StaticConstructObject(template:GetClass(),q,FName('CFDenominationObjective_'..i),0,0,false,false,template)
    assert(U.valid(objective),'Could not create denomination objective')
    q.Objectives[i]=objective
   end
   configureObjective(objective,p,chapter,goal)
  end
 else
  configureObjective(template,p,chapter,chapter)
 end
 q.GlobalSuccessCondition=3;q.GlobalSuccessConditionMinimum=0;q.GlobalFailCondition=1
 each(q.Info.Rewards,function(reward)
  if reward:IsA(A.load('/Script/CashCleanerSim.QuestReward_CryptoCurrency'))then reward.CryptoCurrency=chapter.crypto end
  if reward:IsA(A.load('/Script/CashCleanerSim.QuestReward_Reputation'))then reward.Reputation=chapter.reputation end
 end)
 q.Info.FailurePenalty:Empty();q.Info.CancelFee:Empty()
 return preset
end
function S.prepare(subsystem)
 for _,chain in ipairs(S.chains)do for _,chapter in ipairs(chain.chapters)do
  local preset=assert(S.presets[chapter.tag]);subsystem.QuestPresetsMap:Add(U.tag(chapter.tag),preset)
 end end
end
function S.create(world,subsystem,p,chapter)
 S.prepare(subsystem)
 -- RegisterQuest stores the instance in native UPROPERTY arrays. Rooting every
 -- temporary/completed instance forever prevents normal teardown and reuse.
 local q=S.presets[chapter.tag]:ConstructQuest(subsystem,FName('CFStory_'..p.id..'_'..chapter.chapter),true)
 assert(U.valid(q)and q:IsInitialized(),'Native story construction failed')
 clients.bind(p,q,world)
 if chapter.generation=='native'then require('CFStoryNative').generate(world,q,p,chapter)end
 U.log('Native story constructed: '..chapter.reference)
 subsystem:RegisterQuest(q);assert(S.status(subsystem,chapter.tag)=='existing','Native story registration failed')
 U.log('Story available: '..chapter.reference);return q
end
function S.repairShipment(q)
 -- Available quests may have saved the old one-pile wrapper in their Info.
 -- Flatten only that known wrapper; preserve the same generator UObjects,
 -- counts, modifiers, container and objective/progress. No FText is copied.
 local k=H.GetKismetSystemLibrary();local universal=A.load('/Script/CashCleanerSim.CompositionGenerator_Universal')
 each(q.Info.StartingObjects,function(request)
  local generators={};local changed=false
  local function append(g)
   if U.valid(g)and g:IsA(universal)and k:Conv_SoftClassReferenceToString(g.objectClass):ToString()=='/Game/Core/Objects/BP_MoneyPile.BP_MoneyPile_C'and g.ObjectsCount.Min==1 and g.ObjectsCount.Max==1 then
    changed=true;each(g.CompositionGenerators,append)
   else generators[#generators+1]=g end
  end
  each(request.CompositionGenerators,append)
  if changed then
   request.CompositionGenerators:Empty()
   for i,g in ipairs(generators)do request.CompositionGenerators[i]=g end
   request.bShuffleComposition=true
   U.log('Removed legacy MoneyPile wrapper from saved story shipment')
  end
 end)
end
local function brokenShipment(q)
 if q.Info.StartingObjects:GetArrayNum()==0 then return true end
 local broken=false
 local function inspect(g)
  if not U.valid(g)then broken=true;return end
  if g:IsA(A.load('/Script/CashCleanerSim.CompositionGenerator_Universal'))then each(g.CompositionGenerators,inspect)end
 end
 each(q.Info.StartingObjects,function(request)
  if request.CompositionGenerators:GetArrayNum()==0 then broken=true end
  each(request.CompositionGenerators,inspect)
 end)
 return broken
end
function S.restoreShipment(world,q)
 -- Only unaccepted offers can be repaired automatically. Never reissue money
 -- for active/completed quests whose delivery has already happened.
 if not U.valid(q)or q:GetState()~=0 or not brokenShipment(q)then return false end
 local tag=savedTag(q.Info);if not tag then return false end
 for _,chain in ipairs(S.chains)do for _,chapter in ipairs(chain.chapters)do if chapter.tag==tag then
  if chapter.generation~='native'then return false end
  local c={};for key,value in pairs(chapter)do c[key]=value end
  local objective=q.Objectives[1]
  assert(U.tagName(objective.DesiredMoneyCurrency)==chain.pack.tag,'Saved story currency changed')
  if q.Objectives:GetArrayNum()>1 or (c.objectives and #c.objectives==1)then
   -- Recover the saved objective amounts, even if the author changed the chapter.
   c.value=0;c.denomination='';c.objectives={};c.primary={};c.extra={}
   local rules=require('CFQuests').rules
   each(q.Objectives,function(o)
    each(o.ValidationRules,function(name)
     local rule=rules[U.name(name):lower()]
     if rule and rule.p==chain.pack and rule.d then
      local amount=o.DesiredMoneyValueV2.Value;local face=rule.d.value
      if #c.objectives==0 then
       c.kind=rule.kind=='packs'and'packs'or(c.kind=='packs'and'sort'or c.kind)
       c.plastic_block=rule.kind=='blocks'
       c.rule=require('CFQuests').ruleName(chain.pack,rule.kind)
      end
      c.value=c.value+amount
      c.objectives[#c.objectives+1]={value=amount,denomination=rule.d.tag}
      c.primary[#c.primary+1]={denomination=rule.d.tag,value=face,count=amount/face}
     end
    end)
   end)
   if #c.objectives~=q.Objectives:GetArrayNum()then return false end
  else
   c.objectives=nil
   c.value=objective.DesiredMoneyValueV2.Value;c.sub_value=objective.DesiredMoneyValueV2.SubValue;c.denomination=''
  each(objective.ValidationRules,function(name)
   local rule=require('CFQuests').rules[U.name(name):lower()]
   if rule and rule.p==chain.pack then
    c.rule=U.name(name);c.denomination=rule.d and rule.d.tag or''
    if rule.kind=='packs'then c.kind='packs'elseif rule.kind=='blocks'then c.plastic_block=true end
   end
  end)
  end
  if q.Info.StartingObjects:GetArrayNum()>0 then
   local path=H.GetKismetSystemLibrary():Conv_SoftClassReferenceToString(q.Info.StartingObjects[1].objectClass):ToString()
   c.delivery_container=path:match('/(BP_[%w_]+)%.')or c.delivery_container
  end
  require('CFStoryNative').generate(world,q,chain.pack,c)
  U.log('Restored saved story shipment without changing quest/progress: '..chapter.reference)
  return true
 end end end
 return false
end
function S.reconcile(world)
 if busy or #S.chains==0 then return end
 local subs=A.load('/Script/Engine.Default__SubsystemBlueprintLibrary');local quests=subs:GetWorldSubsystem(world,A.load('/Script/CashCleanerSim.QuestSubsystem'))
 local player=H.GetGameplayStatics():GetPlayerController(world,0)
 if not U.valid(quests)or not U.valid(player)or not U.valid(player.PlayerState)or not U.valid(player.Pawn)then return end
 busy=true;local ok,err=xpcall(function()
  local states={};quests.FinishedQuests:ForEach(function(_,v)local tag=savedTag(U.unwrap(v).QuestInfo);if tag then states[tag]='finished'end end)
  for _,array in ipairs({quests.ActiveQuests,quests.AvailableQuests})do each(array,function(q)if U.valid(q)then local tag=savedTag(q.Info);if tag then
   states[tag]='existing';S.repairShipment(q);S.restoreShipment(world,q)
   -- Repair old saved pack contracts without replacing the quest or progress.
   for _,chain in ipairs(S.chains)do for _,chapter in ipairs(chain.chapters)do if chapter.tag==tag then
    clients.bind(chain.pack,q,world)
    q.Info.bReputationLevelRequirementSet=chapter.reputation_level_required~=false
    q.Info.ReputationLevelRequirement=chapter.reputation_level
    local objective=q.Objectives[1];local rules=objective.ValidationRules
    local kept={};local obsolete=false
    for i=1,rules:GetArrayNum()do
     if U.name(rules[i]):lower()=='packs'then obsolete=true else kept[#kept+1]=FName(U.name(rules[i]))end
    end
    -- Existing quests keep their original amount, denomination and container.
    -- Only remove the old contradictory USD shorthand; never rewrite progress.
    if obsolete then objective:SetValidationRules(kept)
    end
   end end end
  end end end)end
  for _,chain in ipairs(S.chains)do for _,chapter in ipairs(chain.chapters)do
   local state=states[chapter.tag]or'missing'
   if state~='finished'then if state=='missing'and(chapter.reputation_level_required==false or player.PlayerState.ReputationLevel>=chapter.reputation_level)then S.create(world,quests,chain.pack,chapter)end;break end
  end end
 end,debug.traceback);busy=false;if not ok then error(err)end
end
function S.install()
 for _,p in ipairs(R.packs)do if p.story_quests and p.story_quests.enabled then
  local chapters=assert(loadfile(p.root..'/story.lua'))();assert(#chapters==p.story_quests.count and #chapters<=100)
  phone.add(p,chapters)
  for _,chapter in ipairs(chapters)do
   S.references[chapter.tag]=chapter.reference;S.byReference[chapter.reference]=chapter.tag;S.presets[chapter.tag]=configure(p,chapter)
  end
  S.chains[#S.chains+1]={pack=p,chapters=chapters}
 end end
 S.ready=true
 if #S.chains>0 then
  phone.installBranches()
  -- StartQuest is a native function: repair before it consumes a saved offer.
  -- This also covers immediate acceptance before the periodic reconcile/UI.
  local start='/Script/CashCleanerSim.QuestSubsystem:StartQuest'
  local function beforeStart(context,id)
   local subsystem=U.unwrap(context);local q=subsystem:FindQuestById(U.unwrap(id))
   if U.valid(q)and S.owned(q)then
    S.restoreShipment(subsystem:GetWorld(),q)
    phone.beforeStart(subsystem,q,savedTag(q.Info))
   end
  end
  if phone.enabled()then
   -- The native post hook exposes the result, so use the quest tracked in pre.
   A.hook(start,beforeStart,function(context)
    phone.afterStart(U.unwrap(context))
   end)
  else
   A.hook(start,beforeStart)
  end
  local pin='/Game/Core/UI/Smartphone/Applications/DarkNET/W_DarkNET_LocationPin.W_DarkNET_LocationPin_C'
  A.load(pin)
  A.hook(pin..':UpdateState',function(context)
   local widget=U.unwrap(context)
   local subsystem=A.load('/Script/Engine.Default__SubsystemBlueprintLibrary'):GetWorldSubsystem(widget,A.load('/Script/CashCleanerSim.QuestSubsystem'))
   if not U.valid(subsystem)then return end
   local q=subsystem:FindQuestById(widget.QuestId)
   if U.valid(q)and S.owned(q)and U.valid(widget.Goal_RichText)then
    -- Use the widget's native FText copy; assigning a borrowed FText out-param
    -- through UE4SS can corrupt ownership during map unload.
    if q.Objectives:GetArrayNum()>1 then
     local lines={}
     local rules=require('CFQuests').rules
     each(q.Objectives,function(o)
      each(o.ValidationRules,function(name)
       local rule=rules[U.name(name):lower()]
       if rule and rule.d then
        lines[#lines+1]=tostring(o.DesiredMoneyValueV2.Value)..' '..rule.p.code..' in '..tostring(rule.d.value)..'s'
       end
      end)
     end)
     if #lines>0 then widget.Goal_RichText:SetText(FText(table.concat(lines,'; ')));return end
    end
    widget.Goal_RichText:SetText(q.Objectives[1]:GetGoalDescription(U.tag('Quest.Objective.Format.DarkNET')))
   end
  end)
  local hud='/Game/Core/UI/HUD/Quests/W_HUDQuest.W_HUDQuest_C'
  A.load(hud)
  A.hook(hud..':Setup',function(context)
   local widget=U.unwrap(context);local title=S.title(widget.QuestInfo)
   if title and U.valid(widget.QuestName)then widget.QuestName:SetText(title)end
  end)
  local details='/Game/Core/UI/Smartphone/Applications/DarkNET/W_DarkNET_QuestDetails.W_DarkNET_QuestDetails_C'
  A.load(details)
  A.hook(details..':Setup',function(context,id)
   local widget=U.unwrap(context)
   local subsystem=A.load('/Script/Engine.Default__SubsystemBlueprintLibrary'):GetWorldSubsystem(widget,A.load('/Script/CashCleanerSim.QuestSubsystem'))
   if not U.valid(subsystem)then return end
   local q=subsystem:FindQuestById(U.unwrap(id))
   if U.valid(q)then
    S.restoreShipment(widget:GetWorld(),q)
    local title=S.title(q.Info);if title and U.valid(widget.OrderName)then widget.OrderName:SetText(title)end
   end
  end)
  RegisterLoadMapPostHook(function(_,world)
   world=U.unwrap(world);if U.valid(world)then local subs=A.load('/Script/Engine.Default__SubsystemBlueprintLibrary'):GetWorldSubsystem(world,A.load('/Script/CashCleanerSim.QuestSubsystem'));if U.valid(subs)then S.prepare(subs)end end
  end)
  LoopInGameThreadAfterFrames(60,function()
   local ok,err=xpcall(function()
    local gi=H.GetGameInstance();if not U.valid(gi)then return end
    local transition=A.load('/Script/Engine.Default__SubsystemBlueprintLibrary'):GetGameInstanceSubsystem(gi,A.load('/Script/CashCleanerSim.TransitionSubsystem'))
    if U.valid(transition)and transition:IsTransiting()then return end
    local world=gi:GetWorld();if not U.valid(world)or not world:GetFullName():find('GasholderSandbox',1,true)then return end
    if S.world~=world:GetAddress()then S.world=world:GetAddress();S.warmup=0 end;S.warmup=S.warmup+1;if S.warmup>=5 then S.reconcile(world)end
   end,debug.traceback)
   if not ok then U.log('Story quests stopped: '..err);return true end
  end)
 end
 U.log('Story chains enabled: '..#S.chains)
end
return S
