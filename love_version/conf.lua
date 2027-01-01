function love.conf(t)
    t.identity = "itsjustahug"
    t.version = "11.5"
    t.window.title = "It's Just a Hug"
    t.window.width = 640
    t.window.height = 480
    t.window.resizable = true
    t.window.fullscreen = os.getenv("IJAH_HANDHELD") == "1"
    t.window.fullscreentype = "desktop"
    t.window.vsync = 1
    t.window.msaa = 0
    t.window.highdpi = false
    t.modules.physics = false
    t.modules.video = false
end
