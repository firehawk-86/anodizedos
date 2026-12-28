#!/usr/bin/env python3
"""lijst.py ROOT: which files of a finished system are AnodizedOS's own: in no Debian package, or lying over one with a diversion. Used by uitgave/pakket.py.
Prints with --rest what belongs to nobody and is in no rule below: look at it after every change of the image."""
import os, re, sys
# made on the computer itself (caches, compiled lists), or belonging to one computer, or only for the live stick: never in a package
MAAKSEL = re.compile(r"""usr/lib/modules/|.*/__pycache__/|.*\.pyc$|usr/share/mime/(?!packages/)|usr/lib/locale/|usr/share/icons/(?!WhiteSur|AnodizedOS)[^/]*/icon-theme\.cache$|.*/gschemas\.compiled$|.*/(mimeinfo|giomodule|loaders)\.cache$|usr/share/applications/bamf-2\.index$|.*/fonts/.*\.uuid$|usr/share/info/dir|usr/lib/firefox/distribution
|usr/lib/anodizedos/gl/libgallium|usr/share/anodizedos/gi\.stand|usr/share/fonts/.*/(fonts\.(dir|scale)|\.uuid)|usr/lib/systemd/catalog|usr/share/vim|usr/share/perl5/XML/SAX|usr/lib/.*/gtk-[34]\.0/.*\.cache|usr/share/dictionaries|usr/lib/aspell|var/|.*\.debian$|usr/lib/ssl|usr/share/man/
|usr/share/applications/anodizedos-install\.desktop$|usr/local/sbin/anodizedos-live|etc/systemd/system/anodizedos-live|etc/skel/\.cache/|usr/lib/live/|usr/local/lib/python|usr/lib/cups/backend/|.*/graphviz/config|.*/vlc/plugins/plugins\.dat$|usr/lib/udev/hwdb\.bin$|usr/share/fonts/X11/|usr/share/dict/""".replace("\n", ""))
ONS = re.compile(r"usr/local/|usr/share/(icons|themes|backgrounds|anodizedos|plymouth/themes|pixmaps)/|usr/lib/(anodizedos|poweros-video)/")
TEAM = re.compile(r"usr/share/anodizedos/team/")   # package anodizedos-team: the pictures of the G5 family. Their programs are in anodizedos-system
UITERLIJK = re.compile(r"usr/share/(icons/(WhiteSur|AnodizedOS)|themes/|backgrounds/)")   # package anodizedos-look: large, changes rarely
def lijst(R):
    D = R + "/var/lib/dpkg/"; van = set(); eigen = {}
    for f in os.listdir(D + "info"):
        if f.endswith(".list") and f not in ("anodizedos-system.list", "anodizedos-look.list", "anodizedos-team.list"): van |= {re.sub(r"^/(bin|sbin|lib)/", r"/usr/\1/", l) for l in open(D + "info/" + f).read().split("\n")}
    d = open(D + "diversions").read().split("\n"); om = {d[i]: d[i + 1] for i in range(0, len(d) - 2, 3) if d[i + 1].endswith(".debian")}
    alt = set()
    for w, _, fs in os.walk(R + "/usr"):
        for f in fs:
            p = os.path.join(w, f)[len(R):]
            if MAAKSEL.match(p[1:]): continue
            if p in om: eigen[p] = "over"
            elif p not in van:
                if os.path.islink(R + p) and os.readlink(R + p).startswith("/etc/alternatives/"): continue
                eigen[p] = "nieuw"
    return eigen, om
if __name__ == "__main__":
    e, om = lijst(sys.argv[1]); O = os.path.dirname(os.path.abspath(__file__)) + "/../overlay"
    rest = [p for p in e if not ONS.match(p[1:]) and not os.path.lexists(O + p)]
    if "--rest" in sys.argv: print("\n".join(sorted(rest))); sys.exit()
    look = [p for p in e if UITERLIJK.match(p[1:])]; team = [p for p in e if TEAM.match(p[1:])]; apart = {*look, *team}; sys_ = [p for p in e if p not in apart]; g = lambda L: sum(os.lstat(sys.argv[1] + p).st_size for p in L) / 1e6
    print(len(e), "files,", len(om), "diversions; look:", len(look), f"{g(look):.0f} MB; team:", len(team), f"{g(team):.0f} MB; system:", len(sys_), f"{g(sys_):.0f} MB; not in a rule:", len(rest))
