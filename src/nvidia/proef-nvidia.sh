#!/bin/bash
# proef-nvidia.sh: first test of an NVIDIA card (GeForce 6600 LE) on the G5. Changes no settings.
#   sudo bash proef-nvidia.sh        look only: firmware screen, BIOS, outputs, temperature, X driver, errors
#   sudo bash proef-nvidia.sh kleur  a window with named colour bars, for the eye (from the desktop)
#   sudo bash proef-nvidia.sh 3d     also draws in 3D for 20 s; a hang is possible, everything is on disk before it starts
# Result: one text file in the home folder of the user; nothing is sent anywhere. The card's BIOS is not copied.
[ "$(id -u)" = 0 ] || exec sudo "$0" "$@"
U=${SUDO_USER:-$(id -nu 1000 2>/dev/null)}; H=$(getent passwd "$U" | cut -d: -f6); O=${H:-/root}/proef-nvidia-$(date +%Y%m%d-%H%M)-${1:-kijk}.txt
x() { runuser -u "$U" -- env DISPLAY=:0 XAUTHORITY="$H/.Xauthority" "$@"; }
if [ "$1" = kleur ]; then
  x python3 -I -c '
import gi; gi.require_version("Gtk","3.0"); from gi.repository import Gtk
B=[("red",1,0,0),("green",0,1,0),("blue",0,0,1),("yellow",1,1,0),("cyan",0,1,1),("magenta",1,0,1),("orange",1,.5,0),("white",1,1,1),("grey",.5,.5,.5),("black",0,0,0)]
def draw(w,c):
    a=w.get_allocation(); h=a.height/(len(B)+1)
    for i,(n,r,g,b) in enumerate(B):
        c.set_source_rgb(r,g,b); c.rectangle(0,i*h,a.width,h+1); c.fill(); c.set_source_rgb(*((0,0,0) if r+g+b>1.4 else (1,1,1))); c.set_font_size(h*.5); c.move_to(20,(i+.7)*h); c.show_text(n)
    for k in range(256): c.set_source_rgb(k/255,k/255,k/255); c.rectangle(k*a.width/256,len(B)*h,a.width/256+1,h); c.fill()
w=Gtk.Window(title="Does every bar have the colour of its name?"); w.set_default_size(700,800); d=Gtk.DrawingArea(); d.connect("draw",draw); w.add(d); w.connect("destroy",Gtk.main_quit); w.show_all(); Gtk.main()'
  exit; fi
exec > >(tee "$O") 2>&1
h() { echo; echo "== $*"; }
FOUT='nouveau.*(error|fail|timeout|timed out|PGRAPH|PFIFO|DMA_PUSHER|CACHE_ERROR|PROTECTION|SEMAPHORE|missing power|hung|stall|killed)'
h Machine; uname -rv; tr -d '\0' < /proc/device-tree/model; echo; cat /proc/cmdline; echo "chosen: $(cat /run/anodizedos-gpu 2>/dev/null)"; tail -n 5 /var/lib/anodizedos/gpu.log
h "Card"; lspci -nnk | grep -A3 -E ' 03[0-9a-f]{2}|\[03[0-9a-f]{2}\]'
h "Firmware screen (expected: address in video memory, then fb0 ofdrm)"; dmesg | grep -iE 'ofdrm|of-display' | head -20
for n in /proc/device-tree/pci@*/NVDA,Parent*; do [ -d "$n" ] || continue; echo "$n"; [ -e "$n/NVDA,BMP" ] && echo "  BIOS in the device tree: $(stat -c %s "$n/NVDA,BMP") bytes" || echo "  no NVDA,BMP in the device tree"
 for m in "$n"/NVDA,Display*; do echo "  ${m##*/}: depth $(od -An -tu4 --endian=big "$m/depth" 2>/dev/null) width $(od -An -tu4 --endian=big "$m/width" 2>/dev/null) linebytes $(od -An -tu4 --endian=big "$m/linebytes" 2>/dev/null) address $(od -An -tx4 --endian=big "$m/address" 2>/dev/null) palette $([ -e "$m/linux,fixed-palette" ] && echo loaded || echo "not loaded")"; done; done
h "nouveau (expected: NV43, bios version 05.43.02.75.00, DCB version 3.0)"; dmesg | grep -E 'nouveau|\[drm\]' | grep -v of-display | head -80
h "Settings of nouveau"; for p in noaccel modeset nv17_gpu_sync duallink config; do printf '%s=%s\n' $p "$(cat /sys/module/nouveau/parameters/$p 2>/dev/null || echo 'not there')"; done
h Outputs; for d in /sys/class/drm/card*-*; do [ -e "$d/status" ] && echo "${d##*/}: $(cat "$d/status") $(head -1 "$d/modes")"; done
h "Temperature and fan (an empty list means: this card's BIOS has no data for its sensor)"; for d in /sys/class/hwmon/hwmon*; do [ "$(cat "$d/name")" = nouveau ] && for f in "$d"/temp1_input "$d"/pwm1* "$d"/fan1_input; do [ -e "$f" ] && echo "${f##*/}: $(cat "$f" 2>&1)"; done; done
h "X"; L=/var/log/Xorg.0.log; grep -E 'LoadModule: "(nouveau|modesetting|glamoregl|exa|fbdev)|Chipset:|\(EE\)|Acceleration|acceleration|DRI level|DRI2|EXA|NoAccel|Depth|modeline|Output .* (dis)?connected' $L | head -60
E1=$(dmesg | grep -cE "$FOUT"); h "Errors of the card so far: $E1"; dmesg | grep -E "$FOUT" | tail -20; sync
if [ "$1" = 3d ]; then
  h "3D"; date +%T; sync; x timeout 30 glxinfo -B; echo "glxinfo: exit $?"; sync
  echo "glxgears for 20 s; the gears are red (large), green and blue. If the picture stops for more than a minute: hold the power button, next start gives safe graphics."; sync
  x timeout 20 glxgears; echo "glxgears: exit $? (124 = ran the full time)"; sync
  E2=$(dmesg | grep -cE "$FOUT"); h "New errors by the 3D test: $((E2-E1))"; dmesg | grep -E "$FOUT" | tail -20
fi
sync; echo; echo "Saved: $O"; [ -n "$H" ] && chown "$U" "$O"
