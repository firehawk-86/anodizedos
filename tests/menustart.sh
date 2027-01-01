#!/bin/bash
# menustart.sh IMAGES DISK: (in the container poweros-build, work folder tests/run/mk) copies of an installed disk (tests/run/DISK.qcow2), the private stick and the private disc of build/IMAGES, each with another choice
# under "More options" as the one that starts by itself: keys do not reach GRUB in the emulator, and a title that starts with "3D" is read as number 3, so a number. Then start them with tests/vm.sh (stick with snapshot=on)
# and read /proc/cmdline: disk anodizedos.x=exa, stick anodizedos.x=noaccel, disc systemd.unit=multi-user.target. First good run: 33b, 2027-01-01. The quick check without an emulator is tests/menukeuzes.py.
set -e; mkdir -p /work/tests/run/mk; cd /work/tests/run/mk
# the disk that the round has just installed: first choice of the submenu (EXA)
( qemu-img convert -O raw ../$2.qcow2 disk.raw; O=6577717248; e2fsck -fy "disk.raw?offset=$O" >/dev/null 2>&1 || :; debugfs -R "cat /boot/grub/grub.cfg" "disk.raw?offset=$O" 2>/dev/null > /tmp/d; grep -q "^export k$" /tmp/d && echo "disk: the installer wrote the repair"; sed -i 's/^set default=0$/set default="More options>0"/' /tmp/d; printf 'rm /boot/grub/grub.cfg\nwrite /tmp/d /boot/grub/grub.cfg\n' > /tmp/cd; debugfs -w -f /tmp/cd "disk.raw?offset=$O" >/dev/null 2>&1; debugfs -R "cat /boot/grub/grub.cfg" "disk.raw?offset=$O" 2>/dev/null | grep -n "default\|^export" ) &
# the stick: second choice (no acceleration)
( cp --reflink=auto /work/build/$1/AnodizedOS-1.1-g5-usb-prive.img usb.img; O=34603008; debugfs -R "cat /boot/grub/grub.cfg" "usb.img?offset=$O" 2>/dev/null > /tmp/u; grep -q "^export s z k$" /tmp/u && echo "stick: repair on it"; sed -i 's/^set default=0$/set default="More options>1"/' /tmp/u; printf 'rm /boot/grub/grub.cfg\nwrite /tmp/u /boot/grub/grub.cfg\n' > /tmp/cu; debugfs -w -f /tmp/cu "usb.img?offset=$O" >/dev/null 2>&1; debugfs -R "cat /boot/grub/grub.cfg" "usb.img?offset=$O" 2>/dev/null | grep -n "default\|^export" ) &
# the dvd: fourth choice (text only), written in the same place and length
( cp --reflink=auto /work/build/$1/AnodizedOS-1.1-g5-prive.iso dvd.iso; python3 - <<P
import mmap
f=open("dvd.iso","r+b"); m=mmap.mmap(f.fileno(),0); a=b"# colours for the menu in text\n"; b=b"set default=0\n"; i=m.find(a); n=0
while i>=0:
    j=m.find(b,i,i+2000)
    if j>0:
        t=m[i:j+len(b)]; nieuw=t.replace(a,b"").replace(b,b'set default="More options>3"\n'); nieuw=b"#"+b" "*(len(t)-len(nieuw)-2)+b"\n"+nieuw; assert len(nieuw)==len(t); m[i:j+len(b)]=nieuw; n+=1
    i=m.find(a,i+10)
print("dvd: changed",n,"repair on it:",m.find(b"export s z k\n")>0)
P
) & wait
