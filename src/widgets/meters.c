/* meters.c: processor, video card, memory, temperature, fans and network in the bar, two small lines each; a click opens the details.
 * Reads /proc and /sys every two seconds; temperatures and fans every six, in a thread, because the Mac's fan chip answers slowly. */
#include "widget.h"
enum { CPU, GPU, GEH, TMP, FAN, NET, N };
static const char *sleutel[N] = { "processor", "videokaart", "geheugen", "temperatuur", "ventilator", "netwerk" };
static gboolean aan, wil[N]; static char waarde[N][24], onder[24]; static int kernen; static double druk[8], gem, hist[60]; static int hn;
static guint64 oudb[9], oudt[9], rx, tx; static double geht, gehg, down, up, gdr = -1; /* gdr: how busy the video card is, -1 = this card does not tell */ static gint64 nettijd; static GPtrArray *sens; static gboolean bezig; static int beurt;
typedef struct { char *naam; double v; int soort; } Sens; /* 0 degrees, 1 turns, 2 percent */
static void sweg(gpointer p) { Sens *s = p; g_free(s->naam); g_free(s); }
static GtkWidget *graf, *rijen; static GtkWidget *kn[8], *kaart, *geh, *gehb, *netl; static int rijn;

static void cpu(void) {
    char *s; if (!g_file_get_contents("/proc/stat", &s, NULL, NULL)) return; char **l = g_strsplit(s, "\n", 12); g_free(s); kernen = 0;
    for (int i = 0; l[i] && g_str_has_prefix(l[i], "cpu") && i < 9; i++) { guint64 v[8] = {0}; char *p = l[i] + 3; while (*p && *p != ' ') p++; for (int j = 0; j < 8; j++) v[j] = g_ascii_strtoull(p, &p, 10);
        guint64 t = 0; for (int j = 0; j < 8; j++) t += v[j]; guint64 b = t - v[3] - v[4]; double d = t > oudt[i] && oudt[i] ? (double)(b - oudb[i]) / (t - oudt[i]) : 0; oudb[i] = b; oudt[i] = t;
        if (!i) gem = d; else { druk[i - 1] = d; kernen = i; } }
    g_strfreev(l); if (hn < 60) hist[hn++] = gem; else { memmove(hist, hist + 1, 59 * sizeof *hist); hist[59] = gem; }
}
static void mem(void) { char *s; if (!g_file_get_contents("/proc/meminfo", &s, NULL, NULL)) return; char *a = strstr(s, "MemTotal:"), *b = strstr(s, "MemAvailable:"); if (a && b) { geht = atof(a + 9); gehg = geht - atof(b + 13); } g_free(s); }
static void net(void) {
    char *s; if (!g_file_get_contents("/proc/net/dev", &s, NULL, NULL)) return; guint64 r = 0, t = 0; char **l = g_strsplit(s, "\n", 0); g_free(s);
    for (int i = 2; l[i]; i++) { char *c = strchr(l[i], ':'); if (!c) continue; *c = 0; if (!strcmp(g_strstrip(l[i]), "lo")) continue; guint64 v[9]; char *p = c + 1; for (int j = 0; j < 9; j++) v[j] = g_ascii_strtoull(p, &p, 10); r += v[0]; t += v[8]; }
    g_strfreev(l); gint64 n = g_get_monotonic_time(); double d = (n - nettijd) / 1e6; if (nettijd && d > .2 && r >= rx && t >= tx) { down = (r - rx) / d; up = (t - tx) / d; } rx = r; tx = t; nettijd = n;
}
static void gpu(void) { char *s; gdr = -1; if (g_file_get_contents("/run/anodizedos-gpu-druk", &s, NULL, NULL)) { gdr = atof(s); g_free(s); } } /* written by anodizedos-gpudruk, only for cards that can tell */
/* the names of the Mac's own sensors, in words */
static char *noem(const char *n) {
    static const char *w[][3] = { {"cpu-temp", "Processor", "Processor"}, {"cpu-diode", "Processor", "Processor"}, {"cpu-rear-fan", "Ventilator processor achter", "Processor fan, rear"}, {"cpu-front-fan", "Ventilator processor voor", "Processor fan, front"}, {"cpu-fan", "Ventilator processor", "Processor fan"}, {"cpu-intake-fan", "Ventilator processor in", "Processor fan, intake"}, {"cpu-exhaust-fan", "Ventilator processor uit", "Processor fan, exhaust"}, {"cpu-pump", "Koelpomp", "Cooling pump"}, {"cpu-a-fan", "Ventilator processor", "Processor fan"},
        {"hd-temp", "Schijven", "Disks"}, {"hd-fan", "Ventilator schijven", "Disk fan"}, {"drive-bay-fan", "Ventilator schijven", "Disk fan"}, {"optical-drive-temp", "Dvd-speler", "DVD drive"}, {"optical-drive-fan", "Ventilator dvd-speler", "DVD drive fan"}, {"gpu-temp", "Videokaart", "Graphics"}, {"backside-temp", "Achterkant", "Back"}, {"backside-fan", "Ventilator achterkant", "Back fan"}, {"slots-fan", "Ventilator sleuven", "Slot fan"}, {"north-bridge-temp", "Chipset", "Chipset"}, {"incoming-air-temp", "Lucht naar binnen", "Air intake"}, {"ambient", "Omgeving", "Surroundings"} };
    int k = 0; const char *e = n + strlen(n); while (e > n && g_ascii_isdigit(e[-1])) e--; if (*e && e > n && e[-1] == '-') k = atoi(e) + 1;
    for (guint i = 0; i < G_N_ELEMENTS(w); i++) if (g_str_has_prefix(n, w[i][0])) return k ? g_strdup_printf("%s %d", w[i][nl ? 1 : 2], k) : g_strdup(w[i][nl ? 1 : 2]);
    return g_strdup(n);
}
static void voeg(GPtrArray *a, char *naam, double v, int soort) { Sens *s = g_new(Sens, 1); s->naam = naam; s->v = v; s->soort = soort; g_ptr_array_add(a, s); }
static int volgorde(gconstpointer a, gconstpointer b) { const Sens *x = *(Sens **)a, *y = *(Sens **)b; if ((x->soort > 0) != (y->soort > 0)) return x->soort ? 1 : -1; return g_utf8_collate(x->naam, y->naam); }
static void meet(GTask *t, gpointer o, gpointer d, GCancellable *c) {
    GPtrArray *a = g_ptr_array_new_with_free_func(sweg); const char *n; char *s;
    GDir *g = g_dir_open("/sys/devices/platform/windfarm.0", 0, NULL); while (g && (n = g_dir_read_name(g))) { gboolean f = strstr(n, "-fan") || strstr(n, "pump"); if (!f && !strstr(n, "temp") && !strstr(n, "diode")) continue;
        char *p = g_build_filename("/sys/devices/platform/windfarm.0", n, NULL); if (g_file_get_contents(p, &s, NULL, NULL)) { double v = atof(s); if (v > 0) voeg(a, noem(n), v, f ? (v <= 100 ? 2 : 1) : 0); g_free(s); } g_free(p); }
    if (g) g_dir_close(g);
    g = g_dir_open("/sys/class/hwmon", 0, NULL); while (g && (n = g_dir_read_name(g))) { char *p = g_build_filename("/sys/class/hwmon", n, "name", NULL), *w = NULL; g_file_get_contents(p, &w, NULL, NULL); g_free(p); if (!w) continue; g_strstrip(w);
        const char *m = !strcmp(w, "radeon") || !strcmp(w, "nouveau") ? T("Videokaart", "Graphics") : !strcmp(w, "drivetemp") ? T("Schijf", "Disk") : NULL; if (m) { p = g_build_filename("/sys/class/hwmon", n, "temp1_input", NULL); if (g_file_get_contents(p, &s, NULL, NULL)) { double v = atof(s) / 1000; if (v > 0) voeg(a, g_strdup(m), v, 0); g_free(s); } g_free(p); } g_free(w); }
    if (g) g_dir_close(g); g_ptr_array_sort(a, volgorde); g_task_return_pointer(t, a, (GDestroyNotify)g_ptr_array_unref);
}
static void snelheid(double v, char *b, int n) { if (v < 1e3) g_snprintf(b, n, "0 K"); else if (v < 999.5e3) g_snprintf(b, n, "%.0f K", v / 1e3); else g_snprintf(b, n, "%.1f M", v / 1e6); if (nl) for (; *b; b++) if (*b == '.') *b = ','; }
static void ververs(void);
static void gemeten(GObject *o, GAsyncResult *r, gpointer u) { GPtrArray *a = g_task_propagate_pointer(G_TASK(r), NULL); bezig = FALSE; if (!a) return; if (!vak) { g_ptr_array_unref(a); return; } if (sens) g_ptr_array_unref(sens); sens = a; ververs(); }

/* ---- the bar ---- */
static gboolean laat(int i) { return wil[i] && (i != GPU || gdr >= 0); }
static PangoLayout *lay(GtkWidget *w, const char *s, double px, gboolean vet) {
    static PangoAttrList *tn; if (!tn) { tn = pango_attr_list_new(); pango_attr_list_insert(tn, pango_attr_font_features_new("tnum=1")); }
    PangoLayout *l = gtk_widget_create_pango_layout(w, s); PangoFontDescription *f = pango_font_description_copy(pango_context_get_font_description(gtk_widget_get_pango_context(w))); pango_font_description_set_absolute_size(f, px * PANGO_SCALE); pango_font_description_set_weight(f, vet ? PANGO_WEIGHT_SEMIBOLD : PANGO_WEIGHT_MEDIUM);
    pango_layout_set_font_description(l, f); pango_layout_set_attributes(l, tn); pango_font_description_free(f); return l; }
static const char *maat[N] = { "100%", "100%", "100%", "100°", "0000", "↓ 888 K" }, *kop[N];
static int breedte(GtkWidget *w, int i) { int a, b, h; PangoLayout *l = lay(w, maat[i], i == NET ? 9 : 11, FALSE); pango_layout_get_pixel_size(l, &a, &h); g_object_unref(l); if (i == NET) return a; l = lay(w, kop[i], 7.5, TRUE); pango_layout_get_pixel_size(l, &b, &h); g_object_unref(l); return MAX(a, b); }
static gboolean teken(GtkWidget *w, cairo_t *c, gpointer u) {
    GdkRGBA k; GtkStyleContext *s = gtk_widget_get_style_context(w); gtk_style_context_get_color(s, gtk_style_context_get_state(s), &k); int H = gtk_widget_get_allocated_height(w), x = 6, tw, th;
    for (int i = 0; i < N; i++) { if (!laat(i)) continue; int b = breedte(w, i); PangoLayout *l;
        if (i == NET) { char *r[2] = { g_strdup_printf("↑ %s", onder), g_strdup_printf("↓ %s", waarde[NET]) }; for (int j = 0; j < 2; j++) { l = lay(w, r[j], 9, FALSE); pango_layout_get_pixel_size(l, &tw, &th); cairo_set_source_rgba(c, k.red, k.green, k.blue, k.alpha); cairo_move_to(c, x, H / 2. + (j ? -.5 : .5 - th)); pango_cairo_show_layout(c, l); g_object_unref(l); g_free(r[j]); } }
        else { l = lay(w, kop[i], 7.5, TRUE); pango_layout_get_pixel_size(l, &tw, &th); cairo_set_source_rgba(c, k.red, k.green, k.blue, k.alpha * .6); cairo_move_to(c, x + (b - tw) / 2, H / 2. - 10.5); pango_cairo_show_layout(c, l); g_object_unref(l);
            l = lay(w, waarde[i][0] ? waarde[i] : "–", 11, FALSE); pango_layout_get_pixel_size(l, &tw, &th); cairo_set_source_rgba(c, k.red, k.green, k.blue, k.alpha); cairo_move_to(c, x + (b - tw) / 2, H / 2. - 2.5); pango_cairo_show_layout(c, l); g_object_unref(l); }
        x += b + 10; }
    return TRUE; }
static void meetbreed(void) { int b = 2; for (int i = 0; i < N; i++) if (laat(i)) b += breedte(vak, i) + 10; gtk_widget_set_size_request(vak, b, -1); }

/* ---- the window ---- */
static gboolean tgraf(GtkWidget *w, cairo_t *c, gpointer u) {
    int W = gtk_widget_get_allocated_width(w), H = gtk_widget_get_allocated_height(w); GdkRGBA k, a = {.18, .42, .72, 1}; GtkStyleContext *s = gtk_widget_get_style_context(w); gtk_style_context_get_color(s, gtk_style_context_get_state(s), &k); gtk_style_context_lookup_color(s, "theme_selected_bg_color", &a);
    cairo_set_source_rgba(c, k.red, k.green, k.blue, .07); cairo_rectangle(c, 0, 0, W, H); cairo_fill(c); if (hn < 2) return TRUE; double st = W / 59., x0 = W - (hn - 1) * st;
    cairo_move_to(c, x0, H); for (int i = 0; i < hn; i++) cairo_line_to(c, x0 + i * st, H - 1 - hist[i] * (H - 3)); cairo_line_to(c, W, H); cairo_close_path(c); cairo_set_source_rgba(c, a.red, a.green, a.blue, .28); cairo_fill(c);
    for (int i = 0; i < hn; i++) cairo_line_to(c, x0 + i * st, H - 1 - hist[i] * (H - 3)); cairo_set_source_rgba(c, a.red, a.green, a.blue, 1); cairo_set_line_width(c, 1.5); cairo_stroke(c); return TRUE; }
static GtkWidget *rij(GtkWidget *v, const char *a, const char *b) { GtkWidget *h = gtk_box_new(GTK_ORIENTATION_HORIZONTAL, 12), *l = tekst(b, "aw-getal", 1); gtk_box_pack_start(GTK_BOX(h), tekst(a, "aw-zacht", 0), TRUE, TRUE, 0); gtk_box_pack_start(GTK_BOX(h), l, FALSE, FALSE, 0); gtk_box_pack_start(GTK_BOX(v), h, FALSE, FALSE, 0); return l; }
static void komma(char *s) { if (nl) for (; *s; s++) if (*s == '.') *s = ','; }
static gboolean leegt;
static void sensrijen(void) { /* the list only changes shape when a sensor comes or goes */
    char b[32]; int n = sens ? (int)sens->len : 0; if (n != rijn || (!n && sens && !leegt)) { leegt = sens != NULL; gtk_container_foreach(GTK_CONTAINER(rijen), (GtkCallback)gtk_widget_destroy, NULL); rijn = n; for (int i = 0; i < n; i++) { Sens *s = g_ptr_array_index(sens, i); GtkWidget *l = rij(rijen, s->naam, ""); g_object_set_data(G_OBJECT(rijen), g_intern_string((g_snprintf(b, 32, "r%d", i), b)), l); } if (!n) gtk_box_pack_start(GTK_BOX(rijen), tekst(sens ? T("Geen sensoren gevonden", "No sensors found") : "…", "aw-zacht", 0), FALSE, FALSE, 0); gtk_widget_show_all(rijen); }
    for (int i = 0; i < n; i++) { Sens *s = g_ptr_array_index(sens, i); GtkWidget *l = g_object_get_data(G_OBJECT(rijen), (g_snprintf(b, 32, "r%d", i), b)); g_snprintf(b, 32, s->soort == 0 ? "%.0f °C" : s->soort == 1 ? "%.0f rpm" : "%.0f%%", s->v); if (l) gtk_label_set_text(GTK_LABEL(l), b); }
}
static void vul(void) {
    if (!pop) return; char b[64], c[24], d[24]; for (int i = 0; i < kernen && kn[i]; i++) { g_snprintf(b, 64, "%.0f%%", druk[i] * 100); gtk_label_set_text(GTK_LABEL(kn[i]), b); }
    if (kaart) { if (gdr >= 0) g_snprintf(b, 64, "%.0f%%", gdr); else strcpy(b, "–"); gtk_label_set_text(GTK_LABEL(kaart), b); }
    g_snprintf(b, 64, T("%.1f van %.1f GB", "%.1f of %.1f GB"), gehg / 1048576, geht / 1048576); komma(b); gtk_label_set_text(GTK_LABEL(geh), b); gtk_level_bar_set_value(GTK_LEVEL_BAR(gehb), geht ? gehg / geht : 0);
    snelheid(down, c, 24); snelheid(up, d, 24); g_snprintf(b, 64, "↓ %sB/s   ↑ %sB/s", c, d); gtk_label_set_text(GTK_LABEL(netl), b); gtk_widget_queue_draw(graf); sensrijen();
}
static void ververs(void) {
    char o[N][24], oo[24]; memcpy(o, waarde, sizeof o); memcpy(oo, onder, 24); double tm = 0, fm = 0; for (guint i = 0; sens && i < sens->len; i++) { Sens *s = g_ptr_array_index(sens, i); if (s->soort == 0 && s->v > tm) tm = s->v; if (s->soort == 1 && s->v > fm) fm = s->v; }
    g_snprintf(waarde[CPU], 24, "%.0f%%", gem * 100); if (gdr >= 0) g_snprintf(waarde[GPU], 24, "%.0f%%", gdr); else strcpy(waarde[GPU], "–"); g_snprintf(waarde[GEH], 24, "%.0f%%", geht ? 100 * gehg / geht : 0); if (tm) g_snprintf(waarde[TMP], 24, "%.0f°", tm); else strcpy(waarde[TMP], "–"); if (fm) g_snprintf(waarde[FAN], 24, "%.0f", fm); else strcpy(waarde[FAN], "–"); snelheid(down, waarde[NET], 24); snelheid(up, onder, 24);
    gboolean w = FALSE; for (int i = 0; i < N; i++) w |= wil[i] && strcmp(o[i], waarde[i]); w |= wil[NET] && strcmp(oo, onder); if (w) gtk_widget_queue_draw(vak); vul();
}
static gboolean tik(gpointer u) { gboolean h = gdr >= 0; cpu(); gpu(); mem(); net(); if (h != (gdr >= 0) && vak) { meetbreed(); gtk_widget_queue_draw(vak); } if ((pop || wil[TMP] || wil[FAN]) && !bezig && beurt++ % 3 == 0) { bezig = TRUE; GTask *t = g_task_new(NULL, NULL, gemeten, NULL); g_task_run_in_thread(t, meet); g_object_unref(t); } ververs(); return G_SOURCE_CONTINUE; }
static void kies(GtkToggleButton *b, gpointer i) { GKeyFile *k = lees(); g_key_file_set_boolean(k, "meters", sleutel[GPOINTER_TO_INT(i)], gtk_toggle_button_get_active(b)); bewaar(k); }
static void meer(GtkButton *b, gpointer u) { start("btop.desktop", "xfce4-terminal -e btop"); if (pop) gtk_widget_hide(pop); }
static gboolean klik(GtkWidget *w, GdkEventButton *e, gpointer u) {
    if (e->button != 1 || e->type != GDK_BUTTON_PRESS) return FALSE; if (pop) { gtk_widget_hide(pop); return TRUE; } GtkWidget *v = venster(300), *h; char b[40];
    gtk_box_pack_start(GTK_BOX(v), tekst("Processor", "aw-kop", 0), FALSE, FALSE, 0); graf = gtk_drawing_area_new(); gtk_widget_set_size_request(graf, -1, 54); g_signal_connect(graf, "draw", G_CALLBACK(tgraf), NULL); gtk_box_pack_start(GTK_BOX(v), graf, FALSE, FALSE, 0); memset(kn, 0, sizeof kn);
    for (int i = 0; i < kernen && i < 8; i++) { g_snprintf(b, 40, T("Kern %d", "Core %d"), i + 1); kn[i] = rij(v, b, ""); }
    kaart = gdr >= 0 ? rij(v, T("Videokaart", "Graphics card"), "") : NULL;
    h = gtk_box_new(GTK_ORIENTATION_HORIZONTAL, 12); gtk_widget_set_margin_top(h, 6); gtk_box_pack_start(GTK_BOX(h), tekst(T("Geheugen", "Memory"), "aw-kop", 0), TRUE, TRUE, 0); geh = tekst("", "aw-getal", 1); gtk_box_pack_start(GTK_BOX(h), geh, FALSE, FALSE, 0); gtk_box_pack_start(GTK_BOX(v), h, FALSE, FALSE, 0);
    gehb = gtk_level_bar_new(); gtk_level_bar_remove_offset_value(GTK_LEVEL_BAR(gehb), "low"); gtk_level_bar_remove_offset_value(GTK_LEVEL_BAR(gehb), "high"); gtk_level_bar_remove_offset_value(GTK_LEVEL_BAR(gehb), "full"); gtk_box_pack_start(GTK_BOX(v), gehb, FALSE, FALSE, 0);
    h = gtk_box_new(GTK_ORIENTATION_HORIZONTAL, 12); gtk_widget_set_margin_top(h, 6); gtk_box_pack_start(GTK_BOX(h), tekst(T("Netwerk", "Network"), "aw-kop", 0), TRUE, TRUE, 0); netl = tekst("", "aw-getal", 1); gtk_box_pack_start(GTK_BOX(h), netl, FALSE, FALSE, 0); gtk_box_pack_start(GTK_BOX(v), h, FALSE, FALSE, 0);
    h = tekst(T("Temperatuur en ventilatoren", "Temperature and fans"), "aw-kop", 0); gtk_widget_set_margin_top(h, 6); gtk_box_pack_start(GTK_BOX(v), h, FALSE, FALSE, 0); rijen = gtk_box_new(GTK_ORIENTATION_VERTICAL, 4); rijn = -1; leegt = FALSE; gtk_box_pack_start(GTK_BOX(v), rijen, FALSE, FALSE, 0);
    h = gtk_separator_new(GTK_ORIENTATION_HORIZONTAL); gtk_widget_set_margin_top(h, 6); gtk_box_pack_start(GTK_BOX(v), h, FALSE, FALSE, 0); gtk_box_pack_start(GTK_BOX(v), tekst(T("In de balk", "In the bar"), "aw-klein", 0), FALSE, FALSE, 0);
    const char *n[N] = { "Processor", T("Videokaart", "Graphics card"), T("Geheugen", "Memory"), T("Temperatuur", "Temperature"), T("Ventilator", "Fan"), T("Netwerk", "Network") }; GtkWidget *g = gtk_grid_new(); gtk_grid_set_column_spacing(GTK_GRID(g), 14); gtk_grid_set_row_spacing(GTK_GRID(g), 4);
    for (int i = 0, j = 0; i < N; i++) { if (i == GPU && gdr < 0) continue; GtkWidget *c = gtk_check_button_new_with_label(n[i]); gtk_toggle_button_set_active(GTK_TOGGLE_BUTTON(c), wil[i]); g_signal_connect(c, "toggled", G_CALLBACK(kies), GINT_TO_POINTER(i)); gtk_grid_attach(GTK_GRID(g), c, j % 2, j / 2, 1, 1); j++; } gtk_box_pack_start(GTK_BOX(v), g, FALSE, FALSE, 0);
    h = gtk_button_new_with_label(T("Alle processen…", "All processes…")); gtk_widget_set_margin_top(h, 6); g_signal_connect(h, "clicked", G_CALLBACK(meer), NULL); gtk_box_pack_start(GTK_BOX(v), h, FALSE, FALSE, 0);
    beurt = 0; vul(); toon(); return TRUE; }
static void instellen(void) {
    static const gboolean std[N] = { TRUE, TRUE, TRUE, TRUE, FALSE, FALSE }; GKeyFile *k = lees(); aan = ja(k, "meters", "tonen", FALSE); gpu(); gboolean iets = FALSE; for (int i = 0; i < N; i++) iets |= wil[i] = ja(k, "meters", sleutel[i], std[i]); g_key_file_free(k); if (!iets) wil[CPU] = TRUE;
    if (aan && !klok) { memset(oudt, 0, sizeof oudt); nettijd = 0; hn = 0; beurt = 0; tik(NULL); klok = g_timeout_add_seconds(2, tik, NULL); } if (!aan && klok) { g_source_remove(klok); klok = 0; }
    meetbreed(); zicht(aan); gtk_widget_queue_draw(vak); }
static gboolean maatje(XfcePanelPlugin *p, int n, gpointer u) { return TRUE; }
static void vakweg(GtkWidget *w, gpointer u) { vak = NULL; }
static void maak(XfcePanelPlugin *p) {
    taal(); kop[CPU] = "CPU"; kop[GPU] = "GPU"; kop[GEH] = T("GEH", "MEM"); kop[TMP] = "TEMP"; kop[FAN] = "FAN"; kop[NET] = ""; plug = p; vak = gtk_event_box_new(); gtk_event_box_set_visible_window(GTK_EVENT_BOX(vak), FALSE); gtk_widget_set_app_paintable(vak, TRUE);
    g_signal_connect(vak, "draw", G_CALLBACK(teken), NULL); g_signal_connect(vak, "destroy", G_CALLBACK(vakweg), NULL); g_signal_connect(vak, "button-press-event", G_CALLBACK(klik), NULL); gtk_container_add(GTK_CONTAINER(p), vak); gtk_widget_show(vak); gtk_widget_set_tooltip_text(vak, T("Dit systeem", "This system")); xfce_panel_plugin_add_action_widget(p, vak);
    g_signal_connect(p, "size-changed", G_CALLBACK(maatje), NULL); g_signal_connect(p, "free-data", G_CALLBACK(weg), NULL); volg(); instellen(); }
XFCE_PANEL_PLUGIN_REGISTER(maak)
