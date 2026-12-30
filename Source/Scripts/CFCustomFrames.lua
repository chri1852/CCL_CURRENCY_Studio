-- Swap the native artwork texture on each generated frame without changing its border.
local A=require('CFAssets')
local U=require('CFUtil')
local C={}
local artworkMaterial='/Game/Art/AllMoneyCompendium/MI_AllMoneyCompendium.MI_AllMoneyCompendium'

local function existingPath(path)
 local file=io.open(path,'rb')
 if not file then return end
 file:close()
 return path
end

local function artworkDirectory(pack)
 return pack.artwork_dir or pack.root..'/CollectionFrames'
end

function C.frameSet(pack)
 local link=existingPath(pack.root..'/CollectionFrames/frame-set.lua')
 if not link then return end
 local id=assert(loadfile(link))()
 assert(type(id)=='string' and #id==16 and id:match('^FS[0-9A-F]+$'),'Invalid custom frame set ID')
 local root=assert(pack.root:match('^(.*)/CurrencyPacks/[^/]+$'))
 local directory=root..'/CollectionFrames/'..id
 return id,directory
end

local function artworkPath(pack)
 local kind=pack.frame_collectible and 'collectible' or 'regular'
 return existingPath(artworkDirectory(pack)..'/'..kind..'.png')
end

function C.enabled(pack,kind)
 return existingPath(artworkDirectory(pack)..'/'..kind..'-disabled.lua')==nil
end

function C.storeIcon(world,pack,k)
 local kind=pack.frame_collectible and 'collectible' or 'regular'
 local stem=artworkDirectory(pack)..'/'..kind..'-icon'
 local path=existingPath(stem..'-override.png') or existingPath(stem..'.png')
 if not path then return end
 return k:Conv_ObjectToSoftObjectReference(A.texture(world,path))
end

function C.isDoubleSided(pack)
 if not artworkPath(pack)then return false end
 return not pack.frame_collectible or existingPath(artworkDirectory(pack)..'/collectible-double-sided.lua')~=nil
end

-- The stock SM_AllCompendium's front panel maps these texture coordinates
-- onto its local Y/Z plane. The top texture strip is outside the panel.
local function pixelLocation(entry)
 local width,height=440,177
 if entry.vertical then width,height=height,width end
 local x=math.max(0,math.min(entry.x,2048-width))+width/2
 local y=math.max(98,math.min(entry.y,2048-height))+height/2
 return {
  X=4.85,
  Y=53.8768-x*(107.7536/2048),
  Z=45.8641-(y-97.75)*(102.5701/(2048-97.75)),
 }
end

function C.billSlots(actor,pack,denominations,add)
 local front,back={},{}
 local filename=pack.frame_collectible and 'collectible-layout.lua' or 'layout.lua'
 local layouts={}
 local function layoutFor(currency)
  if not layouts[currency.root] then
   local path=existingPath(currency.root..'/CollectionFrames/'..filename)
   layouts[currency.root]=path and assert(loadfile(path))() or {}
  end
  return layouts[currency.root]
 end
 local mathLib=StaticFindObject('/Script/Engine.Default__KismetMathLibrary')
 local doubleSided=C.isDoubleSided(pack)
 local count=#denominations*(pack.frame_collectible and doubleSided and 2 or 1)
 local columns=count>1 and 2 or 1
 local height=76/(pack.frame_collectible and math.ceil(count/columns) or count)
 for i,d in ipairs(denominations)do
  local positions=layoutFor(d.pack or pack)[d.collectible_design_id or d.value] or {}
  for side=1,doubleSided and 2 or 1 do
   local entry=positions[side==1 and 'front' or 'back'] or {}
   local slot=add('StaticMeshComponent')
   slot:SetStaticMesh(actor.USD10.StaticMesh);slot:SetCollisionEnabled(0);slot:SetVisibility(false,false)
   local location={X=4.85,Y=side==1 and 24 or -24,Z=23-(i-1)*height}
   if pack.frame_collectible then
    local index=doubleSided and (i-1)*2+side-1 or i-1
    local row=math.floor(index/columns)
    local column=index%columns
    local inRow=math.min(columns,count-row*columns)
    location={X=4.85,Y=((inRow-1)/2-column)*(96/columns),Z=23-row*height}
   end
   if entry.x and entry.y then location=pixelLocation(entry)end
   slot:K2_SetRelativeLocation(location,false,{},true)
   local rotation={Pitch=180,Yaw=side==1 and 270 or 90,Roll=90}
   if entry.vertical then
    rotation=mathLib:ComposeRotators(rotation,{Pitch=0,Yaw=0,Roll=side==1 and -90 or 90})
   end
   slot:K2_SetRelativeRotation(rotation,false,{},true)
   -- The stock frame's banknote components are uniformly scaled by 1.2.
   slot:SetRelativeScale3D({X=1.2,Y=1.2,Z=1.2})
   if side==1 then front[d.tag]=slot else back[d.tag]=slot end
  end
 end
 return front,back
end

function C.apply(actor,pack)
 local path=artworkPath(pack)
 if not path then return end
 local mesh=actor.StaticMesh
 local native=A.load(artworkMaterial)
 for i=0,mesh:GetNumMaterials()-1 do
  local existing=mesh:GetMaterial(i)
  if U.valid(existing) and existing:GetAddress()==native:GetAddress() then
   local texture=A.texture(actor,path)
   local library=StaticFindObject('/Script/Engine.Default__KismetMaterialLibrary')
   local material=library:CreateDynamicMaterialInstance(actor,native,FName('CFCustomFrameArtwork'),0)
   local parameter=FName('Tex')
   assert(U.valid(material) and U.valid(material:K2_GetTextureParameterValue(parameter)),
          'Native collection frame artwork parameter unavailable')
   material:SetTextureParameterValue(parameter,texture)
   mesh:SetMaterial(i,material)
   return function()if U.valid(mesh)then mesh:SetMaterial(i,existing)end end
  end
 end
 error('Native collection frame artwork material unavailable')
end

return C
