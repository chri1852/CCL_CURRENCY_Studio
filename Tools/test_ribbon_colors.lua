-- Run from the repository root with Lua.
local donor={}
local library={
 ['Get Desired Pack Material']=function()return donor end,
 ['Get Desired Bill Material']=function()return donor end,
}
package.loaded.CFUtil={valid=function(value)return value~=nil end,tag=function(value)return value end}
package.loaded.CFAssets={
 load=function()return {GetCDO=function()return library end}end,
 retain=function()end,hook=function()end,texture=function()return {}end,
}
package.loaded.CFRegistry={}
FName=function(name)return name end
StaticFindObject=function()
 return {CreateDynamicMaterialInstance=function()
  return {
   SetTextureParameterValue=function()end,
   SetVectorParameterValue=function(self,name,value)self[name]=value end,
   K2_GetVectorParameterValue=function(self,name)return self[name]end,
  }
 end}
end
local V=assert(loadfile('Source/Scripts/CFVisuals.lua'))()
V.install()
local function note(tag)
 return {tag=tag,index=0,texture='base.png',uv='uv.png',pack={code='TST',root='test'}}
end
local default=note('Default')
local expected={R=0.9215818562772946,G=0.846873231509858,B=0.4969329950608704,A=1}
local resolved=V.material({},default,'Pack',false).TapeColorA
for key,value in pairs(expected)do assert(math.abs(resolved[key]-value)<1e-8)end
local custom=note('Custom')
custom.pack_tape_base_color={R=.2,G=.3,B=.4,A=1}
custom.pack_tape_color={R=.5,G=.6,B=.7,A=1}
local colors={}
V.applyPackTape({}, {SetVectorParameterValue=function(_,name,value)colors[name]=value end},custom)
assert(colors.TapeColorA==custom.pack_tape_base_color and colors.TapeColorB==custom.pack_tape_color)
assert(V.material({},custom,'Bill',false).TapeColorA==nil)
print('RIBBON_COLORS_PASS')
