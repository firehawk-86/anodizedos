#!/usr/bin/python3 -I
"""gids.py LANG OUT: the guide for GitHub and the website (LANG = en or nl) = what you need before AnodizedOS is on your Mac (gids/begin-LANG.md) + the Help of the system itself (help/LANG.md), with one list of chapters. One text, so the two cannot start to differ."""
import os, re, sys
L = sys.argv[1]; P = os.path.dirname(os.path.realpath(__file__)); H = f"{P}/../overlay/usr/share/anodizedos/help/{L}.md"; b = open(f"{P}/gids/begin-{L}.md", encoding="utf-8").read()
K = dict(en=("Getting started", "Using it, and when something goes wrong"), nl=("Beginnen", "Gebruiken, en als er iets misgaat"))[L]; h = open(H, encoding="utf-8").read()
anker = lambda x: re.sub(r"[^\w -]", "", x.lower()).replace(" ", "-"); lijst = lambda t: "\n".join(f"- [{k}](#{anker(k)})" for k in re.findall(r"^## (.*)", t, re.M)); h = h[h.index("## "):]
i = b.index("## "); uit = b[:i] + f"**{K[0]}**\n\n" + lijst(b) + f"\n\n**{K[1]}**\n\n" + lijst(h) + "\n\n" + b[i:].rstrip() + "\n\n" + h
a = {anker(k) for k in re.findall(r"^##+ (.*)", uit, re.M)}; mis = [u for u in re.findall(r"\]\(#([^)]*)\)", uit) if u not in a]
if mis: sys.exit("links that go nowhere: " + ", ".join(mis))
open(sys.argv[2], "w", encoding="utf-8").write(uit); print(len(uit.split()), "words,", len(re.findall(r"^## ", uit, re.M)), "chapters")
