#!/usr/bin/python3
"""icoon.py: the mark of Cathode -> icoon.svg and symbolisch.svg. The plate is the one of Anode (src/anode/icoon.svg); on it the glass of a picture tube, teal, with the line of light it starts with."""
import math, os
H = os.path.dirname(os.path.abspath(__file__))
def lin(i, *c): return f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">' + "".join(f'<stop offset="{k / (len(c) - 1):.3g}" stop-color="{v}"/>' for k, v in enumerate(c)) + "</linearGradient>"
def glas(x, y, b, h, n=5):   # the glass of a tube: between a rectangle and an ellipse (superellipse)
    p = []
    for k in range(96):
        c, z = math.cos(k * math.pi / 48), math.sin(k * math.pi / 48); p.append(f"{x + b / 2 + math.copysign(abs(c) ** (2 / n), c) * b / 2:.2f} {y + h / 2 + math.copysign(abs(z) ** (2 / n), z) * h / 2:.2f}")
    return "M" + "L".join(p) + "Z"
defs = lin("gra", "#3b3d45", "#26282d", "#191a1e") + lin("met", "#f1f2f5", "#b0b2bb", "#7d808a") + lin("kier", "#0b0c0e", "#1c1e22") + '<radialGradient id="glas" cx=".5" cy=".5" r=".72"><stop offset="0" stop-color="#2fc0b5"/><stop offset=".45" stop-color="#1c9a92"/><stop offset="1" stop-color="#0c4a49"/></radialGradient><radialGradient id="gloed"><stop offset="0" stop-color="#e6fffb" stop-opacity=".95"/><stop offset=".4" stop-color="#8ff3e8" stop-opacity=".4"/><stop offset="1" stop-color="#8ff3e8" stop-opacity="0"/></radialGradient><linearGradient id="licht" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".34"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 256 256"><defs>{defs}</defs>
<rect x="16" y="18" width="224" height="224" rx="52" fill="#000" fill-opacity=".05"/><rect x="14.5" y="20.25" width="227" height="224" rx="53.500" fill="#000" fill-opacity=".05"/><rect x="13" y="22.5" width="230" height="224" rx="55" fill="#000" fill-opacity=".05"/>
<rect x="16" y="16" width="224" height="224" rx="52" fill="url(#gra)"/><rect x="17.5" y="17.5" width="221" height="221" rx="50.500" fill="none" stroke="#fff" stroke-opacity=".24" stroke-width="3"/>
<path d="{glas(42, 58, 172, 140)}" fill="url(#met)"/><path d="{glas(52, 68, 152, 120)}" fill="url(#kier)"/><path d="{glas(56, 72, 144, 112)}" fill="url(#glas)"/>
<ellipse cx="128" cy="128" rx="64" ry="20" fill="url(#gloed)"/><rect x="80" y="125" width="96" height="6" rx="3" fill="#fff"/><path d="M66 100Q67 82 84 80Q128 75 172 80Q189 82 190 100Q128 90 66 100Z" fill="url(#licht)"/></svg>
'''
sym = f'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16"><path d="{glas(1.75, 2.75, 12.5, 10.5, 4.5)}" fill="none" stroke="#2e3436" stroke-width="1.500"/><rect x="4.500" y="7.250" width="7" height="1.500" rx=".75" fill="#2e3436"/></svg>\n'
open(H + "/icoon.svg", "w").write(svg); open(H + "/symbolisch.svg", "w").write(sym)
