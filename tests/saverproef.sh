#!/bin/bash
# saverproef.sh: do our screensavers cover everything, also in a window with an alpha channel, like the preview in the settings? In a container with Xvfb, about 20 s. Reason: on the real G5 the desktop showed through, and in the small preview the screensaver before it stayed.
cd "$(dirname "$0")/.."
command -v Xvfb >/dev/null || { I=localhost/poweros-xvfb; podman image exists $I || printf 'FROM localhost/poweros-build\nRUN apt-get update -qq && apt-get install -y -qq --no-install-recommends xvfb libpango1.0-dev libcairo2-dev libx11-dev pkg-config >/dev/null 2>&1; command -v Xvfb\n' | podman build -q -t $I -f - . >/dev/null; exec podman run --rm -e BRON -v "$PWD":/work:ro localhost/poweros-xvfb bash /work/tests/saverproef.sh; }
T=$(mktemp -d); trap 'kill $X 2>/dev/null; rm -rf $T' EXIT; f=0
gcc -O1 -w -o $T/saver ${BRON:-src/saver/saver.c} $(pkg-config --cflags --libs pangocairo cairo-xlib x11) -lm || exit 1
cat > $T/w.c <<'C'
#include <X11/Xlib.h>
#include <X11/Xutil.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
/* w DEPTH SAVER MODE X: a window full of see-through pink; the saver runs in it; how many pixels are still see-through or pink? */
int main(int n, char **a) { Display *d = XOpenDisplay(0); XVisualInfo v; int s = DefaultScreen(d), D = atoi(a[1]); if (!XMatchVisualInfo(d, s, D, TrueColor, &v)) return 2; XSetWindowAttributes q = { .border_pixel = 0, .background_pixmap = None, .colormap = XCreateColormap(d, RootWindow(d, s), v.visual, AllocNone) };
 Window w = XCreateWindow(d, RootWindow(d, s), atoi(a[4]), D == 32 ? 420 : 0, 640, 400, 0, D, InputOutput, v.visual, CWBorderPixel | CWColormap | CWBackPixmap, &q); XMapRaised(d, w); XSync(d, 0); usleep(200000); GC g = XCreateGC(d, w, 0, 0); XSetForeground(d, g, 0x40ff40ff); XFillRectangle(d, w, g, 0, 0, 640, 400); XSync(d, 0);
 char c[600]; snprintf(c, sizeof c, "SAVER_BEELDEN=100 SAVER_ZAAD=3 XSCREENSAVER_WINDOW=%lu %s %s", w, a[2], a[3]); if (n > 5) { XMoveResizeWindow(d, w, atoi(a[4]), D == 32 ? 420 : 0, atoi(a[5]), atoi(a[5])); XSync(d, 0); if (!fork()) { usleep(600000); Display *e = XOpenDisplay(0); XMoveResizeWindow(e, w, atoi(a[4]), D == 32 ? 420 : 0, 640, 400); XSync(e, 0); _exit(0); } }
 if (system(c)) return 3; XImage *i = XGetImage(d, w, 0, 0, 640, 400, AllPlanes, ZPixmap); long door = 0, roze = 0, kleur = 0; for (int y = 0; y < 400; y++) for (int x = 0; x < 640; x++) { unsigned p = XGetPixel(i, x, y); door += D == 32 && p >> 24 != 255; roze += (p & 0xffffff) == 0xff40ff; kleur += (p & 0xffffff) > 0x202020; }
 printf("see-through %ld, left over %ld, drawn %ld\n", door, roze, kleur); return door || roze || kleur < 200; }
C
gcc -w -o $T/w $T/w.c -lX11 || exit 1; n=97; while [ -e /tmp/.X11-unix/X$n ]; do n=$((n+1)); done; Xvfb :$n -screen 0 2700x900x24 >/dev/null 2>&1 & X=$!; sleep 1; export DISPLAY=:$n
for d in 24 32; do x=0; for m in glans plaat tekst klok; do ( cd overlay/usr/share/anodizedos; r=$($T/w $d $T/saver $m $x); [ $? = 0 ] && echo "ok   depth $d $m: $r" || echo "FAIL depth $d $m: $r" ) & x=$((x+660)); done; wait $(jobs -p | grep -vx $X); x=0; for g in "tekst 10" "tekst 200" "glans 10" "plaat 200"; do set -- $g; ( cd overlay/usr/share/anodizedos; r=$($T/w $d $T/saver $1 $x $2); [ $? = 0 ] && echo "ok   depth $d $1 in a window that grew from $2: $r" || echo "FAIL depth $d $1 in a window that grew from $2: $r" ) & x=$((x+660)); done; wait $(jobs -p | grep -vx $X); done | tee $T/uit; grep -q FAIL $T/uit && f=1; [ $(grep -c '^ok' $T/uit) = 16 ] || f=1; exit $f
