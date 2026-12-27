#!/usr/bin/python3
"""AnodizedOS mark: the drilled aluminium front of the Power Mac G5, lit holes form a P.
logo.py OVERLAY  -> app icon, menu bar icon, boot screen marks (svg), ASCII logo"""
import sys, os
O = sys.argv[1]; IC = O + "/usr/share/icons/hicolor/scalable/apps/"; TMP = sys.argv[2]
P = ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."]          # 5x7
S = ["###.", "#..#", "###.", "#...", "#..."]                                     # small sizes
lit = lambda c, r, g=P, m=1: 0 <= r - m < len(g) and 0 <= c - m < len(g[0]) and g[r - m][c - m] == "#"
def mix(a, b, t): return "#" + "".join("%02x" % round(int(a[i:i+2], 16) * (1 - t) + int(b[i:i+2], 16) * t) for i in (1, 3, 5))
def blue(t): return mix("#5ac8fa", "#0a7aff", t * 2) if t < .5 else mix("#0a7aff", "#5e5ce6", t * 2 - 1)
def icon():
    n, p, d = 9, 22.4, 6.6; o = 128 - p * (n - 1) / 2; h = l = ""
    for r in range(n):
        for c in range(n):
            x, y = o + c * p, o + r * p; on = lit(c - 1, r)
            if (c in (0, 8) and r in (0, 8)): continue
            if on: l += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10.3" fill="{blue(.18+.82*((c-2)/4+(r-1)/6)/2)}"/>'
            else: h += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{d}"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><defs>
<linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbfbfc"/><stop offset=".5" stop-color="#dcdce0"/><stop offset="1" stop-color="#bcbcc3"/></linearGradient>
<linearGradient id="h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a2a2aa"/><stop offset="1" stop-color="#b4b4bb"/></linearGradient></defs>
<rect x="12" y="12" width="232" height="232" rx="54" fill="url(#a)"/><rect x="13.5" y="13.5" width="229" height="229" rx="52.5" fill="none" stroke="#ffffff" stroke-opacity=".7" stroke-width="3"/>
<g fill="#ffffff" fill-opacity=".75" transform="translate(0 1.6)">{h}</g><g fill="url(#h)">{h}</g>{l}</svg>\n'''
def sym():
    s = "".join(f'<circle cx="{3.35+c*3.1:.2f}" cy="{1.8+r*3.1:.2f}" r="1.56" fill="#2e3436"/>' for r in range(5) for c in range(4) if S[r][c] == "#")
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">{s}</svg>\n'
def boot():
    p, d = 24, 10.6; s = ""
    for r in range(9):
        for c in range(7):
            on = lit(c, r); s += f'<circle cx="{18+c*p}" cy="{18+r*p}" r="{d if on else 5.4}" fill="{"#f5f5f7" if on else "#232326"}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{36+6*p}" height="{36+8*p}">{s}</svg>\n'
def ascii():
    out = []
    for r in range(9):
        a = b = ""; cur = None
        for c in range(7):
            on = lit(c, r); k = f"${min(max(r,1),7)}" if on else "$8"
            t, u = ("d88b ", "Y88P ") if on else (" ..  ", " ''  ")
            if k != cur: a += k; b += k; cur = k
            a += t; b += u
        out += [a.rstrip(), b.rstrip()]
    return "\n".join(out) + "\n"
open(IC + "anodizedos.svg", "w").write(icon()); open(IC + "anodizedos-symbolic.svg", "w").write(sym()); open(TMP + "/boot.svg", "w").write(boot()); open(O + "/usr/share/anodizedos/logo.txt", "w").write(ascii())
import json; f = O + "/etc/fastfetch/config.jsonc"; j = json.load(open(f)); j["logo"]["color"] = {**{str(i + 1): blue(i / 6) for i in range(7)}, "8": "#6e6e73"}; json.dump(j, open(f, "w"), indent=1)
import re; print(re.sub(r"\$\d", "", ascii()))
