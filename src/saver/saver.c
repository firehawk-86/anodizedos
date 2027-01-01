/* saver.c: the screensavers of AnodizedOS, for xfce4-screensaver (which hands over its window in XSCREENSAVER_WINDOW). anodizedos-saver glans|plaat|tekst|klok [MINUTES]
 * Made for a slow processor: everything is drawn once into the video card's memory, a picture only copies the few pieces that changed.
 * After MINUTES (or the number in ~/.config/anodizedos/scherm-zwart, or 5) the screen goes black, the screen itself is switched off and the program sleeps; the mouse or a key wakes it. */
#include <X11/Xlib.h>
#include <X11/Xutil.h>
#include <X11/extensions/dpms.h>
#include <cairo/cairo-xlib.h>
#include <pango/pangocairo.h>
#include <locale.h>
#include <math.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <time.h>
#include <unistd.h>
static Display *D; static Window V; static GC G; static Visual *vis; static int W, H, diep; static double eind; static int tel, vanaf, kijk; static double begin;
static char **arg; static int anders;   /* the window got another size, or lost what was in it: begin again */
static double nu(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec / 1e9; }
static double los(void) { return rand() / (RAND_MAX + 1.); }
/* the colours titanium takes when it is anodised, by voltage */
static const double TI[][3] = { {.62,.47,.20}, {.47,.22,.48}, {.20,.20,.62}, {.10,.40,.78}, {.35,.68,.86}, {.72,.80,.55}, {.90,.72,.28}, {.86,.42,.45}, {.55,.28,.62}, {.20,.42,.72}, {.18,.62,.62} };
#define NT 11
static void ti(double t, double *c) { t = fmod(fmod(t, 1) + 1, 1) * NT; int i = (int)t % NT, j = (i + 1) % NT; double f = t - floor(t); f = f * f * (3 - 2 * f); for (int k = 0; k < 3; k++) c[k] = TI[i][k] * (1 - f) + TI[j][k] * f; }
static cairo_t *op(Drawable d, int w, int h) { cairo_surface_t *s = cairo_xlib_surface_create(D, d, vis, w, h); cairo_t *c = cairo_create(s); cairo_surface_destroy(s); return c; }
/* a colour with every bit outside red, green and blue set: the window we get may have an alpha channel (the settings window's does), and plain 0 is see-through there, not black */
static unsigned long dicht(unsigned long kleur) { unsigned long m = vis->red_mask | vis->green_mask | vis->blue_mask; return kleur | (~m & (diep >= 32 ? 0xffffffffUL : (1UL << diep) - 1)); }
static void leeg(void) { XSetForeground(D, G, dicht(0)); XFillRectangle(D, V, G, 0, 0, W, H); }
/* Switch the screen itself off. Here, and not with a timer of X: this program only runs when nothing asked to keep the screen on, so a film in the browser is never cut off.
 * Seen to come back on the real X1900 (kernel 7.3.11-anodizedos with the clock repair of src/patch_schermuit.py) and GeForce 6600 LE, 2026-12-27; a card without one of these two drivers keeps the picture. An empty file /etc/anodizedos/scherm-aan or ~/.config/anodizedos/scherm-aan keeps the screen on. */
static void uit(void) {
    char p[4096], g[8] = ""; const char *h = getenv("HOME"); int a, b; FILE *f = fopen("/run/anodizedos-gpu", "r");
    if (f) { if (!fgets(g, sizeof g, f)) *g = 0; fclose(f); } if (!strncmp(g, "safe", 4) && !getenv("SAVER_UIT")) return;   /* a driver can be loaded for one card while the picture is the firmware's, on another */
    snprintf(p, sizeof p, "%s/.config/anodizedos/scherm-aan", h ? h : "");
    if (W < 640 || H < 480 || !access("/etc/anodizedos/scherm-aan", F_OK) || !access(p, F_OK) || (access("/sys/module/radeon", F_OK) && access("/sys/module/nouveau", F_OK) && !getenv("SAVER_UIT")) || !DPMSQueryExtension(D, &a, &b) || !DPMSCapable(D)) return;
    DPMSSetTimeouts(D, 0, 0, 0); DPMSEnable(D); DPMSForceLevel(D, DPMSModeOff); XSync(D, False); }
/* wait for the next picture; ends the program when the window goes, sleeps for good when the time is up */
static void volgende(double sec) {
    static double t; double n = nu(); if (t < n - 1) t = n; t += sec; XFlush(D);
    while (XPending(D)) { XEvent e; XNextEvent(D, &e); if ((e.type == ConfigureNotify && (e.xconfigure.width != W || e.xconfigure.height != H)) || e.type == MapNotify || (e.type == Expose && !e.xexpose.count)) anders = 1; if (e.type == DestroyNotify || (kijk && nu() > begin + 1 && (e.type == MotionNotify || e.type == ButtonPress || e.type == KeyPress))) exit(0); }
    if (anders && !kijk && nu() > begin + .25) { XSync(D, False); execv("/proc/self/exe", arg); }   /* the settings window starts us before its full-screen window has grown */
    if (tel && !--tel) exit(0);
    if (n > eind) { leeg(); XSync(D, False); uit(); for (;;) { XEvent e; XNextEvent(D, &e); if (e.type == DestroyNotify) exit(0); if (e.type == Expose) leeg(); } }
    n = nu(); if (t > n) { struct timespec r = { (time_t)(t - n), (long)(fmod(t - n, 1) * 1e9) }; nanosleep(&r, NULL); } }
static void pad(cairo_t *c, double g) { /* the A of the logo, g high (ontwerp-anodizedos/iconen.py) */
    static const double A[] = { 109,46, 147,46, 215,210, 169,210, 128,108, 87,210, 41,210 }, B[] = { 140.9,140, 155.4,176, 120,176 }; double q = g / 164;
    for (int i = 0; i < 14; i += 2) cairo_line_to(c, (A[i] - 41) * q, (A[i + 1] - 46) * q); cairo_close_path(c); cairo_new_sub_path(c); for (int i = 0; i < 6; i += 2) cairo_line_to(c, (B[i] - 41) * q, (B[i + 1] - 46) * q); cairo_close_path(c); }

/* 1. glans: the logo glides over the screen and slowly takes on another colour; every side it touches starts the next one */
static void glans(void) {
    int g = H * .30, b = g * 1.061 + 2, r = 3; double x = los() * (W - b), y = los() * (H - g), v = H * .045, dx = los() < .5 ? v : -v, dy = los() < .5 ? v * .72 : -v * .72, k = los(); 
    Pixmap p = XCreatePixmap(D, V, b + 2 * r, g + 2 * r, diep); cairo_t *c = op(p, b + 2 * r, g + 2 * r); leeg(); const double f = 1 / 25.;
    for (int n = 0;; n++) {
        if (n % 3 == 0) { double q[3]; cairo_set_source_rgb(c, 0, 0, 0); cairo_paint(c); cairo_pattern_t *m = cairo_pattern_create_linear(0, 0, b, g); for (int i = 0; i <= 4; i++) { ti(k + i * .055, q); double l = .82 + .30 * exp(-pow((i / 4. - fmod(n * .0022, 1.6) + .3) * 5, 2)); cairo_pattern_add_color_stop_rgb(m, i / 4., fmin(1, q[0] * l), fmin(1, q[1] * l), fmin(1, q[2] * l)); }
            cairo_save(c); cairo_translate(c, r, r); pad(c, g); cairo_restore(c); cairo_set_source(c, m); cairo_fill(c); cairo_pattern_destroy(m); cairo_surface_flush(cairo_get_target(c)); }
        x += dx * f; y += dy * f; k += .00035; if (x < 0 || x > W - b) { dx = -dx; x = x < 0 ? 0 : W - b; k += .09; } if (y < 0 || y > H - g) { dy = -dy; y = y < 0 ? 0 : H - g; k += .09; }
        int nx = x, ny = y; XCopyArea(D, p, V, G, 0, 0, b + 2 * r, g + 2 * r, nx - r, ny - r); volgende(f); } } /* the black edge of the picture wipes its own trail: it never moves more than r at once */

/* 2. plaat: a perforated plate over which light in the colours of titanium wanders */
#define TR 48
static void plaat(void) {
    double m = H / 26.; int nx = W / m + 2, ny = H / (m * .866) + 2, z = ceil(m); unsigned char *oud = malloc(nx * ny); memset(oud, 255, nx * ny); Pixmap p = XCreatePixmap(D, V, z * TR, z, diep); cairo_t *c = op(p, z * TR, z); cairo_set_source_rgb(c, .035, .037, .042); cairo_paint(c);
    for (int i = 0; i < TR; i++) { double l = i / (TR - 1.), q[3]; ti(.18 + l * .62, q); double a = .05 + .95 * l * l; for (int k = 0; k < 3; k++) q[k] = .07 * (1 - l) + q[k] * a; double x = i * z + z / 2., y = z / 2., r = m * (.30 + .10 * l);
        cairo_pattern_t *g = cairo_pattern_create_radial(x - r * .3, y - r * .4, r * .1, x, y, r); cairo_pattern_add_color_stop_rgb(g, 0, fmin(1, q[0] * 1.25), fmin(1, q[1] * 1.25), fmin(1, q[2] * 1.25)); cairo_pattern_add_color_stop_rgb(g, 1, q[0] * .8, q[1] * .8, q[2] * .8); cairo_set_source(c, g); cairo_arc(c, x, y, r, 0, 7); cairo_fill(c); cairo_pattern_destroy(g); }
    cairo_surface_flush(cairo_get_target(c)); XSetForeground(D, G, dicht(0x09090b)); XFillRectangle(D, V, G, 0, 0, W, H); double a = los() * 99;
    for (double t = a;; t += 1 / 15.) { double lx[3], ly[3]; for (int i = 0; i < 3; i++) { lx[i] = W * (.5 + .46 * sin(t * (.071 + .023 * i) + i * 2.1)); ly[i] = H * (.5 + .42 * sin(t * (.093 - .017 * i) + i * 1.3)); }
        for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) { double x = (i + (j & 1 ? .5 : 0)) * m, y = j * m * .866, l = .5 + .5 * sin(x / W * 5 + y / H * 3 - t * .35), s = .26 * l * l; for (int k = 0; k < 3; k++) { double ex = (x - lx[k]) / H, ey = (y - ly[k]) / H, e = 1 - (ex * ex + ey * ey) * (3.2 + 1.8 * k); if (e > 0) s += .80 * e * e; }
            int n = s >= 1 ? TR - 1 : s * (TR - 1) + .5, o = oud[j * nx + i]; if (o == 255 || n != o) { if (n != o) { oud[j * nx + i] = n; XCopyArea(D, p, V, G, n * z, 0, z, z, x - m / 2, y - m / 2); } } }
        volgende(1 / 15.); } }

/* 3. tekst: the logo in characters, put together and taken apart in several ways */
#define KL 12
static gunichar abc[160]; static int na;
static int teken(gunichar u) { for (int i = 0; i < na; i++) if (abc[i] == u) return i; if (na < 160) { abc[na] = u; return na++; } return 0; }
static void tekst(void) {
    static struct { int k, r, g; double t, u; } cel[4000]; int n = 0, kol = 0, rg = 0; teken(' '); FILE *f = fopen("/usr/share/anodizedos/logo.txt", "r"); if (!f) f = fopen("logo.txt", "r"); char l[4096]; int k0 = 9999;
    while (f && fgets(l, sizeof l, f)) { int k = 0; for (char *p = l; *p && *p != '\n';) { if (*p == 27) { while (*p && *p != 'm') p++; if (*p) p++; continue; } gunichar u = g_utf8_get_char_validated(p, -1); if (u == (gunichar)-1 || u == (gunichar)-2) break; p = g_utf8_next_char(p); if (u == 0x2588 && n && cel[n-1].r == rg && cel[n-1].k == k - 1 && cel[n-1].g == teken(0x25E3)) cel[n-1].g = teken(u); /* the folded piece touches the leg: no notch */ if (u != ' ' && n < 3600) { cel[n].k = k; cel[n].r = rg; cel[n++].g = teken(u); if (k > kol) kol = k; if (k < k0) k0 = k; } k++; } rg++; } if (f) fclose(f);
    const char *nm = "A n o d i z e d O S"; int br = kol - k0 + 1; for (int i = 0; i < n; i++) cel[i].k -= k0; for (int i = 0; nm[i]; i++) if (nm[i] != ' ') { cel[n].k = (br - (int)strlen(nm)) / 2 + i; cel[n].r = rg + 1; cel[n++].g = teken(nm[i]); } rg += 2;
    for (const char *p = "0123456789<>/=+*#%&$@!?ABCDEFXZ{}[]"; *p; p++) teken(*p); int nr = na;
    int ch = H * .62 / rg, cw; PangoFontDescription *fd = pango_font_description_from_string("JetBrains Mono, DejaVu Sans Mono, monospace"); Pixmap t0 = XCreatePixmap(D, V, 8, 8, diep); cairo_t *c = op(t0, 8, 8); PangoLayout *la; int gw, gh; pango_font_description_set_absolute_size(fd, 100 * PANGO_SCALE); la = pango_cairo_create_layout(c); pango_layout_set_font_description(la, fd); pango_layout_set_text(la, "█", -1); pango_layout_get_pixel_size(la, &gw, &gh); double sz = 100. * ch / gh; cw = (int)(gw * sz / 100 + .5); g_object_unref(la); cairo_destroy(c);
    pango_font_description_set_absolute_size(fd, sz * PANGO_SCALE); Pixmap p = XCreatePixmap(D, V, na * cw, KL * ch, diep); c = op(p, na * cw, KL * ch); cairo_set_source_rgb(c, 0, 0, 0); cairo_paint(c); la = pango_cairo_create_layout(c); pango_layout_set_font_description(la, fd);
    for (int i = 1; i < na; i++) { char u[8]; u[g_unichar_to_utf8(abc[i], u)] = 0; pango_layout_set_text(la, u, -1); for (int k = 0; k < KL; k++) { double q[3]; ti(.22 + .62 * k / KL, q); cairo_save(c); cairo_rectangle(c, i * cw, k * ch, cw, ch); cairo_clip(c); cairo_set_source_rgb(c, fmin(1, q[0] * 1.15), fmin(1, q[1] * 1.15), fmin(1, q[2] * 1.15)); int X = i * cw, Y = k * ch, blok = abc[i] == 0x2588 ? 15 : abc[i] == 0x25E2 ? 14 : abc[i] == 0x25E3 ? 13 : abc[i] == 0x25E4 ? 7 : abc[i] == 0x25E5 ? 11 : 0; /* the blocks of the logo: drawn here, fonts leave gaps between them */
            if (blok) { if (blok != 14) cairo_line_to(c, X, Y); if (blok != 13) cairo_line_to(c, X + cw, Y); if (blok != 7) cairo_line_to(c, X + cw, Y + ch); if (blok != 11) cairo_line_to(c, X, Y + ch); cairo_close_path(c); cairo_set_antialias(c, blok == 15 ? CAIRO_ANTIALIAS_NONE : CAIRO_ANTIALIAS_DEFAULT); cairo_fill(c); } else { cairo_move_to(c, X, Y); pango_cairo_show_layout(c, la); } cairo_restore(c); } }
    cairo_surface_flush(cairo_get_target(c)); int GK = W / cw, GR = H / ch, ox = (GK - br) / 2, oy = (GR - rg) / 2; short *ol = malloc(GK * GR * sizeof *ol), *ne = malloc(GK * GR * sizeof *ne); memset(ol, 0, GK * GR * sizeof *ol); leeg(); int px = (W - GK * cw) / 2, py = (H - GR * ch) / 2;
    for (int ef = rand() % 5;; ef = (ef + 1 + rand() % 4) % 5) { for (int i = 0; i < n; i++) { cel[i].u = los(); cel[i].t = ef == 0 ? los() * 2.2 : ef == 1 ? cel[i].k * .035 + los() * .9 : ef == 2 ? (rg - cel[i].r) * .11 + los() * .8 : ef == 3 ? hypot(cel[i].k - br / 2., (cel[i].r - rg / 2.) * 2) * .06 : los() * 1.6; }
        const double HOU = 9, UIT = 3; double kl = los() * KL;
        for (double t = 0; t < 4 + HOU + UIT; t += 1 / 20.) { memset(ne, 0, GK * GR * sizeof *ne); for (int i = 0; i < n; i++) { double e = t - cel[i].t; if (t > 4 + HOU) { double w = t - 4 - HOU - cel[i].u * 2.2; if (w > .5) continue; if (w > 0) { int kk = ox + cel[i].k, rr = oy + cel[i].r + (int)(w * w * 40 * cel[i].u); if (rr < GR) ne[rr * GK + kk] = (nr - 1 - rand() % 34) + 200 * (i % KL); continue; } }
                if (e < 0 && ef != 4) continue; double kk = ox + cel[i].k, rr = oy + cel[i].r; int g = cel[i].g, col = ((int)(cel[i].k * .12 + cel[i].r * .35 + kl + t * .7)) % KL;
                if (ef == 0 && e < .7) g = nr - 1 - rand() % 34; else if (ef == 1 && e < .35) { g = nr - 1 - rand() % 34; col = 5; } else if (ef == 2 && e < .6) { double w = 1 - e / .6; rr -= w * w * (oy + cel[i].r + 1); } else if (ef == 3 && e < .25) { g = teken('*'); col = 6; } else if (ef == 4) { double w = 1 - fmin(1, fmax(0, t - cel[i].t) / 1.6); w = w * w * w; kk += w * (cel[i].u - .5) * GK * 1.6; rr += w * (sin(cel[i].u * 91) * .5) * GR * 1.6; }
                int a = lround(kk), b = lround(rr); if (a >= 0 && a < GK && b >= 0 && b < GR) ne[b * GK + a] = g + 200 * col; }
            for (int i = 0; i < GK * GR; i++) if (ne[i] != ol[i]) { ol[i] = ne[i]; int g = ne[i] % 200, k = ne[i] / 200; XCopyArea(D, p, V, G, g * cw, k * ch, cw, ch, px + i % GK * cw, py + i / GK * ch); }
            volgende(1 / 20.); }
        for (int i = 0; i < 16; i++) volgende(1 / 20.); } }

/* 4. klok: the time, large and quiet, every minute in another place */
static void klok(void) {
    char a[16], b[80], o[16] = ""; double k = los(); leeg(); int bw = W * .62, bh = H * .42; Pixmap p = XCreatePixmap(D, V, bw, bh, diep); cairo_t *c = op(p, bw, bh);
    for (;;) { time_t t = time(NULL); struct tm *m = localtime(&t); strftime(a, sizeof a, "%H:%M", m); if (strcmp(a, o)) { strcpy(o, a); strftime(b, sizeof b, "%A %-d %B", m); int x = los() * (W - bw), y = los() * (H - bh), w, h, w2, h2; k += .037; cairo_set_source_rgb(c, 0, 0, 0); cairo_paint(c); PangoLayout *l = pango_cairo_create_layout(c), *l2 = pango_cairo_create_layout(c); PangoFontDescription *f = pango_font_description_from_string("Inter Light, Inter, sans-serif"); PangoAttrList *at = pango_attr_list_new(); pango_attr_list_insert(at, pango_attr_font_features_new("tnum=1")); pango_layout_set_attributes(l, at); pango_attr_list_unref(at);
            pango_font_description_set_absolute_size(f, bh * .62 * PANGO_SCALE); pango_layout_set_font_description(l, f); pango_layout_set_text(l, a, -1); pango_layout_get_pixel_size(l, &w, &h); pango_font_description_set_absolute_size(f, bh * .105 * PANGO_SCALE); pango_layout_set_font_description(l2, f); pango_layout_set_text(l2, b, -1); pango_layout_get_pixel_size(l2, &w2, &h2); pango_font_description_free(f);
            cairo_pattern_t *g = cairo_pattern_create_linear((bw - w) / 2, 0, (bw + w) / 2, h); for (int i = 0; i <= 5; i++) { double q[3]; ti(k + i * .06, q); cairo_pattern_add_color_stop_rgb(g, i / 5., fmin(1, q[0] * 1.1), fmin(1, q[1] * 1.1), fmin(1, q[2] * 1.1)); } cairo_set_source(c, g); cairo_move_to(c, (bw - w) / 2, 0); pango_cairo_show_layout(c, l); cairo_pattern_destroy(g);
            cairo_set_source_rgb(c, .55, .57, .60); cairo_move_to(c, (bw - w2) / 2, h * .92); pango_cairo_show_layout(c, l2); cairo_surface_flush(cairo_get_target(c)); g_object_unref(l); g_object_unref(l2); leeg(); XCopyArea(D, p, V, G, 0, 0, bw, bh, x, y); }
        volgende(vanaf ? .1 : 1); } }

int main(int n, char **a) { arg = a;
    const char *w = getenv("XSCREENSAVER_WINDOW"), *m = n > 1 ? a[1] : "glans"; setlocale(LC_ALL, ""); if (!(D = XOpenDisplay(NULL))) return 1; setpriority(PRIO_PROCESS, 0, 10); double min = 0; { char p[4096]; const char *h = getenv("HOME"); FILE *f; snprintf(p, sizeof p, "%s/.config/anodizedos/scherm-zwart", h ? h : ""); if ((f = fopen(p, "r"))) { if (fscanf(f, "%lf", &min) != 1) min = 0; fclose(f); } } if (n > 2) min = atof(a[2]); eind = nu() + 60 * (min > 0 ? min : 5); if (getenv("SAVER_BEELDEN")) { tel = atoi(getenv("SAVER_BEELDEN")); vanaf = 1; } srand(getenv("SAVER_ZAAD") ? atoi(getenv("SAVER_ZAAD")) : time(NULL) ^ getpid());
    kijk = n > 3; begin = nu(); if (kijk) { /* a look at it from the First Steps window: over everything, until the mouse or a key moves */
        int s = DefaultScreen(D); XSetWindowAttributes q = { .override_redirect = True, .background_pixel = BlackPixel(D, s), .event_mask = PointerMotionMask | ButtonPressMask | KeyPressMask }; Pixmap l = XCreateBitmapFromData(D, RootWindow(D, s), "\0", 1, 1); XColor z = { 0 }; q.cursor = XCreatePixmapCursor(D, l, l, &z, &z, 0, 0);
        V = XCreateWindow(D, RootWindow(D, s), 0, 0, DisplayWidth(D, s), DisplayHeight(D, s), 0, CopyFromParent, InputOutput, CopyFromParent, CWOverrideRedirect | CWBackPixel | CWEventMask | CWCursor, &q); XMapRaised(D, V); XSync(D, False); usleep(100000); XGrabKeyboard(D, V, True, GrabModeAsync, GrabModeAsync, CurrentTime); XGrabPointer(D, V, True, PointerMotionMask | ButtonPressMask, GrabModeAsync, GrabModeAsync, V, None, CurrentTime);
    } else if (w && *w) V = strtoul(w, NULL, 0); else { int s = DefaultScreen(D); V = XCreateSimpleWindow(D, RootWindow(D, s), 0, 0, DisplayWidth(D, s), DisplayHeight(D, s), 0, 0, 0); XMapRaised(D, V); XSync(D, False); usleep(200000); }
    XWindowAttributes i; if (!V || !XGetWindowAttributes(D, V, &i)) return 1; W = i.width; H = i.height; vis = i.visual; diep = i.depth; G = XCreateGC(D, V, 0, NULL); XSetGraphicsExposures(D, G, False); XSelectInput(D, V, StructureNotifyMask | ExposureMask | (kijk ? PointerMotionMask | ButtonPressMask | KeyPressMask : 0)); for (int k = 0; (W < 40 || H < 30) && k < 60; k++) { usleep(50000); if (!XGetWindowAttributes(D, V, &i)) return 1; W = i.width; H = i.height; } if (W < 40 || H < 30) return 1; begin = nu();
    !strcmp(m, "plaat") ? plaat() : !strcmp(m, "tekst") ? tekst() : !strcmp(m, "klok") ? klok() : glans(); return 0; }
