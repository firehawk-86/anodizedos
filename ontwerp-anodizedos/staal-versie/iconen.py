#!/usr/bin/python3
"""iconen.py OUTDIR [licht|donker]: the ElstarOS icon family in aluminium and steel for AnodizedOS, with its own mark. MOCK-UP: takes ../ontwerp-elstaros/iconen.py and bestanden.py and swaps palette and mark.
Mark: a sharp A cut from plate metal, folded along its middle (light side, dark side), with one drilled hole. No rainbow: he asked for black, white, grey, aluminium and steel."""
import sys, os, types
H = os.path.dirname(os.path.abspath(__file__)); E = H + "/../ontwerp-elstaros/"
MERK = os.environ.get("MERK", "driehoek")   # gat: drilled hole; driehoek: open A, a small triangle folded out of the dark leg; open: triangle cut out as in a printed A
O, OR = "M109 46H147L215 210H169", "M128 46H147L215 210H169"
MARKS = {"gat": (O + "L155 176H101L87 210H41zM108 128a20 20 0 1 0 40 0a20 20 0 1 0 -40 0z", OR + "L155 176H128V148a20 20 0 0 0 0-40z", "", "M6.300 1H9.700L15.500 15H11.500L10.300 12H5.700L4.500 15H.5zM8 5.800a1.900 1.900 0 1 0 0 3.800 1.900 1.900 0 0 0 0-3.800z"),
 "driehoek": (O + "L128 108L87 210H41z", OR + "L128 108z", "M140.900 140L155.400 176H120z", "M6.300 1H9.700L15.500 15H11.800L10.630 12H7.300L9.300 8.600 8 5.200 4.200 15H.5z"),
 "open": (O + "L155 176H101L87 210H41zM128 96L111 142H145z", OR + "L155 176H128V142H145L128 96z", "", "M6.300 1H9.700L15.500 15H11.500L10.300 12H5.700L4.500 15H.5zM8 5.200L6.600 9H9.400z")}
A, RIGHT, TRI, SYM = MARKS[MERK]
def lin(i, c, x1=0, y1=0, x2=0, y2=1): return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">' + "".join(f'<stop offset="{k/(len(c)-1):.3g}" stop-color="{v}"/>' for k, v in enumerate(c)) + "</linearGradient>"
def metal(): return lin("pl", ("#ffffff", "#dfe3e8", "#f6f7f9", "#b4bac3"), x2=.35) + lin("pr", ("#a2aab5", "#727b87", "#8f98a4", "#4d5560"), x2=.35) + lin("pt", ("#c3cad3", "#eef0f3"), x2=1)
def part(): return f'<path fill-rule="evenodd" d="{A}" fill="url(#pl)"/><path d="{RIGHT}" fill="url(#pr)"/><path d="M109.500 47H146.500" stroke="#fff" stroke-width="2" stroke-opacity=".9"/>' + (f'<path d="{TRI}" fill="url(#pt)"/>' if TRI else '<path d="M110.500 137a19.500 19.500 0 0 0 35 0" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="2.200"/>' if MERK == "gat" else "")
def symbolic(c="#2e3436"): return f'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16"><path fill="{c}" fill-rule="evenodd" d="{SYM}"/></svg>\n'
LOGO = '''from anod import part, metal, symbolic as star_symbolic
SKIN = metal() + lg("st", "#4b515a", "#262a30", "#121417")
def slice_(c=128, k=1): return f'<g transform="translate({c} {c}) scale({k * 1.05}) translate(-128 -128)">{part()}</g>'
def star_logo():
    return svg(SH + rr(16, 16, 224, 224, 52, "url(#st)") + rr(17.5, 17.5, 221, 221, 50.5, "none", f'stroke="#fff" stroke-opacity="{.34 if DARK else .2}" stroke-width="3"') + f'<g transform="translate(0 4)" opacity=".45"><path fill-rule="evenodd" d="{__import__("anod").A + __import__("anod").TRI}" fill="#000"/></g>' + part(), SKIN)
def star_boot(): return "<svg/>"
# ---- folders
'''
SKY = ('"#ffd66b", "#ff9a4a", "#ee4b4b"', '"#eef2f6", "#b3c3d2", "#7690a9"')
SWAP = [('"#ffc63a", "#ff7b2e", "#e3263f", "#0a7aff", "#35c46f"', '"#c3cfda", "#8aa1b8", "#4f6a85", "#4f6a85", "#6fa08c"'), ('(GRN, GRN, GRN, YEL, YEL, RED)[r]', '("#5b7691", "#6f8aa5", "#8ba3ba", "#a9bccd", "#cbd6e0", "#f6f8fa")[r]'),
 ('lg("fol", "#79caff", "#2f8df6") + lg("folb", "#2c7fe0", "#1b62c4")', 'lg("fol", "#b9c9d8", "#7f98b0") + lg("folb", "#67809a", "#4a6078")'), ('((80, 160, YEL), (128, 92, ORA), (176, 140, RED))', '((80, 160, "#8aa1b8"), (128, 92, "#5b7691"), (176, 140, "#d9e0e7" if DARK else "#2f4155"))'),
 ('lg("yel", "#ffdb76", "#ffc040", "#f7a52c") + lg("red", "#ff7a45", "#f04440", "#d6243f")', 'lg("yel", "#ffffff", "#e3e6ea", "#bcc2ca") + lg("red", "#9aa7b5", "#74828f", "#505d6a")'), ('hole = "#35201f"', 'hole = "#15181c"'),
 (SKY[0], SKY[1]), ('"#fff6dc"', '"#ffffff"'), ('"#4aa3ff" if DARK else BLU', '"#a9bccd" if DARK else BLU'), ("# ---- folders\n", LOGO)]
MANY = [("#7d2a48", "#46596d"), ("#3b2038", "#26323e"), ("#1657b4", "#33475b"), ("#2f8df6", "#7d96ae"), ("#ff7b2e", "#3d5268"), ("#ffe7a8", "#d5dde5")]
FILES = [SKY, ('"#fff6dc"', '"#ffffff"')]
FMANY = [("#7d2a48", "#46596d"), ("#3b2038", "#26323e"), ("#d6243f", "#a63a47"), ("#f4a63a", "#9fb0c0"), ("#d9792a", "#6f8499"), ("#ffd27a", "#d3dce4")]
def swap(s, one, many):
    for a, b in one: assert s.count(a) == 1, (s.count(a), a[:50]); s = s.replace(a, b)
    for a, b in many: assert a in s, a; s = s.replace(a, b)
    return s
def main():
    out, mode = sys.argv[1], (sys.argv[2:] or ["licht"])[0]; m = types.ModuleType("anod"); m.__dict__.update({k: globals()[k] for k in ("part", "metal", "symbolic", "A", "TRI")}); sys.modules["anod"] = m
    b = types.ModuleType("bestanden"); b.__file__ = E + "bestanden.py"; exec(compile(swap(open(b.__file__).read(), FILES, FMANY), b.__file__, "exec"), b.__dict__); sys.modules["bestanden"] = b
    sys.argv = [E + "iconen.py", out, "warm", mode, "ster"]; exec(compile(swap(open(E + "iconen.py").read(), SWAP, MANY), "iconen", "exec"), {"__file__": E + "iconen.py", "__name__": "x"})
if __name__ == "__main__": main()
