package.preload.CFAssets=function()return{}end
package.preload.CFUtil=function()return{}end
local L=assert(loadfile(arg[1]))()
for _,case in ipairs({{0,4},{1,4},{4,4},{5,8},{61,64},{64,64},{65,68},{128,128}})do
 local p=case[1]>0 and {tag=case[1]-1}or{};local size,required=L.capacity(p)
 assert(size==case[2]and required==case[1])
end
assert(not pcall(L.capacity,{bad=128}))
assert(not pcall(L.capacity,{bad=-1}))
assert(not pcall(L.capacity,{bad=1.5}))
print('ADAPTIVE_CAPACITY_PASS')
