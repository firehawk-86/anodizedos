#!/bin/bash
# oa.sh MODE SWAP [more]: recorded match with the installed OpenArena; own settings folder, so the owner's stay as they are; stops by itself at the end
export DISPLAY=:0 XAUTHORITY=$HOME/.Xauthority XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus PULSE_LATENCY_MSEC=60
pgrep -x "ioquake3|dhewm3|mpv" && { echo "something is running already"; exit 1; }
M=$1 V=$2; shift 2; rm -rf /tmp/oaproef; mkdir -p /tmp/oaproef; xset s reset
TEL_FILE=/tmp/oaproef/tel LD_PRELOAD=$HOME/proef/d3/tel.so setsid nohup /usr/games/openarena +set fs_homepath /tmp/oaproef/home +set com_introplayed 1 +set r_mode $M +set r_fullscreen 1 +set r_swapInterval $V +set nextdemo quit "$@" +demo demo088-test1 > /tmp/oaproef/uit 2>&1 < /dev/null &
