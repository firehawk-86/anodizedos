#!/bin/bash
# kleinproef.sh: four small things in an emulator that runs, with the files of this tree: a network folder with spaces in its name, two searches at once in Connect to Server, a Mac whose clock is wrong, and pictures that lie loose in Pictures. VM=NAME, account from tests/testaccount (it logs in on the screen by itself). Installs nfs-kernel-server there: use a throwaway disk. About a minute, the first time two.
D=$(cd "$(dirname "$0")/.." && pwd); T=${TESTACCOUNT:-$HOME/Work/poweros/tests/testaccount}; export VU=$(cut -d: -f1 $T); v() { "$D/tests/vssh" "$@"; }; O=${OVERLAY:-$D/overlay}
tar cf - -C $O usr/local/bin/anodizedos-verbind usr/local/bin/anodizedos-uiterlijk-venster usr/local/sbin/anodizedos-koppel usr/share/anodizedos/weetje.sh usr/share/anodizedos/weetjes.py | v 'rm -rf /tmp/klein; mkdir /tmp/klein; tar xf - -C /tmp/klein; cat > /dev/null'
v 'pgrep -x xfce4-panel >/dev/null' </dev/null || { "$(dirname $T)/typ.sh" ${VM:-pwr-vm} password ret; for i in $(seq 30); do sleep 4; v 'pgrep -x xfce4-panel >/dev/null && pgrep -x plank >/dev/null' </dev/null && break; done; sleep 15; }   # the windows need a desktop: log in
v 'cat > /tmp/klein/vensters.py' <<'V'
import glob, os, sys, time, types
K = "/tmp/klein/usr/"; sys.path[:0] = [K + "share/anodizedos", "/usr/share/anodizedos"]; fout = 0
def moet(wat, a, b):
    global fout; print(("ok   " if a == b else "FAIL ") + wat + ": " + repr(a) + ("" if a == b else " instead of " + repr(b))); fout |= a != b
def lees(n, eind):
    s = open(K + "local/bin/" + n).read(); assert s.rstrip().endswith(eind); m = types.ModuleType(n); exec(compile(s.rstrip()[:-len(eind)], n, "exec"), m.__dict__); return m
# 1. the clock
import weetjes
echt = time.localtime
for klok, en, nl in (((2005, 1), "in 2005.", "uit in 2005."), ((1970, 1), "in 2005.", "uit in 2005."), ((2005, 10), "0 years ago.", "0 jaar geleden uit."), ((2026, 9), "20 years ago.", "20 jaar geleden uit."), ((2026, 10), "21 years ago.", "21 jaar geleden uit.")):
    os.environ["MODEL"] = "PowerMac11,2"; time.localtime = lambda *a, k=klok: types.SimpleNamespace(tm_year=k[0], tm_mon=k[1])
    moet(f"installer, clock {klok}", (en in weetjes.deze_mac(True)[3], nl in weetjes.deze_mac(False)[3]), (True, True))
time.localtime = echt
# 2. Connect to Server
v = lees("anodizedos-verbind", "W(); Gtk.main()"); w = v.W()
def draai(s):
    t = time.time()
    while time.time() - t < s: v.Gtk.main_iteration_do(False); time.sleep(.02)
def zoek(h): w.host.set_text(h); w.host.emit("activate")
def klaar():
    t = time.time()
    while not w.go.get_sensitive() and time.time() - t < 60: draai(.2)
zoek("127.0.0.1"); klaar(); moet("folders found", sorted(n for k, h, n in w.rows if k == "nfs"), ["/srv/klein/Mijn oude  foto's", "/srv/klein/gewoon"])
os.environ["PATH"] = "/tmp/klein/nep:" + os.environ["PATH"]   # a showmount that takes 6 seconds for "traag"
zoek("traag"); draai(1); zoek("vlug"); klaar(); a = list(w.rows); draai(9); moet("the newest search stays", (a, list(w.rows), w.go.get_sensitive()), ([("nfs", "vlug", "/van vlug")], [("nfs", "vlug", "/van vlug")], True)); w.hide()
# 3. pictures
u = lees("anodizedos-uiterlijk-venster", "vul(); win.show_all(); Gtk.main()"); d = u.GLib.get_user_special_dir(u.GLib.UserDirectory.DIRECTORY_PICTURES)
moet("pictures of the owner", sorted(os.path.relpath(p, d) for p in u.lijst() if p.startswith(d + "/klein-") or "/klein map/" in p), ["klein map/in map.png", "klein-GROOT.JPG", "klein-foto.jpg", "klein-lang.jpeg"])
moet("ours are still there", len([p for p in u.lijst() if p.startswith("/usr/share/backgrounds/anodizedos/")]), len(glob.glob("/usr/share/backgrounds/anodizedos/*.jpg")))
u.vul(); u.win.show_all(); t = time.time()
while time.time() - t < 25: u.Gtk.main_iteration_do(False); time.sleep(.005)
k = {b.get_children()[0].get_tooltip_text(): b.get_children()[0] for b in u.fb.get_children()}; moet("names under the pictures", [n in k for n in ("klein GROOT", "klein foto", "klein lang", "in map", "klein stuk")], [True, True, True, True, False])
k["klein lang"].clicked(); time.sleep(6); moet("wallpaper chosen", [os.path.basename(open(f).read().strip()) for f in glob.glob(u.C + "achtergrond-*") if "klein-lang" in open(f).read()], ["klein-lang.jpeg"])
sys.exit(fout)
V
v 'cat > /tmp/klein/proef' <<'V'
IFS= read -r W; s() { printf '%s\n' "$W" | sudo -S -p '' "$@"; }; f=0; moet() { [ "$2" = "$3" ] && echo "ok   $1: $2" || { echo "FAIL $1: '$2' instead of '$3'"; f=1; }; }; cd /tmp/klein
for sh in sh bash; do for r in "2005 01|2005" "1970 01|2005" "2005 10|2005, 0 years old" "2026 09|2005, 20 years old" "2026 10|2005, 21 years old"; do
 moet "greeting in $sh, clock ${r%|*}" "$(MODEL=PowerMac11,2 K="${r%|*}" $sh -c '. usr/share/anodizedos/weetje.sh; __ao_nu() { R=$K; }; __ao_weetje mac; echo "$R"')" "${r#*|}"; done; done
moet "greeting, clock of now" "$(MODEL=PowerMac7,2 bash usr/share/anodizedos/weetje.sh mac)" "2003, $(($(date +%Y) - 2003 - ($(date +%-m) < 6))) years old"
[ -x /usr/sbin/exportfs ] || { s apt-get -q update >/dev/null 2>&1; s env DEBIAN_FRONTEND=noninteractive apt-get install -y -q --no-install-recommends nfs-kernel-server >/dev/null 2>&1; }
S="/srv/klein/Mijn oude  foto's"; s mkdir -p "$S" /srv/klein/gewoon; echo hier > /tmp/klein/hier; s cp /tmp/klein/hier "$S/hier"; printf '"%s" 127.0.0.1(rw,no_subtree_check,insecure,fsid=11) 10.9.8.0/24(ro,no_subtree_check,fsid=11)\n/srv/klein/gewoon *(ro,no_subtree_check,insecure,fsid=12)\n' "$S" > exports; s cp exports /etc/exports; s systemctl restart nfs-kernel-server; /usr/sbin/showmount --no-headers -e 127.0.0.1
mkdir -p nep; printf '#!/bin/sh\ncase $3 in traag) sleep 6; echo "/van traag (everyone)";; vlug) echo "/van vlug (everyone)";; *) exec /usr/sbin/showmount "$@";; esac\n' > nep/showmount; chmod 755 nep/showmount
P=$(xdg-user-dir PICTURES); mkdir -p "$P/klein map"; B=$(ls /usr/share/backgrounds/anodizedos/*.jpg | head -1); for n in klein-foto.jpg klein-GROOT.JPG klein-lang.jpeg; do cp "$B" "$P/$n"; done; python3 -I -c 'import sys,gi; gi.require_version("GdkPixbuf","2.0"); from gi.repository import GdkPixbuf as G; G.Pixbuf.new_from_file_at_scale(sys.argv[1],400,250,True).savev(sys.argv[2],"png",[],[])' "$B" "$P/klein map/in map.png"; ln -sfn /nergens "$P/klein-stuk.jpg"; echo tekst > "$P/klein-brief.txt"
oud=$(cat ~/.config/anodizedos/achtergrond-* 2>/dev/null | md5sum); mkdir -p bewaar; cp ~/.config/anodizedos/achtergrond-* bewaar/ 2>/dev/null
DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus python3 vensters.py 2>&1 | grep -v "Warning\|^ *$\|dconf"; [ ${PIPESTATUS[0]} = 0 ] || f=1
printf '{"kind":"nfs","host":"127.0.0.1","share":"%s","keep":true}' "$S" > j; cp /etc/fstab fstab.eerst; M=$(s sh -c 'python3 -I /tmp/klein/usr/local/sbin/anodizedos-koppel < /tmp/klein/j' 2>&1 | tail -1); moet "opened" "$M" "/media/Mijn oude  fotos"; moet "what is inside" "$(cat "$M/hier")" hier
s umount "$M"; s systemctl daemon-reload; s systemctl restart remote-fs.target; moet "opened by itself" "$(cat "$M/hier")" hier; s cp fstab.eerst /etc/fstab; s systemctl stop "$(systemd-escape -p --suffix=automount "$M")"; s umount "$M" 2>/dev/null; s systemctl daemon-reload
rm -rf "$P"/klein-* "$P/klein map"; rm -f ~/.config/anodizedos/achtergrond-*; cp bewaar/* ~/.config/anodizedos/ 2>/dev/null; DISPLAY=:0 anodizedos-uiterlijk bijwerken start >/dev/null 2>&1; [ $f = 0 ] && echo "all ok"; exit $f
V
cut -d: -f2 $T | v "bash /tmp/klein/proef"
