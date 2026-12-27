// bureau-meet.c: how smoothly does the desktop follow the mouse? Moves the pointer along a line (over the dock) or drags a window by its title bar with XTEST,
// at RATE steps per second, and measures how often the watched window (or the root) is really redrawn (XDamage) and how long the X server lets a program wait.
// usage: bureau-meet hover X0 Y0 X1 Y1 SECONDS [WINDOW]   |   bureau-meet drag X0 Y0 X1 Y1 SECONDS [WINDOW]   |   bureau-meet still SECONDS [WINDOW]   |   bureau-meet rust WINDOW (returns 0.4 s after the last drawing)
#include <X11/Xlib.h>
#include <X11/extensions/XTest.h>
#include <X11/extensions/Xcomposite.h>
#include <X11/extensions/Xdamage.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec / 1e9; }
static void wait_until(double t) { double d = t - now(); if (d > 0) { struct timespec s = {(time_t)d, (long)((d - (time_t)d) * 1e9)}; nanosleep(&s, 0); } }
static int cmp(const void *a, const void *b) { double x = *(double *)a - *(double *)b; return x < 0 ? -1 : x > 0; }
static int ok(Display *d, XErrorEvent *e) { return 0; }
int main(int c, char **v) {
  Display *d = XOpenDisplay(0), *w = XOpenDisplay(0); if (!d || !w) return 1; XSetErrorHandler(ok);
  if (!strcmp(v[1], "rust")) { // wait until window v[2] has not been drawn in for 0.4 s (at most 15 s)
    Window q = strtoul(v[2], 0, 0); int e0, e1; XDamageQueryExtension(w, &e0, &e1); Damage k = XDamageCreate(w, q, XDamageReportNonEmpty); XSync(w, 0); double b = now(), l = b;
    while (now() - l < .4 && now() - b < 15) { while (XPending(w)) { XEvent e; XNextEvent(w, &e); if (e.type == e0 + XDamageNotify) { XDamageSubtract(w, k, None, None); l = now(); } } XSync(w, 0); wait_until(now() + .01); }
    return 0; }
  int still = !strcmp(v[1], "still"), drag = !strcmp(v[1], "drag"); double x0 = 0, y0 = 0, x1 = 0, y1 = 0, s; Window win = 0;
  if (still) { s = atof(v[2]); if (c > 3) win = strtoul(v[3], 0, 0); }
  else { x0 = atof(v[2]); y0 = atof(v[3]); x1 = atof(v[4]); y1 = atof(v[5]); s = atof(v[6]); if (c > 7) win = strtoul(v[7], 0, 0); }
  int ev, er, n = 0, frames = 0; static double lat[20000]; XDamageQueryExtension(w, &ev, &er); Damage dm = 0; int moves = 0; if (win) { dm = XDamageCreate(w, win, XDamageReportNonEmpty); } int beeld = 0, px = -1, py = -1; Damage out = 0; { Window ov = XCompositeGetOverlayWindow(w, DefaultRootWindow(w)), a, b, *k = 0; unsigned nk = 0; XQueryTree(w, ov, &a, &b, &k, &nk); out = XDamageCreate(w, nk ? k[nk - 1] : ov, XDamageReportNonEmpty); } XSync(w, 0);
  if (!still) { XTestFakeMotionEvent(d, -1, x0, y0, 0); XSync(d, 0); wait_until(now() + .3); if (drag) { XTestFakeButtonEvent(d, 1, 1, 0); XSync(d, 0); } }
  double t0 = now(), last = 0, gap = 0; const double rate = 100;
  for (;;) { double t = now() - t0; if (t > s) break;
    if (!still) { double p = .5 - .5 * cos(t * 2 * M_PI / 2.5); XTestFakeMotionEvent(d, -1, lrint(x0 + (x1 - x0) * p), lrint(y0 + (y1 - y0) * p), 0); }
    double a = now(); XSync(d, 0); if (n < 20000) lat[n++] = (now() - a) * 1000;
    while (XPending(w)) { XEvent e; XNextEvent(w, &e); if (e.type != ev + XDamageNotify) continue; if (((XDamageNotifyEvent *)&e)->damage == out) { XDamageSubtract(w, out, None, None); beeld++; } else { XDamageSubtract(w, dm, None, None); double f = now() - t0; if (frames && f - last > gap) gap = f - last; last = f; frames++; } }
    if (win) { Window z; int x = 0, y = 0; XTranslateCoordinates(w, win, DefaultRootWindow(w), 0, 0, &x, &y, &z); if (px >= 0 && (x != px || y != py)) moves++; px = x; py = y; }
    wait_until(t0 + t + 1 / rate); }
  double el = now() - t0; if (drag) { XTestFakeMotionEvent(d, -1, x0, y0, 0); XSync(d, 0); wait_until(now() + .2); XTestFakeButtonEvent(d, 1, 0, 0); XSync(d, 0); }
  qsort(lat, n, sizeof *lat, cmp); printf("%s: %.0f steps/s, window drawn %.1f/s, moved %.1f/s, screen %.1f pictures/s, longest gap %.0f ms, X answers in %.1f ms (middle), %.1f (95%%), %.1f (worst)\n", v[1], n / el, frames / el, moves / el, beeld / el, gap * 1000, lat[n / 2], lat[n * 95 / 100], lat[n - 1]);
  return 0; }
