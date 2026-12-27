#!/usr/bin/python3
"""icoon.py: the browser's icon, three directions, light and dark. icoon.py OUTDIR
Subject: corundum, the hard crystal form of aluminium oxide; it grows as six-sided crystals and is called sapphire when it is blue. a = cut crystal, b = crystal with the lines of a globe, c = globe of punched holes."""
import os, math, re, sys
P = os.path.expanduser("~/Work/poweros/build/themeout/icons/AnodizedOS-%s/apps/scalable/org.xfce.settings.display.svg"); O = sys.argv[1]
def mix(a, b, t): f = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]; return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(f(a), f(b)))
def pt(r, k, c=(128, 128)): t = math.radians(60 * k - 90); return c[0] + r * math.cos(t), c[1] + r * math.sin(t)
def poly(ps, fill, extra=""): return '<path d="M' + "L".join(f"{x:.2f} {y:.2f}" for x, y in ps) + f'Z" fill="{fill}" {extra}/>'
for mode in ("light", "dark"):
    s = open(P % mode).read(); defs = s[s.index("<defs>") + 6:s.index("</defs>")]; body = s[s.index("</defs>") + 7:]; plate = body[:body.index("<path")] if "<path" in body else ""
    B = "#2f74c8" if mode == "light" else mix("#2f74c8", "#ffffff", .1); W, K = "#ffffff", "#061a38"
    R, r = 92, 50; out = [pt(R, k) for k in range(6)]; inn = [pt(r, k) for k in range(6)]
    lum = (.34, .10, -.26, -.42, -.20, .16)   # light from the upper left; side k lies between corner k and k+1
    lum = (.14, -.22, -.44, -.30, .10, .38); sh = lambda t: mix(B, W, t) if t > 0 else mix(B, K, -t)
    join = 'stroke-linejoin="round" stroke-width="3" stroke="%s"'
    def crystal(table=True):
        b = poly(out, sh(-.1), 'stroke="%s" stroke-width="14" stroke-linejoin="round"' % sh(-.12))
        for k in range(6): b += poly([out[k], out[(k + 1) % 6], inn[(k + 1) % 6], inn[k]], sh(lum[k]), join % sh(lum[k]))
        if table: b += poly(inn, "url(#tab)", 'stroke="#fff" stroke-opacity=".28" stroke-width="2"')
        return b
    extra = f'<linearGradient id="tab" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{sh(.46)}"/><stop offset="1" stop-color="{sh(.02)}"/></linearGradient><clipPath id="hx">{poly(out, W)}</clipPath>'
    def save(n, b): open(f"{O}/browser-{n}-{mode}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 256 256"><defs>{defs}{extra}</defs>{plate}{b}</svg>')
    save("a", crystal())
    ln = lambda d, w=7: f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{w}" stroke-linecap="round"/>'
    save("b", crystal(False) + poly(inn, sh(-.04)) + f'<g clip-path="url(#hx)">' + ln("M128 30V226") + ln("M128 34C78 74 78 182 128 222") + ln("M128 34C178 74 178 182 128 222") + ln("M44 100H212") + ln("M44 156H212") + "</g>")
    # the choice: the cut crystal stays visible, three lines make it a globe
    globe = lambda w, op=.95: f'<g clip-path="url(#hx)" stroke-opacity="{op}">' + ln("M128 32C64 80 64 176 128 224C192 176 192 80 128 32Z", w) + ln("M36 128H220", w) + "</g>"
    save("d", crystal() + globe(8)); save("e", crystal() + f'<g clip-path="url(#hx)">' + ln("M128 32C64 80 64 176 128 224C192 176 192 80 128 32Z", 7.5) + ln("M40 98C90 112 166 112 216 98", 7.5) + ln("M40 158C90 144 166 144 216 158", 7.5) + "</g>")
    # his choice (2026-12-25): the globe of punched holes, like the case of the G5. The holes lie on a real ball (rows of latitude, every other row half a step on), so they get narrow and close together at the edge.
    def globe_of(n, rows, per, hole, line_w, ion, solid=False, RR=84, cy=126):
        g = ""; tilt = math.radians(-22); a_, b_ = 95, 29; lean = math.radians(16); C0 = (128, cy)
        P_ = lambda t: (C0[0] + a_ * math.cos(t) * math.cos(tilt) - b_ * math.sin(t) * math.sin(tilt), C0[1] + a_ * math.cos(t) * math.sin(tilt) + b_ * math.sin(t) * math.cos(tilt))
        for r_ in range(rows):
            la = math.radians(-90 + 180 * (r_ + .5) / rows); m = max(1, round(per * math.cos(la)))
            for k in range(m):
                lo = 2 * math.pi * (k + (r_ % 2) / 2) / m; X, Y, Z = math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)
                Y, Z = Y * math.cos(lean) - Z * math.sin(lean), Y * math.sin(lean) + Z * math.cos(lean)
                if Z < .2: continue
                x, y = C0[0] + RR * X, C0[1] + RR * Y; q = math.hypot(X, Y); ang = math.degrees(math.atan2(Y, X))
                u, v = (x - C0[0]) * math.cos(tilt) + (y - C0[1]) * math.sin(tilt), -(x - C0[0]) * math.sin(tilt) + (y - C0[1]) * math.cos(tilt)
                if v > 0 and abs(u) < a_ and abs(v - b_ * math.sqrt(1 - (u / a_) ** 2)) < line_w * .5 + hole * .45: continue
                g += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{hole * max(Z, .3):.1f}" ry="{hole}" transform="rotate({ang:.0f} {x:.1f} {y:.1f})" fill="{"#17181c" if solid else "url(#ink)"}"/>' + (f'<ellipse cx="{x:.1f}" cy="{y + 1.6:.1f}" rx="{hole * max(Z, .3):.1f}" ry="{hole}" transform="rotate({ang:.0f} {x:.1f} {y + 1.6:.1f})" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.6" clip-path="url(#low)"/>' if solid == 2 else "")
        if solid: g = f'<circle cx="128" cy="{cy}" r="{RR + 3}" fill="url(#ball)"/>' + g
        t0, t1, N_ = math.radians(-6), math.radians(186), 48; L, Rr = [], []
        for k in range(N_ + 1):   # the path: thin where it goes behind the ball, thick in front
            t = t0 + (t1 - t0) * k / N_; x, y = P_(t); x2, y2 = P_(t + .01); l = math.hypot(x2 - x, y2 - y); nx, ny = -(y2 - y) / l, (x2 - x) / l; w = line_w / 2 * (.12 + .88 * math.sin(math.pi * k / N_) ** .7); L.append((x + nx * w, y + ny * w)); Rr.append((x - nx * w, y - ny * w))
        x, y = P_(math.radians(ion[1])); lit = f'<linearGradient id="path" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="{mix(B, K, .22)}"/><stop offset=".55" stop-color="{B}"/><stop offset="1" stop-color="{mix(B, W, .3)}"/></linearGradient><radialGradient id="ball" cx=".36" cy=".28" r=".85"><stop offset="0" stop-color="#ffffff"/><stop offset=".45" stop-color="#d9dce2"/><stop offset="1" stop-color="#8d919b"/></radialGradient><radialGradient id="ion" cx=".36" cy=".3" r=".8"><stop offset="0" stop-color="{mix(B, W, .55)}"/><stop offset=".5" stop-color="{B}"/><stop offset="1" stop-color="{mix(B, K, .3)}"/></radialGradient>'
        save(n, f"<defs>{lit}</defs>" + g + poly(L + Rr[::-1], "url(#path)") + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{ion[0]}" fill="url(#ion)"/>')
    globe_of("f", 9, 18, 9.4, 13, (15, 14)); globe_of("h", 7, 14, 10.4, 16, (17, 14), True)
    keep = plate   # the ball of bare aluminium stands on graphite, by day too: light metal on a light plate would disappear
    plate = plate.replace("url(#alu)", "url(#gra)"); globe_of("k", 7, 14, 10.4, 16, (17, 14), True); globe_of("m", 9, 18, 8.2, 14, (16, 14), True); plate = keep
