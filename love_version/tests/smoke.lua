-- Run from gamedata with Lua 5.1+ (or LuaJIT): lua ../tests/smoke.lua
-- Tests simulation and exercises LÖVE callbacks using a mock API.
local G=require("game")
local function read(path)
    local f=assert(io.open(path,"rb")); local t=f:read("*a");f:close();return t
end
local maps={}
for i=1,10 do
    maps[i]=G.parseMap(read("data/maps/map"..i..".txt"))
    assert(#maps[i].spawns==2)
end
local n=0
for _,m in ipairs(maps) do if m.playable then n=n+1 end end
assert(n>=1)
local s=G.new(maps,G.chooseMap(maps,nil))
assert(s.players[1].bomb~=s.players[2].bomb)
local blank=G.parseMap("1                              2   \n")
local m={blank}
local keys={{},{}} -- No input.
s=G.new(m,1)
s.players[1].x,s.players[2].x=100,100
local old=s.players[1].bomb
local event
s,event=G.step(s,keys,1/60)
assert(event=="pass" and s.players[1].bomb~=old)
s,event=G.step(s,keys,1/60)
assert(event~="pass")
s.players[2].x=300
s=G.step(s,keys,1/60)
assert(s.separated)
s.players[2].x=s.players[1].x
s,event=G.step(s,keys,1/60)
assert(event=="pass")
s.remaining=1/60
local winner=s.players[1].bomb and 2 or 1
s,event=G.step(s,keys,1/60)
assert(event=="explosion" and s.players[winner].score==1)
for i=1,241 do s=G.step(s,keys,1/60) end
assert(s.phase=="play" and s.players[winner].score==1 and s.remaining>59)
-- Bounds, ground and jump.
s=G.new(m,1)
for i=1,100 do s=G.step(s,keys,1/60) end
assert(s.players[1].y==512)
s=G.step(s,{{jump=true},{}},1/60)
assert(s.players[1].y<512)
for i=1,300 do s=G.step(s,{{left=true},{}},1/60) end
assert(s.players[1].x==0)
-- Tile and portal behavior.
local testMap=G.parseMap("1        2\n P      P\nSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSS\n")
s=G.new({testMap},1)
s.players[1].x,s.players[1].y=32,32
s=G.step(s,keys,1/60)
assert(s.players[1].x==256 and s.players[1].portalLock)
-- Random selection never picks empty maps as long as a playable map exists.
for i=1,100 do assert(maps[G.chooseMap(maps,nil)].playable) end
print("OK simulation: maps, random selection, transfer, bounce lock, scores, explosion, round change, bounds, jump and portals")

local noop=function()end
local function img(w,h) return {setFilter=noop,getDimensions=function()return w or 1120,h or 576 end} end
local function sound() return {setVolume=noop,setLooping=noop,play=noop,pause=noop,stop=noop} end
local pressed,axes,draws,labels = {},{},{},{}
local drawDetails,labelDetails,currentFont = {},{},nil
local pad={
    getName=function()return "Mock R36S" end,
    isGamepad=function()return true end,
    isConnected=function()return true end,
    isGamepadDown=function(self,...)
        for i=1,select("#",...) do if pressed[select(i,...)] then return true end end
        return false
    end,
    getGamepadAxis=function(self,name)return axes[name] or 0 end
}
love={
 graphics=setmetatable({
    newImage=function(path) assert(io.open(path,"rb")):close(); local im=img();im.path=path;return im end,
    newFont=function(path,size)
        if type(path)=="string" then assert(io.open(path,"rb")):close() else size=path end
        local f=img()
        f.path=path
        f.getHeight=function() return size end
        return f
    end,
    draw=function(im,...)
        draws[#draws+1]=im.path
        drawDetails[#drawDetails+1]={path=im.path,args={...}}
    end,
    printf=function(text,x,y,w,align)
        labels[#labels+1]=text
        labelDetails[#labelDetails+1]={text=text,x=x,y=y,w=w,align=align,h=currentFont:getHeight(),fontPath=currentFont.path}
    end,
    newQuad=function()return {} end,
    setFont=function(font) assert(font,"Invalid font size"); currentFont=font end,
    getDimensions=function()return 640,480 end
 },{__index=function()return noop end}),
 mouse={setVisible=noop}, audio={newSource=function(path) assert(io.open(path,"rb")):close();return sound() end},
 filesystem={read=read}, joystick={getJoysticks=function()return {pad}end},
 keyboard={isDown=function()return false end},event={quit=noop}
}
require("main")
love.load()
local function frame() draws={};labels={};drawDetails={};labelDetails={};love.update(1/60);love.draw() end
local function press(button) love.gamepadpressed(pad,button);frame() end
local function assertBombBehindTitle(screen)
    local b,t
    for i,path in ipairs(draws) do
        if path=="data/titleScreen/bombAnimation.png" then b=i end
        if path=="data/titleScreen/title.png" then t=i end
    end
    assert(b and t and b<t,screen..": the bomb must be drawn before the title")
end
frame() -- title
assertBombBehindTitle("title")
assert(labels[1]=="2 JUGADORES  ·  R36S  ·  v"..read("VERSION"):match("^%s*(.-)%s*$"),
    "Title screen must show the game version from VERSION")
press("start") -- menu
assertBombBehindTitle("menu")
press("dpdown");press("a") -- maps
press("dpright");press("start") -- game
local bombDraw,timerDraw
for _,v in ipairs(drawDetails) do
    if v.path=="data/titleScreen/bombAnimation.png" then bombDraw=v.args end
end
for _,v in ipairs(labelDetails) do
    if v.text:match("^%d%d$") then timerDraw=v end
end
assert(bombDraw and timerDraw,"HUD must draw a bomb and a timer")
assert(bombDraw[2]==492 and bombDraw[3]==-1 and bombDraw[5]==.65,"Bomb position/size must stay unchanged")
local x,y=timerDraw.x+timerDraw.w/2,timerDraw.y+timerDraw.h/2
assert(timerDraw.align=="center")
assert(math.abs((x-bombDraw[2])/bombDraw[5]-(45-15)/.32)<.001)
assert(math.abs((y-bombDraw[3])/bombDraw[5]-(49-15)/.32)<.001)
print("OK v0.3 timer: original Pygame anchor and unchanged bomb position")
-- Inspect the inputs actually passed from love.update to the simulation.
local origStep=G.step
local inspected
G.step=function(state,input,dt)
    inspected=input
    return origStep(state,input,dt)
end
local function testInput(button,axisValues,left,right,jump)
    pressed={};axes=axisValues or {}
    if button then pressed[button]=true end
    frame()
    local p=inspected[2]
    assert(not not p.left==left and not not p.right==right and not not p.jump==jump,
        "Incorrect red controls: "..tostring(button))
end
testInput("y",nil,true,false,false)
testInput("a",nil,false,true,false)
testInput("x",nil,false,false,true)
testInput("b",nil,false,false,false)
testInput("rightshoulder",nil,false,false,true)
testInput(nil,{rightx=-.8},true,false,false)
testInput(nil,{rightx=.8},false,true,false)
testInput(nil,{righty=-.8},false,false,true)
testInput(nil,{leftx=-.8},false,false,false)
assert(inspected[1].left)
testInput(nil,{leftx=.8},false,false,false)
assert(inspected[1].right)
testInput(nil,{lefty=-.8},false,false,false)
assert(inspected[1].jump)
pressed={};axes={}
G.step=origStep
for i=1,100 do frame() end
press("start") -- pause
press("dpdown");press("start") -- reset
press("back");press("dpdown");press("dpdown");press("a") -- main menu
press("dpdown");press("a") -- credits
press("back");press("dpdown");press("a") -- help
local function hasLabel(str)
    for _,v in ipairs(labels) do if v==str then return true end end
    return false
end
assert(hasLabel("Izq. / der.: mover"))
assert(hasLabel("Arriba o L1: saltar"))
assert(hasLabel("Y: izquierda    A: derecha"))
assert(hasLabel("X o R1: saltar"))
for _,v in ipairs(labelDetails) do
    assert(v.fontPath=="data/fonts/monogram_extended.ttf","Help uses a different typeface")
end
print("OK v0.4: original Monogram pixel font on all help labels")
press("back")
print("OK v0.2: bomb layer in both menus, help labels, Y/A/X and unchanged stick axes")
print("OK callback smoke: all screens and controller actions (mock; no graphics or actual hardware)")
