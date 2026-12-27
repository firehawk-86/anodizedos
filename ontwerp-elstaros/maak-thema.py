#!/usr/bin/python3
"""maak-thema.py WHITESUR_ICONS OUTDIR: icon themes ElstarOS-light and ElstarOS-dark.
Own icons first, everything else comes from WhiteSur. Every other name that WhiteSur gives to a replaced picture gets our picture too.
Small sizes (16-24 px, file manager side bar) stay WhiteSur's line icons, except Apple's own shapes."""
import os, re, sys, subprocess, shutil
W, OUT = (os.path.abspath(p) for p in sys.argv[1:3]); H = os.path.dirname(os.path.abspath(__file__))
SAME = {"apps/web-browser": ["org.gnome.Epiphany", "epiphany", "org.gnome.epiphany"], "apps/org.xfce.ristretto": ["ristretto", "multimedia-photo-viewer"], "apps/multimedia-video-player": "totem org.gnome.Totem org.gnome.totem parole org.xfce.parole org.xfce.Parole videoplayer xplayer xine gxine vidiot application-vidiot thereel com.vicr123.thereel com.github.rafostar.Clapper MvGather avidemux avidemux_icon org.avidemux.Avidemux org.gnome.Pitivi org.pitivi.Pitivi".split(), "apps/utilities-system-monitor": ["btop", "htop"], "devices/computer": ["video-display"], "devices/drive-harddisk": ["drive-harddisk-ieee1394", "drive-harddisk-system"], "devices/drive-removable-media": ["drive-harddisk-usb", "drive-removable-media-usb", "media-removable"], "places/folder": ["inode-directory", "folder-open"], "places/start-here": ["distributor-logo", "distributor-logo-debian", "emblem-debian"]}
# file types: first rule that fits the name of WhiteSur's picture wins; what fits nothing keeps WhiteSur's icon
MIME = [(re.compile(r), n) for r, n in (
 (r"^video|flash-video|kdenlivetitle", "video-x-generic"), (r"^audio|application-audio|playlist|ogg|podcast", "audio-x-generic"), (r"pdf", "application-pdf"),
 (r"spreadsheet|ms-excel|table|sql|ms-access|kexi", "x-office-spreadsheet"), (r"presentation|powerpoint|opendocument.chart", "x-office-presentation"),
 (r"office-document|msword|ms-word|word-?template|wordprocessing|opendocument.(text|formula|web)|document|epub|ebook|fictionbook|publisher|scribus|xopp|rnote|msonenote|richtext|postscript|x-chm|htmlhelp|bzdvi", "x-office-document"),
 (r"^image|application-image|photoshop|illustrator|drawing|vector|dicom", "image-x-generic"), (r"^font|x-tt|opentype", "font-x-generic"),
 (r"x-deb|x-rpm|x-alpm|apk|flatpak|snap|appimage|addon|x-xar", "application-x-deb"), (r"cd-image|efi.iso|ms-wim|ovf|firmware|macbinary", "application-x-cd-image"),
 (r"archive|x-tar|compressed-tar|zip|x-ar[cj]?$|x-ace|x-rar|lzma|lzop|lrzip|xz|zstd|tzo|tarz|x-thz|cab-compressed|package-x|java-archive", "application-x-archive"),
 (r"shellscript|x-bat$", "application-x-shellscript"), (r"executable|msdownload|x-desktop|ms-shortcut|software", "application-x-executable"), (r"html|rss|web-template|coffeescript", "text-html"),
 (r"octet-stream|x-object|sharedlib|x-hex|x-partial", "application-octet-stream"), (r"^unknown|blank", "unknown"),
 (r"^text-(plain|x-generic|x-copying|x-readme|x-authors|x-changelog|x-install|x-preview|markdown|wiki|org|x-tex)|application-text|ascii|x-srt|subrip|info$", "text-x-generic"),
 (r"^text-|json|yaml|toml|xml|script|java|ruby|perl|python|php|godot", "text-x-script"))]
for mode, dark in (("light", "licht"), ("dark", "donker")):
    T = f"{OUT}/ElstarOS-{mode}"; shutil.rmtree(T, ignore_errors=True); base = f"{W}/WhiteSur-{mode}"; tmp = f"{OUT}/.{mode}"; subprocess.run([sys.executable, H + "/iconen.py", tmp, "warm", dark], check=True, stdout=subprocess.DEVNULL)
    dirs = set(); n = a = 0
    for ctx in ("apps", "places", "devices", "mimes"):
        d = f"{T}/{ctx}/scalable"; os.makedirs(d); dirs.add((ctx, "scalable")); src = f"{W}/WhiteSur/{ctx}/scalable"; own = {f[:-4] for f in os.listdir(f"{tmp}/{ctx}")}
        for f in own: shutil.copy(f"{tmp}/{ctx}/{f}.svg", d); n += 1
        real = {}
        for f in os.listdir(src): real.setdefault(os.path.basename(os.path.realpath(f"{src}/{f}"))[:-4], []).append(f[:-4])
        for f in own:
            t = os.path.basename(os.path.realpath(f"{src}/{f}.svg"))[:-4]
            for alias in set(real.get(t, []) + [t] + SAME.get(f"{ctx}/{f}", [])) - own:
                p = f"{d}/{alias}.svg"
                if not os.path.lexists(p): os.symlink(f + ".svg", p); a += 1
        if ctx == "mimes":
            left = set()
            for t, all_ in real.items():
                hit = next((n_ for r, n_ in MIME if r.search(t)), None)
                for alias in all_:
                    p = f"{d}/{alias}.svg"
                    if alias in own: continue
                    if os.path.islink(p): os.unlink(p); a -= 1
                    if hit: os.symlink(hit + ".svg", p); a += 1
                    else: left.add(t); os.symlink(f"../../../WhiteSur/{ctx}/scalable/{alias}.svg", p) # or GTK would take our general icon before the exact one
        names = {f[:-4] for f in os.listdir(d)}
        for size in ("16", "22", "24"):
            s = f"{base}/{ctx}/{size}"
            if not os.path.isdir(s): continue
            for f in names - {"start-here", "distributor-logo"}:
                if ctx == "mimes" and size in ("16", "22") and os.path.realpath(f"{d}/{f}.svg").endswith("/application-pdf.svg"):
                    os.makedirs(f"{T}/{ctx}/{size}", exist_ok=True); dirs.add((ctx, size)); shutil.copy(f"{tmp}/merk/pdf-{size}.svg", f"{T}/{ctx}/{size}/{f}.svg"); continue
                if ctx == "mimes" and not os.path.exists(f"{s}/{f}.svg"): # a type without a small icon gets the small one of its kind, so a list looks even
                    k = os.path.basename(os.path.realpath(f"{d}/{f}.svg"))
                    if k[:-4] in own and os.path.exists(f"{s}/{k}"): os.makedirs(f"{T}/{ctx}/{size}", exist_ok=True); dirs.add((ctx, size)); os.symlink(f"../../../WhiteSur-{mode}/{ctx}/{size}/{k}", f"{T}/{ctx}/{size}/{f}.svg")
                    continue
                if os.path.exists(f"{s}/{f}.svg"): os.makedirs(f"{T}/{ctx}/{size}", exist_ok=True); dirs.add((ctx, size)); os.symlink(f"../../../WhiteSur-{mode}/{ctx}/{size}/{f}.svg", f"{T}/{ctx}/{size}/{f}.svg")
    y = f"{T}/places/symbolic"; os.makedirs(y); dirs.add(("places", "symbolic"))
    for f in ("start-here-symbolic", "elstaros-symbolic", "distributor-logo-symbolic"): shutil.copy(f"{tmp}/merk/elstaros-symbolic.svg", f"{y}/{f}.svg")
    shutil.rmtree(tmp); L = sorted(dirs); C = {"apps": "Applications", "places": "Places", "devices": "Devices", "mimes": "MimeTypes"}
    with open(f"{T}/index.theme", "w") as o:
        o.write(f"[Icon Theme]\nName=ElstarOS {mode}\nComment=Drilled aluminium icons for ElstarOS\nInherits=WhiteSur-{mode},hicolor,breeze\nExample=folder\nDirectories={','.join('/'.join(x) for x in L)}\n")
        for c, z in L: o.write(f"\n[{c}/{z}]\nContext={C[c]}\n" + (f"Size={z}\nType=Fixed\n" if z.isdigit() else "Size=16\nMinSize=8\nMaxSize=512\nType=Scalable\n" if z == "symbolic" else "Size=64\nMinSize=25\nMaxSize=512\nType=Scalable\n"))
    print(f"ElstarOS-{mode}: {n} own, {a} other names; file types still from WhiteSur: {" ".join(sorted(left))}")
