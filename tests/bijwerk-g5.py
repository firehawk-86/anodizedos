#!/usr/bin/env python3
"""bijwerk-g5.py G5LIST NEWLIST OUTDIR: what an installed system needs to become the new version (both lists from tests/afdruk.py).
Writes OUTDIR/bestanden.lst (files to bring), OUTDIR/pakketten.lst (our own packages that changed: go through dpkg) and OUTDIR/weg.lst (our files that the new version no longer has). Changes nothing."""
import os, re, sys
L = lambda f: dict(l.rstrip("\n").split("\t", 1) for l in open(f, errors="replace") if "\t" in l)
g, n, out = L(sys.argv[1]), L(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True)
# belongs to this one computer, its owner or its users: never touched
EIGEN = re.compile(r"usr/share/applications/anodizedos-install\.desktop|etc/lightdm/lightdm\.conf\.d/90-live\.conf|etc/polkit-1/rules\.d/90-live|etc/xdg/autostart/anodizedos-welkom|usr/lib/anodizedos/gl/libgallium|etc/(\.updated|passwd|shadow|group|gshadow|sub[ug]id|fstab|host(name|s)|machine-id|mtab|resolv|adjtime|localtime|timezone|locale|default/(locale|keyboard|grub)|ssh/|sudoers\.d/|cups/|NetworkManager/|X11/xorg\.conf\.d/|anodizedos-disk|vconsole|console-setup|lightdm/lightdm-gtk-greeter\.conf\.d/|xdg/user-dirs|systemd/system/(.*\.wants/|anodizedos-nas)|modprobe\.d/|\.pwd\.lock|ld\.so\.cache)|boot/(grub|initrd)|usr/lib/firmware/radeon/vbios|var/lib/dpkg/|.*__pycache__/|usr/share/(applications/(mimeinfo\.cache|bamf-2\.index)|mime/|glib-2\.0/schemas/gschemas\.compiled)|usr/lib/.*(/gdk-pixbuf-.*cache|giomodule\.cache)")
PAK = {"firefox": re.compile(r"usr/lib/firefox/(?!anode\.cfg|defaults/pref/anode\.js)|usr/bin/firefox"), "xfwm4": re.compile(r"usr/bin/xfwm4|usr/lib/.*/xfwm4/|usr/share/xfwm4/")}
new = [p for p in n if g.get(p) != n[p]]; own = [p for p in new if EIGEN.match(p)]; new = [p for p in new if not EIGEN.match(p)]
pak = {k for k, r in PAK.items() for p in new if r.match(p)}; files = [p for p in new if not any(r.match(p) for r in PAK.values())]
weg = [p for p in g if p not in n and not EIGEN.match(p) and re.match(r"usr/(local|share/(anodizedos|backgrounds/anodizedos|icons/AnodizedOS[^/]*|themes/WhiteSur[^/]*))/", p)]
for f, x in (("bestanden", files), ("pakketten", sorted(pak)), ("weg", weg)): open(f"{out}/{f}.lst", "w").write("".join(p + "\n" for p in sorted(x)))
print(len(files), "files,", "packages:", " ".join(sorted(pak)) or "none", "-", len(weg), "to remove -", len(own), "left alone because they are this computer's own:"); print("  " + "\n  ".join(sorted(own)[:40]))
