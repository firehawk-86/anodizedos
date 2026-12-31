#!/usr/bin/python3 -I
"""gids-html.py GUIDE.md OUT.html: the guide as one page of its own, to read on a phone or to put on the website later. Only the kinds of text that the guide has."""
import html, re, sys
anker = lambda x: re.sub(r"[^\w -]", "", x.lower()).replace(" ", "-")
def mooi(x):
    d = []; x = re.sub(r"`([^`]+)`", lambda m: d.append(f"<code>{html.escape(m[1])}</code>") or f"\0{len(d) - 1}\0", x); x = html.escape(x, quote=False)
    x = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', x); x = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", x); return re.sub("\0(\\d+)\0", lambda m: d[int(m[1])], x)
r = open(sys.argv[1], encoding="utf-8").read().split("\n"); u = []; lijst = None; i = 0; tekst = []
def dicht(alles=True):
    global lijst
    if tekst: u.append(("<p>%s</p>" if alles else "%s") % mooi(" ".join(tekst))); tekst.clear()
def lijstdicht():
    global lijst
    if lijst: u.append(f"</li></{lijst}>"); lijst = None
while i < len(r):
    x = r[i]; kaal = x.strip()
    if kaal.startswith("```"):
        dicht(); j = i + 1
        while not r[j].strip().startswith("```"): j += 1
        diep = len(x) - len(x.lstrip()); u.append("<pre>%s</pre>" % html.escape("\n".join(y[diep:] for y in r[i + 1:j]))); i = j
    elif m := re.match(r"(#+) (.*)", x): dicht(); lijstdicht(); n = len(m[1]); u.append(f'<h{n} id="{anker(m[2])}">{mooi(m[2])}</h{n}>')
    elif m := re.match(r"(-|\d+\.) (.*)", x):
        dicht(); s = "ul" if m[1] == "-" else "ol"
        if lijst != s: lijstdicht(); u.append(f"<{s}><li>"); lijst = s
        else: u.append("</li><li>")
        u.append(mooi(m[2]))
    elif x.startswith("|"):
        dicht(); lijstdicht(); j = i
        while j < len(r) and r[j].startswith("|"): j += 1
        c = [[y.strip() for y in z.strip("|").split("|")] for z in r[i:j]]; u.append("<table>" + "".join("<tr>%s</tr>" % "".join(f"<td>{mooi(y)}</td>" for y in z) for k, z in enumerate(c) if k > 1) + "</table>"); i = j - 1
    elif not kaal: dicht()
    elif lijst and x.startswith("  "): u.append(f"<p>{mooi(kaal)}</p>")
    else: lijstdicht(); tekst.append(kaal)
    i += 1
dicht(); lijstdicht()
open(sys.argv[2], "w", encoding="utf-8").write('''<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Your first time with AnodizedOS</title><style>
:root{color-scheme:light dark;--t:#232326;--z:#5c5c63;--a:#f6f6f7;--v:#fff;--l:#dcdce0;--b:#1f5fd0}@media(prefers-color-scheme:dark){:root{--t:#ececee;--z:#a9a9b0;--a:#1d1d1f;--v:#29292c;--l:#3d3d41;--b:#7fb0ff}}
body{margin:0 auto;max-width:44rem;padding:1.5rem 1.1rem 4rem;font:1.05rem/1.6 Inter,system-ui,sans-serif;color:var(--t);background:var(--a);overflow-wrap:break-word}h1{font-size:1.8rem;line-height:1.2}h2{font-size:1.35rem;margin:2.6rem 0 .6rem}h3{font-size:1.05rem;margin:1.6rem 0 .2rem}a{color:var(--b)}li{margin:.35rem 0}li p{margin:.3rem 0}
code,pre{font:.92em/1.5 ui-monospace,monospace;background:var(--v);border:1px solid var(--l);border-radius:6px}code{padding:.08em .35em}pre{padding:.7rem .9rem;overflow-x:auto}table{border-collapse:collapse;width:100%;background:var(--v);border:1px solid var(--l);border-radius:10px;border-spacing:0;display:block;overflow-x:auto}td{padding:.5rem .8rem;border-top:1px solid var(--l);vertical-align:top}tr:first-child td{border-top:0}td:first-child{white-space:nowrap;font-weight:600}td+td{width:100%}
</style>''' + "\n".join(u) + "</html>\n"); print(len(u), "parts")
