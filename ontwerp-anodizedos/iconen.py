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
def part(): return f'<path fill-rule="evenodd" d="{A}" fill="url(#pl)"/><path d="{RIGHT}" fill="url(#pr)"/>' + (f'<path d="{TRI}" fill="url(#pt)"/>' if TRI else '<path d="M110.500 137a19.500 19.500 0 0 0 35 0" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="2.200"/>' if MERK == "gat" else "")
def symbolic(c="#2e3436"): return f'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16"><path fill="{c}" fill-rule="evenodd" d="{SYM}"/></svg>\n'
LOGO = '''from anod import part, metal, symbolic as star_symbolic
SKIN = metal() + lg("st", "#4b515a", "#262a30", "#121417")
def slice_(c=128, k=1): return f'<g transform="translate({c} {c}) scale({k * 1.05}) translate(-128 -128)">{part()}</g>'
def star_logo():
    return svg(SH + rr(16, 16, 224, 224, 52, "url(#st)") + rr(17.5, 17.5, 221, 221, 50.5, "none", f'stroke="#fff" stroke-opacity="{.34 if DARK else .2}" stroke-width="3"') + f'<g transform="translate(0 4)" opacity=".45"><path fill-rule="evenodd" d="{__import__("anod").A + __import__("anod").TRI}" fill="#000"/></g>' + part(), SKIN)
def star_boot(): return "<svg/>"
# ---- folders
'''
# anodised colours: deep and a little satin, one main colour per icon; bare metal does the rest
C = dict(red="#cf3440", cop="#e57a2e", gold="#e3ab34", green="#3f9f63", teal="#1c9a92", blue="#2f74c8", vio="#7350c6")
SWAP = [('"#ffc63a", "#ff7b2e", "#e3263f", "#0a7aff", "#35c46f"', '"%(gold)s", "%(cop)s", "%(red)s", "%(blue)s", "%(green)s"' % C),
 # start menu: three colours, one per row, not a rainbow
 ('ramp((r + c) / 4, (YEL, ORA, RED))) for r in range(3)', '("%(red)s", "%(gold)s", "%(blue)s")[r]) for r in range(3)' % C),
 ('rr(126, 150, 62, 19, 5, YEL)', 'rr(126, 150, 62, 19, 5, "#54c07c")'), ('(GRN, GRN, GRN, YEL, YEL, RED)[r]', '("#4bb673", "#4bb673", "#4bb673", YEL, YEL, RED)[r]'),
 ('((80, 160, YEL), (128, 92, ORA), (176, 140, RED))', '((80, 160, RED), (128, 92, YEL), (176, 140, BLU))'), ('ramp(((r + c) / 5), (YEL, ORA, RED)) if full', '"%(gold)s" if full' % C),
 ('lg("fol", "#79caff", "#2f8df6") + lg("folb", "#2c7fe0", "#1b62c4")', 'lg("fol", "#7db0e4", "#3c7bc2") + lg("folb", "#2f68a8", "#224e84")'),
 ('lg("yel", "#ffdb76", "#ffc040", "#f7a52c") + lg("red", "#ff7a45", "#f04440", "#d6243f")', 'lg("yel", "#ffffff", "#e3e6ea", "#bcc2ca") + lg("red", "#e8565f", "#cf3440", "#9d2230")'), ('hole = "#35201f"', 'hole = "#15181c"'),
 ('"#4aa3ff" if DARK else BLU', '"#4bb673" if DARK else GRN'), ("# ---- folders\n", LOGO)]
MANY = [("#7d2a48", "#46637f"), ("#3b2038", "#223a50"), ("#1657b4", "#1c457a"), ("#2f8df6", "#2f74c8"), ("#ff7b2e", "#cf3440")]
FILES = [('13, RED) + line("M102 136l70-16", 13, RED)', '13, "#7350c6") + line("M102 136l70-16", 13, "#7350c6")'), ("((89, 194, ORA), (159, 179, RED))", '((89, 194, "#9a7de0"), (159, 179, "#7350c6"))'), ('rr(124, 172, 58, 16, 4, YEL)', 'rr(124, 172, 58, 16, 4, "#54c07c")')]
FMANY = [("#7d2a48", "#46637f"), ("#3b2038", "#223a50"), ("#d6243f", "#cf3440")]
def swap(s, one, many):
    for a, b in one: assert s.count(a) == 1, (s.count(a), a[:50]); s = s.replace(a, b)
    for a, b in many: assert a in s, a; s = s.replace(a, b)
    return s
def main():
    out, mode = sys.argv[1], (sys.argv[2:] or ["licht"])[0]; m = types.ModuleType("anod"); m.__dict__.update({k: globals()[k] for k in ("part", "metal", "symbolic", "A", "TRI")}); sys.modules["anod"] = m
    b = types.ModuleType("bestanden"); b.__file__ = E + "bestanden.py"; exec(compile(swap(open(b.__file__).read(), FILES, FMANY), b.__file__, "exec"), b.__dict__); sys.modules["bestanden"] = b
    sys.argv = [E + "iconen.py", out, "warm", mode, "ster"]; g = {"__file__": E + "iconen.py", "__name__": "x"}; exec(compile(swap(open(E + "iconen.py").read(), SWAP, MANY), "iconen", "exec"), g)
    sys.path.insert(0, H); import instellingen
    for n, s in instellingen.icons(g).items(): f = f"{out}/{n}.svg"; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w").write(s)
if __name__ == "__main__": main()
