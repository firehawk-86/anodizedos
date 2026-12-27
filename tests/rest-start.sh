#!/bin/bash
# rest-start.sh PROGRAM... (runs on the G5): seconds until a program's window is drawn (window visible and its first damage is over), twice each; TH=theme name tries another GTK theme
export DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus; [ -n "$TH" ] && export GTK_THEME=$TH
ms() { echo $(($(date +%s%N)/1000000)); }
vensters() { xprop -root _NET_CLIENT_LIST | sed 's/.*# //' | tr -d ' ' | tr ',' '\n' | sort; }
one() { local n=$1; shift; vensters > /tmp/rest/v0; local s=$(ms) w=; "$@" >/tmp/rest/$n.log 2>&1 & local p=$!; for i in $(seq 1500); do w=$(vensters | comm -13 /tmp/rest/v0 - | head -1); [ -n "$w" ] && break; sleep .02; done; local e=$(ms); /tmp/rest/bm rust $((w)) > /tmp/rest/rust.txt 2>&1; local r=$(ms); echo "$n: window after $((e-s)) ms, drawn after $((r-s-400)) ms, cpu $(awk '{print ($14+$15+$16+$17)*10}' /proc/$p/stat 2>/dev/null) ms"; xdotool windowclose $((w)) 2>/dev/null; sleep .4; kill $p 2>/dev/null; wait $p 2>/dev/null; sleep .3; }
for n in "$@"; do for k in 1 2; do case $n in
 thunar) one thunar thunar --name=resttest /usr/share/applications;; terminal) one terminal xfce4-terminal --disable-server;; mousepad) one mousepad mousepad --disable-server;; instellingen) one instellingen xfce4-settings-manager;; leeg) one leeg yad --text=hoi;; writer) one writer soffice --norestore --nologo --writer -env:UserInstallation=file:///tmp/rest/lo;; calc) one calc soffice --norestore --nologo --calc -env:UserInstallation=file:///tmp/rest/lo;;
esac; done; done
