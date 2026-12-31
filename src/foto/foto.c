/* foto.c: pictures of the screen, for Print Screen (F13 on an Apple keyboard).
 * anodizedos-foto          the screen stands still: drag for a part, click a window for that window, click beside the windows (or Return) for everything. Esc, the right button or the key again: never mind.
 * anodizedos-foto scherm   everything, at once
 * The picture goes to the Pictures folder and to the clipboard, and a message offers to open it. Then the program sleeps for as long as its picture is on the clipboard: that is how copying works in X.
 * Only Xlib, no GTK: the screen must stand still the moment the key is pressed, also on a G5. */
#include <X11/Xlib.h>
#include <X11/Xutil.h>
#include <X11/Xatom.h>
#include <X11/XKBlib.h>
#include <X11/XF86keysym.h>
#include <X11/cursorfont.h>
#include <X11/keysym.h>
#include <X11/extensions/Xcomposite.h>
#include <X11/extensions/shape.h>
#include <cairo/cairo-xlib.h>
#include <pango/pangocairo.h>
#include <errno.h>
#include <fcntl.h>
#include <locale.h>
#include <png.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
static Display *D; static Window R, V, T; static Visual *vis; static GC G; static int W, H, diep, nl; static Pixmap licht, donker; static unsigned long lijn;
typedef struct { int x, y, w, h; } Vak;
static Vak *ven; static Window *wie; static int nven, mis; static Vak nu;
static const char *t(const char *a, const char *b) { return nl ? a : b; }
static Atom at(const char *n) { return XInternAtom(D, n, False); }
static int stil(Display *d, XErrorEvent *e) { (void)d; (void)e; mis = 1; return 0; }   /* a window that closed just now is no reason to stop */
static cairo_t *op(Drawable d, int w, int h) { cairo_surface_t *s = cairo_xlib_surface_create(D, d, vis, w, h); cairo_t *c = cairo_create(s); cairo_surface_destroy(s); return c; }

/* a list of numbers that belongs to a window; NULL when it has none */
static unsigned long *lijst(Window w, const char *naam, unsigned long *n)
{
    Atom a; int f; unsigned long rest; unsigned char *p = NULL; *n = 0;
    if (XGetWindowProperty(D, w, at(naam), 0, 4096, False, AnyPropertyType, &a, &f, n, &rest, &p) != Success || f != 32 || !*n) { if (p) XFree(p); *n = 0; return NULL; }
    return (unsigned long *)p;
}
static int heeft(Window w, const char *naam, const char *wat) { unsigned long n, *l = lijst(w, naam, &n); int r = 0; for (unsigned long i = 0; i < n; i++) r |= l[i] == at(wat); if (l) XFree(l); return r; }
static Vak binnen(Vak v) { if (v.x < 0) v.w += v.x, v.x = 0; if (v.y < 0) v.h += v.y, v.y = 0; if (v.x + v.w > W) v.w = W - v.x; if (v.y + v.h > H) v.h = H - v.y; return v; }
/* the windows on this desktop with their frames, the one on top first; not the bar, the dock and the desktop itself */
static void vensters(void)
{
    unsigned long n, m, *l = lijst(R, "_NET_CLIENT_LIST_STACKING", &n), *p, blad = 0; if ((p = lijst(R, "_NET_CURRENT_DESKTOP", &m))) { blad = p[0]; XFree(p); }
    ven = calloc(n + 1, sizeof *ven); wie = calloc(n + 1, sizeof *wie);
    for (unsigned long i = n; i-- > 0;) {
        Window w = l[i], k; XWindowAttributes a; Vak v; long op = -1;
        if (!XGetWindowAttributes(D, w, &a) || a.map_state != IsViewable || heeft(w, "_NET_WM_STATE", "_NET_WM_STATE_HIDDEN") || heeft(w, "_NET_WM_WINDOW_TYPE", "_NET_WM_WINDOW_TYPE_DOCK") || heeft(w, "_NET_WM_WINDOW_TYPE", "_NET_WM_WINDOW_TYPE_DESKTOP")) continue;
        if ((p = lijst(w, "_NET_WM_DESKTOP", &m))) { op = (p[0] & 0xffffffffUL) == 0xffffffffUL ? -1 : (long)p[0]; XFree(p); }
        if (op >= 0 && op != (long)blad) continue;
        v.w = a.width; v.h = a.height; XTranslateCoordinates(D, w, R, 0, 0, &v.x, &v.y, &k);
        if ((p = lijst(w, "_GTK_FRAME_EXTENTS", &m))) { if (m == 4) v.x += p[0], v.y += p[2], v.w -= p[0] + p[1], v.h -= p[2] + p[3]; XFree(p); }   /* a window that draws its own shadow */
        else if ((p = lijst(w, "_NET_FRAME_EXTENTS", &m))) { if (m == 4) v.x -= p[0], v.y -= p[2], v.w += p[0] + p[1], v.h += p[2] + p[3]; XFree(p); }
        v = binnen(v); if (v.w > 8 && v.h > 8) wie[nven] = w, ven[nven++] = v;
    }
    if (l) XFree(l);
}
static int welk(int x, int y) { for (int i = 0; i < nven; i++) if (x >= ven[i].x && y >= ven[i].y && x < ven[i].x + ven[i].w && y < ven[i].y + ven[i].h) return i; return -1; }
static Vak onder(int x, int y) { int i = welk(x, y); return i < 0 ? (Vak){ 0 } : ven[i]; }
/* a window with another one partly over it: put all of it in the picture. The compositor keeps every window whole; without one the picture stays what was on the screen */
static void heel(int i)
{
    int j = 0; for (; j < i; j++) if (ven[j].x < ven[i].x + ven[i].w && ven[i].x < ven[j].x + ven[j].w && ven[j].y < ven[i].y + ven[i].h && ven[i].y < ven[j].y + ven[j].h) break;
    if (j == i) return;
    Window f = wie[i], r, ouder, *k; unsigned nk; XWindowAttributes a; int n = 0, orde, b;   /* f: the frame, which is what the compositor keeps */
    for (;;) { k = NULL; if (!XQueryTree(D, f, &r, &ouder, &k, &nk)) return; if (k) XFree(k); if (ouder == R || !ouder) break; f = ouder; }
    if (!XCompositeQueryExtension(D, &n, &b) || !XGetWindowAttributes(D, f, &a)) return;
    XSync(D, False); mis = 0; Pixmap p = XCompositeNameWindowPixmap(D, f); XSync(D, False); if (mis) return;
    cairo_surface_t *s = cairo_xlib_surface_create(D, p, a.visual, a.width, a.height); cairo_t *c = op(licht, W, H); XRectangle *q = XShapeGetRectangles(D, f, ShapeBounding, &n, &orde);   /* the round corners are not part of the window */
    for (int m = 0; q && m < n; m++) cairo_rectangle(c, a.x + q[m].x, a.y + q[m].y, q[m].width, q[m].height);
    if (q && n) cairo_clip(c);
    cairo_set_source_surface(c, s, a.x, a.y); cairo_paint(c); cairo_surface_flush(cairo_get_target(c)); cairo_destroy(c); cairo_surface_destroy(s); if (q) XFree(q); XFreePixmap(D, p); XSync(D, False);
}

/* show v bright, with a line around it, and the rest dark; only what changes is drawn */
static void toon(Vak v)
{
    if (!memcmp(&v, &nu, sizeof v)) return;
    Region a = XCreateRegion(), b = XCreateRegion(), c = XCreateRegion(); XRectangle q = { nu.x, nu.y, nu.w, nu.h }, r = { v.x, v.y, v.w, v.h };
    if (nu.w) XUnionRectWithRegion(&q, a, a);
    if (v.w) XUnionRectWithRegion(&r, b, b);
    XSubtractRegion(a, b, c); if (!XEmptyRegion(c)) { XSetRegion(D, G, c); XCopyArea(D, donker, V, G, nu.x, nu.y, nu.w, nu.h, nu.x, nu.y); XSetClipMask(D, G, None); }
    if (v.w) { XCopyArea(D, licht, V, G, v.x, v.y, v.w, v.h, v.x, v.y); XSetForeground(D, G, lijn); for (int i = 0; i < 2; i++) if (v.w > 2 * i + 1 && v.h > 2 * i + 1) XDrawRectangle(D, V, G, v.x + i, v.y + i, v.w - 1 - 2 * i, v.h - 1 - 2 * i); }
    XDestroyRegion(a); XDestroyRegion(b); XDestroyRegion(c); nu = v; XFlush(D);
}
/* what you can do, in a small dark panel near the bottom, until the first click */
static void tip(void)
{
    cairo_surface_t *s = cairo_image_surface_create(CAIRO_FORMAT_A8, 1, 1); cairo_t *c = cairo_create(s); PangoLayout *l = pango_cairo_create_layout(c); PangoFontDescription *f = pango_font_description_from_string("Inter 11"); int w, h; Pixmap p;
    pango_layout_set_font_description(l, f); pango_layout_set_text(l, t("Sleep voor een stuk  ·  klik op een venster  ·  klik ernaast voor alles  ·  Esc: toch niet", "Drag for a part  ·  click a window  ·  click beside it for everything  ·  Esc: never mind"), -1);
    pango_layout_get_pixel_size(l, &w, &h); w += 32; h += 18; if (w > W) w = W; p = XCreatePixmap(D, R, w, h, diep); cairo_t *d = op(p, w, h);
    cairo_set_source_rgb(d, .13, .13, .14); cairo_paint(d); cairo_set_source_rgb(d, .33, .33, .35); cairo_set_line_width(d, 1); cairo_rectangle(d, .5, .5, w - 1, h - 1); cairo_stroke(d);
    cairo_set_source_rgb(d, .93, .93, .94); cairo_move_to(d, 16, 9); pango_cairo_update_layout(d, l); pango_cairo_show_layout(d, l); cairo_surface_flush(cairo_get_target(d)); cairo_destroy(d);
    T = XCreateSimpleWindow(D, V, (W - w) / 2, H - h - H / 8, w, h, 0, 0, 0); XSetWindowBackgroundPixmap(D, T, p); XFreePixmap(D, p); XMapWindow(D, T); g_object_unref(l); pango_font_description_free(f); cairo_destroy(c); cairo_surface_destroy(s);
}
static int ingedrukt(KeyCode k) { char m[32]; XQueryKeymap(D, m); return k && (m[k / 8] >> (k % 8) & 1); }
/* let the user choose; an empty box = never mind */
static Vak kies(Time *tijd)
{
    XSetWindowAttributes a = { .override_redirect = True, .background_pixmap = donker, .cursor = XCreateFontCursor(D, XC_crosshair), .event_mask = ButtonPressMask | ButtonReleaseMask | PointerMotionMask | KeyPressMask | KeyReleaseMask | StructureNotifyMask };
    V = XCreateWindow(D, R, 0, 0, W, H, 0, diep, InputOutput, vis, CWOverrideRedirect | CWBackPixmap | CWCursor | CWEventMask, &a); tip(); XMapRaised(D, V); XEvent e; XWindowEvent(D, V, StructureNotifyMask, &e);
    int muis = 0, toets = 0, bezig = 0, x0 = 0, y0 = 0, x, y, d; unsigned m; Window w; Vak leeg = { 0 }, uit = leeg;
    for (int i = 0; i < 100 && !(muis && toets); i++) {   /* the key that started us may still be held, and with it the keyboard */
        if (!muis) muis = XGrabPointer(D, V, False, ButtonPressMask | ButtonReleaseMask | PointerMotionMask, GrabModeAsync, GrabModeAsync, None, a.cursor, CurrentTime) == GrabSuccess;
        if (!toets) toets = XGrabKeyboard(D, V, False, GrabModeAsync, GrabModeAsync, CurrentTime) == GrabSuccess;
        if (!(muis && toets)) usleep(20000);
    }
    if (!muis) { fprintf(stderr, "anodizedos-foto: another program holds the mouse\n"); return leeg; }
    KeyCode k1 = XKeysymToKeycode(D, XK_Print), k2 = XKeysymToKeycode(D, XF86XK_Tools); XkbSetDetectableAutoRepeat(D, True, NULL); int vast = ingedrukt(k1) || ingedrukt(k2);
    if (XQueryPointer(D, R, &w, &w, &x, &y, &d, &d, &m)) toon(onder(x, y));
    for (;;) {
        XNextEvent(D, &e);
        if (e.type == KeyRelease && (e.xkey.keycode == k1 || e.xkey.keycode == k2)) vast = 0;
        if (e.type == KeyPress) {
            KeySym k = XkbKeycodeToKeysym(D, e.xkey.keycode, 0, 0); *tijd = e.xkey.time;
            if (k == XK_Escape || ((e.xkey.keycode == k1 || e.xkey.keycode == k2) && !vast)) break;
            if (k == XK_Return || k == XK_KP_Enter) { uit = (Vak){ 0, 0, W, H }; break; }
        }
        if (e.type == ButtonPress) {
            if (e.xbutton.button == 3) break;
            if (e.xbutton.button == 1) { bezig = 1; x0 = e.xbutton.x; y0 = e.xbutton.y; XUnmapWindow(D, T); }
        }
        if (e.type == MotionNotify) {
            while (XCheckTypedWindowEvent(D, V, MotionNotify, &e)) ;
            x = e.xmotion.x; y = e.xmotion.y; if (bezig && (abs(x - x0) > 4 || abs(y - y0) > 4)) bezig = 2;
            toon(bezig == 2 ? (Vak){ x < x0 ? x : x0, y < y0 ? y : y0, abs(x - x0) + 1, abs(y - y0) + 1 } : bezig ? nu : onder(x, y));
        }
        if (e.type == ButtonRelease && e.xbutton.button == 1 && bezig) { *tijd = e.xbutton.time; x = e.xbutton.x; y = e.xbutton.y; uit = bezig == 2 ? (Vak){ x < x0 ? x : x0, y < y0 ? y : y0, abs(x - x0) + 1, abs(y - y0) + 1 } : onder(x0, y0); if (bezig == 1 && welk(x0, y0) >= 0) heel(welk(x0, y0)); if (!uit.w) uit = (Vak){ 0, 0, W, H }; break; }
    }
    XUngrabKeyboard(D, CurrentTime); XUngrabPointer(D, CurrentTime); XDestroyWindow(D, V); XFreePixmap(D, donker); XFlush(D); return binnen(uit);
}

/* the picture as a PNG file in memory. Fast rather than small: a G5 needs seconds for the last tenth */
static unsigned char *png; static size_t npng, ruimte;
static void erbij(png_structp p, png_bytep b, png_size_t n) { if (npng + n > ruimte) { ruimte = (npng + n) * 2; if (!(png = realloc(png, ruimte))) png_error(p, "memory"); } memcpy(png + npng, b, n); npng += n; }
static void niets(png_structp p) { (void)p; }
static int maakpng(const unsigned char *rgb, int w, int h)
{
    png_structp p = png_create_write_struct(PNG_LIBPNG_VER_STRING, NULL, NULL, NULL); png_infop i = p ? png_create_info_struct(p) : NULL; npng = 0; if (!i) return 0;
    if (setjmp(png_jmpbuf(p))) { png_destroy_write_struct(&p, &i); return 0; }
    png_set_write_fn(p, NULL, erbij, niets); png_set_IHDR(p, i, w, h, 8, PNG_COLOR_TYPE_RGB, PNG_INTERLACE_NONE, PNG_COMPRESSION_TYPE_DEFAULT, PNG_FILTER_TYPE_DEFAULT); png_set_compression_level(p, 2); png_set_filter(p, 0, PNG_FILTER_SUB); png_write_info(p, i);
    for (int y = 0; y < h; y++) png_write_row(p, (png_bytep)rgb + (size_t)y * w * 3);
    png_write_end(p, NULL); png_destroy_write_struct(&p, &i); return 1;
}
static int schuif(unsigned long m) { int s = 0; while (m && !(m & 1)) m >>= 1, s++; return s; }
static unsigned char *haal(Vak v)
{
    XImage *im = XGetImage(D, licht, v.x, v.y, v.w, v.h, AllPlanes, ZPixmap); unsigned char *rgb = im ? malloc((size_t)v.w * v.h * 3) : NULL, *q = rgb; if (!rgb) return NULL;
    int r = schuif(vis->red_mask), g = schuif(vis->green_mask), b = schuif(vis->blue_mask), snel = im->bits_per_pixel == 32 && vis->red_mask >> r == 255, msb = im->byte_order == MSBFirst;
    for (int y = 0; y < v.h; y++) for (int x = 0; x < v.w; x++, q += 3) {
        unsigned long p; if (snel) { unsigned char *s = (unsigned char *)im->data + (size_t)y * im->bytes_per_line + x * 4; p = msb ? (unsigned long)s[0] << 24 | s[1] << 16 | s[2] << 8 | s[3] : (unsigned long)s[3] << 24 | s[2] << 16 | s[1] << 8 | s[0]; } else p = XGetPixel(im, x, y);
        q[0] = ((p & vis->red_mask) >> r) * 255 / (vis->red_mask >> r); q[1] = ((p & vis->green_mask) >> g) * 255 / (vis->green_mask >> g); q[2] = ((p & vis->blue_mask) >> b) * 255 / (vis->blue_mask >> b);
    }
    XDestroyImage(im); return rgb;
}
static int schrijf(const char *f, int vlag) { int d = open(f, O_WRONLY | O_CREAT | O_CLOEXEC | vlag, 0600); size_t n = 0; if (d < 0) return 0; while (n < npng) { ssize_t k = write(d, png + n, npng - n); if (k <= 0) { if (k < 0 && errno == EINTR) continue; k = errno; close(d); unlink(f); errno = k; return 0; } n += k; } return !close(d); }
/* the message: with a small picture of the picture, and a button that opens it */
static void meld(const char *kop, const char *tekst, const char *plaatje, const char *f)
{
    if (fork()) return;
    setsid(); close(ConnectionNumber(D));
    execl("/bin/sh", "sh", "-c", "if [ \"$4\" ]; then [ \"$(notify-send -a AnodizedOS -i \"$3\" -A \"open=$5\" \"$1\" \"$2\")\" ] && exec xdg-open \"$4\"; else exec notify-send -a AnodizedOS -i \"$3\" \"$1\" \"$2\"; fi", "sh", kop, tekst, plaatje, f, t("Openen", "Open"), NULL); _exit(1);
}
int main(int n, char **a)
{
    setlocale(LC_ALL, ""); const char *taal = setlocale(LC_MESSAGES, NULL); nl = taal && !strncmp(taal, "nl", 2); signal(SIGCHLD, SIG_IGN);
    if (!(D = XOpenDisplay(NULL))) { fprintf(stderr, "anodizedos-foto: no screen\n"); return 1; }
    fcntl(ConnectionNumber(D), F_SETFD, FD_CLOEXEC); XSetErrorHandler(stil); int s = DefaultScreen(D); R = RootWindow(D, s); vis = DefaultVisual(D, s); diep = DefaultDepth(D, s); W = DisplayWidth(D, s); H = DisplayHeight(D, s);
    /* first the picture, then the rest: what was on the screen when the key was pressed */
    XGCValues gv = { .subwindow_mode = IncludeInferiors, .graphics_exposures = False }; G = XCreateGC(D, R, GCSubwindowMode | GCGraphicsExposures, &gv); licht = XCreatePixmap(D, R, W, H, diep); XCopyArea(D, R, licht, G, 0, 0, W, H, 0, 0); XFlush(D); XSetSubwindowMode(D, G, ClipByChildren);
    Vak v = { 0, 0, W, H }; Time tijd = CurrentTime;
    if (n < 2 || strcmp(a[1], "scherm")) {
        XColor c = { .red = 0x2f00, .green = 0x6b00, .blue = 0xe600, .flags = DoRed | DoGreen | DoBlue }; XAllocColor(D, DefaultColormap(D, s), &c); lijn = c.pixel;
        donker = XCreatePixmap(D, R, W, H, diep); XCopyArea(D, licht, donker, G, 0, 0, W, H, 0, 0); cairo_t *k = op(donker, W, H); cairo_set_source_rgba(k, 0, 0, 0, .42); cairo_paint(k); cairo_surface_flush(cairo_get_target(k)); cairo_destroy(k);
        vensters(); v = kies(&tijd); if (!v.w || !v.h) return 0;
    }
    /* the clipboard is ours from now on; who asks before the picture is ready simply waits a moment */
    Atom KB = at("CLIPBOARD"), TG = at("TARGETS"), TS = at("TIMESTAMP"), PN = at("image/png"), BE = at("x-special/gnome-copied-files"); Window b = XCreateSimpleWindow(D, R, -9, -9, 1, 1, 0, 0, 0); XSelectInput(D, b, PropertyChangeMask); XEvent e;
    if (tijd == CurrentTime) { XChangeProperty(D, b, TS, XA_INTEGER, 32, PropModeAppend, NULL, 0); XWindowEvent(D, b, PropertyChangeMask, &e); tijd = e.xproperty.time; }
    XSetSelectionOwner(D, KB, b, tijd); XFlush(D);
    unsigned char *rgb = haal(v); XFreePixmap(D, licht); XFlush(D);
    if (!rgb || !maakpng(rgb, v.w, v.h)) { meld(t("Geen schermfoto", "No screenshot"), t("Er is te weinig geheugen vrij.", "There is not enough memory free."), "dialog-error", ""); return 1; }
    const char *map = g_get_user_special_dir(G_USER_DIRECTORY_PICTURES); if (!map) map = g_get_home_dir(); g_mkdir_with_parents(map, 0755);
    char uur[40], *f = NULL; time_t nou = time(NULL); strftime(uur, sizeof uur, "%Y-%m-%d %H.%M.%S", localtime(&nou)); int goed = 0;
    for (int i = 1; i < 50 && !goed; i++) { char nr[12] = ""; if (i > 1) snprintf(nr, sizeof nr, " (%d)", i); g_free(f); f = g_strdup_printf("%s/%s %s%s.png", map, t("Schermfoto", "Screenshot"), uur, nr); goed = schrijf(f, O_EXCL); if (!goed && errno != EEXIST) break; }
    int fout = errno; char *uri = goed ? g_filename_to_uri(f, NULL, NULL) : NULL, *bestand = uri ? g_strdup_printf("copy\n%s", uri) : NULL;
    unsigned char *groot = png; size_t ngroot = npng;   /* the small one for the message, 192 points at most */
    png = NULL; npng = ruimte = 0; int st = ((v.w > v.h ? v.w : v.h) + 191) / 192, kw = v.w / st, kh = v.h / st; char *klein = g_strdup("image-x-generic");
    if (goed && kw && kh) {
        unsigned char *k = malloc((size_t)kw * kh * 3), *q = k;
        for (int y = 0; k && y < kh; y++) for (int x = 0; x < kw; x++) for (int c = 0; c < 3; c++) { unsigned som = 0; for (int i = 0; i < st; i++) for (int j = 0; j < st; j++) som += rgb[((size_t)(y * st + i) * v.w + x * st + j) * 3 + c]; *q++ = som / (st * st); }
        char *p = g_strdup_printf("%s/anodizedos-foto-%s.png", g_get_user_runtime_dir(), uur); if (k && maakpng(k, kw, kh) && schrijf(p, O_TRUNC)) { g_free(klein); klein = p; } else g_free(p);
        free(k);
    }
    free(rgb); free(png);
    if (goed) meld(t("Schermfoto bewaard", "Screenshot saved"), t("In Afbeeldingen, en op het klembord om te plakken.", "In Pictures, and on the clipboard to paste."), klein, f);
    else { char *m = g_strdup_printf("%s: %s", map, strerror(fout)); meld(t("Schermfoto niet bewaard, wel op het klembord", "Screenshot not saved, but it is on the clipboard"), m, "dialog-error", ""); }
    printf("%s %dx%d %zu bytes\n", goed ? f : "-", v.w, v.h, ngroot); fflush(stdout);
    while (XGetSelectionOwner(D, KB) == b) {   /* asleep until somebody pastes, or copies something else */
        XNextEvent(D, &e); if (e.type == SelectionClear) break;
        if (e.type != SelectionRequest) continue;
        XSelectionRequestEvent *v = &e.xselectionrequest; XSelectionEvent z = { .type = SelectionNotify, .requestor = v->requestor, .selection = v->selection, .target = v->target, .property = v->property ? v->property : v->target, .time = v->time }; Atom l[] = { TG, TS, PN, BE };
        if (v->target == TG) XChangeProperty(D, z.requestor, z.property, XA_ATOM, 32, PropModeReplace, (unsigned char *)l, bestand ? 4 : 3);
        else if (v->target == TS) { long q = tijd; XChangeProperty(D, z.requestor, z.property, XA_INTEGER, 32, PropModeReplace, (unsigned char *)&q, 1); }
        else if (v->target == PN && ngroot < (size_t)XExtendedMaxRequestSize(D) * 4 - 64) XChangeProperty(D, z.requestor, z.property, PN, 8, PropModeReplace, groot, ngroot);
        else if (v->target == BE && bestand) XChangeProperty(D, z.requestor, z.property, BE, 8, PropModeReplace, (unsigned char *)bestand, strlen(bestand));
        else z.property = None;
        XSendEvent(D, z.requestor, False, 0, (XEvent *)&z); XFlush(D);
    }
    return 0;
}
