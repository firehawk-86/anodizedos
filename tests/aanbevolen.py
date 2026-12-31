#!/usr/bin/python3 -I
"""aanbevolen.py STATUS: what Debian recommends for the packages we have, and we do not have. STATUS = var/lib/dpkg/status of the image. We install without recommendations, so somebody has to look at what that leaves out.
tests/aanbevolen.weg holds what was looked at and left out on purpose (first word of a line = package, then the reason). Anything else that is missing is reported, so a new one is seen when it comes."""
import collections, os, re, sys
P, prov = {}, set()
for b in open(sys.argv[1], encoding="utf-8").read().split("\n\n"):
    d = dict(re.findall(r"^([A-Za-z-]+): (.*(?:\n .*)*)", b, re.M))
    if "Package" in d and " installed" in d.get("Status", ""): P[d["Package"]] = d; prov |= {d["Package"]} | {re.split(r"[ (]", x.strip())[0] for x in d.get("Provides", "").split(",") if x.strip()}
weg = {l.split()[0] for l in open(os.path.dirname(os.path.realpath(__file__)) + "/aanbevolen.weg", encoding="utf-8") if l.strip() and l[0] != "#"}; mis = collections.defaultdict(list); n = 0
for p, d in P.items():
    for g in d.get("Recommends", "").split(","):
        a = [re.split(r"[ (:\[]", x.strip())[0] for x in g.split("|") if x.strip()]; n += bool(a)
        if a and not any(x in prov for x in a) and not any(x in weg for x in a): mis[" | ".join(a)].append(p)
for k, v in sorted(mis.items()): print("FAIL recommended, not there and not looked at: %s   (for %s)" % (k[:70], ", ".join(v[:4])))
over = sorted(weg & prov); over and print("in aanbevolen.weg, but installed now:", ", ".join(over)); mis or print(f"ok   recommendations: {n} for {len(P)} packages, the missing ones were all left out on purpose"); sys.exit(bool(mis))
