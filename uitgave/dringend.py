#!/usr/bin/env python3
"""dringend.py PACKAGES: put the marks of dringend.tsv into the list of our package source (bron.sh, before it is signed). updates-kijk on the Mac reads them."""
import os, sys
D = {}
for l in open(os.path.dirname(os.path.abspath(__file__)) + "/dringend.tsv", encoding="utf-8"):
    r = l.rstrip("\n").split("\t")
    if l.strip() and l[0] != "#": assert len(r) == 4 and all(r), "four parts with a tab between them: " + l; D[r[0]] = r[1:]
s = open(sys.argv[1], encoding="utf-8").read(); uit = []; er = set()
for b in s.split("\n\n"):
    n = next((x[9:] for x in b.split("\n") if x.startswith("Package: ")), None)
    if n in D: v, e, nl = D[n]; er.add(n); b = b.rstrip("\n") + f"\nAnodized-Urgent: {v}\nAnodized-Urgent-En: {e}\nAnodized-Urgent-Nl: {nl}"
    uit.append(b)
assert er == set(D), "not in the list: " + " ".join(set(D) - er); open(sys.argv[1], "w", encoding="utf-8").write("\n\n".join(uit)); print("important:", " ".join(sorted(er)) or "none")
