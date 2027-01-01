"""team.py: the pair of figures that belongs to this Mac (team.sh), as a picture for a window or as a wallpaper.
The parts are in team/: per figure a JPEG with the colours, a PNG with the outline and a small PNG; per colour of the card a background with one or two circles."""
import os, subprocess
import cairo, gi; gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf
HIER = os.path.dirname(os.path.realpath(__file__)); D = HIER + "/team/"
KLEUR = {k: "groen" for k in ("fx5200", "6800", "6600", "7800", "fx4500")} | {k: "rood" for k in ("9600", "9800", "x800", "x1900", "hd5770")}
PLAAT = {"groen": "../team/plaat-groen", "rood": "rood"}   # colour of the light in the plate of the installer (plaat.py); its own green is another one
STIJL = {"donker": ((18, 11, 23), (185, 169, 189)), "licht": ((141, 122, 98), (122, 101, 82))}   # shadow, text
def wie(toch=False):
    """fighter, mate (or ""), their two names, one sentence; five empty words when this Mac is unknown or the team is switched off (toch: also then)"""
    try: r = subprocess.run(["sh", HIER + "/team.sh"], capture_output=True, text=True, env=os.environ | ({"TOCH": "1"} if toch else {})).stdout.split("\n")[:5]
    except OSError: r = []
    return r if len(r) == 5 and os.path.exists(f"{D}{r[0]}.jpg") else [""] * 5
def aan():
    """does this user want the figures? yes, until switched off"""
    try: return open(os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "anodizedos", "team-keuze")).read().strip() != "uit"
    except OSError: return True
def van_team(p): return p.startswith(D)   # the group portraits: in a folder of their own (team/muur), so that no other program lists them beside the normal wallpapers
def klein(n, hoog, schaal=1):   # for windows; schaal 2 on a screen with double points
    return Gdk.cairo_surface_create_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(f"{D}{n}-klein.png", -1, hoog * schaal, True), schaal, None)
def samen(hoog, schaal=1, toch=False):
    """the pair side by side with their feet on one line, as one picture"""
    a, b, *_ = wie(toch)
    if not a: return None
    s = [klein(a, hoog, schaal)] + ([klein(b, round(hoog * .74), schaal)] if b else []); m = [(x.get_width() / schaal, x.get_height() / schaal) for x in s]; over = round(hoog * .06) if b else 0
    u = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(sum(w for w, _ in m) - over) * schaal, hoog * schaal); u.set_device_scale(schaal, schaal); c = cairo.Context(u)
    if b: c.set_source_surface(s[1], m[0][0] - over, hoog - m[1][1]); c.paint()
    c.set_source_surface(s[0], 0, 0); c.paint(); return u
def _los(n, hoog):
    """one figure without its background, this high; from the large picture"""
    r = cairo.ImageSurface.create_from_png(f"{D}{n}-rand.png"); q = hoog / r.get_height(); u = cairo.ImageSurface(cairo.FORMAT_ARGB32, round(r.get_width() * q), hoog); g = cairo.ImageSurface(cairo.FORMAT_ARGB32, r.get_width(), r.get_height())
    c = cairo.Context(g); Gdk.cairo_set_source_pixbuf(c, GdkPixbuf.Pixbuf.new_from_file(f"{D}{n}.jpg"), 0, 0); c.mask_surface(r, 0, 0); c = cairo.Context(u); c.scale(q, q); c.set_source_surface(g, 0, 0); c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); return u
def voor_plaat(a, b, breed, hoog, voet=440):
    """the pair for in front of the plate of the installer (weetjes.py): the fighter in front, the mate a little behind; as large as fits. Gives the picture and the middle of the sun behind them"""
    maat = lambda n: (lambda r: r.get_width() / r.get_height())(cairo.ImageSurface.create_from_png(f"{D}{n}-rand.png")); f, m = maat(a), .74 * maat(b) if b else 0; over = .16 * min(f, m); h = round(min(300, (breed - 20) / (f + m - over))); x = (breed - h * (f + m - over)) / 2
    u = cairo.ImageSurface(cairo.FORMAT_ARGB32, breed, hoog); c = cairo.Context(u)
    for n, l, k, y in ([(b, x + h * (f - over), .74, voet - 8)] if b else []) + [(a, x, 1, voet)]:
        g = _los(n, round(h * k)); w = g.get_width(); c.save(); c.translate(l + w / 2, y - 4); c.scale(w * .5, 10); c.arc(0, 0, 1, 0, 6.2832); c.restore(); c.set_source_rgba(0, 0, 0, .5); c.fill(); c.set_source_surface(g, round(l), y - g.get_height()); c.paint()
    return u, voet - .7 * h
def _figuur(c, n, x, voet, schaduw):
    r = cairo.ImageSurface.create_from_png(f"{D}{n}-rand.png"); w, h = r.get_width(), r.get_height(); c.set_source_rgba(*(q / 255 for q in schaduw), .55)
    c.save(); c.translate(x, voet - 8); c.scale(w * .52, h * .045); c.arc(0, 0, 1, 0, 6.2832); c.restore(); c.fill()
    c.set_source_rgba(13 / 255, 8 / 255, 18 / 255, .5); c.mask_surface(r, round(x - w / 2) + 9, voet - h + 10)
    Gdk.cairo_set_source_pixbuf(c, GdkPixbuf.Pixbuf.new_from_file(f"{D}{n}.jpg"), round(x - w / 2), voet - h); c.mask_surface(r, round(x - w / 2), voet - h)
def muur(stand, uit, a, b, na, nb):
    """the wallpaper of 2560 x 1600: takes a G5 a few seconds, so it is made once and kept"""
    p = GdkPixbuf.Pixbuf.new_from_file(f"{D}grond-{KLEUR.get(b, 'alleen')}-{stand}.jpg"); s = cairo.ImageSurface(cairo.FORMAT_RGB24, p.get_width(), p.get_height()); c = cairo.Context(s); Gdk.cairo_set_source_pixbuf(c, p, 0, 0); c.paint(); del p; schaduw, tekst = STIJL[stand]
    breed = lambda n: cairo.ImageSurface.create_from_png(f"{D}{n}-rand.png").get_width()
    if b: _figuur(c, b, 2070, 1415, schaduw); _figuur(c, a, min(1420, 2070 - breed(b) / 2 - breed(a) / 2 + 90), 1430, schaduw)
    else: _figuur(c, a, 1440, 1430, schaduw)
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(32); c.set_source_rgb(*(q / 255 for q in tekst))
    for i, r in enumerate([na] + ([f"+ {nb}"] if b else [])):
        x = 297
        for l in r: c.move_to(x, 827 + 40 * i); c.show_text(l); x += c.text_extents(l).x_advance + 3.3
    s.flush(); q = Gdk.pixbuf_get_from_surface(s, 0, 0, s.get_width(), s.get_height()); q.savev(uit + ".deel", "jpeg", ["quality"], ["88"]); os.replace(uit + ".deel", uit)
