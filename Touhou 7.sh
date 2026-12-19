#!/usr/bin/env bash

XDG_DATA_HOME=${XDG_DATA_HOME:-$HOME/.local/share}

if [ -d "/opt/system/Tools/PortMaster/" ]; then
  controlfolder="/opt/system/Tools/PortMaster"
elif [ -d "/opt/tools/PortMaster/" ]; then
  controlfolder="/opt/tools/PortMaster"
elif [ -d "$XDG_DATA_HOME/PortMaster/" ]; then
  controlfolder="$XDG_DATA_HOME/PortMaster"
elif [ -d "/mnt/SDCARD/Emus/h700/PORTS.pak/PortMaster/" ]; then
  controlfolder="/mnt/SDCARD/Emus/h700/PORTS.pak/PortMaster"
else
  controlfolder="/roms/ports/PortMaster"
fi

source "$controlfolder/control.txt"
[ -f "${controlfolder}/mod_${CFW_NAME}.txt" ] && source "${controlfolder}/mod_${CFW_NAME}.txt"

get_controls

GAMEDIR=/$directory/ports/th07
BINARY=th07.${DEVICE_ARCH}

cd "$GAMEDIR" || exit 1

> "$GAMEDIR/launch.log" && exec > >(tee "$GAMEDIR/launch.log") 2>&1

mkdir -p "$GAMEDIR/replay" "$GAMEDIR/snapshot"

missing=""
for f in th07.dat thbgm.dat; do
  [ -f "$GAMEDIR/$f" ] || missing="$missing $f"
done

if [ -n "$missing" ]; then
  pm_message "Missing Touhou 7 data files:$missing. Copy th07.dat and thbgm.dat from your own Touhou 7 v1.00b installation into $GAMEDIR."
  sleep 6
  pm_finish
  exit 1
fi

if [ ! -f "$GAMEDIR/msgothic.ttc" ] && [ ! -f "$GAMEDIR/NotoSansJP-Regular.ttf" ]; then
  pm_message "No Japanese font found. Put NotoSansJP-Regular.ttf (or msgothic.ttc) in $GAMEDIR."
  sleep 6
  pm_finish
  exit 1
fi

export LD_LIBRARY_PATH="$GAMEDIR/libs.${DEVICE_ARCH}:$LD_LIBRARY_PATH"
export SDL_GAMECONTROLLERCONFIG="$sdl_controllerconfig"

if [ -n "$GPTOKEYB2" ]; then
  # Menu+Start is handled by the game itself (guide=F12, start=Esc) so th07.cfg
  # is written on exit; Back also maps to Esc (pause). Move gptokeyb2's
  # force-kill hotkey away from Back.
  HOTKEY=l3 $GPTOKEYB2 "$BINARY" -c "$GAMEDIR/th07.ini" &
fi

pm_platform_helper "$GAMEDIR/$BINARY"

./"$BINARY"

pm_finish
