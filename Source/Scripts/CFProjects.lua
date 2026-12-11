local U=require('CFUtil')
local P={maximum=128}
local function literal(path)
 local value=assert(loadfile(path,'t',{}))()
 assert(type(value)=='table','Expected a data table in '..path)
 return value
end
local function validId(id)
 return type(id)=='string' and #id<=64 and id:match('^[a-z0-9][a-z0-9_%-]*$')
end
local function settings(root)
 local path=root..'/project-config.lua'
 local f=io.open(path,'rb')
 if not f then return nil end
 f:close()
 local config=literal(path)
 for _,key in ipairs({'banknotes','coins'})do
  local n=config[key] or 64
  assert(math.type(n)=='integer'and n>=0 and n<=P.maximum,'Invalid project limit: '..key)
  config[key]=n
 end
 local priority={}
 for i,id in ipairs(config.priority or{})do
  assert(validId(id)and not priority[id],'Invalid/duplicate project priority: '..tostring(id))
  priority[id]=i
 end
 config.priority=priority
 return config
end
P.settings=settings

local function projectDirectory(tree)
 -- UE4SS exposes named directory nodes with an absolute path on each node.
 for _,name in ipairs({'Binaries','Win64','ue4ss','Mods','CurrencyFramework','Projects'})do
  local found
  for key,value in pairs(tree)do
   if type(key)=='string'and key:lower()==name:lower()and type(value)=='table'then found=value;break end
  end
  if not found then return nil end
  tree=found
 end
 return tree
end

function P.discover()
 local tree=assert(IterateGameDirectories(),'UE4SS could not enumerate installed Project Packs')
 local directory=projectDirectory(tree)
 if not directory then
  for _,node in pairs(tree)do
   if type(node)=='table'then directory=projectDirectory(node);if directory then break end end
  end
 end
 return directory or {}
end

local function readProject(root,id)
 local project=literal(root..'/project.lua')
 assert(project.schema_version==1 and project.id==id,'Unsupported project manifest or mismatched project ID')
 local rows,seenIds,seenTags,bills,coins={},{},{},{},{}
 for _,currency in ipairs(project.currencies)do
  assert(type(currency)=='string'and currency:match('^[%w_%-]+$')and not seenIds[currency:lower()],'Invalid/duplicate currency folder')
  local data=literal(root..'/CurrencyPacks/'..currency..'/currency.lua')
  assert(data.id==currency and data.schema_version==1 and type(data.usd_rate)=='number'and data.usd_rate>0,'Invalid currency definition')
  assert(type(data.tag)=='string'and data.tag:match('^Object%.Property%.Denomination%.[%w_]+$'),'Invalid currency tag')
  local tag=data.tag:lower()
  assert(not seenTags[tag],'Duplicate currency tag')
  seenIds[currency:lower()]=true;seenTags[tag]=true
  rows[#rows+1]={root=root,id=currency,pack=data}
  for _,note in ipairs(data.denominations)do bills[note.tag:lower()]=true end
  for _,coin in ipairs(data.coins or{})do coins[coin.tag:lower()]=true end
 end
 assert(next(bills)or next(coins),'No currency denominations enabled')
 return {rows=rows,tags=seenTags,bills=bills,coins=coins}
end

local function count(tags,native)
 local total,added=0,0
 for tag in pairs(tags)do
  total=total+1
  if not native[tag]then added=added+1 end
 end
 return total,added
end

function P.select(directory,config,snapshot)
 local ids={}
 for id,node in pairs(directory)do
  if validId(id)and type(node)=='table'and type(node.__absolute_path)=='string'then ids[#ids+1]=id end
 end
 table.sort(ids,function(a,b)
  local pa,pb=config.priority[a]or math.huge,config.priority[b]or math.huge
  if pa~=pb then return pa<pb end
  return a<b
 end)
 local rows,tags,loaded={},{},{}
 local banknotes,coins,billAdded,coinAdded=0,0,0,0
 local native,stopped
 for _,id in ipairs(ids)do
  if stopped then
   U.log('PROJECT_SKIPPED '..id..' after capacity was reached by '..stopped)
  else
   local ok,project=pcall(readProject,directory[id].__absolute_path:gsub('\\','/'),id)
   if ok then
    for tag in pairs(project.tags)do
     if tags[tag]then ok=false;project='Currency tag already supplied by '..tags[tag]..': '..tag;break end
    end
   end
   if not ok then U.log('PROJECT_SKIPPED '..id..' '..tostring(project))
   else
    native=native or snapshot()
    local b,db=count(project.bills,native.bills)
    local c,dc=count(project.coins,native.coins)
    if banknotes+b>config.banknotes or coins+c>config.coins or native.billCount+billAdded+db>P.maximum or native.coinCount+coinAdded+dc>P.maximum then
     stopped=id
     U.log(('PROJECT_SKIPPED %s capacity authored bills=%d/%d coins=%d/%d; complete palette bills=%d/%d coins=%d/%d'):format(
      id,banknotes+b,config.banknotes,coins+c,config.coins,native.billCount+billAdded+db,P.maximum,native.coinCount+coinAdded+dc,P.maximum))
    else
     banknotes=banknotes+b;coins=coins+c;billAdded=billAdded+db;coinAdded=coinAdded+dc
     for tag in pairs(project.tags)do tags[tag]=id end
     for _,row in ipairs(project.rows)do rows[#rows+1]=row end
     loaded[#loaded+1]={id=id,bills=b,coins=c}
    end
   end
  end
 end
 return rows,loaded
end
return P
