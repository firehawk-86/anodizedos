#!/usr/bin/python3
"""namen.py ROOT: plain names in the program grid and the settings window, in /usr/local/share/applications (goes before /usr/share, so an update of a package does not undo it).
Only English and Dutch change; other languages keep the translation of the package. Every name must stay unique: the owner stumbled over two programs called "Appearance"."""
import os, re, sys
R = sys.argv[1]; SRC, DST = f"{R}/usr/share/applications", f"{R}/usr/local/share/applications"
N = {  # file: (English, Dutch[, icon])
    "xfce-ui-settings": ("Theme and Fonts", "Thema en lettertypes", "preferences-desktop-font"),
    "xfwm4-settings": ("Windows", "Vensters"), "xfwm4-tweaks-settings": ("Windows: More Options", "Vensters: meer opties"),
    "xfwm4-workspace-settings": ("Workspaces", "Werkbladen"), "panel-preferences": ("Menu Bar", "Menubalk"), "xfce-backdrop-settings": ("Desktop", "Bureaublad"),
    "xfce4-clipman-settings": ("Clipboard", "Klembord"), "thunar-volman-settings": ("Discs and USB Drives", "Schijfjes en usb-sticks"), "thunar-settings": ("Files Settings", "Instellingen van Bestanden"),
    "xfce4-power-manager-settings": ("Energy", "Energie"), "org.pulseaudio.pavucontrol": ("Sound", "Geluid"), "xfce4-screensaver-preferences": ("Screensaver", "Schermbeveiliging"), "xfce-session-settings": ("Session and Startup", "Sessie en opstart"),
    "xfce-mouse-settings": ("Mouse", "Muis"), "xfce4-terminal-settings": ("Terminal Settings", "Instellingen van Terminal"), "org.xfce.mousepad-settings": ("Text Editor Settings", "Instellingen van Teksteditor"),
    "nm-connection-editor": ("Network", "Netwerk"), "atril": ("Document Viewer", "Documentlezer"), "org.xfce.Catfish": ("Find Files", "Bestanden zoeken"), "galculator": ("Calculator", "Rekenmachine"),
    "org.xfce.ristretto": ("Pictures", "Foto's"), "org.gnome.FileRoller": ("Archives", "Archieven"), "xfburn": ("Burn Discs", "Schijfjes branden"), "backintime-qt": ("Backups", "Reservekopieën"), "org.xfce.mousepad": ("Text Editor", "Teksteditor"),
    "libreoffice-writer": ("Writer", "Writer"), "libreoffice-calc": ("Calc", "Calc"), "libreoffice-draw": ("Draw", "Draw"), "libreoffice-impress": ("Impress", "Impress"),   # the full names were cut off alike in the grid
    "gimp": ("GIMP", "GIMP"), "mpv": ("mpv", "mpv"), "vlc": ("VLC", "VLC"), "system-config-printer": ("Printers", "Printers")}
HIDE = ("mc", "mcedit", "synaptic", "backintime-qt-root", "blueman-adapters", "xfce4-color-settings")   # Synaptic: our own window Programs and Updates took its place; terminal tools without a use in the grid; still there as a command. htop stays: the owner's wish. Bluetooth Adapters does nothing at all without Bluetooth, and the Bluetooth window has a way to it (found by tests/klik-venster.sh). Colour Profiles needs colord, which we leave out (tests/aanbevolen.weg): the window never shows a device
os.makedirs(DST, exist_ok=True); n = 0; miss = []
for f, v in [*N.items(), *((h, None) for h in HIDE)]:
    p = f"{SRC}/{f}.desktop"
    if not os.path.exists(p): miss.append(f); continue
    s = open(p, encoding="utf-8").read(); head, sep, rest = s.partition("\n[Desktop Action")   # names of the extra actions stay
    if v is None: head = re.sub(r"^NoDisplay=.*\n", "", head, flags=re.M).rstrip("\n") + "\nNoDisplay=true\n"
    else:
        if v[0]:
            if f == "xfce-ui-settings": head = re.sub(r"^Name\[.*\n", "", head, flags=re.M)   # its translations clash with the name of our own window
            head = re.sub(r"^Name(\[(nl|en|en_\w+)\])?=.*\n?", "", head, flags=re.M).replace("[Desktop Entry]\n", f"[Desktop Entry]\nName={v[0]}\nName[nl]={v[1]}\n", 1)
        if f == "xfce-session-settings": head = head.replace("X-XfcePluggable=true", "X-XfcePluggable=false")   # opens beside Settings: inside it, it never comes on a 64-bit big-endian machine (see src/bureau/xfwm4-venster.patch; the session package is Debian's own)
        if v[2:]: head = re.sub(r"^Icon=.*$", f"Icon={v[2]}", head, flags=re.M)
    x = re.search(r"^Exec=(\S+)", head, re.M)   # TryExec: our copy disappears from the grid when the program itself is removed
    if x and x[1] not in ("env", "sh", "bash") and "\nTryExec=" not in head: head = head.rstrip("\n") + f"\nTryExec={x[1]}\n"
    open(f"{DST}/{f}.desktop", "w", encoding="utf-8").write(head + sep + rest); n += 1
print(f"names: {n} programs" + (f"; not installed: {' '.join(miss)}" if miss else ""))
