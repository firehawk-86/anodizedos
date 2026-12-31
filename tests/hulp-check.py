#!/usr/bin/python3 -I
"""hulp-check.py [FOLDER that holds usr, default overlay]: is the Help right? Both languages have the same chapters, every link inside goes somewhere, every program it can open has an entry in the menu, and nothing of our own opens in the browser."""
import glob, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.realpath(__file__)) + "/../overlay"; f = 0
def fout(x): global f; f = 1; print("FAIL help:", x)
anker = lambda x: re.sub(r"[^\w -]", "", x.lower()).replace(" ", "-"); T = {l: open(f"{R}/usr/share/anodizedos/help/{l}.md", encoding="utf-8").read() for l in ("en", "nl")}
vorm = {l: [m[0] if m[0] != "|" else "|" for m in re.findall(r"^(## |### |- |\||```)", t, re.M)] for l, t in T.items()}
if vorm["en"] != vorm["nl"]: fout("the two languages are not built the same: %d and %d parts" % (len(vorm["en"]), len(vorm["nl"])))
bron = open(f"{R}/usr/local/bin/anodizedos-hulp", encoding="utf-8").read(); apps = dict(re.findall(r'"([^"]+)": "([a-z0-9-]+)"', bron[bron.index("APPS = {"):bron.index("def app(")]))
for l, t in T.items():
    a = {anker(k) for k in re.findall(r"^## (.*)", t, re.M)}
    for u in re.findall(r"\]\(#([^)]*)\)", t): u in a or fout(f"{l}: link to #{u} goes nowhere")
    k = {"en": "ask-for-help", "nl": "hulp-vragen"}[l]; k in a and "#" + k in bron or fout(f"{l}: the window points to #{k} when nothing is found")
    los = {b for b in re.findall(r"\*\*(.+?)\*\*", t)} & set(apps); print(f"{l}: {len(a)} chapters, opens {len(los)} programs: {', '.join(sorted(los))}")
for n, d in apps.items():
    if d.startswith("anodizedos-") and not os.path.exists(f"{R}/usr/share/applications/{d}.desktop"): fout(f"{n}: no {d}.desktop")
    if not any(f"**{n}**" in t for t in T.values()): fout(f"{n} is in the list of programs but not in the text")
for p in glob.glob(f"{R}/usr/local/bin/*") + glob.glob(f"{R}/usr/share/applications/*.desktop") + glob.glob(f"{R}/usr/share/anodizedos/menu/*.desktop"):
    if re.search(r"(firefox|xdg-open|exo-open)[^\n]*file://", open(p, encoding="utf-8", errors="replace").read()): fout(f"{os.path.basename(p)} opens a page of our own in the browser: far too slow on a G5")
f or print("ok   help: both languages, links, programs, no browser"); sys.exit(f)
