#!/usr/bin/env python3
"""menukeuzes.py FILE...: every variable used inside a submenu of a GRUB menu has to be exported, or GRUB does not know it there. Ends with 1 when one is missing."""
import re, sys
fout = 0
for p in sys.argv[1:]:
    s = open(p, encoding="utf-8").read(); i = s.find("\nsubmenu "); vrij = {"root", "prefix"}                       # GRUB exports these itself
    for m in re.finditer(r"(?m)^\s*export ([\w ]+)$", s[:i]): vrij |= set(m[1].split())
    mist = sorted(set(re.findall(r"\$\{?([a-z_]\w*)", s[i:])) - vrij) if i >= 0 else []
    print(p, "MISSING in the submenu: " + " ".join(mist) if mist else "good"); fout |= bool(mist)
sys.exit(fout)
