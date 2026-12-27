#!/bin/bash
# vlak.sh OLD NEW [N...]: (on the G5) shows vlak.html#N full screen with two Firefox folders and counts the pixels that differ on the real screen. Not with --screenshot: Firefox draws that with Skia and not with the code for the screen (SWGL).
export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000; cd /tmp/kan; O=$1 W=$2; shift 2
F=; trap '[ -n "$F" ] && kill $F 2>/dev/null; sleep 1; [ -n "$F" ] && kill -9 $F 2>/dev/null' EXIT; trap 'exit 1' HUP TERM PIPE INT
pgrep -a firefox | grep /tmp/kan/pf- && { echo 'a Firefox of an earlier test is still open'; exit 1; }
one() { # folder page name
  rm -rf pf-$3; mkdir pf-$3; echo 'user_pref("browser.shell.checkDefaultBrowser",false);user_pref("datareporting.policy.dataSubmissionEnabled",false);user_pref("browser.aboutwelcome.enabled",false);user_pref("browser.startup.page",0);user_pref("browser.sessionstore.resume_from_crash",false);user_pref("full-screen-api.warning.timeout",0);' > pf-$3/user.js
  $1/firefox --kiosk --no-remote --profile /tmp/kan/pf-$3 "file:///tmp/kan/vlak.html#$2" >/dev/null 2>&1 & local f=$! a= b=x i t=; F=$f
  for i in $(seq 40); do sleep .5; t=$(xdotool search --onlyvisible --class firefox getwindowname 2>/dev/null | head -1); [ -n "$t" ] && break; done
  local c=0; for i in $(seq 14); do sleep 1.5; import -window root -silent $3.png; c=$(identify -format %k $3.png); a=$(convert $3.png rgb:- | cksum); [ "$c" -gt 5000 ] && [ "$a" = "$b" ] && break; b=$a; done
  kill -0 $f 2>/dev/null || { echo "$3 page $2: Firefox ended by itself"; exit 1; }
  echo "$3 page $2: libxul $(grep -m1 -o '/[^ ]*libxul.so' /proc/$f/maps), $c colours, page ready and still: $([ "$c" -gt 5000 ] && [ "$a" = "$b" ] && echo yes || echo NO)"
  kill $f; for i in $(seq 20); do kill -0 $f 2>/dev/null || break; sleep .3; done; kill -9 $f 2>/dev/null; wait $f 2>/dev/null; F=; rm -rf pf-$3; }
for n in ${*:-1}; do one $O $n vo; one $W $n vn
  printf "page $n: pixels that differ: "; compare -metric AE vo.png vn.png vd.png 2>&1; printf ", by more than 2 of 255: "; compare -metric AE -fuzz 0.8% vo.png vn.png null: 2>&1; printf ", largest: "; compare -metric PAE vo.png vn.png null: 2>&1; echo
  cp vo.png vo$n.png; cp vn.png vn$n.png; done
