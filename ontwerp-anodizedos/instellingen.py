"""instellingen.py: icons for the settings window and the system's own tools, in the AnodizedOS family. icons(g) gets the globals of vormen/iconen.py after the colour swap.
Rules: the same metal plate for everything you set or open, graphite for what runs; the sign is INK (metal); exactly ONE part is anodised, large enough to see at 32 px.
Colour follows the subject: blue = screen and network, teal = sound, scan and disk, gold = attention and energy, copper = paper, hands and discs, violet = look and type, green = go / ready, red = capture and leave.
Programs with a brand of their own (Firefox, VLC, GIMP, FileZilla, Transmission, mpv, the parts of LibreOffice) keep it."""
import math, re
def icons(g):
    svg, rr, dot, line, tile, lg, mix, DARK, INK, TRACK = (g[k] for k in "svg rr dot line tile lg mix DARK INK TRACK".split())
    C = dict(red="#cf3440", cop="#e57a2e", gold="#e3ab34", green="#3f9f63", teal="#1c9a92", blue="#2f74c8", vio="#7350c6")
    if DARK: C = {k: mix(v, "#ffffff", .1) for k, v in C.items()}
    IN = "#3a3d45" if DARK else "#eceef2"   # cut-outs in an INK part
    PL = "#4b4e57" if DARK else "#e6e8ec"   # about the plate's own colour: gaps between parts
    W, LN = "#ffffff", "#b3b7c0"
    def out(b): used = sorted(set(re.findall(r"url\(#a_(\w+)\)", b))); return svg(b, "".join(lg("a_" + k, mix(C[k], "#ffffff", .2), C[k], mix(C[k], "#000000", .14)) for k in used))
    edge = 'stroke="#fff" stroke-opacity=".3" stroke-width="2.5"'
    a = lambda k: f"url(#a_{k})"
    def shape(d, k, m=edge): return f'<path d="{d}" fill="{a(k) if k in C else k}" {m if k in C else ""}/>'
    def box(x, y, w, h, r, k): return rr(x, y, w, h, r, a(k), edge)
    def disc(x, y, r, k): return dot(x, y, r, a(k), edge)
    def top(x, y, w, h, r): return f"M{x} {y+h}V{y+r}a{r} {r} 0 0 1 {r}-{r}h{w-2*r}a{r} {r} 0 0 1 {r} {r}v{h-r}z"
    def arc(x, y, r, a0, a1): p = lambda t: (x + r * math.sin(math.radians(t)), y - r * math.cos(math.radians(t))); (x0, y0), (x1, y1) = p(a0), p(a1); return f"M{x0:.4g} {y0:.4g}A{r} {r} 0 {int(a1 - a0 > 180)} 1 {x1:.4g} {y1:.4g}"
    def paper(x, y, w, h, rows=(), r=12): return rr(x, y + 3, w, h, r, "#000", 'fill-opacity=".13"') + rr(x, y, w, h, r, W, f'stroke="{LN}" stroke-width="2"') + "".join(line(f"M{x+20} {q}H{x+w-(20 if i % 3 else 44)}", 8, LN) for i, q in enumerate(rows))
    S = {}
    # ---- settings
    S["org.xfce.settings.accessibility"] = tile() + disc(128, 128, 78, "teal") + dot(128, 88, 14, W) + line("M84 114c28 9 60 9 88 0M128 120v30M128 148l-20 40M128 148l20 40", 14, W)
    S["blueman"] = tile() + f'<ellipse cx="128" cy="128" rx="58" ry="80" fill="{a("blue")}" {edge}/>' + line("M102 100l52 54-26 26V76l26 26-52 54", 12, W)
    S["xfce4-clipman-plugin"] = tile() + rr(62, 58, 132, 152, 20, INK) + paper(78, 80, 100, 114, (108, 132, 156), 8) + box(94, 42, 68, 36, 13, "cop") + dot(128, 60, 7, W)
    S["org.xfce.settings.color"] = tile() + "".join(f'<circle cx="{x}" cy="{y}" r="47" fill="{a(k)}" fill-opacity=".9" {edge}/>' for x, y, k in ((128, 94, "red"), (98, 148, "gold"), (158, 148, "blue")))
    S["org.xfce.settings.default-applications"] = tile() + "".join(rr(x, y, 66, 66, 17, INK, 'fill-opacity=".82"') for x, y in ((54, 54), (54, 136), (136, 54))) + box(130, 130, 78, 78, 20, "green") + line("M151 170l13 13 24-27", 13, W)
    S["org.xfce.xfdesktop"] = tile() + rr(42, 58, 172, 140, 20, INK) + box(54, 70, 148, 116, 10, "vio") + rr(54, 70, 148, 17, 8, W, 'fill-opacity=".92"') + rr(90, 160, 76, 17, 8.5, W, 'fill-opacity=".92"')
    S["org.xfce.settings.display"] = tile() + line("M128 172v28M94 202h68", 16, INK) + rr(40, 50, 176, 124, 20, INK) + box(53, 63, 150, 98, 9, "blue") + '<path d="M62 64h62L78 160H62a8 8 0 0 1-8-8V72a8 8 0 0 1 8-8z" fill="#fff" fill-opacity=".2"/>'
    key = lambda x, y, w: rr(x, y, w, 19, 5, IN)
    S["org.xfce.settings.keyboard"] = tile() + rr(34, 74, 188, 108, 20, INK) + "".join(key(50 + i * 26.6, 90, 19) for i in range(6)) + "".join(key(50 + i * 26.6, 118.500, 19) for i in range(4)) + key(50, 147, 19) + key(76.6, 147, 72) + box(156.4, 118.500, 49, 47.500, 8, "cop")
    S["org.xfce.settings.mouse"] = tile() + rr(80, 44, 96, 168, 48, INK) + line("M82 122H174", 5, PL) + line("M128 46V120", 5, PL) + f'<rect x="117" y="72" width="22" height="38" rx="11" fill="{a("red")}" stroke="{PL}" stroke-width="5"/>'
    S["org.xfce.notification"] = tile() + line("M128 52v12", 16, INK) + shape("M106 184a22 22 0 0 0 44 0z", INK) + shape("M128 58c-34 0-50 25-50 56 0 34-9 44-19 55a6 6 0 0 0 4.500 10h129a6 6 0 0 0 4.500-10c-10-11-19-21-19-55 0-31-16-56-50-56z", "gold")
    S["org.xfce.panel"] = tile() + rr(42, 56, 172, 144, 20, INK) + rr(54, 104, 148, 84, 9, IN) + shape(top(54, 68, 148, 30, 9), "blue") + "".join(dot(72 + k * 19, 83, 5.500, W) for k in range(3)) + line("M158 83h26", 9, W)
    S["org.xfce.powermanager"] = tile() + shape("M146 42a6 6 0 0 1 10.500 5l-13 59h41a7 7 0 0 1 5.500 11.300l-78 96a6 6 0 0 1-10.500-5l13-62H73a7 7 0 0 1-5.500-11.300z", "gold")
    S["org.xfce.volman"] = tile() + shape("M118.500 60.500a12.500 12.500 0 0 1 19 0l56 66a11 11 0 0 1-8.400 18H70.900a11 11 0 0 1-8.400-18z", "cop") + rr(60, 164, 136, 29, 11, INK)
    S["org.xfce.session"] = tile() + line(arc(128, 136, 64, 40, 320), 21, INK) + box(116.500, 46, 23, 88, 11.500, "green")
    pen = lambda k: f'<g transform="translate(170 150) rotate(40)"><path d="M-14-78a8 8 0 0 1 8-8H6a8 8 0 0 1 8 8v14h-28z" fill="{INK}"/><path d="M-14-60h28V30h-28z" fill="{a(k)}" {edge}/><path d="M-14 34h28L0 64z" fill="#f4dcc0" stroke="{LN}" stroke-width="1.500"/><path d="M-5.500 52h11L0 64z" fill="#33353c"/></g>'
    # LibreOffice, the start window: WhiteSur has an empty sheet there. Its programs (Writer, Calc ...) keep WhiteSur's pictures
    sheet = lambda f, m="": f'<path d="M72 40h78l42 42v116a16 16 0 0 1-16 16H80a16 16 0 0 1-16-16V56a16 16 0 0 1 16-16z" fill="{f}" {m}/>'
    S["libreoffice-startcenter"] = tile() + f'<g transform="translate(0 4)" opacity=".2">{sheet("#000")}</g>' + sheet(a("teal"), edge) + '<path d="M150 40l42 42h-30a12 12 0 0 1-12-12z" fill="#fff" fill-opacity=".55"/>' + line("M88 74h34M88 98h48", 11, W) + "".join(rr(x, 190 - h, 20, h, 5, W) for x, h in ((88, 34), (118, 52), (148, 72)))
    S["org.xfce.mousepad"] = tile() + paper(50, 46, 128, 164, (82, 106, 130, 154, 178)) + pen("cop")
    S["preferences-desktop-font"] = tile() + line("M52 184L96 72l44 112M68 148h56", 19, INK) + f'<circle cx="172" cy="156" r="25" fill="none" stroke="{a("vio")}" stroke-width="18"/>' + rr(189, 118, 19, 75, 9.500, a("vio"))
    S["multimedia-volume-control"] = tile() + shape("M54 102h30l37-32a8 8 0 0 1 13 6v104a8 8 0 0 1-13 6l-37-32H54a10 10 0 0 1-10-10v-32a10 10 0 0 1 10-10z", INK) + "".join(dot(128 + R * math.cos(math.radians(t)), 128 + R * math.sin(math.radians(t)), 9, a("teal")) for R, ts in ((37, (-36, 0, 36)), (72, (-46, -23, 0, 23, 46))) for t in ts)
    win = lambda x, y, w, h, bar, body, holes: rr(x, y + 3, w, h, 15, "#000", 'fill-opacity=".14"') + rr(x, y, w, h, 15, body) + shape(top(x, y, w, 32, 15), bar) + "".join(dot(x + 18 + k * 16, y + 16, 5, holes) for k in range(3))
    S["org.xfce.xfwm4"] = tile() + win(42, 50, 128, 106, INK, INK, IN) + f'<rect x="78" y="88" width="142" height="124" rx="21" fill="{PL}"/>' + win(84, 94, 130, 112, "blue", W, W)
    S["org.xfce.xfwm4-tweaks"] = tile() + box(48, 62, 160, 58, 29, "vio") + dot(179, 91, 21, W) + rr(48, 136, 160, 58, 29, INK, 'fill-opacity=".55"') + dot(77, 165, 21, W)
    S["org.xfce.workspaces"] = tile() + "".join(rr(x, y, 78, 62, 13, INK, 'fill-opacity=".82"') for x, y in ((44, 60), (134, 60), (134, 134))) + box(44, 134, 78, 62, 13, "blue") + line("M60 152h22", 8, W)
    # ---- tools
    S["preferences-system-network"] = tile() + line("M128 96v34M72 164v-24a10 10 0 0 1 10-10h92a10 10 0 0 1 10 10v24", 12, INK) + box(94, 46, 68, 54, 14, "blue") + rr(44, 154, 56, 48, 13, INK) + rr(156, 154, 56, 48, 13, INK) + dot(112, 73, 6, W) + dot(144, 73, 6, W)
    S["atril"] = tile() + paper(56, 44, 144, 168, (128, 152, 176)) + shape("M136 40h40v78l-20-17-20 17z", "red") + line("M76 74h38M76 98h38", 8, LN)
    S["org.xfce.catfish"] = tile() + line("M154 154l40 40", 27, INK) + dot(112, 112, 64, INK) + disc(112, 112, 46, "blue") + line(arc(112, 112, 29, 285, 350), 9, W, 'stroke-opacity=".85"')
    S["claws-mail"] = tile() + rr(38, 71, 180, 124, 18, "#000", 'fill-opacity=".14"') + rr(38, 68, 180, 124, 18, W, f'stroke="{LN}" stroke-width="2"') + line("M52 180l54-50M204 180l-54-50", 7, LN) + shape("M46 73a16 16 0 0 1 10-4h144a16 16 0 0 1 10 4l-70 66a18 18 0 0 1-24 0z", "cop")
    S["backintime"] = tile() + line("M70 98a66 66 0 1 1-4 50", 19, a("blue")) + line("M64 57v43h37", 19, a("blue")) + line("M128 92v40l28 18", 17, INK)   # back in time: the backup program
    S["anodizedos-melding"] = tile() + shape("M68 56h120a22 22 0 0 1 22 22v66a22 22 0 0 1-22 22h-48l-36 36v-36H68a22 22 0 0 1-22-22V78a22 22 0 0 1 22-22z", "gold") + line("M128 80v34", 17, W) + dot(128, 142, 9.500, W)
    platter = lambda: dot(128, 131, 84, "#000", 'fill-opacity=".14"') + dot(128, 128, 84, "url(#met)", f'stroke="#9a9ca6" stroke-width="2"')
    hub = dot(128, 128, 25, INK) + dot(128, 128, 9, PL)
    S["org.gnome.DiskUtility"] = tile() + platter() + "".join(f'<circle cx="128" cy="128" r="{r}" fill="none" stroke="#6b7078" stroke-opacity=".35" stroke-width="3"/>' for r in (44, 62)) + hub + line("M196 196L150 118", 19, a("teal")) + disc(196, 196, 20, "teal")
    S["gparted"] = tile() + dot(128, 128, 84, PL) + "".join(f'<path d="{arc(128, 128, 56, x + 5, y - 5)}" fill="none" stroke="{a(k)}" stroke-width="54"/>' for x, y, k in ((0, 170, "blue"), (170, 270, "gold"), (270, 360, "red"))) + dot(128, 128, 14, INK)
    S["org.gnome.SimpleScan"] = tile() + line("M52 96L192 54", 19, INK) + rr(40, 104, 176, 92, 19, INK) + rr(56, 120, 144, 42, 7, IN) + box(56, 133, 144, 17, 6, "teal") + dot(188, 179, 6.500, IN)
    S["org.gnome.FileRoller"] = tile() + shape("M66 52h124a18 18 0 0 1 18 18v116a18 18 0 0 1-18 18H66a18 18 0 0 1-18-18V70a18 18 0 0 1 18-18z", "cop") + "".join(rr(112 if k % 2 else 128, 56 + k * 15, 16, 11, 3, W) for k in range(5)) + rr(110, 132, 36, 50, 12, "url(#met)", 'stroke="#6b7078" stroke-width="2.500"') + rr(121, 156, 14, 16, 5, "#4b4e57")
    S["galculator"] = tile() + rr(60, 38, 136, 180, 22, INK) + rr(76, 54, 104, 40, 8, IN) + "".join(rr(76 + c * 37, 108 + r * 33, 30, 25, 7, IN) for r in range(3) for c in range(3) if not (c == 2 and r > 0)) + box(150, 141, 30, 58, 8, "cop")
    S["MidnightCommander"] = tile("gra") + "".join(box(x, 58, 74, 140, 12, "blue") + "".join(line(f"M{x+15} {y}h{w}", 8, "#fff", 'stroke-opacity=".9"') for y, w in q) for x, q in ((48, ((80, 44), (128, 34), (152, 42), (176, 26))), (134, ((80, 34), (104, 44), (128, 28), (152, 40), (176, 34))))) + rr(56, 95, 58, 18, 5, "#f0c04f")
    S["printer"] = tile() + paper(80, 40, 96, 70, (), 8) + rr(40, 92, 176, 82, 20, INK) + dot(192, 116, 7.500, IN) + rr(70, 134, 116, 14, 7, IN) + paper(80, 141, 96, 74, (), 8) + box(94, 156, 68, 44, 6, "teal")
    S["org.xfce.screenshooter"] = tile() + line("M52 92V72a20 20 0 0 1 20-20h20M164 52h20a20 20 0 0 1 20 20v20M204 164v20a20 20 0 0 1-20 20h-20M92 204H72a20 20 0 0 1-20-20v-20", 17, INK) + disc(128, 128, 44, "red") + f'<circle cx="128" cy="128" r="29" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="6"/>'
    crate = lambda x, y, k: (box(x, y, 78, 74, 13, k) if k in C else rr(x, y, 78, 74, 13, k)) + rr(x + 29, y, 20, 28, 3, W if k in C else IN, 'fill-opacity=".9"')
    S["synaptic"] = tile() + crate(46, 132, INK) + crate(132, 132, INK) + crate(89, 50, "vio")
    S["stock_xfburn"] = tile() + platter() + line(arc(128, 128, 60, -20, 215), 32, a("cop"), 'style="stroke-linecap:butt"') + dot(128, 128, 27, "#fff", 'stroke="#9a9ca6" stroke-width="2.500"') + dot(128, 128, 12, PL)
    S["audacious"] = tile("gra") + shape("M98 62l90-20a8 8 0 0 1 10 8v106a28 24 0 1 1-20-23V92l-62 14v70a28 24 0 1 1-20-23V70a8 8 0 0 1 2-8z", "vio")
    # Audacity, from Programs and Updates: a sound wave. WhiteSur has a plain music note, and with that it was taken for Audacious, the player (the owner, 1 January 2027)
    S["audacity"] = tile("gra") + "".join(rr(51 + i * 22, 128 - h, 14, 2 * h, 7, a("teal"), 'stroke="#fff" stroke-opacity=".22" stroke-width="1.5"') for i, h in enumerate((14, 34, 62, 28, 78, 46, 20))) + line("M44 128H212", 4, W, 'stroke-opacity=".55"')
    S["htop"] = tile("gra") + "".join(line(f"M58 {y}v32M198 {y}v32", 7, "#8c919b") + "".join(rr(72 + k * 17, y + 2, 10, 28, 4, a("green") if k < n else "#fff", "" if k < n else 'fill-opacity=".13"') for k in range(7)) for y, n in ((62, 6), (112, 3), (162, 5)))
    # Doom 3, fetched by the user (src/doom3): Mars behind three steel bars
    S["anodizedos-doom3"] = tile("gra") + disc(128, 128, 80, "red") + "".join(dot(x, y, r, "#000", 'fill-opacity=".16"') for x, y, r in ((80, 104, 13), (104, 176, 10), (152, 84, 11), (178, 150, 15), (128, 132, 8))) + "".join(rr(x, 46, 20, 164, 6, "#c9ccd3", 'stroke="#fff" stroke-opacity=".5" stroke-width="2"') for x in (81, 118, 155))
    # ---- log out window
    S["xfsm-logout"] = tile() + line("M124 62H78a14 14 0 0 0-14 14v104a14 14 0 0 0 14 14h46", 19, INK) + line("M110 128h90M166 92l36 36-36 36", 21, a("red"))
    S["xfsm-shutdown"] = tile() + line(arc(128, 136, 64, 40, 320), 21, INK) + box(116.500, 46, 23, 88, 11.500, "red")
    S["xfsm-reboot"] = tile() + line(arc(128, 142, 58, 62, 350), 21, INK) + shape("M112 50a5 5 0 0 1 8-4l42 32a7 7 0 0 1 0 11l-42 32a5 5 0 0 1-8-4z", "green")
    moon = "M150 46a84 84 0 1 0 60 112a5 5 0 0 0-6.500-6A72 72 0 0 1 154 53a5 5 0 0 0-4-7z"
    S["xfsm-suspend"] = tile() + shape(moon, "gold")
    S["xfsm-hibernate"] = tile() + shape(moon, "blue") + dot(180, 84, 9, INK) + dot(206, 116, 6, INK) + dot(172, 118, 6, INK)
    S["xfsm-lock"] = tile() + line("M92 118V88a36 36 0 0 1 72 0v30", 20, INK) + box(66, 108, 124, 94, 19, "gold") + dot(128, 146, 12, W) + line("M128 150v24", 11, W)
    who = lambda x, y, k: shape(f"M{x-46} {y+92}a46 44 0 0 1 92 0a8 8 0 0 1-8 8h-76a8 8 0 0 1-8-8z", k) + (disc(x, y + 14, 27, k) if k in C else dot(x, y + 14, 27, k))
    S["xfsm-switch-user"] = tile() + who(162, 62, INK) + f'<g stroke="{PL}" stroke-width="9">{who(102, 86, PL)}</g>' + who(102, 86, "blue")
    # ---- signs in dialogs: no plate, they stand next to a text
    sg = {}
    sg["dialog-information"] = dot(128, 132, 98, "#000", 'fill-opacity=".14"') + disc(128, 128, 98, "blue") + dot(128, 82, 13, W) + line("M128 118v60", 22, W)
    sg["dialog-question"] = dot(128, 132, 98, "#000", 'fill-opacity=".14"') + disc(128, 128, 98, "vio") + line("M98 104a30 30 0 1 1 44 27c-10 5-14 10-14 20", 20, W) + dot(128, 183, 12.500, W)
    sg["dialog-warning"] = shape("M112 38a18.500 18.500 0 0 1 32 0l90 158a18.500 18.500 0 0 1-16 28H38a18.500 18.500 0 0 1-16-28z", "gold") + line("M128 96v52", 21, "#2b2410") + dot(128, 186, 13, "#2b2410")
    sg["dialog-error"] = shape("M92 30h72a16 16 0 0 1 11 5l46 46a16 16 0 0 1 5 11v72a16 16 0 0 1-5 11l-46 46a16 16 0 0 1-11 5H92a16 16 0 0 1-11-5l-46-46a16 16 0 0 1-5-11V92a16 16 0 0 1 5-11l46-46a16 16 0 0 1 11-5z", "red") + line("M94 94l68 68M162 94l-68 68", 22, W)
    return {**{f"apps/{k}": out(v) for k, v in S.items()}, **{f"status/{k}": out(v) for k, v in sg.items()}}
