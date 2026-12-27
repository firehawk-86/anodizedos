#!/usr/bin/python3
"""iconen.py OUTDIR [licht|donker]: the ElstarOS icon family in AnodizedOS colours, with its own mark. MOCK-UP: takes ../ontwerp-elstaros/iconen.py and swaps palette and mark.
Mark: a machined aluminium part in the shape of an A, with the colours metal takes in the anodising bath: gold, copper, magenta, violet, blue, teal."""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); SRC = H + "/../ontwerp-elstaros/iconen.py"
OX = [(0, "#f6b52e"), (.2, "#ea6f3c"), (.42, "#cc3590"), (.62, "#7440dc"), (.82, "#1f7ff3"), (1, "#12c0ae")]
VOLT = ["#c3c6ce", "#f0b030", "#d9437f", "#7a45de", "#2482f2", None]   # boot screen: bare metal, then the colour of each voltage, last the whole range
def ox(i="ox", stops=OX): return f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="72" y1="208" x2="150" y2="54">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + "</linearGradient>"
TRI = "M128 72L67 184H189z"
def part(fill="url(#ox)", i="a", light=.5, shade=True):
    m = f'<mask id="{i}" maskUnits="userSpaceOnUse" x="0" y="0" width="256" height="256"><path d="{TRI}" fill="#fff" stroke="#fff" stroke-width="42" stroke-linejoin="round"/><circle cx="128" cy="125" r="19"/><path d="M106 230v-44a22 22 0 0 1 44 0v44z"/></mask>'
    edge = f'<g fill="none" stroke="#fff" stroke-width="3.4"><path d="M104.500 206v-20a23.500 23.500 0 0 1 47 0v20" stroke-opacity="{light}"/><circle cx="128" cy="125" r="20.5" stroke-opacity="{light}"/></g>'
    # chamfer: a light line just inside the upper edge, a dark one inside the lower edge
    ch = f'<path d="M128 72L67 184H189z" fill="none" stroke="#fff" stroke-opacity="{light*.75:.3g}" stroke-width="42" stroke-linejoin="round"/><path d="{TRI}" fill="{fill}" stroke="{fill}" stroke-width="35.500" stroke-linejoin="round" transform="translate(0 .8)"/>' if shade else ""
    return m + f'<g mask="url(#{i})"><rect width="256" height="256" fill="{fill}"/>{ch}{edge if shade else ""}</g>'
def symbolic(c="#2e3436"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16"><path fill="{c}" fill-rule="evenodd" d="M8 .8c.75 0 1.4.4 1.750 1.050l5.300 10.500c.75 1.450-.2 2.950-1.750 2.950h-2.900v-2.200a2.400 2.400 0 0 0-4.800 0v2.200H2.700c-1.550 0-2.500-1.500-1.750-2.950L6.250 1.850C6.600 1.200 7.250.8 8 .8zM8 5.200a1.900 1.900 0 1 0 0 3.800 1.900 1.900 0 0 0 0-3.800z"/></svg>\n'
SWAP = [('YEL, ORA, RED, BLU, GRN = "#ffc63a", "#ff7b2e", "#e3263f", "#0a7aff", "#35c46f"', 'YEL, ORA, RED, BLU, GRN = "#f3b433", "#cf3b8d", "#2f7df0", "#0a7aff", "#35c46f"'),
 ('(GRN, GRN, GRN, YEL, YEL, RED)[r]', '(GRN, GRN, GRN, YEL, YEL, "#e3263f")[r]'),
 ('lg("yel", "#ffdb76", "#ffc040", "#f7a52c") + lg("red", "#ff7a45", "#f04440", "#d6243f")', 'lg("yel", "#ffd873", "#f6b936", "#e59a22") + lg("red", "#e0529b", "#a63fc4", "#6a3fdc")'), ('hole = "#35201f"', 'hole = "#2a1b38"'),
 ("# ---- folders\n", '''from anod import part, ox, symbolic as star_symbolic
SKIN = ox()
def slice_(c=128, k=1): return f'<g transform="translate({c} {c}) scale({k * 1.02}) translate(-128 -134)">{part()}</g>'
def star_logo(): return svg(tile() + f'<g transform="translate(128 128) scale(1.02) translate(-128 -134)">' + part("#000", "s", 0, False).replace("<g mask", '<g opacity=".16" transform="translate(0 5)" mask') + part() + "</g>", SKIN)
def star_boot(): return "<svg/>"
# ---- folders
''')]
def main():
    out, mode = sys.argv[1], (sys.argv[2:] or ["licht"])[0]; s = open(SRC).read()
    for a, b in SWAP: assert s.count(a) == 1, a[:50]; s = s.replace(a, b)
    import types; m = types.ModuleType("anod"); m.part, m.ox, m.symbolic = part, ox, symbolic; sys.modules["anod"] = m; sys.argv = [SRC, out, "warm", mode, "ster"]; exec(compile(s, SRC, "exec"), {"__file__": SRC, "__name__": "x"})
if __name__ == "__main__": main()
