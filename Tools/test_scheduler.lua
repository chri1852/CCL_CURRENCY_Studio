-- Real scheduler implementation, one mocked engine driver.
local driver;local registrations=0;local logs={}
package.loaded.CFUtil={log=function(s)logs[#logs+1]=s end};package.loaded.UEHelpers={}
LoopInGameThreadAfterFrames=function(n,fn)assert(n==1);registrations=registrations+1;driver=fn end
local A=assert(loadfile(assert(arg[1])))();assert(registrations==1)
local calls,child=0,0
A.everyFrames(2,function()calls=calls+1;if calls==1 then A.everyFrames(1,function()child=child+1;return true end)end;return calls==3 end)
A.everyFrames(1,function()error('expected isolated failure')end)
for i=1,8 do driver()end
assert(calls==3 and child==1 and registrations==1 and #logs==1)
print('CF_SCHEDULER_PASS one-engine-driver intervals stop nested-add error-isolation')
