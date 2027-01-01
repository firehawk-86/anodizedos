/* anodizedos-uiterlijk licht|donker|auto|wissel|status|achtergrond FILE|bijwerken [start]|doek|inlogbeeld FILE: light and dark, as on macOS.
 * The programs of the desktop change over one after the other, which took some three seconds in bits and pieces. So: a picture of the screen goes over everything (with a compositor, and not over a film on
 * the whole screen), all settings go out in one go, the program waits until the windows below are done, and then the picture fades away. It was a Python script; only starting that took a second on a G5. */
#include <gio/gio.h>
#include <gdk-pixbuf/gdk-pixbuf.h>
#include <X11/Xlib.h>
#include <X11/Xatom.h>
#include <X11/Xutil.h>
#include <X11/extensions/Xdamage.h>
#include <X11/extensions/Xfixes.h>
#include <X11/extensions/Xrandr.h>
#include <X11/extensions/shapeconst.h>
#include <glib/gstdio.h>
#include <poll.h>
#include <signal.h>
#include <string.h>
#include <sys/file.h>
#include <fcntl.h>
#include <time.h>
#include <unistd.h>
#define STIL 110     /* ms without a change and with every window answering at once: they are done */
#define TRAAG 35     /* ms: an answer that takes longer comes from a program that is still at work */
#define LANGST 2500  /* ms: never keep the picture longer than this */
#define VERVAAG 200  /* ms */
static char *map; static GDBusConnection *bus; static int open_; static Display *d; static Window wortel; static double t0;
static double nu(void) { return g_get_monotonic_time() / 1000.; }
static void spoor(const char *w) { if (g_getenv("UITERLIJK_SPOOR")) g_printerr("%5.0f ms %s\n", nu() - t0, w); }
static char *lees(const char *n, const char *anders) { g_autofree char *p = g_build_filename(map, n, NULL); char *t = NULL; if (g_file_get_contents(p, &t, NULL, NULL)) { g_strstrip(t); if (*t) return t; g_free(t); } return g_strdup(anders); }
static void schrijf(const char *n, const char *w) { g_autofree char *p = g_build_filename(map, n, NULL), *t = g_strconcat(w, "\n", NULL); g_file_set_contents(p, t, -1, NULL); }
/* ---- settings of the desktop: sent off without waiting for each answer, so that they arrive together ---- */
static void antwoord(GObject *o, GAsyncResult *r, gpointer x) { GError *e = NULL; GVariant *v = g_dbus_connection_call_finish(G_DBUS_CONNECTION(o), r, &e); if (v) g_variant_unref(v); else { g_printerr("%s\n", e->message); g_error_free(e); } open_--; }
static void zet(const char *kanaal, const char *naam, GVariant *w) { if (!bus) { g_variant_unref(g_variant_ref_sink(w)); return; } open_++; g_dbus_connection_call(bus, "org.xfce.Xfconf", "/org/xfce/Xfconf", "org.xfce.Xfconf", "SetProperty", g_variant_new("(ssv)", kanaal, naam, w), NULL, 0, 8000, NULL, antwoord, NULL); }
static void tekst(const char *k, const char *n, const char *w) { zet(k, n, g_variant_new_string(w)); }
static void afwachten(void) { while (open_ > 0) g_main_context_iteration(NULL, TRUE); }
static GVariant *alles(const char *kanaal, const char *vanaf) { if (!bus) return NULL; GVariant *r = g_dbus_connection_call_sync(bus, "org.xfce.Xfconf", "/org/xfce/Xfconf", "org.xfce.Xfconf", "GetAllProperties", g_variant_new("(ss)", kanaal, vanaf), G_VARIANT_TYPE("(a{sv})"), 0, 8000, NULL, NULL); if (!r) return NULL; GVariant *a = g_variant_get_child_value(r, 0); g_variant_unref(r); return a; }
static GSettings *instellingen(const char *schema, const char *pad) { GSettingsSchema *s = g_settings_schema_source_lookup(g_settings_schema_source_get_default(), schema, TRUE); if (!s) return NULL; g_settings_schema_unref(s); GSettings *g = pad ? g_settings_new_with_path(schema, pad) : g_settings_new(schema); g_settings_delay(g); return g; }
static void papier(const char *f)
{
    GHashTable *n = g_hash_table_new_full(g_str_hash, g_str_equal, g_free, NULL); GVariant *a = alles("xfce4-desktop", "/backdrop"); GVariantIter i; const char *k; GVariant *v;
    if (a) { g_variant_iter_init(&i, a); while (g_variant_iter_next(&i, "{&sv}", &k, &v)) { if (g_str_has_suffix(k, "/last-image")) g_hash_table_add(n, g_strndup(k, strlen(k) - 11)); g_variant_unref(v); } g_variant_unref(a); }
    if (d) { XRRScreenResources *r = XRRGetScreenResourcesCurrent(d, wortel);   /* Current: does not ask the screens again */
        for (int o = 0; r && o < r->noutput; o++) { XRROutputInfo *u = XRRGetOutputInfo(d, r, r->outputs[o]); if (u && u->connection == RR_Connected) g_hash_table_add(n, g_strdup_printf("/backdrop/screen0/monitor%s/workspace0", u->name)); if (u) XRRFreeOutputInfo(u); }
        if (r) XRRFreeScreenResources(r); }
    GHashTableIter h; gpointer p; g_hash_table_iter_init(&h, n);
    while (g_hash_table_iter_next(&h, &p, NULL)) { g_autofree char *x = g_strconcat(p, "/image-style", NULL), *y = g_strconcat(p, "/last-image", NULL); zet("xfce4-desktop", x, g_variant_new_int32(5)); tekst("xfce4-desktop", y, f); }
    g_hash_table_unref(n);
}
static char *papier_van(const char *m) { g_autofree char *n = g_strconcat("achtergrond-", m, NULL); char *f = lees(n, ""); if (*f) return f; g_free(f); f = g_strdup_printf("/usr/share/backgrounds/anodizedos-%s.jpg", m); char *r = realpath(f, NULL); if (!r) return f; g_free(f); f = g_strdup(r); free(r); return f; }
/* "Set as wallpaper" in Files goes to the desktop only. Without this, the next login or change of look put the old one back. */
static void onthoud(const char *m)
{
    g_autofree char *f = papier_van(m), *n = g_strconcat("achtergrond-", m, NULL); GVariant *a = alles("xfce4-desktop", "/backdrop"); GVariantIter i; const char *k; GVariant *v; gboolean klaar = FALSE; if (!a) return; g_variant_iter_init(&i, a);
    while (g_variant_iter_next(&i, "{&sv}", &k, &v)) { const char *p = g_variant_is_of_type(v, G_VARIANT_TYPE_STRING) ? g_variant_get_string(v, NULL) : ""; if (!klaar && g_str_has_suffix(k, "/last-image") && *p == '/' && strcmp(p, f) && g_file_test(p, G_FILE_TEST_IS_REGULAR)) { schrijf(n, p); klaar = TRUE; } g_variant_unref(v); }
    g_variant_unref(a);
}
/* inlogbeeld FILE: the picture as JPEG on the output, no larger than a screen needs. For anodizedos-inlog-kleur, which runs this as the user: the login screen cannot look into a home. */
static gboolean naar_uit(const char *b, gsize n, GError **e, gpointer x) { return fwrite(b, 1, n, stdout) == n; }
static int inlogbeeld(const char *f)
{
    int b, h; if (!gdk_pixbuf_get_file_info(f, &b, &h) || b < 1 || h < 1) return 1; double m = MIN(1, MAX(2560. / b, 1600. / h));
    GdkPixbuf *q = gdk_pixbuf_new_from_file_at_scale(f, MAX(1, (int)(b * m + .5)), MAX(1, (int)(h * m + .5)), FALSE, NULL); return !q || !gdk_pixbuf_save_to_callback(q, naar_uit, NULL, "jpeg", NULL, "quality", "92", NULL) || fflush(stdout);
}
static void verwijs(const char *van, const char *naar) { if (g_file_test(naar, G_FILE_TEST_IS_SYMLINK)) unlink(naar); if (symlink(van, naar)) {} }
/* the bar gives an icon beside the clock its colour once, before the new look is there, and never again: let it draw them once more */
static void balkiconen(void)
{
    GVariant *a = alles("xfce4-panel", "/plugins"); GVariantIter i; const char *k; GVariant *v; if (!a) return; g_variant_iter_init(&i, a);
    while (g_variant_iter_next(&i, "{&sv}", &k, &v)) { if (g_str_has_suffix(k, "/symbolic-icons") && g_variant_is_of_type(v, G_VARIANT_TYPE_BOOLEAN) && g_variant_get_boolean(v)) { zet("xfce4-panel", k, g_variant_new_boolean(FALSE)); zet("xfce4-panel", k, g_variant_new_boolean(TRUE)); } g_variant_unref(v); }
    g_variant_unref(a); afwachten();
}
/* ---- the picture over the screen ---- */
static int fout(Display *x, XErrorEvent *e) { return 0; }   /* a window that has just gone */
static Atom at(const char *n) { return XInternAtom(d, n, False); }
static gulong eigenschap(Window w, const char *n, Atom soort, int hoeveelste) { Atom t; int f; gulong c, r; guchar *p = NULL; gulong u = 0; if (XGetWindowProperty(d, w, at(n), hoeveelste, 1, False, soort, &t, &f, &c, &r, &p) == Success && p) { if (c && f == 32) u = *(gulong *)p; XFree(p); } return u; }
static gboolean film_vol(void) { Window w = eigenschap(wortel, "_NET_ACTIVE_WINDOW", XA_WINDOW, 0); if (w) for (int i = 0; i < 12; i++) { Atom a = eigenschap(w, "_NET_WM_STATE", XA_ATOM, i); if (!a) break; if (a == at("_NET_WM_STATE_FULLSCREEN")) return TRUE; } return FALSE; }
static void dekking(Window w, double x) { gulong o = x >= 1 ? 0xfffffffeUL : (gulong)(x * 0xffffffffUL); XChangeProperty(d, w, at("_NET_WM_WINDOW_OPACITY"), XA_CARDINAL, 32, PropModeReplace, (guchar *)&o, 1); XFlush(d); }   /* never fully opaque: xfwm4 would then take the whole screen away from the compositor */
static Window dek(void)
{
    int s = DefaultScreen(d), b = DisplayWidth(d, s), h = DisplayHeight(d, s); char n[24]; g_snprintf(n, sizeof n, "_NET_WM_CM_S%d", s);
    if (!XGetSelectionOwner(d, at(n)) || film_vol()) return 0;
    Pixmap p = XCreatePixmap(d, wortel, b, h, DefaultDepth(d, s)); XGCValues g = { .subwindow_mode = IncludeInferiors, .graphics_exposures = False }; GC c = XCreateGC(d, wortel, GCSubwindowMode | GCGraphicsExposures, &g); XCopyArea(d, wortel, p, c, 0, 0, b, h, 0, 0); XFreeGC(d, c);
    XSetWindowAttributes a = { .background_pixmap = p, .override_redirect = True }; Window w = XCreateWindow(d, wortel, 0, 0, b, h, 0, CopyFromParent, InputOutput, CopyFromParent, CWBackPixmap | CWOverrideRedirect, &a); XFreePixmap(d, p);
    Atom t = at("_NET_WM_WINDOW_TYPE_NOTIFICATION"); XChangeProperty(d, w, at("_NET_WM_WINDOW_TYPE"), XA_ATOM, 32, PropModeReplace, (guchar *)&t, 1); XStoreName(d, w, "anodizedos-uiterlijk"); dekking(w, 1);
    int x, y; if (XFixesQueryExtension(d, &x, &y)) { XserverRegion r = XFixesCreateRegion(d, NULL, 0); XFixesSetWindowShapeRegion(d, w, ShapeInput, 0, 0, r); XFixesDestroyRegion(d, r); }   /* clicks go to what is below */
    XMapRaised(d, w); XSync(d, False); return w;
}
/* ---- the wallpaper on the bare screen, where no login screen has left one (the stick, or a Mac that logs in by itself): otherwise the screen is black until xfdesktop is there ---- */
static void doek(const char *f)
{
    int s = DefaultScreen(d), b = DisplayWidth(d, s), h = DisplayHeight(d, s), diep = DefaultDepth(d, s), pw, ph; Visual *v = DefaultVisual(d, s); if (diep != 24 || v->red_mask != 0xff0000 || v->blue_mask != 0xff) return;
    XRRScreenResources *r = XRRGetScreenResourcesCurrent(d, wortel); int aan = 0; for (int i = 0; r && i < r->ncrtc; i++) { XRRCrtcInfo *c = XRRGetCrtcInfo(d, r, r->crtcs[i]); if (c && c->mode) aan++; if (c) XRRFreeCrtcInfo(c); } if (r) XRRFreeScreenResources(r);
    if (aan > 1 || !gdk_pixbuf_get_file_info(f, &pw, &ph) || pw < 1 || ph < 1) return;   /* two screens: each has a picture of its own, leave that to xfdesktop */
    double m = MAX((double)b / pw, (double)h / ph); int w = MAX(b, (int)(pw * m + .5)), g = MAX(h, (int)(ph * m + .5)); GdkPixbuf *q = gdk_pixbuf_new_from_file_at_scale(f, w, g, FALSE, NULL); if (!q) return;   /* fills the screen, what is too much falls off on both sides: "zoomed" */
    int n = gdk_pixbuf_get_n_channels(q), rs = gdk_pixbuf_get_rowstride(q), x0 = (w - b) / 2, y0 = (g - h) / 2; const guchar *u = gdk_pixbuf_read_pixels(q); guint32 *z = g_new(guint32, (gsize)b * h);
    for (int y = 0; y < h; y++) { const guchar *k = u + (gsize)(y + y0) * rs + x0 * n; guint32 *o = z + (gsize)y * b; for (int x = 0; x < b; x++, k += n) o[x] = 0xff000000u | k[0] << 16 | k[1] << 8 | k[2]; }
    XImage *i = XCreateImage(d, v, diep, ZPixmap, 0, (char *)z, b, h, 32, b * 4); if (!i) return; i->byte_order = G_BYTE_ORDER == G_BIG_ENDIAN ? MSBFirst : LSBFirst;
    Pixmap p = XCreatePixmap(d, wortel, b, h, diep); GC c = XCreateGC(d, p, 0, NULL); XPutImage(d, p, c, i, 0, 0, 0, 0, b, h); XFreeGC(d, c);
    XGrabServer(d); if (!eigenschap(wortel, "_XROOTPMAP_ID", XA_PIXMAP, 0)) {   /* still nobody else */
        XChangeProperty(d, wortel, at("_XROOTPMAP_ID"), XA_PIXMAP, 32, PropModeReplace, (guchar *)&p, 1); XChangeProperty(d, wortel, at("ESETROOT_PMAP_ID"), XA_PIXMAP, 32, PropModeReplace, (guchar *)&p, 1);
        XSetWindowBackgroundPixmap(d, wortel, p); XClearWindow(d, wortel); XSetCloseDownMode(d, RetainPermanent); }   /* the picture stays when this program is gone */
    XUngrabServer(d); XSync(d, False); spoor("wallpaper on the bare screen");
}
static int schade = -1;
static void letop(Window niet) { int f; if (!XDamageQueryExtension(d, &schade, &f)) { schade = -1; return; } Window r, o, *k = NULL; guint n = 0; if (!XQueryTree(d, wortel, &r, &o, &k, &n)) return; for (guint i = 0; i < n; i++) { XWindowAttributes a; if (k[i] != niet && XGetWindowAttributes(d, k[i], &a) && a.map_state == IsViewable && a.class == InputOutput) XDamageCreate(d, k[i], XDamageReportNonEmpty); } if (k) XFree(k); XSync(d, False); }
/* Quiet on the screen is not enough: a program that is still reading the theme draws nothing either. So every window is also asked for a sign of life (_NET_WM_PING) again and again; one that is at work answers late. */
typedef struct { Window w; double weg, terug, druk, som; gboolean wacht; } Venster; static Venster ven[64]; static int nven; static double bezig;
static void vensters(void)
{
    Atom t; int f; gulong c, r; guchar *p = NULL; XSelectInput(d, wortel, SubstructureNotifyMask);
    if (XGetWindowProperty(d, wortel, at("_NET_CLIENT_LIST"), 0, 64, False, XA_WINDOW, &t, &f, &c, &r, &p) != Success || !p) return;
    for (gulong i = 0; i < c && nven < 64; i++) { Window w = ((Window *)p)[i]; XWindowAttributes a; Atom *q = NULL; int n = 0; gboolean kan = FALSE; if (!XGetWindowAttributes(d, w, &a) || a.map_state != IsViewable || !XGetWMProtocols(d, w, &q, &n)) continue;
        while (n--) kan |= q[n] == at("_NET_WM_PING"); XFree(q); if (kan) ven[nven++] = (Venster){ .w = w }; }
    XFree(p);
}
static void vraag(int i) { XEvent e = { .xclient = { .type = ClientMessage, .window = ven[i].w, .message_type = at("WM_PROTOCOLS"), .format = 32 } }; e.xclient.data.l[0] = at("_NET_WM_PING"); e.xclient.data.l[1] = 7 + i; e.xclient.data.l[2] = ven[i].w; XSendEvent(d, ven[i].w, False, NoEventMask, &e); ven[i].weg = nu(); ven[i].wacht = TRUE; }
static gboolean stil(double minst)   /* waits until the windows are done; FALSE when that took too long */
{
    double begin = nu(), laatst = begin; Atom ping = at("_NET_WM_PING"); bezig = begin; for (int i = 0; i < nven; i++) ven[i].wacht = FALSE, ven[i].terug = 0;
    for (;;) {
        while (XPending(d)) { XEvent e; XNextEvent(d, &e);
            if (schade >= 0 && e.type == schade + XDamageNotify) { XDamageSubtract(d, ((XDamageNotifyEvent *)&e)->damage, None, None); laatst = nu(); if (g_getenv("UITERLIJK_SPOOR")) { Window q = ((XDamageNotifyEvent *)&e)->drawable; char *nm = NULL; XFetchName(d, q, &nm); g_printerr("      %5.0f drawn 0x%lx %s\n", laatst - t0, q, nm ? nm : ""); if (nm) XFree(nm); } }
            else if (e.type == ClientMessage && (Atom)e.xclient.data.l[0] == ping) { int i = e.xclient.data.l[1] - 7; if (i >= 0 && i < nven && e.xclient.data.l[2] == (long)ven[i].w && ven[i].wacht) { ven[i].wacht = FALSE; ven[i].terug = nu(); if (ven[i].terug - ven[i].weg > TRAAG) bezig = ven[i].druk = ven[i].terug, ven[i].som += ven[i].terug - ven[i].weg; } } }
        g_main_context_iteration(NULL, FALSE); double n = nu();
        for (int i = 0; i < nven; i++) if (!ven[i].wacht && n - ven[i].terug > 30) vraag(i); else if (ven[i].wacht && n - ven[i].weg > TRAAG && n - ven[i].weg < 5000) bezig = n;
        XFlush(d); if (n - begin >= minst && n - laatst >= STIL && n - bezig >= STIL && !open_) return TRUE; if (n - t0 > LANGST) return FALSE;
        struct pollfd p = { ConnectionNumber(d), POLLIN, 0 }; poll(&p, 1, 8);
    }
}
static void wie(void) { if (g_getenv("UITERLIJK_SPOOR")) for (int i = 0; i < nven; i++) { XClassHint h = { 0 }; XGetClassHint(d, ven[i].w, &h); g_printerr("      %-22s at work %4.0f ms, until %5.0f\n", h.res_class ? h.res_class : "?", ven[i].som, ven[i].druk ? ven[i].druk - t0 : 0); } }
static void weg(Window w) { double b = nu(), x; while ((x = (nu() - b) / VERVAAG) < 1) { double r = 1 - x; dekking(w, r * r * (3 - 2 * r)); XSync(d, False); g_usleep(9000); } XDestroyWindow(d, w); XSync(d, False); }
/* ---- */
static void kantoor(void)
{
    /* LibreOffice hears it from portaal.c now, also while it is open. In the trials of 27 its choice was written here: take that away again */
    char *a[] = { "dconf", "reset", "/org/libreoffice/registry/org.openoffice.Office.Common/Appearance/ApplicationAppearance", NULL };
    g_spawn_async(NULL, a, NULL, G_SPAWN_SEARCH_PATH | G_SPAWN_STDOUT_TO_DEV_NULL | G_SPAWN_STDERR_TO_DEV_NULL, NULL, NULL, NULL, NULL);
}
static void doe(const char *m, gboolean login)
{
    { g_autofree char *was = lees("actief", ""); if (*was) onthoud(was); }
    gboolean k = !strcmp(m, "donker"); const char *L = k ? "Dark" : "Light", *l = k ? "dark" : "light"; g_autofree char *T = g_strconcat("WhiteSur-", L, NULL), *I = g_strconcat("AnodizedOS-", l, NULL), *D = g_strconcat("AnodizedOS-", L, NULL), *f = papier_van(m);
    Window w = 0; if (d && !login) { w = dek(); letop(w); vensters(); } spoor("picture over the screen");
    zet("xfce4-panel", "/panels/dark-mode", g_variant_new_boolean(FALSE));   /* the theme is dark by itself; with this on, the bar read the whole theme again for each of its parts, 1.5 s */
    tekst("xsettings", "/Net/ThemeName", T); tekst("xsettings", "/Net/IconThemeName", I); tekst("xfwm4", "/general/theme", T); papier(f);
    tekst("xfce4-terminal", "/color-background", k ? "#1e1e1e" : "#ffffff"); tekst("xfce4-terminal", "/color-foreground", k ? "#f2f2f2" : "#1d1d1f"); zet("xfce4-terminal", "/color-use-theme", g_variant_new_boolean(FALSE));
    tekst("xfce4-terminal", "/color-palette", k ? "#2A2C31;#F0626E;#5DBF80;#E3AB34;#6FA8F0;#A88BEC;#45BDB3;#C9CCD1;#7F848D;#FF8A93;#82D79F;#F3C766;#9AC4FA;#C6B0F8;#74D6CD;#F5F5F7" : "#1D1D1F;#C22B38;#2A7A48;#8C6200;#2460AE;#6340B5;#0E7770;#6E7279;#5C6068;#A61F2C;#1F6539;#734F00;#1B4C8E;#4F2F9B;#0A605A;#2F3136");
    GSettings *s = instellingen("org.gnome.desktop.interface", NULL), *p = instellingen("net.launchpad.plank.dock.settings", "/net/launchpad/plank/docks/dock1/");
    if (p) { g_settings_set_string(p, "theme", D); g_settings_apply(p); }
    if (s) { g_settings_set_string(s, "color-scheme", k ? "prefer-dark" : "default"); g_settings_set_string(s, "gtk-theme", T); g_settings_set_string(s, "icon-theme", I); g_settings_apply(s); }
    const char *cfg = g_get_user_config_dir(); g_autofree char *g4 = g_build_filename(cfg, "gtk-4.0", NULL), *bt = g_build_filename(cfg, "btop/themes", NULL), *bf = g_build_filename(bt, "anodizedos.theme", NULL), *bn = g_strdup_printf("/usr/share/btop/themes/anodizedos-%s.theme", l);
    g_mkdir_with_parents(g4, 0755); g_mkdir_with_parents(bt, 0755); const char *g[] = { "gtk.css", "gtk-dark.css", "assets", "windows-assets" };
    for (guint i = 0; i < G_N_ELEMENTS(g); i++) { g_autofree char *a = g_strdup_printf("/usr/share/themes/%s/gtk-4.0/%s", T, g[i]), *b = g_build_filename(g4, g[i], NULL); if (g_file_test(a, G_FILE_TEST_EXISTS)) verwijs(a, b); }
    unlink(bf); verwijs(bn, bf); char *pk[] = { "pkill", "-USR2", "-u", g_strdup_printf("%d", getuid()), "-x", "btop", NULL }; g_spawn_async(NULL, pk, NULL, G_SPAWN_SEARCH_PATH | G_SPAWN_STDERR_TO_DEV_NULL, NULL, NULL, NULL, NULL);   /* btop reads this one before the system's */
    afwachten(); g_settings_sync(); schrijf("actief", m); spoor("settings sent"); gboolean ok = FALSE;
    if (d && !login) { ok = stil(220); wie(); spoor(ok ? "windows are done" : "windows not done in time"); if (ok) { balkiconen(); ok = stil(60); spoor("icons of the bar"); } if (w) weg(w); spoor("picture gone"); }
    if (!ok) { char *n[] = { "/proc/self/exe", "balk", NULL }; n[0] = g_file_read_link("/proc/self/exe", NULL); g_spawn_async(NULL, n, NULL, G_SPAWN_STDOUT_TO_DEV_NULL | G_SPAWN_STDERR_TO_DEV_NULL, (GSpawnChildSetupFunc)setsid, NULL, NULL, NULL); }   /* a busy Mac: later, by itself */
}
int main(int n, char **a)
{
    const char *o = n > 1 ? a[1] : "status"; if (!strcmp(o, "inlogbeeld")) return n > 2 ? inlogbeeld(a[2]) : 1; t0 = nu(); map = g_build_filename(g_get_user_config_dir(), "anodizedos", NULL); g_mkdir_with_parents(map, 0755);
    if (!strcmp(o, "wissel") || !strcmp(o, "licht") || !strcmp(o, "donker") || !strcmp(o, "auto") || !strcmp(o, "bijwerken")) { g_autofree char *s = g_build_filename(map, ".slot", NULL); int f = g_open(s, O_CREAT | O_RDWR | O_CLOEXEC, 0600); if (f >= 0) flock(f, LOCK_EX); }   /* one change at a time */
    char *stand = lees("uiterlijk", "auto"), *act = lees("actief", ""); time_t t = time(NULL); int u = localtime(&t)->tm_hour; const char *klok = u >= 7 && u < 19 ? "licht" : "donker"; t0 = nu();
    #define WENS(m) (!strcmp(m, "auto") ? klok : (m))
    if (!strcmp(o, "status")) { g_print("mode: %s, now: %s\n", stand, *act ? act : "unknown"); return 0; }
    if (!strcmp(o, "bijwerken") && n < 3 && !strcmp(WENS(stand), act)) { if ((bus = g_bus_get_sync(G_BUS_TYPE_SESSION, NULL, NULL))) onthoud(act); return 0; }   /* the usual case, every five minutes */
    GError *e = NULL; if (strcmp(o, "doek") && !(bus = g_bus_get_sync(G_BUS_TYPE_SESSION, NULL, &e))) { g_printerr("%s\n", e->message); g_clear_error(&e); }
    if ((d = XOpenDisplay(NULL))) { wortel = DefaultRootWindow(d); XSetErrorHandler(fout); }
    if (!strcmp(o, "licht") || !strcmp(o, "donker") || !strcmp(o, "auto")) { schrijf("uiterlijk", o); doe(WENS(o), FALSE); }
    else if (!strcmp(o, "wissel")) { const char *m = !strcmp(act, "donker") ? "licht" : "donker"; schrijf("uiterlijk", m); doe(m, FALSE); }
    else if (!strcmp(o, "achtergrond") && n > 2 && g_file_test(a[2], G_FILE_TEST_IS_REGULAR)) { char *f = realpath(a[2], NULL); g_autofree char *k = g_strconcat("achtergrond-", *act ? act : "licht", NULL); if (!f) return 1; schrijf(k, f); papier(f); afwachten(); }
    else if (!strcmp(o, "bijwerken")) { gboolean login = n > 2 && !strcmp(a[2], "start"); if (strcmp(WENS(stand), act)) doe(WENS(stand), login); else if (login) { kantoor(); onthoud(act); g_autofree char *f = papier_van(act); papier(f); zet("xfce4-panel", "/panels/dark-mode", g_variant_new_boolean(FALSE)); afwachten(); } }
    else if (!strcmp(o, "doek")) { if (d && !eigenschap(wortel, "_XROOTPMAP_ID", XA_PIXMAP, 0)) { const char *m = WENS(stand); g_autofree char *f = papier_van(m); doek(f); } return 0; }
    else if (!strcmp(o, "balk")) { static const int w[] = { 1, 2, 7 }; for (int i = 0; i < 3; i++) { sleep(w[i]); balkiconen(); } }
    else { g_printerr("anodizedos-uiterlijk licht|donker|auto|wissel|status|achtergrond FILE|bijwerken\n"); return 1; }
    return 0;
}
