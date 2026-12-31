#!/usr/bin/python3 -I
"""gids.py BEGIN OUT: the guide for GitHub and the website = what you need before AnodizedOS is on your Mac (BEGIN) + the Help of the system itself (help/en.md), with one list of chapters. One text, so the two cannot start to differ."""
import os, re, sys
H = os.path.dirname(os.path.realpath(__file__)) + "/../overlay/usr/share/anodizedos/help/en.md"; b = open(sys.argv[1], encoding="utf-8").read(); h = open(H, encoding="utf-8").read()
anker = lambda x: re.sub(r"[^\w -]", "", x.lower()).replace(" ", "-"); lijst = lambda t: "\n".join(f"- [{k}](#{anker(k)})" for k in re.findall(r"^## (.*)", t, re.M)); h = h[h.index("## "):]
i = b.index("## "); uit = b[:i] + "**Getting started**\n\n" + lijst(b) + "\n\n**Using it, and when something goes wrong**\n\n" + lijst(h) + "\n\n" + b[i:].rstrip() + "\n\n" + h
a = {anker(k) for k in re.findall(r"^##+ (.*)", uit, re.M)}; mis = [u for u in re.findall(r"\]\(#([^)]*)\)", uit) if u not in a]
if mis: sys.exit("links that go nowhere: " + ", ".join(mis))
open(sys.argv[2], "w", encoding="utf-8").write(uit); print(len(uit.split()), "words,", len(re.findall(r"^## ", uit, re.M)), "chapters")
