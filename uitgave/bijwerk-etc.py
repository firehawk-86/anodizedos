#!/usr/bin/env python3
"""bijwerk-etc.py [ROOT]: bring the settings in /etc from /usr/share/anodizedos/etc, and leave alone what the owner changed.
A file is replaced only when it is still exactly as an earlier version of AnodizedOS left it (remembered in /var/lib/anodizedos/etc.stand; for systems from before that file: etc-geschiedenis.tsv), or as Debian brought it. A file the owner removed stays away."""
import hashlib, os, shutil, subprocess, sys
R = sys.argv[1] if len(sys.argv) > 1 else ""; B = R + "/usr/share/anodizedos/"; S = R + "/var/lib/anodizedos/etc.stand"
LOOK = {"etc/dconf/db/local.d/00-anodizedos", *(f"etc/xdg/xfce4/xfconf/xfce-perchannel-xml/{n}.xml" for n in ("xsettings", "xfwm4", "xfce4-panel"))}
def donker(b):
    """what the installer does with the four files of LOOK when somebody chooses dark (anodizedos-install)"""
    for x, y in ((b"WhiteSur-Light", b"WhiteSur-Dark"), (b"AnodizedOS-Light", b"AnodizedOS-Dark"), (b"AnodizedOS-light", b"AnodizedOS-dark"), (b'"dark-mode" type="bool" value="false"', b'"dark-mode" type="bool" value="true"')): b = b.replace(x, y)
    return b
def som(p, d=False):
    if os.path.islink(p): return "l:" + hashlib.sha256(os.readlink(p).encode()).hexdigest()
    try: b = open(p, "rb").read()
    except OSError: return None
    return hashlib.sha256(donker(b) if d else b).hexdigest()
if sys.argv[1:2] == ["--donker"]:   # for geschiedenis.sh: the checksums of the dark ones
    for p in sorted(LOOK): h = som(sys.argv[2] + "/" + p, True); h and print("d:" + h + "  " + p)
    sys.exit()
rij = lambda f: [l.rstrip("\n").split("\t") for l in open(f)] if os.path.exists(f) else []
stand = {r[0]: r[1:] for r in rij(S) if len(r) > 1}; eerst = not stand; oud = {}
for p, *h in rij(B + "etc-geschiedenis.tsv"): oud[p] = set(h)
toen = {r[0] for r in rij(B + "etc-15.list")}   # our settings in version 15, the last one without etc.stand: only one of these can have been taken away, everything later is new for such a system
debian = {}   # a file that is still as its Debian package brought it was not changed by the owner either (dpkg-query: the status file itself is behind while dpkg is working)
try:
    for l in subprocess.run(["dpkg-query", "--admindir=" + R + "/var/lib/dpkg", "-W", "-f=${Conffiles}\n"], capture_output=True, text=True, errors="replace").stdout.splitlines():
        d = l.split()
        if len(d) > 1 and d[0].startswith("/"): debian[d[0][1:]] = d[1]
except OSError: pass
def van_debian(p):
    try: return debian.get(p) == hashlib.md5(open(R + "/" + p, "rb").read()).hexdigest()
    except OSError: return False
nieuw = 0; laat = []
for w, _, fs in os.walk(B + "etc"):
    for f in fs:
        bron = os.path.join(w, f); p = os.path.relpath(bron, B); doel = R + "/" + p; wij = [som(bron), som(bron, True)] if p in LOOK else [som(bron)]; nu = som(doel); was = stand.get(p, []); eerder = oud.get(p, set())
        if nu in wij: stand[p] = wij; continue
        if nu is None:
            if was or (eerst and p in toen): stand[p] = wij; continue   # it was there once: taken away on purpose
        elif nu not in was and nu not in eerder and "d:" + nu not in eerder and not van_debian(p): laat.append(p); continue
        os.makedirs(os.path.dirname(doel), exist_ok=True); t = doel + ".anodizedos-nieuw"
        if nu and (nu in was[1:] or "d:" + nu in eerder): open(t, "wb").write(donker(open(bron, "rb").read())); shutil.copymode(bron, t)
        else: shutil.copy2(bron, t, follow_symlinks=False)
        if os.geteuid() == 0: os.chown(t, 0, 0, follow_symlinks=False)
        os.replace(t, doel); stand[p] = wij; nieuw += 1
os.makedirs(os.path.dirname(S), exist_ok=True); open(S + ".n", "w").write("".join(p + "\t" + "\t".join(h) + "\n" for p, h in sorted(stand.items()))); os.replace(S + ".n", S)
print(f"AnodizedOS: {nieuw} settings brought up to date" + (f", {len(laat)} of your own kept: " + " ".join(sorted(laat)[:12]) if laat else ""))
