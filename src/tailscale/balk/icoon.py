#!/usr/bin/python3
"""icoon.py: the pictures of the Tailscale package -> balk/icoon.svg, symbolisch.svg, via.svg. Our own mark, not the logo of Tailscale: three computers tied together. Plate of Anode and Cathode, blue as the anodised colour."""
import math, os
H = os.path.dirname(os.path.abspath(__file__))
def lin(i, *c, x=0): return f'<linearGradient id="{i}" x1="0" y1="0" x2="{x}" y2="1">' + "".join(f'<stop offset="{k / (len(c) - 1):.3g}" stop-color="{v}"/>' for k, v in enumerate(c)) + "</linearGradient>"
P = [(128, 76), (73, 171), (183, 171)]   # the three; same distances
band = "M" + "L".join(f"{x} {y}" for x, y in P) + "Z"
def schijf(x, y): return f'<circle cx="{x}" cy="{y + 3}" r="31" fill="#000" fill-opacity=".35"/><circle cx="{x}" cy="{y}" r="30" fill="url(#met)"/><circle cx="{x}" cy="{y}" r="29" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="2"/><circle cx="{x}" cy="{y}" r="17" fill="url(#gat)"/><circle cx="{x}" cy="{y}" r="17" fill="none" stroke="#000" stroke-opacity=".35" stroke-width="2"/>'
open(H + "/icoon.svg", "w").write(f'''<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 256 256"><defs>{lin("gra", "#3b3d45", "#26282d", "#191a1e")}{lin("met", "#f1f2f5", "#b0b2bb", "#7d808a")}{lin("gat", "#1b1c20", "#33353c")}{lin("blauw", "#5a9bea", "#2f74c8", "#1c4c8a")}</defs>
<rect x="16" y="18" width="224" height="224" rx="52" fill="#000" fill-opacity=".05"/><rect x="14.5" y="20.25" width="227" height="224" rx="53.500" fill="#000" fill-opacity=".05"/><rect x="13" y="22.5" width="230" height="224" rx="55" fill="#000" fill-opacity=".05"/>
<rect x="16" y="16" width="224" height="224" rx="52" fill="url(#gra)"/><rect x="17.5" y="17.5" width="221" height="221" rx="50.500" fill="none" stroke="#fff" stroke-opacity=".24" stroke-width="3"/>
<path d="{band}" fill="none" stroke="#000" stroke-opacity=".35" stroke-width="25" stroke-linejoin="round" transform="translate(0 3)"/><path d="{band}" fill="none" stroke="url(#blauw)" stroke-width="22" stroke-linejoin="round"/><path d="{band}" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="4" stroke-linejoin="round" transform="translate(0 -4)"/>
{"".join(schijf(*p) for p in P)}</svg>
''')
# 16 px, for the bar. Only filled shapes: GTK gives a symbolic icon its colour through the fill, a stroke disappears
Q = [(8, 3.7), (3.35, 12), (12.65, 12)]; R = 2.75
def ring(x, y, rx, ry, d):
    def o(a, b, z): return f"M{x - a:.2f} {y}a{a:.2f} {b:.2f} 0 1 {z} {2 * a:.2f} 0a{a:.2f} {b:.2f} 0 1 {z} {-2 * a:.2f} 0z"
    return f'<path fill-rule="evenodd" d="{o(rx, ry, 1)}{o(rx - d, ry - d, 0)}"/>'
def balk(a, b, d):   # a bar from the edge of one ring to the other
    n = math.dist(a, b); u, v = (b[0] - a[0]) / n, (b[1] - a[1]) / n; g = R - .3; x, y, p, q = a[0] + u * g, a[1] + v * g, b[0] - u * g, b[1] - v * g; w, h = -v * d / 2, u * d / 2
    return f'<path d="M{x + w:.2f} {y + h:.2f}L{p + w:.2f} {q + h:.2f}L{p - w:.2f} {q - h:.2f}L{x - w:.2f} {y - h:.2f}z"/>'
sym = '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16"><g fill="#2e3436">{}</g></svg>\n'
open(H + "/symbolisch.svg", "w").write(sym.format("".join(ring(x, y, R, R, 1.45) for x, y in Q) + "".join(balk(Q[a], Q[b], 1.45) for a, b in ((0, 1), (1, 2), (2, 0)))))
open(H + "/via.svg", "w").write(sym.format(ring(8, 8, 6.75, 6.75, 1.3) + ring(8, 8, 3.3, 6.75, 1.2) + '<path d="M2 5.200h12v1.200H2zM2 9.600h12v1.200H2z"/>'))
