#!/usr/bin/env python3
"""beheerder.py FILE.deb...: a package that we changed names us as its maintainer, so that Debian gets no questions about our work (wiki.debian.org/Derivatives/Guidelines).
Maintainer = AnodizedOS, the old one becomes Original-Maintainer, Bugs = our own list. Only the control part is written anew, the files of the package stay byte for byte as they are. A package that is right already is left alone."""
import io, os, re, sys, tarfile
WIJ, LIJST = "AnodizedOS <anodizedos@proton.me>", "https://github.com/firehawk-86/anodizedos/issues"
def leden(b):
    p = 8
    while p < len(b): n = int(b[p + 48:p + 58]); yield b[p:p + 16].decode().strip().rstrip("/"), b[p + 60:p + 60 + n]; p += 60 + n + n % 2
def nieuw(t):
    v = re.search(r"^Maintainer: (.*)$", t, re.M)[1]; t = re.sub(r"^(Bugs|Maintainer): .*\n", "", t, flags=re.M); eigen = "nodizedos" in v
    kop = f"Maintainer: {WIJ}\n" + ("" if eigen or "\nOriginal-Maintainer: " in t else f"Original-Maintainer: {v}\n") + f"Bugs: {LIJST}\n"
    return re.sub(r"^(Version: .*\n)", lambda m: m[1] + kop, t, count=1, flags=re.M)
for f in sys.argv[1:]:
    b = open(f, "rb").read(); assert b[:8] == b"!<arch>\n", f; uit = b"!<arch>\n"; klaar = False
    for n, d in leden(b):
        if n.startswith("control.tar"):
            o = io.BytesIO()
            with tarfile.open(fileobj=io.BytesIO(d)) as i, tarfile.open(fileobj=o, mode="w:xz", format=tarfile.GNU_FORMAT) as w:
                for m in i:
                    x = i.extractfile(m).read() if m.isfile() else None
                    if os.path.normpath(m.name) == "control": t = x.decode(); klaar = f"\nMaintainer: {WIJ}\n" in t and f"\nBugs: {LIJST}\n" in t; x = nieuw(t).encode(); m.size = len(x)
                    w.addfile(m, io.BytesIO(x) if x is not None else None)
            n, d = "control.tar.xz", o.getvalue()
        uit += b"%-16s%-12d%-6d%-6d%-8s%-10d`\n" % (n.encode(), 0, 0, 0, b"100644", len(d)) + d + b"\n" * (len(d) % 2)
    if klaar: continue
    st = os.stat(f); open(f + ".nieuw", "wb").write(uit); os.rename(f + ".nieuw", f); os.utime(f, ns=(st.st_atime_ns, st.st_mtime_ns)); print("maintainer:", os.path.basename(f))
