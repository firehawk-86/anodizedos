#!/bin/bash
# speler-instellingen.sh (on the PC): do the settings of the players still say what was measured to be best on the G5?
cd "$(dirname "$0")/.."; f=0; w() { grep -qx "$2" "$1" && echo "ok   $2" || { echo "BAD  $1 lacks: $2"; f=1; }; }
w overlay/etc/mpv/mpv.conf vd-lavc-threads=4; w overlay/etc/mpv/mpv.conf gpu-dumb-mode=yes; w overlay/etc/mpv/mpv.conf vo=gpu,xv,x11; w overlay/etc/mpv/mpv.conf vd-lavc-skiploopfilter=nonref; w overlay/etc/skel/.config/vlc/vlcrc avcodec-threads=4; w overlay/etc/skel/.config/vlc/vlcrc avcodec-hw=none; grep -q -- "--vout=gl,xcb_xv,xcb_x11" overlay/usr/local/bin/vlc && echo "ok   vlc wrapper uses the 3D card" || { echo "BAD  vlc wrapper"; f=1; }; exit $f
