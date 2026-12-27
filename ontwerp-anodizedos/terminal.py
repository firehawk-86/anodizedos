#!/usr/bin/python3
"""terminal.py [write]: the terminal in the look of AnodizedOS. Palette with the contrast of every colour on its background, and the A for fastfetch (logo.txt large, logo-klein.txt small).
Left side = the letter colour of the terminal, so it works on white and on black; right side = steel blue, light above and deep below, as in the wallpaper Folded."""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); O = H + "/../overlay/usr/share/anodizedos"
#        black      red        green      gold       blue       violet     teal       white
DARK = ("#2A2C31", "#F0626E", "#5DBF80", "#E3AB34", "#6FA8F0", "#A88BEC", "#45BDB3", "#C9CCD1",
        "#7F848D", "#FF8A93", "#82D79F", "#F3C766", "#9AC4FA", "#C6B0F8", "#74D6CD", "#F5F5F7")
LIGHT = ("#1D1D1F", "#C22B38", "#2A7A48", "#8C6200", "#2460AE", "#6340B5", "#0E7770", "#6E7279",
         "#5C6068", "#A61F2C", "#1F6539", "#734F00", "#1B4C8E", "#4F2F9B", "#0A605A", "#2F3136")
def lum(h): return sum(k * (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for k, c in zip((.2126, .7152, .0722), (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))))
def contrast(a, b): a, b = sorted((lum(a), lum(b)), reverse=True); return (a + .05) / (b + .05)
for n, p, bg in (("dark", DARK, "#1e1e1e"), ("light", LIGHT, "#ffffff")): print(n, " ".join(f"{contrast(c, bg):.1f}" for c in p))
def logo(rows, top, leg, tri):
    """The A from full cells and corner triangles. A cell is about twice as high as wide, so one column a row is .44, almost the slope of the mark (.415): the slanted sides are straight, no stairs.
    rows: height; top: width of the flat top; leg: width of a foot; tri: first and last row of the small triangle, which shares its slanted cells with the dark leg (two colours in one cell)."""
    w = top + 2 * rows; mid = w // 2; apex = rows - (mid - leg); steel = lambda r: [round(a + (b - a) * r / (rows - 1)) for a, b in zip((150, 184, 228), (56, 88, 130))]; out = []
    for r in range(rows):
        c = [(" ", None, None)] * w; S = steel(r); lo = rows - 1 - r; hi = w - 1 - lo; a, b = (mid, mid) if r < apex else (mid - (r - apex), mid + (r - apex))   # free space between a and b at the top of this row
        for x in range(lo, a): c[x] = ("█", "L", None)
        for x in range(b, hi + 1): c[x] = ("█", S, None)
        c[lo] = ("◢", "L", None); c[hi] = ("◣", S, None)
        if r >= apex:
            c[a - 1] = ("◤", "L", None); c[b] = ("◥", S, None)
            if tri[0] <= r < tri[1]:
                k = r - tri[0]; left = mid + (tri[0] - apex) - 1 - k; c[left] = ("◢", "L", None); c[b] = ("◣", "L", S)
                for x in range(left + 1, b): c[x] = ("█", "L", None)
        t, cur = "", None
        for ch, f, g in c:
            if ch != " " and (f, g) != cur or ch == " " and cur and cur[1]: t += "\x1b[0m" + ("" if ch == " " else ("\x1b[39m" if f == "L" else "\x1b[38;2;%d;%d;%dm" % tuple(f)) + ("\x1b[48;2;%d;%d;%dm" % tuple(g) if g else "")); cur = None if ch == " " else (f, g)
            t += ch
        out.append(t.rstrip() + "\x1b[0m")
    return "\n".join(out) + "\n", w, rows
if sys.argv[1:] == ["write"]:
    for f, a in (("logo.txt", (16, 6, 10, (9, 13))), ("logo-klein.txt", (10, 4, 6, (6, 8)))): t, w, h = logo(*a); open(f"{O}/{f}", "w").write(t); print(t, f, w, h)
    print("palette dark :", ";".join(DARK)); print("palette light:", ";".join(LIGHT))
