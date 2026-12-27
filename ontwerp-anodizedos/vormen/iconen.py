#!/usr/bin/python3
"""AnodizedOS logo + icon family. iconen.py OUTDIR [warm|blauw] [licht|donker] [ster|e]
One idea: the drilled aluminium front of the G5. Things you open are aluminium, things that run or measure are graphite,
and all colour comes from what sits in or behind the holes. No Apple shapes. Own work, CC0."""
import os, sys, math
OUT = sys.argv[1]; PAL = sys.argv[2] if len(sys.argv) > 2 else "warm"; DARK = sys.argv[3:4] == ["donker"]; MARK = sys.argv[4] if len(sys.argv) > 4 else "ster"
YEL, ORA, RED, BLU, GRN = "#ffc63a", "#ff7b2e", "#e3263f", "#0a7aff", "#35c46f"
# dark mode: the same metal, anodised dark, and the signs on it light
INK, TRACK = ("#ecedf1", "#80838e") if DARK else ("#33353c", "#a6a8b2")
ALU = ("#646772", "#494c55", "#34363d") if DARK else ("#fcfcfd", "#e3e4e9", "#c6c8d0")
GRA = ("#3b3d45", "#26282d", "#191a1e") if DARK else ("#484b54", "#2d2f36", "#1f2025")
HOL = ("#24262b", "#2f3138") if DARK else ("#9fa1ab", "#b6b8c1")
SIGN = ("#f7f7f9", "#c3c5cd") if DARK else ("#50535d", "#2f3138")
MET = ("#dcdde2", "#b0b2bb", "#8b8e98") if DARK else ("#fafafb", "#d3d5db", "#b2b4bd")
SLIT = "#6a6d78" if DARK else "#7d808b"
STOPS = {"warm": (YEL, ORA, "#f0324a") if DARK else ("#ffae1c", "#fb6424", "#d81b3a"), "blauw": ("#5ac8fa", "#0a7aff", "#5e5ce6")}[PAL]

def mix(a, b, t): return "#" + "".join("%02x" % round(int(a[i:i+2], 16) * (1 - t) + int(b[i:i+2], 16) * t) for i in (1, 3, 5))
def ramp(t, s=STOPS):
    t = min(max(t, 0), 1); return mix(s[0], s[1], t * 2) if t < .5 else mix(s[1], s[2], t * 2 - 1)
def lg(i, *c, x2=0, y2=1): return f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}">' + "".join(f'<stop offset="{k/(len(c)-1):.3g}" stop-color="{v}"/>' for k, v in enumerate(c)) + "</linearGradient>"
DEFS = lg("alu", *ALU) + lg("gra", *GRA) + lg("hol", *HOL) + lg("ink", *SIGN) + lg("box", "#50535d", "#2f3138") + lg("fol", "#79caff", "#2f8df6") + lg("folb", "#2c7fe0", "#1b62c4") + lg("met", *MET)
def svg(body, defs="", n=256): return f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 {n} {n}"><defs>{DEFS}{defs}</defs>{body}</svg>\n'
def rr(x, y, w, h, r, fill, more=""): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {more}/>'
def dot(x, y, r, fill, more=""): return f'<circle cx="{x:.4g}" cy="{y:.4g}" r="{r}" fill="{fill}" {more}/>'
def line(d, w, c, more=""): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {more}/>'
# same 224 px tile as the other icons in the dock, with a soft shadow made of plain shapes (no blur filter: slow on a G5)
SH = "".join(rr(16 - k, 18 + k * 1.5, 224 + 2 * k, 224, 52 + k, "#000", f'fill-opacity="{.05}"') for k in (0, 1.5, 3))
def tile(kind="alu"):
    a = kind == "alu"
    return SH + rr(16, 16, 224, 224, 52, f"url(#{kind})") + rr(17.5, 17.5, 221, 221, 50.5, "none", f'stroke="#fff" stroke-opacity="{(.24 if a else .27) if DARK else (.75 if a else .16)}" stroke-width="3"')

# ---- mark
E = ["#####", "#....", "#....", "####.", "#....", "#....", "#####"]
ES = ["####", "#...", "###.", "#...", "####"]
on = lambda c, r, g=E: 0 <= r < len(g) and 0 <= c < len(g[0]) and g[r][c] == "#"
def logo():
    n, p = 9, 21.8; o = 128 - p * 4; h = l = ""
    for r in range(n):
        for c in range(n):
            if c in (0, 8) and r in (0, 8): continue
            x, y = o + c * p, o + r * p
            if on(c - 2, r - 1): l += dot(x, y, 10.4, ramp(((c - 2) / 4 * .8 + (r - 1) / 6 * 1.2) / 2))
            else: h += f'<circle cx="{x:.4g}" cy="{y:.4g}" r="6.1"/>'
    return svg(tile() + f'<g fill="#fff" fill-opacity="{.16 if DARK else .8}" transform="translate(0 1.7)">{h}</g><g fill="url(#hol)">{h}</g>{l}')
def symbolic():
    return '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">' + "".join(dot(3.35 + c * 3.1, 1.8 + r * 3.1, 1.5, "#2e3436") for r in range(5) for c in range(4) if on(c, r, ES)) + "</svg>\n"
def boot():
    p = 24; b = "".join(dot(18 + c * p, 18 + r * p, 10.6 if on(c - 1, r - 1) else 5.4, "#f5f5f7" if on(c - 1, r - 1) else "#232326") for r in range(9) for c in range(7))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{36+6*p}" height="{36+8*p}">{b}</svg>\n'

# ---- second mark: an apple cut across shows a star of five seed chambers (El-star), with ten small dots around it, as in a real apple
def petal(r0, r1, w): d = r1 - r0; f = lambda t: f"{-(r0 + d * t):.4g}"; return f"M0 {-r0}C{w*.75:.4g} {f(.06)} {w} {f(.3)} {w*.72:.4g} {f(.52)}C{w*.5:.4g} {f(.72)} {w*.16:.4g} {f(.88)} 0 {-r1}C{-w*.16:.4g} {f(.88)} {-w*.5:.4g} {f(.72)} {-w*.72:.4g} {f(.52)}C{-w} {f(.3)} {-w*.75:.4g} {f(.06)} 0 {-r0}z"
def star(cx, cy, r0, r1, w, fill, more=""): return "".join(f'<path transform="translate({cx} {cy}) rotate({k*72})" d="{petal(r0, r1, w)}" fill="{fill}" {more}/>' for k in range(5))
def ring(cx, cy, R, r, fill, more="", n=10): return "".join(dot(cx + R * math.sin(math.pi * (2 * i + 1) / n), cy - R * math.cos(math.pi * (2 * i + 1) / n), r, fill, more) for i in range(n))
SKIN = lg("skin", *STOPS, x2=.55) + lg("flesh", "#fffaf0", "#ffe9ba")
def slice_(c=128, k=1): return f'<g transform="translate({c} {c}) scale({k})">' + dot(0, 0, 90, "url(#skin)") + dot(0, 0, 74, "url(#flesh)") + star(0, 0, 5, 67, 21, "#f7cd82") + dot(0, 0, 9, "#f7cd82") + star(0, 0, 17, 47, 10, "#5a2820") + ring(0, 0, 57, 3.7, "#ef9a35") + "</g>"
def star_logo(): return svg(tile() + dot(128, 132, 91, "#000", 'fill-opacity=".13"') + slice_(), SKIN)
def star_symbolic(c="#2e3436"): return f'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16"><path d="M8 .5a7.5 7.5 0 1 0 0 15A7.5 7.5 0 0 0 8 .5zm0 1.3a6.2 6.2 0 1 1 0 12.4A6.2 6.2 0 0 1 8 1.8z" fill="{c}"/>{star(8, 8.05, 1.3, 5.3, 1.65, c)}</svg>\n'
def star_boot(): return f'<svg xmlns="http://www.w3.org/2000/svg" width="180" height="180" viewBox="0 0 180 180"><circle cx="90" cy="90" r="80" fill="none" stroke="#f5f5f7" stroke-width="13"/><mask id="m"><rect width="180" height="180" fill="#fff"/>{star(90, 91, 19, 44, 7.5, "#000")}</mask><g mask="url(#m)">{star(90, 91, 4, 63, 22, "#f5f5f7")}{dot(90, 91, 9, "#f5f5f7")}</g></svg>\n'

# ---- folders
def folder(x, y, w, glyph=""):
    k = w / 216; b = f'<path d="M0 26a18 18 0 0 1 18-18h52c6 0 10 2 14 6l10 10c4 4 8 6 14 6h90a18 18 0 0 1 18 18v106a18 18 0 0 1-18 18H18a18 18 0 0 1-18-18z" fill="url(#folb)"/>'
    b += rr(0, 50, 216, 122, 18, "url(#fol)") + rr(1.5, 51.5, 213, 119, 16.5, "none", 'stroke="#fff" stroke-opacity=".38" stroke-width="3"')
    b += "".join(dot(24 + i * 16.8, 154, 4.4, "#1657b4", 'fill-opacity=".55"') for i in range(11))
    return f'<g transform="translate({x} {y}) scale({k:.4g})">{b}{glyph}</g>'
def fg(d, w=9): return line(d, w, "#1657b4", 'stroke-opacity=".72"')
GL = {"folder": "", "user-home": fg("M80 104l28-25 28 25M88 99v30h40V99"), "user-desktop": fg("M76 78h64v38H76zM98 132h20"),
 "folder-documents": fg("M88 74h26l16 16v44H88zM100 104h18M100 118h18", 8), "folder-download": fg("M108 72v44M90 100l18 18 18-18M84 134h48"), "folder-music": fg("M96 126V80l34-8v46") + "".join(dot(x, y, 8.5, "#1657b4", 'fill-opacity=".72"') for x, y in ((88, 126), (122, 118))),
 "folder-pictures": fg("M74 76h68v54H74zM76 124l20-22 14 14 10-9 20 19", 8), "folder-videos": fg("M74 80h46v46H74zM120 98l22-13v36l-22-13", 8), "folder-publicshare": fg("M90 122l28-20-28-20") + "".join(dot(x, y, 10, "#1657b4", 'fill-opacity=".72"') for x, y in ((86, 80), (86, 124), (124, 102))),
 "folder-templates": fg("M76 76h28v24H76zM114 76h28v54h-28zM76 110h28v20H76z", 8), "folder-remote": fg("M108 72a30 30 0 1 0 .1 0M78 102h60M108 72c-18 18-18 42 0 60M108 72c18 18 18 42 0 60", 7)}

# ---- tiles
def files():
    # a friendly face, half yellow and half red like the apple itself; eyes and mouth are drilled into the metal
    d = lg("yel", "#ffdb76", "#ffc040", "#f7a52c") + lg("red", "#ff7a45", "#f04440", "#d6243f") + '<clipPath id="t"><rect x="16" y="16" width="224" height="224" rx="52"/></clipPath>'
    P = [(128 + 74 * math.sin(a), 113 + 74 * math.cos(a)) for a in (math.radians(14.6 * k) for k in range(-4, 5))]; hole = "#35201f"
    cut = lambda dy, c, m="": line(f"M84 {88+dy}v24M172 {88+dy}v24", 19, c, m) + "".join(dot(x, y + dy, 8.2, c, m) for x, y in P)
    return svg(SH + f'<g clip-path="url(#t)">{rr(16, 16, 224, 224, 0, "url(#yel)")}<path d="M140 16C118 74 118 182 140 240H240V16z" fill="url(#red)"/></g>' + rr(17.5, 17.5, 221, 221, 50.5, "none", f'stroke="#fff" stroke-opacity="{.3 if DARK else .5}" stroke-width="3"') + cut(2.4, "#fff", 'opacity=".38"') + cut(0, hole), d)
def settings():
    b = tile()
    for y, x, c in ((80, 160, YEL), (128, 92, ORA), (176, 140, RED)):
        b += line(f"M60 {y}H196", 13, TRACK) + line(f"M60 {y}H{x}", 13, INK) + dot(x, y + 2.5, 21, "#000", 'fill-opacity=".16"') + dot(x, y, 21, c) + f'<circle cx="{x}" cy="{y}" r="19.5" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="3"/>'
    return svg(b)
def apps():
    return svg(tile("gra") + "".join(dot(78 + c * 50, 78 + r * 50, 18.5, ramp((r + c) / 4, (YEL, ORA, RED))) for r in range(3) for c in range(3)))
def terminal(): return svg(tile("gra") + line("M70 92l38 36-38 36", 19, "#f5f5f7") + rr(126, 150, 62, 19, 5, YEL))
def monitor():
    H = [2, 3, 5, 4, 6, 3, 4]; b = tile("gra")
    for c, h in enumerate(H):
        for r in range(6): lit = r < h; col = (GRN, GRN, GRN, YEL, YEL, RED)[r]; b += dot(53 + c * 25, 190 - r * 25, 9.4 if lit else 7, col if lit else "#fff", "" if lit else 'fill-opacity=".14"')
    return svg(b)
def trash(full):
    hole = lambda r, c: ramp(((r + c) / 5), (YEL, ORA, RED)) if full else SLIT
    body = '<path d="M76 104h104l-8 82a16 16 0 0 1-16 14h-56a16 16 0 0 1-16-14z" fill="url(#ink)"/>' + "".join(dot(98 + c * 20 , 128 + r * 24, 6.8 if full else 5.6, hole(r, c)) for r in range(3) for c in range(4))
    lid = rr(64, 78, 128, 17, 8.5, "url(#ink)") + line("M108 76v-6a8 8 0 0 1 8-8h24a8 8 0 0 1 8 8v6", 11, "#f0f1f4" if DARK else "#444750")
    if not full: return svg(tile() + body + lid)
    paper = f'<g stroke="#a9acb7" stroke-width="3" stroke-linejoin="round"><path d="M88 118l6-34 30-5 6 39z" fill="#fff"/><path d="M122 118l12-34 32 9-8 25z" fill="#ffe7a8"/></g>'
    return svg(tile() + f'<g transform="translate(0 8)">{paper}{body}</g><g transform="rotate(-13 64 95) translate(4 -14)">{lid}</g>')
def photos():
    d = lg("sky", "#ffd66b", "#ff9a4a", "#ee4b4b") + '<clipPath id="p"><rect x="46" y="60" width="164" height="136" rx="16"/></clipPath>'
    b = tile() + rr(46, 63, 164, 136, 16, "#000", 'fill-opacity=".14"') + '<g clip-path="url(#p)">' + rr(46, 60, 164, 136, 0, "url(#sky)") + dot(160, 104, 19, "#fff6dc") + '<path d="M46 162l42-44 38 38 22-20 62 50v10H46z" fill="#7d2a48"/><path d="M46 184l54-28 44 24 30-14 36 18v12H46z" fill="#3b2038"/></g>' + rr(47.5, 61.5, 161, 133, 14.5, "none", 'stroke="#fff" stroke-opacity=".8" stroke-width="4"')
    return svg(b, d)
def appearance():
    d = '<clipPath id="r"><rect x="128" y="0" width="128" height="256"/></clipPath>'
    return svg(SH + rr(16, 16, 224, 224, 52, "#eeeff2") + f'<g clip-path="url(#r)">{rr(16, 16, 224, 224, 52, "#26282e")}</g>' + rr(17.5, 17.5, 221, 221, 50.5, "none", 'stroke="#fff" stroke-opacity=".3" stroke-width="3"') + '<path d="M128 78a50 50 0 0 0 0 100z" fill="#33353c"/><path d="M128 78a50 50 0 0 1 0 100z" fill="#f1f2f5"/>', d)
def locale():
    b = tile() + '<path d="M66 62h84a16 16 0 0 1 16 16v46a16 16 0 0 1-16 16H96l-22 20v-20h-8a16 16 0 0 1-16-16V78a16 16 0 0 1 16-16z" fill="#2f8df6"/>' + line("M92 122l16-42 16 42M98 108h20", 10, "#fff")
    b += f'<path d="M126 116h64a16 16 0 0 1 16 16v38a16 16 0 0 1-16 16h-6v18l-20-18h-38a16 16 0 0 1-16-16v-38a16 16 0 0 1 16-16z" fill="#ff7b2e" stroke="{ALU[1]}" stroke-width="7"/>'
    return svg(b + line("M134 140h48M158 132v8M172 140c-4 16-18 26-34 30M146 150c6 10 16 16 30 20", 8, "#fff"))
def software(): return svg(tile() + line("M128 62v78M94 110l34 34 34-34", 21, "#4aa3ff" if DARK else BLU) + line("M62 150v26a16 16 0 0 0 16 16h100a16 16 0 0 0 16-16v-26", 19, INK))
def browser():
    b = tile("alu") + dot(124, 122, 66, "url(#fol)") + '<g fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="6.5"><circle cx="124" cy="122" r="62.5"/><ellipse cx="124" cy="122" rx="28" ry="62"/><path d="M62 122h124M71 90h106M71 154h106"/></g>'
    return svg(b + '<path d="M138 132l66 26-28 12-12 28z" fill="#33353c" stroke="#fff" stroke-width="8" stroke-linejoin="round"/>')
def computer():
    d = lg("scr", "#34363e", "#1c1d21"); b = rr(20, 38, 216, 146, 18, "#000", 'fill-opacity=".12"') + rr(100, 178, 56, 28, 0, "url(#met)") + rr(72, 202, 112, 14, 7, "url(#met)", 'stroke="#9a9ca6" stroke-width="1.5"') + rr(20, 34, 216, 148, 18, "url(#met)", 'stroke="#9a9ca6" stroke-width="2"') + rr(32, 46, 192, 124, 9, "url(#scr)")
    if MARK == "ster": return svg(b + f'<g transform="translate(0 -20)">{slice_(128, .56)}</g>', d + SKIN)
    for r in range(7):
        for c in range(11): x, y = 48 + c * 16, 60 + r * 16; lit = on(c - 3, r); b += dot(x, y, 6.6 if lit else 2.8, ramp(((c - 3) / 4 + r / 6) / 2) if lit else "#fff", "" if lit else 'fill-opacity=".16"')
    return svg(b, d)
def drive(kind):
    if kind == "usb":
        b = rr(98, 20, 60, 54, 6, "url(#met)", 'stroke="#8f929c" stroke-width="2.5"') + rr(111, 36, 12, 14, 2, "#33353c") + rr(133, 36, 12, 14, 2, "#33353c") + rr(74, 72, 108, 164, 26, "url(#box)") + rr(75.5, 73.5, 105, 161, 24.5, "none", 'stroke="#fff" stroke-opacity=".18" stroke-width="3"')
        return svg(b + "".join(dot(104 + c * 16, 150 + r * 16, 4.6, "#7d808b") for r in range(4) for c in range(4)) + dot(128, 108, 8.5, YEL))
    b = rr(22, 62, 212, 142, 24, "#000", 'fill-opacity=".13"') + rr(22, 56, 212, 142, 24, "url(#met)", 'stroke="#9a9ca6" stroke-width="2"') + '<path d="M22 148h212v26a24 24 0 0 1-24 24H46a24 24 0 0 1-24-24z" fill="url(#box)"/>'
    return svg(b + "".join(dot(46 + c * 16.4, 78 + r * 16, 4.6, "url(#hol)") for r in range(4) for c in range(11)) + dot(50, 173, 7.5, GRN) + "".join(dot(140 + c * 14, 173, 4.2, "#7d808b") for c in range(6)))
def server():
    b = rr(26, 40, 204, 184, 22, "#000", 'fill-opacity=".12"')
    for y, c in ((36, GRN), (98, GRN), (160, YEL)): b += rr(26, y, 204, 56, 15, "url(#met)", 'stroke="#9a9ca6" stroke-width="2"') + dot(52, y + 28, 8, c) + "".join(dot(118 + k * 15, y + 20 + r * 16, 4.6, "#33353c", 'fill-opacity=".7"') for r in range(2) for k in range(7))
    return svg(b)
def mouse(): return svg(rr(74, 34, 108, 190, 54, "#000", 'fill-opacity=".14"') + rr(74, 30, 108, 190, 54, "url(#met)", 'stroke="#9a9ca6" stroke-width="2"') + line("M128 32v64", 3, "#9a9ca6") + line("M128 66v22", 13, "#33353c"))

MAIN = star_logo() if MARK == "ster" else logo()
S = {"apps/file-manager": files(), "apps/preferences-system": settings(), "apps/view-app-grid": apps(), "apps/terminal": terminal(), "apps/utilities-system-monitor": monitor(), "apps/org.xfce.ristretto": photos(),
 "apps/preferences-desktop-theme": appearance(), "apps/preferences-desktop-locale": locale(), "apps/system-software-install": software(), "apps/web-browser": browser(), "apps/anodizedos": MAIN,
 "places/user-trash": trash(0), "places/user-trash-full": trash(1), "places/network-server": server(), "places/start-here": MAIN, **{f"places/{n}": svg(folder(20, 36, 216, g)) for n, g in GL.items()},
 "devices/computer": computer(), "devices/drive-harddisk": drive("hd"), "devices/drive-removable-media": drive("usb"), "devices/input-mouse": mouse()}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bestanden
S.update({f"mimes/{n}": i for n, i in bestanden.icons(globals()).items()}); S["apps/multimedia-video-player"] = bestanden.player(globals())
for n, s in S.items():
    f = f"{OUT}/{n}.svg"; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w").write(s)
os.makedirs(OUT + "/merk", exist_ok=True); open(OUT + "/merk/anodizedos-symbolic.svg", "w").write(star_symbolic() if MARK == "ster" else symbolic()); open(OUT + "/merk/opstart.svg", "w").write(star_boot() if MARK == "ster" else boot())
for z in (16, 22): open(f"{OUT}/merk/pdf-{z}.svg", "w").write(bestanden.pdf_small(z))
print(len(S) + 4, "svg")
