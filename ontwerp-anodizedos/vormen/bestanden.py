"""File type icons for iconen.py: a metal sheet with a folded corner. Video is film, whose edges are drilled by nature."""
import json, os
LET = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "letters.json")))  # outlines of A, ? and PDF from Inter (OFL)
PI = "#33353c"
def icons(env):
    globals().update({k: env[k] for k in "svg tile dot rr line lg ring YEL ORA RED BLU GRN DARK".split()})
    return {"video-x-generic": video(), "audio-x-generic": audio(), "image-x-generic": image(), "text-x-generic": text(), "x-office-document": writer(), "x-office-spreadsheet": calc(), "x-office-presentation": impress(), "application-pdf": pdf(), "application-x-archive": archive(), "application-x-deb": deb(), "application-x-cd-image": disc(), "application-x-shellscript": script(), "application-x-executable": program(), "text-html": html(), "text-x-script": code(), "font-x-generic": font(), "application-octet-stream": binary(), "unknown": unknown()}
def letter(t, x, y, size, c): return f'<path transform="translate({x} {y}) scale({size/100})" d="{LET[t]}" fill="{c}"/>'
def warm(): return lg("warm", YEL, ORA, RED, x2=1)
def sheet(body, kind="pap", defs=""):
    d = "M58 12h98l62 62v150a20 20 0 0 1-20 20H58a20 20 0 0 1-20-20V32a20 20 0 0 1 20-20z"; f = "M156 12v44a18 18 0 0 0 18 18h44z"; g = kind == "film"
    edge, o = ("#fff", .3 if DARK else .22) if g else ("#9a9ca6", .7)
    pap = lg("pap", "#ecedf1", "#cfd1d8", "#b4b7c0") if DARK else lg("pap", "#ffffff", "#eff0f4", "#d9dbe2")
    return svg(f'<path d="{d}" fill="#000" fill-opacity=".12" transform="translate(0 4)"/><path d="{d}" fill="url(#{kind})" stroke="{edge}" stroke-opacity="{o}" stroke-width="2.5"/>{body}<path d="{f}" fill="#000" fill-opacity=".13" transform="translate(-3 5)"/><path d="{f}" fill="{"#6b6e79" if g else "#fff"}" stroke="{edge}" stroke-opacity="{o}" stroke-width="2.5" stroke-linejoin="round"/>', pap + lg("film", "#50535d", "#2b2d34", "#202126") + warm() + defs)
def rows(ys, x0=68, ends=(188, 176, 188, 150, 170)): return "".join(line(f"M{x0} {y}H{ends[i % len(ends)]}", 9, PI, 'stroke-opacity=".78"') for i, y in enumerate(ys))
def video():
    h = "".join(rr(x, y, 15, 17, 5, "#fff", 'fill-opacity=".82"') for x in (52, 189) for y in range(94, 230, 28)) + "".join(rr(52, y, 15, 17, 5, "#fff", 'fill-opacity=".82"') for y in (38, 66))
    return sheet(h + '<path d="M95 112a9 9 0 0 1 13.6-7.8l62 37a9 9 0 0 1 0 15.6l-62 37A9 9 0 0 1 95 186z" fill="url(#warm)"/>', "film")
def audio(): return sheet(line("M102 192V114l70-16v80", 13, RED) + line("M102 136l70-16", 13, RED) + "".join(f'<ellipse cx="{x}" cy="{y}" rx="19" ry="16" fill="{c}" transform="rotate(-14 {x} {y})"/>' for x, y, c in ((89, 194, ORA), (159, 179, RED))))
def image():
    d = lg("sky", "#ffd66b", "#ff9a4a", "#ee4b4b") + '<clipPath id="p"><rect x="58" y="96" width="140" height="116" rx="12"/></clipPath>'
    return sheet('<g clip-path="url(#p)">' + rr(58, 96, 140, 116, 0, "url(#sky)") + dot(158, 130, 15, "#fff6dc") + '<path d="M58 184l36-40 32 34 18-18 54 44v10H58z" fill="#7d2a48"/><path d="M58 202l46-24 36 20 24-12 34 16v12H58z" fill="#3b2038"/></g>', defs=d)
def text(): return sheet(rows((98, 126, 154, 182, 210)))
def writer(): return sheet(rr(62, 92, 58, 46, 7, BLU) + line("M138 100H190M138 126H180", 9, PI, 'stroke-opacity=".78"') + rows((162, 188, 214)))
def calc(): return sheet("".join(rr(62 + c * 45, 94 + r * 32, 39, 26, 5, GRN if r == 0 or c == 0 else PI, "" if r == 0 or c == 0 else 'fill-opacity=".2"') for r in range(4) for c in range(3)))
def impress(): return sheet("".join(rr(x, y, 26, 208 - y, 6, c) for x, y, c in ((74, 160, YEL), (115, 132, ORA), (156, 104, RED))) + line("M66 222H190", 8, PI, 'stroke-opacity=".5"'))
def pdf(): return sheet(rows((98, 122)) + rr(38, 146, 180, 64, 0, "#d6243f") + letter("PDF", 128, 195, 47, "#fff"))
def archive(): return sheet("".join(dot(118 if i % 2 else 138, 34 + i * 17, 6.5, PI, 'fill-opacity=".8"') for i in range(7)) + rr(110, 152, 36, 54, 11, "url(#warm)") + rr(120, 180, 16, 16, 5, "#fff", 'fill-opacity=".9"'))
def deb(): return sheet('<path d="M128 98l58 28v60l-58 28-58-28v-60z" fill="#f4a63a"/><path d="M128 154l58-28v60l-58 28z" fill="#d9792a"/><path d="M128 98l58 28-58 28-58-28z" fill="#ffd27a"/><path d="M99 112l58 28v22l14-7v-22l-58-28z" fill="#fff" fill-opacity=".75"/>')
def disc(): return sheet(dot(128, 154, 60, "url(#disc)") + ring(128, 154, 41, 4.5, "#fff", 'fill-opacity=".8"') + dot(128, 154, 21, "#fff", 'fill-opacity=".9"') + dot(128, 154, 10, PI), "film", lg("disc", "#e9eaee", "#a9acb7", x2=1))
def script(): return sheet(line("M76 112l34 32-34 32", 16, "#f5f5f7") + rr(124, 172, 58, 16, 4, YEL), "film")
def program(): return sheet(rr(66, 98, 124, 104, 14, PI) + '<path d="M66 124v-12a14 14 0 0 1 14-14h96a14 14 0 0 1 14 14v12z" fill="#fff" fill-opacity=".14"/>' + "".join(dot(82 + i * 16, 111, 4.6, c) for i, c in enumerate((YEL, ORA, RED))) + "".join(dot(96 + c * 21.5, 146 + r * 18, 5.6, "#fff", 'fill-opacity=".55"') for r in range(3) for c in range(4)))
def html(): return sheet(line("M100 122l-34 34 34 34M156 122l34 34-34 34", 13, BLU) + line("M141 112l-26 88", 11, PI, 'stroke-opacity=".7"'))
def code():
    L = (((68, 104, BLU), (122, 176, PI)), ((84, 130, ORA), (148, 188, PI)), ((84, 112, PI), (130, 170, RED)), ((84, 150, PI),), ((68, 92, BLU), (110, 140, ORA)))
    return sheet("".join(line(f"M{a} {98 + i * 28}H{b}", 9, c, 'stroke-opacity=".9"') for i, l in enumerate(L) for a, b, c in l))
def font(): return sheet(letter("A", 128, 206, 142, PI))
def binary(): return sheet("".join(dot(74 + c * 21.6, 104 + r * 21.6, 7.6 if b == "1" else 4.4, PI, f'fill-opacity="{.85 if b == "1" else .4}"') for r, l in enumerate(("101101", "011010", "110011", "010110", "101001", "001101")) for c, b in enumerate(l)))
def unknown(): return sheet(letter("?", 128, 206, 142, "#8b8e98"))
def player(env): return env["svg"](env["tile"]("gra") + '<path d="M94 82a11 11 0 0 1 16.500-9.500l74 45.500a11 11 0 0 1 0 19l-74 45.500A11 11 0 0 1 94 173z" fill="url(#warm)"/>', env["lg"]("warm", env["YEL"], env["ORA"], env["RED"], x2=1))
def pdf_small(n): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{n}" height="{n}" viewBox="0 0 16 16"><path d="M3.5 1.500h6l3 3v10h-9zM9.500 1.500v3h3" fill="none" stroke="#d6243f"/><path d="M5 8h6v1.200H5zM5 10.500h4v1.200H5z" fill="#d6243f"/></svg>\n'
