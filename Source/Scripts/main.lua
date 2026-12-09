local H=require('UEHelpers');local U=require('CFUtil');local R=require('CFRegistry');local V=require('CFVisuals')
local source=debug.getinfo(1,'S').source:gsub('^@',''):gsub('\\','/')
local root=assert(source:match('^(.*)/Scripts/main.lua$'),'Currency Framework installation path unavailable')
local initialized=false
LoopInGameThreadAfterFrames(30,function()
 if initialized then return true end
 local gi=H.GetGameInstance();if not U.valid(gi)then return end
 initialized=true
 local ok,err=xpcall(function()R.load(root);R.install(gi:GetWorld());require('CFCoins').install(gi:GetWorld());V.install();require('CFPiles').install(gi:GetWorld());require('CFMachines').install();require('CFUI').install();require('CFSpawn').install();require('CFQuests').install();require('CFFrames').install()end,debug.traceback)
 if not ok then U.log('DISABLED: '..err)end
 return true
end)
