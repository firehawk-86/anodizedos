/* loslaten.c: does releasing a key grab work when the unused field "status" holds rubbish? GTK 3 does this after every drag. Fails with Debian's libXi 1.8.4 on ppc64. */
#include <X11/Xlib.h>
#include <X11/extensions/XInput2.h>
#include <stdio.h>
static int fout; static int opvang(Display *d, XErrorEvent *e) { fout = e->error_code; printf("error %d, request %d/%d; ", e->error_code, e->request_code, e->minor_code); return 0; }
int main(void) {
    Display *d = XOpenDisplay(NULL); if (!d) { puts("no display"); return 2; } XSetErrorHandler(opvang); int groot = 2, klein = 2, op, ev, er; if (!XQueryExtension(d, "XInputExtension", &op, &ev, &er) || XIQueryVersion(d, &groot, &klein)) { puts("no XInput 2"); return 2; }
    unsigned char m[XIMaskLen(XI_LASTEVENT)] = {0}; XIEventMask k = {XIAllMasterDevices, sizeof m, m}; XISetMask(m, XI_KeyPress); XIGrabModifiers a = {0, 0}; int n = XIGrabKeycode(d, XIAllMasterDevices, 9, DefaultRootWindow(d), GrabModeAsync, GrabModeAsync, False, &k, 1, &a); XSync(d, False);
    XIGrabModifiers b = {0, 0x7ffd1234}; XIUngrabKeycode(d, XIAllMasterDevices, 9, DefaultRootWindow(d), 1, &b); XSync(d, False); printf("grab %d, release %s\n", n, fout ? "FAILS" : "good"); return !!fout; }
