-- Core simulation adapted from python_version/player.py and scenes.py.
-- Logical arena stays 1120 x 576; all movement runs at 60 fixed steps/s.
local M = {}
M.W, M.H, M.TILE = 1120, 576, 32
local function overlap(a,b)
    return a.x < b.x+b.w and a.x+a.w > b.x and a.y < b.y+b.h and a.y+a.h > b.y
end
M.overlap = overlap

function M.parseMap(text)
    local map = {tiles={}, portals={}, spawns={}, playable=false}
    local row = 0
    for line in (text.."\n"):gmatch("([^\n]*)\n") do
        line = line:gsub("\r","")
        if row >= 18 then break end
        for i=1, math.min(#line,35) do
            local c = line:sub(i,i)
            local x,y = (i-1)*32,row*32
            if c == "S" then
                map.tiles[#map.tiles+1] = {x=x,y=y,w=32,h=32}
                map.playable = true
            elseif c == "P" then
                map.portals[#map.portals+1] = {x=x,y=y,w=32,h=32}
            elseif c == "1" or c == "2" then
                map.spawns[tonumber(c)] = {x=x,y=y}
            end
        end
        row = row+1
    end
    map.spawns[1] = map.spawns[1] or {x=64,y=32}
    map.spawns[2] = map.spawns[2] or {x=1024,y=32}
    return map
end

local function player(spawn, bomb, score)
    return {x=spawn.x,y=spawn.y,w=32,h=64,vx=0,vy=0,
        grounded=false,facing=1,bomb=bomb,score=score or 0,
        portalLock=false,moving=false,animation=0}
end
function M.chooseMap(maps, previous)
    local pool = {}
    for i,map in ipairs(maps) do
        if map.playable and i ~= previous then pool[#pool+1] = i end
    end
    if #pool == 0 then
        for i,map in ipairs(maps) do
            if map.playable then pool[#pool+1] = i end
        end
    end
    if #pool == 0 then return previous or 1 end
    return pool[math.random(#pool)]
end

function M.new(maps, index, old)
    local bomb = math.random(2) == 1
    local map = maps[index]
    return {maps=maps,map=map,index=index,players={
        player(map.spawns[1],bomb,old and old.players[1].score),
        player(map.spawns[2],not bomb,old and old.players[2].score)
    },remaining=60,phase="play",explosion=0,separated=true}
end

local function blocked(p,map)
    if p.x < 0 or p.x+p.w > M.W or p.y < 0 or p.y+p.h > M.H then return true end
    -- Pixel-by-pixel motion preserves the original movement and collision rules.
    for _,tile in ipairs(map.tiles) do
        if math.abs(p.x-tile.x) <= 64 and math.abs(p.y-tile.y) <= 64 and overlap(p,tile) then
            return true
        end
    end
    return false
end

local function portal(p,map)
    if p.portalLock then
        for _,q in ipairs(map.portals) do
            if (p.x-q.x)^2+(p.y-q.y)^2 < 64^2 then return end
        end
        p.portalLock = false
        return
    end
    if #map.portals < 2 then return end
    for i,q in ipairs(map.portals) do
        if overlap(p,q) then
            local j = math.random(#map.portals-1)
            if j >= i then j=j+1 end
            local dest = map.portals[j]
            p.x,p.y=dest.x,dest.y
            p.vx,p.vy=0,0
            p.portalLock=true
            return
        end
    end
end

local function move(p,map,keys)
    local direction = (keys.right and 1 or 0) - (keys.left and 1 or 0)
    p.vx = direction * 4
    if direction ~= 0 then p.facing=direction end
    if p.grounded and keys.jump then
        p.vy=-14
    elseif not p.grounded then
        p.vy=math.min(p.vy+1,15)
    else
        p.vy=0
    end
    portal(p,map)
    p.moving=false
    local dx = p.vx >= 0 and 1 or -1
    for i=1,math.abs(p.vx) do
        p.x=p.x+dx
        if blocked(p,map) then p.x=p.x-dx; break end
        p.moving=true
    end
    local dy = p.vy >= 0 and 1 or -1
    p.grounded=false
    for i=1,math.abs(p.vy) do
        p.y=p.y+dy
        if blocked(p,map) then
            p.y=p.y-dy
            p.vy=0
            if dy>0 then p.grounded=true end
            break
        end
    end
    if p.vy==0 then
        p.y=p.y+1
        p.grounded=blocked(p,map)
        p.y=p.y-1
    end
    p.animation=(p.animation+1/60)%1
end

function M.step(state, input, dt)
    if state.phase=="explode" then
        state.explosion=state.explosion+dt
        if state.explosion>=4 then
            return M.new(state.maps,M.chooseMap(state.maps,state.index),state),"round"
        end
        return state
    end
    state.remaining=math.max(0,state.remaining-dt)
    if state.remaining<=0.000001 then
        state.remaining=0
        state.phase="explode"
        local winner=state.players[1].bomb and 2 or 1
        state.players[winner].score=state.players[winner].score+1
        return state,"explosion"
    end
    move(state.players[2],state.map,input[2])
    move(state.players[1],state.map,input[1])
    local a,b=state.players[1],state.players[2]
    if (a.x-b.x)^2+(a.y-b.y)^2 > 80^2 then state.separated=true end
    if state.separated and overlap(a,b) then
        a.bomb,b.bomb=b.bomb,a.bomb
        state.separated=false
        return state,"pass"
    end
    return state
end
return M
