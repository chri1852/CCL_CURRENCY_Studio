local k=require('UEHelpers').GetKismetSystemLibrary()
local project=assert(k:GetCommandLine():ToString():match('%-CurrencyFrameworkProject="([^"]+)"'))
local path=debug.getinfo(1,'S').source:gsub('^@','')
local f=assert(io.open(project..'/Tools/currency-runtime-probe.lua','r'));local source=f:read('*a');f:close()
source=source:gsub('/Tools/currency%-t3%-feed%-check.lua','/Tools/adaptive-pile-visual-check.lua')
_G.CurrencyT3FeedCheck=true
assert(load(source,'@'..path))()
