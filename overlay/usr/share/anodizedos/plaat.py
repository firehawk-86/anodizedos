"""plaat.py: the perforated plate of the installer. A picture is a set of holes with the light on.
Two photos of the same plate (made in Blender, ontwerp-anodizedos/ruimte/scenes.py, scene "plaat"): light off and light on. Only the lit holes are taken from the second one,
so a picture costs one paint, and nothing at all while it stands there: the G5 needs both processors for the copying."""
import math, os
import cairo, gi; gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk, GdkPixbuf
HIER = os.path.dirname(os.path.realpath(__file__)) + "/installateur/"
B, H, A = 308, 560, 14   # points; the holes stand A apart, with the same number in between
GATEN = [(x * A + o, y * A + o) for y in range(41) for o in (0, A // 2) for x in range(23) if x * A + o <= B and y * A + o <= H]
KLEUR = {"blauw": "blue", "goud": "gold", "koper": "copper", "groen": "green", "rood": "red"}
_foto = {}
def foto(naam):
    if naam not in _foto:
        p = GdkPixbuf.Pixbuf.new_from_file(HIER + naam + ".jpg"); s = cairo.ImageSurface(cairo.FORMAT_RGB24, B, H); c = cairo.Context(s); Gdk.cairo_set_source_pixbuf(c, p, 0, 0); c.paint(); _foto[naam] = s
    return _foto[naam]

# shapes: every function gives a test "is the hole at (x, y) lit"; the middle of the plate is (154, 280)
X, Y = B / 2, H / 2
def en(*f): return lambda x, y: all(g(x, y) for g in f)
def of(*f): return lambda x, y: any(g(x, y) for g in f)
def niet(f): return lambda x, y: not f(x, y)
def rond(cx, cy, r, r0=0): return lambda x, y: r0 <= math.hypot(x - cx, y - cy) <= r
def blok(x0, y0, x1, y1): return lambda x, y: x0 <= x <= x1 and y0 <= y <= y1
def lijn(x0, y0, x1, y1, d):
    def f(x, y):
        l = (x1 - x0) ** 2 + (y1 - y0) ** 2; t = max(0, min(1, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / l)) if l else 0; return math.hypot(x - x0 - t * (x1 - x0), y - y0 - t * (y1 - y0)) <= d
    return f
def vlak(*p):
    def f(x, y):
        r = False
        for (a, b), (c, d) in zip(p, p[1:] + p[:1]):
            if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a: r = not r
        return r
    return f
def raam(x0, y0, x1, y1, d=10): return en(blok(x0, y0, x1, y1), niet(blok(x0 + d, y0 + d, x1 - d, y1 - d)))
def eerste(n, x0=0, y0=0, x1=B, y1=H):
    """exactly n holes, row by row from the bottom: for facts that are a number"""
    g = sorted((q for q in GATEN if x0 <= q[0] <= x1 and y0 <= q[1] <= y1), key=lambda q: (-q[1], q[0])); s = set(g[:n]); return lambda x, y: (x, y) in s

def letter_a():   # the mark: outline of uit/logo, 256 points wide; the gaps a little wider, or the holes close them
    k = 1.5; P = lambda q: [(X + (x - 128) * k, Y + (y - 128) * k) for x, y in q]
    return of(vlak(*P([(106, 40), (128, 40), (128, 104), (83, 214), (38, 214)])), vlak(*P([(128, 40), (150, 40), (218, 214), (173, 214), (128, 104)])), vlak(*P([(134, 150), (113, 188), (148, 188)])))
def klok(uur=10, minuut=10):
    r = 112; a = math.radians(minuut * 6 - 90); b = math.radians((uur % 12 + minuut / 60) * 30 - 90)
    return of(rond(X, Y, r + 8, r - 6), lijn(X, Y, X + 84 * math.cos(a), Y + 84 * math.sin(a), 5.5), lijn(X, Y, X + 54 * math.cos(b), Y + 54 * math.sin(b), 8))
def zon():
    return of(rond(X, Y, 56), *(lijn(X + 82 * math.cos(a), Y + 82 * math.sin(a), X + 118 * math.cos(a), Y + 118 * math.sin(a), 6) for a in (math.pi / 4 * q for q in range(8))))
def maan(): return en(rond(X, Y, 104), niet(rond(X + 48, Y - 34, 92)))
def dagnacht(): return of(en(rond(X, Y, 108), lambda x, y: x <= X), en(rond(X, Y, 112, 100), lambda x, y: x > X))
def schijf(): return of(raam(X - 91, Y - 126, X + 91, Y + 126, 9), rond(X, Y - 28, 70, 58), rond(X, Y - 28, 15), lijn(X + 60, Y + 88, X + 18, Y - 2, 6), blok(X - 72, Y + 88, X - 30, Y + 104))
def persoon(): return of(rond(X, Y - 62, 50), en(rond(X, Y + 116, 104), blok(0, 0, B, Y + 96)))
def vink(): return of(lijn(X - 78, Y + 8, X - 22, Y + 66, 13), lijn(X - 22, Y + 66, X + 84, Y - 66, 13))
def uitroep(): return of(lijn(X, Y - 100, X, Y + 34, 14), rond(X, Y + 88, 16))
def ventilatoren():   # nine, in the four zones of the case
    r = []
    for y, rij in ((92, (2, 30)), (214, (3, 30)), (336, (2, 30)), (458, (2, 30))): n, d = rij; r += [f for i in range(n) for f in (rond(X + (i - (n - 1) / 2) * 92, y, d + 9, d - 1), rond(X + (i - (n - 1) / 2) * 92, y, 8))]
    return of(*r, *(blok(0, y - 3, B, y + 3) for y in (154, 280, 392)))
def tv():
    g = {(X + dx, Y - 20 + dy) for dx in (-63, -21, 21, 63) for dy in (-28, 28)}; return of(raam(X - 119, Y - 98, X + 119, Y + 70, 12), lijn(X, Y - 100, X - 56, Y - 160, 5), lijn(X, Y - 100, X + 56, Y - 160, 5), *(rond(x, y, 9) for x, y in g))
def spel(): return of(en(of(rond(X - 70, Y, 62), rond(X + 70, Y, 62), blok(X - 70, Y - 62, X + 70, Y + 34)), niet(of(rond(X + 70, Y - 26, 8), rond(X + 70, Y + 26, 8), rond(X + 44, Y, 8), rond(X + 96, Y, 8), blok(X - 98, Y - 8, X - 42, Y + 8), blok(X - 78, Y - 28, X - 62, Y + 28)))))
def balken(): return of(en(blok(X - 84, 0, X - 14, H - 70), blok(0, 70 + 420 * .1, B, H)), raam(X + 14, 70, X + 84, H - 70, 9))   # 2.7 of the 3.0
def druppel():
    return of(rond(X, Y + 46, 78), vlak((X - 71, Y + 14), (X, Y - 132), (X + 71, Y + 14)))
def vier():
    """four registers of 32 holes: 128 bits"""
    s = {(x * A + o, y0 * A + o) for y0 in (10, 16, 22, 28) for x in range(3, 19) for o in (0, 7)}; return lambda x, y: (x, y) in s
def kast():   # the case from the front: a field of holes between the smooth edges, a handle above and feet below
    return of(raam(X - 84, Y - 112, X + 84, Y + 112, 9), en(blok(X - 62, Y - 24, X + 62, Y + 92), lambda x, y: x % 14 == 0), blok(X - 60, Y - 78, X + 60, Y - 70), raam(X - 84, Y - 154, X + 84, Y - 104, 9), raam(X - 84, Y + 104, X + 84, Y + 140, 9))
def gewicht(): return of(vlak((X - 66, Y - 50), (X + 66, Y - 50), (X + 98, Y + 118), (X - 98, Y + 118)), rond(X, Y - 82, 40, 27))
def thermometer(deel=.5):
    top, onder = Y - 170, Y + 96; v = onder - (onder - top - 20) * max(0, min(1, deel)); return of(rond(X, Y + 130, 38), blok(X - 14, v, X + 14, Y + 110), en(blok(X - 30, top - 14, X + 30, Y + 100), niet(blok(X - 21, top - 4, X + 21, H))))
def alles(): return lambda x, y: True
def jaartal(j):
    """a year as two rows of two figures, 3 x 5 blocks each"""
    F = dict(zip("0123456789", ("75557", "26227", "71747", "71717", "55711", "74717", "74757", "71122", "75757", "75717"))); q = 28; s = []
    for i, c in enumerate(str(j)):
        x0, y0 = 56 + (i % 2) * 4 * q - 7, 126 + (i // 2) * 6 * q - 7
        for r, w in enumerate(F[c]): s += [blok(x0 + k * q, y0 + r * q, x0 + k * q + 21, y0 + r * q + 21) for k in range(3) if int(w) >> (2 - k) & 1]
    return of(*s)

class Plaat(Gtk.DrawingArea):
    """the plate itself; toon(shape, colour) puts another picture on it, with voor (a picture as wide and high as the plate) standing in front of it"""
    def __init__(s, donker=False):
        super().__init__(); s.set_size_request(B, H); s.donker = donker; s.vorm = s.voor = None; s.kleur = "blauw"; s.beeld = None; s.connect("draw", s.teken)
    def toon(s, vorm=None, kleur=None, donker=None, voor=None):
        if vorm is not None: s.voor = voor
        n = (vorm if vorm is not None else s.vorm, kleur or s.kleur, s.donker if donker is None else donker); s.vorm, s.kleur, s.donker = n; s.beeld = None; s.queue_draw()
    def maak(s):
        m = "donker" if s.donker else "licht"; s.beeld = cairo.ImageSurface(cairo.FORMAT_RGB24, B, H); c = cairo.Context(s.beeld); c.set_source_surface(foto("uit-" + m)); c.paint()
        if s.vorm:
            for x, y in GATEN:
                if s.vorm(x, y): c.new_sub_path(); c.arc(x, y, 5.2, 0, 2 * math.pi)   # the hole and its bright edge
            c.set_source_surface(foto(s.kleur + "-" + m)); c.fill()
        if s.voor: c.set_source_surface(s.voor); c.paint()
    def teken(s, w, c):
        if not s.beeld: s.maak()
        c.set_source_surface(s.beeld); c.paint(); return True

class Strook(Gtk.DrawingArea):
    """the progress: two rows of holes that fill with light. Only drawn when a hole more goes on"""
    def __init__(s, n=52, donker=False):
        super().__init__(); s.n = n; s.donker = donker; s.aan = 0; s.set_size_request(n * 9, 14); s.connect("draw", s.teken)
    def zet(s, deel):
        a = round(2 * s.n * max(0, min(1, deel)))
        if a != s.aan: s.aan = a; s.queue_draw()
    def teken(s, w, c):
        leeg = (1, 1, 1, .13) if s.donker else (0, 0, 0, .13); vol = (.36, .60, .94, 1) if s.donker else (.17, .41, .69, 1)
        for a, b, kl in ((0, s.aan, vol), (s.aan, 2 * s.n, leeg)):
            for i in range(a, b): c.new_sub_path(); c.arc(4 + i * 4.5, 4 if i % 2 == 0 else 9.5, 2.7, 0, 2 * math.pi)
            c.set_source_rgba(*kl); c.fill()
        return True
