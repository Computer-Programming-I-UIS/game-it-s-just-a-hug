#!/bin/bash
# Launch through the shared PortMaster LÖVE runtime (64-bit).
XDG_DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
GAMEDIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/itsjustahug"
mkdir -p "$GAMEDIR/conf" || exit 1
cd "$GAMEDIR" || exit 1
exec > >(tee "$GAMEDIR/log.txt") 2>&1
echo "It's Just a Hug - PortMaster / $(date)"
for folder in /opt/system/Tools/PortMaster /opt/tools/PortMaster "$XDG_DATA_HOME/PortMaster" /roms/ports/PortMaster /roms2/ports/PortMaster; do
    if [ -f "$folder/control.txt" ]; then
        controlfolder="$folder"
        break
    fi
done
if [ -z "$controlfolder" ]; then
    echo "No se encontró PortMaster. Instálalo o actualízalo."
    exit 1
fi
export controlfolder
source "$controlfolder/control.txt"
[ -f "$controlfolder/mod_${CFW_NAME}.txt" ] && source "$controlfolder/mod_${CFW_NAME}.txt"
get_controls
cd "$GAMEDIR" || exit 1
export XDG_DATA_HOME="$GAMEDIR/conf"
export SDL_GAMECONTROLLERCONFIG="$sdl_controllerconfig"
export IJAH_HANDHELD=1
runtime="$controlfolder/runtimes/love_11.5/love.txt"
if [ ! -f "$runtime" ]; then
    echo "Falta LÖVE 11.5 compartido. Actualiza PortMaster desde su menú."
    pm_message "Update PortMaster to get LÖVE 11.5"
    sleep 4
    pm_finish
    exit 1
fi
source "$runtime"
$GPTOKEYB "$LOVE_GPTK" &
pm_platform_helper "$LOVE_BINARY"
$LOVE_RUN "$GAMEDIR/gamedata"
status=$?
echo "Game exit status: $status"
pm_finish
exit "$status"
