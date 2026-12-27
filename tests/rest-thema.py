#!/usr/bin/python3 -I
"""rest-thema.py IN.css OUT.css: leave out the rules that can never match on this system (parts of other desktops and programs that are not on it). Only a selector that needs such a class or widget name is dropped; a rule goes when all its selectors go. Everything else stays letter for letter."""
import re, sys
NEVER = r"budgie|raven|nautilus|nemo|caja|geary|mate-|matepanel|PanelApplet|brisk|ValaPanel|contacts-|gedit|xed-|pluma|tweak|epiphany|gala|elementary|dynamic-notebook|terminal-titlebar|conversation|photos-|documents-|polari|totem|evince|eog-|gnome-|GearyMain|CanvasGrid|SwitchBoard|switchboard|workspace-switcher|tasklist-button|NaDesktop|WnckPager|WnckTasklist|unity|cinnamon|csd-|sushi|baobab|software|rhythmbox|audio-widget|mpris-widget|shortcuts-pane|emoji-picker|EmojiChooser|app-notification|primary-toolbar|windowhandle|unpinned|dock-mode|whiskermenu-windowx"
NEVER = NEVER.replace("|EmojiChooser", "").replace("|emoji-picker", "").replace("|app-notification", "").replace("|primary-toolbar", "").replace("|csd-", "").replace("|unpinned", "").replace("|shortcuts-pane", "").replace("|whiskermenu-windowx", "").replace("|windowhandle", "")
nev = re.compile(r"[.#]?[A-Za-z_-]*(?:%s)[A-Za-z_-]*" % NEVER)
s = open(sys.argv[1]).read(); out = []; i = 0; dropped = kept = 0; names = {}
def splitsel(x):
    r = []; d = 0; c = ""
    for ch in x:
        d += ch == "("; d -= ch == ")"
        if ch == "," and d == 0: r.append(c); c = ""
        else: c += ch
    return r + [c]
while i < len(s):
    m = re.compile(r"\s*(/\*.*?\*/|@[a-z-]+[^;{]*;)", re.S).match(s, i)
    if m: out.append(m.group(0)); i = m.end(); continue
    a = s.find("{", i)
    if a < 0: out.append(s[i:]); break
    d = 1; b = a + 1
    while d: d += (s[b] == "{") - (s[b] == "}"); b += 1
    sel, body = s[i:a], s[a:b]; i = b
    if sel.strip().startswith("@"): out.append(sel + body); continue
    keep = []
    for x in splitsel(sel):
        bare = re.sub(r":not\([^)]*\)", "", x); h = nev.search(bare)   # ":not(.nautilus-window)" does match here
        if h: dropped += 1; names[h.group(0)] = names.get(h.group(0), 0) + 1
        else: keep.append(x); kept += 1
    if keep: out.append(",".join(keep) + body)
t = "".join(out); open(sys.argv[2], "w").write(t); print(f"{len(s)} -> {len(t)} bytes, {dropped} selectors out, {kept} stay"); print(sorted(names.items(), key=lambda x: -x[1])[:70])
