#!/usr/bin/python3
"""balkproef.py [PROGRAM]: the bar of somebody who comes from an older version, after the update and a restart: does "anodizedos-balk nieuw" bring the bell in, does it keep an order of their own, and does it do nothing the second time? On the PC, in a second.
With a xfconf-query of our own that answers like the real one: the defaults of the system come along in -lv. They hid the missing bell of version 27 (found 2026-12-28 on the settings of the real G5; the rehearsal missed it, as its xfconfd still had the old defaults)."""
import json, os, re, subprocess, sys, tempfile
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = sys.argv[1] if len(sys.argv) > 1 else H + "/overlay/usr/local/bin/anodizedos-balk"; IDS = "/panels/panel-1/plugin-ids"
x = open(H + "/overlay/etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml").read()
nu = {f"/plugins/{n}": w for n, w in re.findall(r'name="(plugin-\d+)" type="string" value="([^"]*)"', x)}
for n, blok in re.findall(r'name="(plugin-\d+)" type="string" value="launcher">(.*?)</property>\s*</property>', x, re.S): nu[f"/plugins/{n}/items"] = re.findall(r'value="([^"]+\.desktop)"', blok)
VALS = '''#!/usr/bin/python3 -I
import json, os, sys
f = os.environ["STAAT"]; d = json.load(open(f)); a = sys.argv[1:]; p = a[a.index("-p") + 1]
if "-lv" in a:
    for k, w in d.items():
        if k.startswith(p): print(k, " ", w if isinstance(w, str) else "<<UNSUPPORTED>>")
elif "-s" in a:
    w = [a[i + 1] for i, y in enumerate(a) if y == "-s"]; d[p] = w if "-a" in a or len(w) > 1 else w[0]; json.dump(d, open(f, "w"))
elif p not in d: sys.exit(1)
elif isinstance(d[p], list): print("Value is an array with", len(d[p]), "items:\\n"); print("\\n".join(d[p]))
else: print(d[p])
'''
fout = 0
with tempfile.TemporaryDirectory() as T:
    os.makedirs(T + "/bin"); os.makedirs(T + "/py"); open(T + "/py/licht.py", "w").close()
    for n, w in (("xfconf-query", VALS), ("xfce4-panel", "#!/bin/sh\n")): open(f"{T}/bin/{n}", "w").write(w); os.chmod(f"{T}/bin/{n}", 0o755)
    st = T + "/staat.json"; env = {**os.environ, "PATH": T + "/bin:" + os.environ["PATH"], "PYTHONPATH": T + "/py", "PYTHONDONTWRITEBYTECODE": "1", "STAAT": st, "LANG": "en_US.UTF-8"}
    def draai(): r = subprocess.run([sys.executable, P, "nieuw"], env=env, capture_output=True, text=True); d = json.load(open(st)); return r, d[IDS], [d.get("/plugins/plugin-" + i, "?") for i in d[IDS]]
    vers = re.findall(r'<value type="int" value="(\d+)"/>', x.split('name="plugin-ids"')[1].split("</property>")[0])
    for naam, ids in (("order of version 26", "1 2 3 10 11 12 4 5 6 7 8 9".split()), ("an order of their own", "1 2 8 3 11 12 10 4 5 6 7 9".split()), ("a new installation", vers)):
        json.dump({**nu, IDS: ids}, open(st, "w")); r, i1, s1 = draai(); r2, i2, s2 = draai(); f = []
        if r.returncode or r2.returncode: f.append("stopped: " + (r.stderr or r2.stderr)[-200:])
        if s1.count("notification-plugin") != 1: f.append(f"{s1.count('notification-plugin')} bells")
        elif s1[s1.index("notification-plugin") - 1] != "pulseaudio": f.append("bell not beside the sound")
        if i2 != i1: f.append("changes again the second time")
        if naam[:2] == "an" and [i for i in i1 if i in ids] != ids: f.append("their order is gone")
        if naam[:5] == "a new" and i1 != ids: f.append("changed")
        print(("FAIL " if f else "ok   ") + naam + ": " + (", ".join(f) or " ".join(i1))); fout += bool(f)
print("FAIL the bar after an update" if fout else "good bar: the bell comes in after an update"); sys.exit(fout)
