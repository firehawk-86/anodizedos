#!/bin/bash
# koppelproef.sh: network folders (anodizedos-koppel) in an emulator that runs: two NFS servers and one SMB server inside it, all with a folder "data" in which a program lies that wants to be root. VM=NAME, account from tests/testaccount. Installs samba and nfs-kernel-server there: use a throwaway disk. About a minute, the first time two.
D=$(cd "$(dirname "$0")/.." && pwd); T=${TESTACCOUNT:-$HOME/Work/poweros/tests/testaccount}; export VU=$(cut -d: -f1 $T); v() { "$D/tests/vssh" "$@"; }; v 'cat > /tmp/koppel' < "$D/overlay/usr/local/sbin/anodizedos-koppel"
v 'cat > /tmp/koppelproef' <<'V'
IFS= read -r W; s() { printf '%s\n' "$W" | sudo -S -p '' "$@"; }; f=0; H=127.0.0.1
k() { printf '%s' "$1" > /tmp/j; s sh -c "python3 -I /tmp/koppel < /tmp/j" 2>&1 | tail -1; }
N() { printf '{"kind":"nfs","host":"%s","share":"%s","keep":%s}' $H "$1" "$2"; }; M() { printf '{"kind":"smb","host":"%s","share":"data","user":"root","password":"proef","keep":%s}' $H "$1"; }
moet() { [ "$2" = "$3" ] && echo "ok   $1: $2" || { echo "FAIL $1: '$2' instead of '$3'"; f=1; }; }; af() { s umount "/media/data ($H) 2" "/media/data ($H)" /media/data 2>/dev/null; }
[ -x /usr/sbin/smbd ] && [ -x /usr/sbin/exportfs ] || { s apt-get -q update >/dev/null 2>&1; s env DEBIAN_FRONTEND=noninteractive apt-get install -y -q --no-install-recommends samba nfs-kernel-server >/dev/null 2>&1; }
for d in een twee; do s mkdir -p /srv/$d/data; s cp /usr/bin/id /srv/$d/data/rootid; s chmod 4755 /srv/$d/data/rootid; s sh -c "echo $d > /srv/$d/data/wie"; done
printf '[global]\nserver role = standalone\n[data]\npath=/srv/een/data\nread only=no\n' > /tmp/smb.conf; s cp /tmp/smb.conf /etc/samba/smb.conf; printf 'proef\nproef\n' > /tmp/pw; s sh -c 'smbpasswd -s -a root < /tmp/pw' >/dev/null; s systemctl restart smbd
printf '/srv/een/data 127.0.0.1(rw,no_subtree_check,no_root_squash,insecure,fsid=1)\n/srv/twee/data 127.0.0.1(rw,no_subtree_check,no_root_squash,insecure,fsid=2)\n' > /tmp/exports; s cp /tmp/exports /etc/exports; s systemctl restart nfs-kernel-server
af; grep -v " /media/data" /etc/fstab > /tmp/fstab.eerst; s cp /tmp/fstab.eerst /etc/fstab; s systemctl daemon-reload; s rm -f /etc/anodizedos/smb-127_0_0_1_data.cred   # of a round before
moet "NFS een" "$(k "$(N /srv/een/data false)")" "/media/data"; moet "the same once more" "$(k "$(N /srv/een/data false)")" "/media/data"; moet "NFS twee" "$(k "$(N /srv/twee/data false)")" "/media/data ($H)"; moet "SMB" "$(k "$(M false)")" "/media/data ($H) 2"
moet "what is inside" "$(cat /media/data/wie "/media/data ($H)/wie" "/media/data ($H) 2/wie" | tr '\n' ' ')" "een twee een "
for d in "/media/data" "/media/data ($H)" "/media/data ($H) 2"; do moet "not root in $d" "$("$d/rootid" -u 2>/dev/null)" "$(id -u)"; moet "options" "$(findmnt -no OPTIONS "$d" | grep -o nosuid,nodev)" nosuid,nodev; done
moet "no password left on the disk" "$(s sh -c 'ls /etc/anodizedos/smb-127*' 2>/dev/null)" ""; af
moet "NFS kept" "$(k "$(N /srv/een/data true)")" /media/data; moet "SMB kept" "$(k "$(M true)")" "/media/data ($H)"; af; s systemctl daemon-reload; s systemctl restart remote-fs.target
moet "NFS kept, once more" "$(k "$(N /srv/een/data true)")" /media/data; moet "opened by itself" "$(cat /media/data/wie "/media/data ($H)/wie" | tr '\n' ' ')" "een een "; moet "not root" "$(/media/data/rootid -u)" "$(id -u)"; moet "lines in fstab" "$(diff /tmp/fstab.eerst /etc/fstab | grep -c '^>')" 2
s cp /tmp/fstab.eerst /etc/fstab; s systemctl daemon-reload; s systemctl stop media-data.automount 'media-data\x20\x28127.0.0.1\x29.automount'; af; s systemctl daemon-reload; exit $f
V
cut -d: -f2 $T | v "bash /tmp/koppelproef"
