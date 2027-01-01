local Game = require("game")
local W,H,ARENA_Y = 1120,840,132
local g = love.graphics
local paths = "data/"
local state,scene,menuIndex,mapIndex,pauseIndex = nil,"title",1,1,1
local items = {"Jugar","Mapas","Créditos","¿Cómo jugar?","Salir"}
local pauseItems = {"Continuar","Reiniciar partida","Volver al menú"}
local colors = {{0.0,0.73,0.86},{1.0,0.26,0.28}}
local white = {1,1,1}
local muted = {.70,.78,.84}
local maps,images,fonts,sounds,quads = {},{},{},{},{}
local elapsed,accum = 0,0
local activePad
local music
local gameVersion

local axisHeld={x=0,y=0}

local function image(path)
    local im = g.newImage(paths..path)
    im:setFilter("nearest","nearest")
    return im
end
local function audio(name,filename,kind,volume)
    local ok, result = pcall(love.audio.newSource,paths.."sounds/"..filename,kind)
    if ok then
        sounds[name]=result
        result:setVolume(volume)
        if kind=="stream" then result:setLooping(true) end
    else
        print("Audio no disponible: "..filename.." - "..tostring(result))
    end
end
local function sfx(name)
    if sounds[name] then sounds[name]:stop(); sounds[name]:play() end
end
local function updateMusic()
    local target = (scene=="game" or scene=="pause") and "game" or "title"
    if sounds[target] ~= music then
        if music then music:pause() end
        music=sounds[target]
        if music then music:play() end
    end
end
local function sheet(im,w,h,n,rows)
    local out={}
    for row=0,rows-1 do
        out[row+1]={}
        for i=0,n-1 do
            out[row+1][i+1]=g.newQuad(i*w,row*h,w,h,im:getDimensions())
        end
    end
    return out
end
function love.load()
    math.randomseed(os.time())
    local versionText=assert(love.filesystem.read("VERSION"))
    gameVersion=versionText:match("^%s*(.-)%s*$")
    g.setDefaultFilter("nearest","nearest")
    love.mouse.setVisible(false)
    for _,s in ipairs({24,32,40,44,48,56,60,72,90}) do
        fonts[s]=g.newFont(paths.."fonts/monogram_extended.ttf",s)
        fonts[s]:setFilter("nearest","nearest")
    end
    images.title=image("titleScreen/title.png")
    images.bg=image("titleScreen/only_background.png")
    images.blue=image("titleScreen/player_azul.png")
    images.red=image("titleScreen/player_rojo.png")
    images.bomb=image("titleScreen/bombAnimation.png")
    quads.bomb=sheet(images.bomb,200,200,10,1)
    images.portal=image("sprites/teleport.png")
    quads.portal=sheet(images.portal,64,64,8,1)
    images.players={}
    for i=1,2 do
        local pre="sprites/player0"..i
        local p={}
        for key,filename in pairs({walking="_walking.png",bomb="_bomb.png",explosion="_bomb_Actived.png"}) do
            local im=image(pre..filename)
            p[key]={im=im,q=sheet(im,64,64,10,2)}
        end
        p.skin=image(pre.."_skin.png")
        images.players[i]=p
    end
    for i=1,10 do
        local txt=assert(love.filesystem.read(paths.."maps/map"..i..".txt"))
        local map=Game.parseMap(txt)
        map.image=image("maps/map"..i..".png")
        maps[i]=map
    end
    audio("title","8bit-Smooth_Presentation_-_David_Fesliyan.mp3","stream",.18)
    audio("game","Never_Surrender.mp3","stream",.12)
    audio("click","pcmouseclick2.mp3","static",.15)
    audio("explosion","explosion.mp3","static",.35)
    for _,j in ipairs(love.joystick.getJoysticks()) do
        print("Joystick: "..j:getName().." | gamepad: "..tostring(j:isGamepad()))
        if not activePad and j:isGamepad() then activePad=j end
    end
    updateMusic()
end

local function startGame(index)
    state=Game.new(maps,index or Game.chooseMap(maps,nil))
    scene="game"
    accum=0
    updateMusic()
end
local function menu()
    scene="menu"
    state=nil
    accum=0
    updateMusic()
end
local function selectAction()
    sfx("click")
    if scene=="title" then scene="menu"
    elseif scene=="menu" then
        if menuIndex==1 then startGame()
        elseif menuIndex==2 then scene="maps"
        elseif menuIndex==3 then scene="credits"
        elseif menuIndex==4 then scene="help"
        else love.event.quit() end
    elseif scene=="maps" then startGame(mapIndex)
    elseif scene=="pause" then
        if pauseIndex==1 then scene="game"; accum=0
        elseif pauseIndex==2 then startGame(state.index)
        else menu() end
    elseif scene=="help" or scene=="credits" then scene="menu" end
end
local function backAction()
    sfx("click")
    if scene=="title" then love.event.quit()
    elseif scene=="menu" then scene="title"
    elseif scene=="game" then scene="pause"; pauseIndex=1; accum=0
    elseif scene=="pause" then scene="game"; accum=0
    else scene="menu" end
end
local function navigate(dir)
    if scene=="menu" then
        if dir=="up" then menuIndex=(menuIndex-2)%#items+1
        elseif dir=="down" then menuIndex=menuIndex%#items+1
        else return end
    elseif scene=="pause" then
        if dir=="up" then pauseIndex=(pauseIndex-2)%#pauseItems+1
        elseif dir=="down" then pauseIndex=pauseIndex%#pauseItems+1
        else return end
    elseif scene=="maps" then
        if dir=="left" or dir=="up" then mapIndex=(mapIndex-2)%#maps+1
        elseif dir=="right" or dir=="down" then mapIndex=mapIndex%#maps+1
        else return end
    else return end
    sfx("click")
end
function love.keypressed(key,scancode,isrepeat)
    if isrepeat then return end
    if key=="escape" then backAction()
    elseif key=="return" or (key=="space" and scene~="game") then
        if scene=="game" then backAction() else selectAction() end
    elseif scene~="game" then
        local direction={up="up",w="up",down="down",s="down",left="left",a="left",right="right",d="right"}
        if direction[key] then navigate(direction[key]) end
    end
end
function love.gamepadpressed(joystick,button)
    if not activePad then activePad=joystick end
    if joystick~=activePad then return end
    if button=="start" then
        if scene=="game" then backAction() else selectAction() end
    elseif button=="back" then backAction()
    elseif scene~="game" then
        if button=="a" then selectAction()
        elseif button=="b" then backAction()
        elseif button=="dpup" then navigate("up")
        elseif button=="dpdown" then navigate("down")
        elseif button=="dpleft" then navigate("left")
        elseif button=="dpright" then navigate("right") end
    end
end
function love.joystickadded(j)
    print("Joystick conectado: "..j:getName().." | gamepad: "..tostring(j:isGamepad()))
    if not activePad and j:isGamepad() then activePad=j end
end
function love.joystickremoved(j)
    if j==activePad then
        activePad=nil
        for _,other in ipairs(love.joystick.getJoysticks()) do
            if other~=j and other:isGamepad() then activePad=other; break end
        end
        if scene=="game" then scene="pause"; pauseIndex=1; accum=0 end
    end
end
local function isDown(k) return love.keyboard.isDown(k) end
local function pad(...)
    return activePad and activePad:isConnected() and activePad:isGamepadDown(...)
end
local function axis(key)
    return activePad and activePad:isConnected() and activePad:getGamepadAxis(key) or 0
end
local function controls()
    local lx,ly,rx,ry=axis("leftx"),axis("lefty"),axis("rightx"),axis("righty")
    return {
        {left=isDown("a") or pad("dpleft") or lx<-.45,
         right=isDown("d") or pad("dpright") or lx>.45,
         jump=isDown("w") or pad("dpup","leftshoulder") or ly<-.55},
        -- R36S face labels: Y = left, A = right, X = jump.
        -- Preserve the right stick and the R1 shortcut from v0.1.
        {left=isDown("left") or pad("y") or rx<-.45,
         right=isDown("right") or pad("a") or rx>.45,
         jump=isDown("up") or pad("x","rightshoulder") or ry<-.55}
    }
end
function love.update(dt)
    dt=math.min(dt,.15)
    elapsed=elapsed+dt
    if scene=="game" then
        accum=accum+dt
        local inputs=controls()
        while accum>=1/60 do
            accum=accum-1/60
            local event
            state,event=Game.step(state,inputs,1/60)
            if event=="pass" then sfx("click")
            elseif event=="explosion" then sfx("explosion") end
        end
    else
        local function edge(a,key,negative,positive)
            local dir=a<-.65 and -1 or a>.65 and 1 or 0
            if dir~=0 and axisHeld[key]~=dir then navigate(dir<0 and negative or positive) end
            axisHeld[key]=dir
        end
        edge(axis("leftx"),"x","left","right")
        edge(axis("lefty"),"y","up","down")
    end
    updateMusic()
end

local function color(c) g.setColor(c[1],c[2],c[3],c[4] or 1) end
local function rect(x,y,w,h,c)
    color(c); g.rectangle("fill",x,y,w,h)
end
local function label(text,size,x,y,w,c,align)
    g.setFont(fonts[size]); color(c or white)
    g.printf(text,x,y,w,align or "center")
end
local function draw(im,x,y,sx,sy)
    color(white); g.draw(im,x,y,0,sx or 1,sy or sx or 1)
end
local function animation(im,q,x,y,scale)
    color(white); g.draw(im,q,x,y,0,scale or 1,scale or 1)
end
local function panelTitle(name)
    draw(images.bg,0,0,1,H/576)
    rect(0,0,W,H,{.02,.07,.12,.82})
    label(name,72,0,28,W,white)
end
local function footer(text)
    label(text,32,20,777,W-40,muted)
end
local function option(text,index,selected,y,size)
    if selected==index then
        rect(178,y-4,764,66,{.05,.20,.27,.98})
        rect(178,y-4,8,66,{0,.78,.86})
        label(">  "..text,size,190,y,740,white)
    else label(text,size,190,y,740,muted) end
end
local function title()
    draw(images.bg,0,ARENA_Y)
    animation(images.bomb,quads.bomb[1][math.floor(elapsed*10)%10+1],660,ARENA_Y+20,1)
    draw(images.title,0,ARENA_Y)
    draw(images.blue,0,ARENA_Y)
    draw(images.red,0,ARENA_Y)
    label("2 JUGADORES  ·  R36S  ·  v"..gameVersion,40,0,35,W,muted)
    if math.floor(elapsed*2)%2==0 then
        label("Pulsa START o A para continuar",48,20,745,W-40,white)
    end
end
local function mainMenu()
    draw(images.bg,0,0,1,H/576)
    rect(0,0,W,H,{.02,.07,.12,.7})
    -- Draw the animated bomb BEHIND the title at the same relative position
    -- and scale as on the title screen.
    animation(images.bomb,quads.bomb[1][math.floor(elapsed*10)%10+1],100+660*.82,10+20*.82,.82)
    draw(images.title,100,10,.82,.82)
    for i,item in ipairs(items) do option(item,i,menuIndex,292+(i-1)*85,56) end
    footer("CRUCETA / STICK  navegar   ·   START / A  aceptar")
end
local function mapMenu()
    panelTitle("Mapas")
    local map=maps[mapIndex]
    local ww,hh=960,960*576/1120
    draw(map.image,(W-ww)/2,145,ww/1120,hh/576)
    color({0,.78,.86}); g.setLineWidth(4); g.rectangle("line",(W-ww)/2,145,ww,hh)
    label("<    MAPA "..mapIndex.." / "..#maps.."    >",48,0,665,W,white)
    label(map.playable and "Mapa de juego" or "Mapa vacío (selección manual)",32,0,722,W,muted)
    footer("IZQ / DER  cambiar   ·   START / A  jugar   ·   SELECT  volver")
end
local function help()
    draw(images.bg,0,0,1,H/576)
    rect(0,0,W,H,{.02,.07,.12,.82})
    label("Cómo jugar",72,0,30,W,white)
    label("¡Pasa la bomba al otro jugador antes de que explote!",44,30,120,W-60,white)
    rect(36,198,510,372,{0,.20,.28,.95}); rect(574,198,510,372,{.30,.08,.10,.95})
    label("AZUL",60,36,219,510,colors[1])
    label("Cruceta o stick izquierdo",40,48,292,486,white)
    label("Izq. / der.: mover",40,48,356,486,white)
    label("Arriba o L1: saltar",40,48,426,486,white)
    label("ROJO",60,574,219,510,colors[2])
    label("Stick derecho o botones",40,586,292,486,white)
    label("Y: izquierda    A: derecha",40,586,356,486,white)
    label("X o R1: saltar",40,586,414,486,white)
    label("Stick arriba: saltar",32,586,478,486,white)
    label("60 segundos por ronda.",40,28,610,W-56,white)
    label("Gana el punto quien no tenga la bomba.",40,28,659,W-56,white)
    label("Teclado: A D W (azul) / flechas (rojo)",32,28,722,W-56,muted)
    label("START: aceptar    SELECT: volver",32,20,790,W-40,muted)
end
local function credits()
    panelTitle("Créditos")
    label("Programación original",48,0,132,W,white)
    label("Sebastián García Angarita\nJuan Sebastian Guerrero Peña (Konat)",40,40,188,W-80,muted)
    label("Gráficos",48,0,306,W,white)
    label("Juan Sebastian Guerrero Peña (Konat) · Bayat Games",40,30,362,W-60,muted)
    label("Música y sonidos",48,0,440,W,white)
    label("Fesliyan Studios · Patrick de Arteaga\nPartners in Rhyme · Free Sound Effects",40,30,498,W-60,muted)
    label("Agradecimientos UIS: Alex Julián Mantilla Ríos\ny Camilo Eduardo Rojas",32,40,631,W-80,muted)
    footer("SELECT  volver")
end
local function gameplay()
    local timer=math.ceil(state.remaining)
    draw(state.map.image,0,ARENA_Y)
    for _,portal in ipairs(state.map.portals) do
        animation(images.portal,quads.portal[1][math.floor(elapsed*10)%8+1],portal.x,ARENA_Y+portal.y,.5)
    end
    for i,p in ipairs(state.players) do
        local exploding=state.phase=="explode" and p.bomb
        local kind=exploding and "explosion" or p.bomb and "bomb" or "walking"
        local sheetData=images.players[i][kind]
        local row=p.facing==1 and 1 or 2
        local frame=exploding and math.min(10,math.floor(state.explosion*10)+1) or (p.moving and math.floor(p.animation*10)%10+1 or 1)
        animation(sheetData.im,sheetData.q[row][frame],p.x-16,ARENA_Y+p.y)
    end
    rect(0,0,W,ARENA_Y,{.035,.065,.09})
    rect(0,ARENA_Y+576,W,H-ARENA_Y-576,{.035,.065,.09})
    for i,p in ipairs(state.players) do
        local x=i==1 and 30 or 815
        rect(x,24,275,82,{.08,.13,.16})
        rect(x,24,6,82,colors[i])
        draw(images.players[i].skin,x+10,33,1)
        label((i==1 and "AZUL" or "ROJO").."  "..p.score,48,x+80,38,186,colors[i],"left")
    end
    -- Match the Pygame original: a 200px frame was scaled by .32 and
    -- drawn at (15,15); the timer rect was centered at (45,49).
    -- Convert that offset to the current scale, without moving the bomb.
    local bombX,bombY,bombScale=492,-1,.65
    local timerCenterX=bombX+(45-15)/.32*bombScale
    local timerCenterY=bombY+(49-15)/.32*bombScale
    animation(images.bomb,quads.bomb[1][math.floor(elapsed*10)%10+1],bombX,bombY,bombScale)
    local timerWidth=200*bombScale
    label(string.format("%02d",timer),60,
        timerCenterX-timerWidth/2,timerCenterY-fonts[60]:getHeight()/2,timerWidth,white)
    if state.phase=="explode" then
        local winner=state.players[1].bomb and 2 or 1
        rect(213,360,694,113,{.03,.05,.08,.9})
        label((winner==1 and "¡AZUL" or "¡ROJO").." GANA EL PUNTO!",60,223,375,674,colors[winner])
    end
    label("AZUL:  CRUCETA / L1",40,20,736,530,colors[1])
    label("ROJO: Y / A / X - STICK",40,570,736,530,colors[2])
    label("START  Pausa  ·  SELECT  Volver",32,0,793,W,muted)
end
local function pause()
    gameplay()
    rect(0,0,W,H,{.01,.02,.04,.82})
    label("PAUSA",90,0,145,W,white)
    for i,item in ipairs(pauseItems) do option(item,i,pauseIndex,310+(i-1)*88,48) end
    footer("CRUCETA  navegar  ·  START / A  aceptar")
end
function love.draw()
    g.clear(.035,.065,.09,1)
    local width,height=g.getDimensions()
    local scale=math.min(width/W,height/H)
    g.push()
    g.translate((width-W*scale)/2,(height-H*scale)/2)
    g.scale(scale,scale)
    if scene=="title" then title()
    elseif scene=="menu" then mainMenu()
    elseif scene=="maps" then mapMenu()
    elseif scene=="help" then help()
    elseif scene=="credits" then credits()
    elseif scene=="game" then gameplay()
    elseif scene=="pause" then pause() end
    g.pop()
end
