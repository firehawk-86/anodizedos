#!/usr/bin/env python3
"""stand.py ROOT: see stand.sh"""
import os, re, sys
R = sys.argv[1]; D = R + "/var/lib/dpkg/"
print("#", re.search(r"debian-ports/(\S+)", open(R + "/etc/apt/sources.list.d/anodizedos.sources").read())[1], sep="\t")
d = open(D + "diversions").read().split("\n"); over = {d[i] for i in range(0, len(d) - 2, 3) if d[i + 1].endswith(".debian") and re.search(r"\.so(\.|$)|/s?bin/", d[i])}   # programs and libraries, no translations or menu entries
kopie = {f for w, _, fs in os.walk(R + "/usr/lib") if "/anodizedos" in w or "/poweros-video" in w for f in fs if ".so" in f}   # our faster copy of a Debian library, beside it: must follow Debian's version
van = {}
for f in os.listdir(D + "info"):
    if f.endswith(".list") and not f.startswith("anodizedos-"):
        for l in open(D + "info/" + f).read().split("\n"):
            l = re.sub(r"^/(bin|sbin|lib)/", r"/usr/\1/", l)
            if l in over or ".so" in l and os.path.basename(l) in kopie: van.setdefault(f[:-5].split(":")[0], []).append(l)
for s in open(D + "status").read().split("\n\n"):
    f = dict(re.findall(r"^([A-Za-z-]+): (.*)$", s, re.M))
    if "installed" not in f.get("Status", "").split(): continue
    p, v = f["Package"], f["Version"]; m = re.match(r"(\S+)(?: \((.*)\))?", f.get("Source", p)); sv = m[2] or re.sub(r"\+b\d+$", "", v)
    print(p, v, m[1], sv, "own" if re.search(r"poweros|anodizedos|\+b1\d\d$", v) or p.startswith("anodizedos-") else "over" if p in van else "-", sep="\t")
