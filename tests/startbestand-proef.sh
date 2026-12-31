#!/bin/bash
# startbestand-proef.sh INITRD [SHELL]: the part of uitgave/postinst that makes and packs the start file, against made-up situations (disk full, cut off, disk moved), in a folder of its own.
# In the build container, because a Mac runs it with dash: podman run --rm -v $PWD:/w:ro -v INITRD:/i.img:ro localhost/poweros-build bash /w/tests/startbestand-proef.sh /i.img
I=$(realpath "$1"); SH=${2:-dash}; V=$(realpath "$(dirname "$0")/.."); f=0; T=$(mktemp -d); cd $T; mkdir -p $T/bin; command -v $SH >/dev/null || { echo "no $SH here"; exit 1; }
cp "$I" i.img; cp i.img z.img; python3 -I $V/overlay/usr/local/sbin/anodizedos-initrd-pak zstd z.img; [ "$(python3 -I $V/overlay/usr/local/sbin/anodizedos-initrd-pak kijk z.img | cut -d' ' -f1)" = zstd ] || { echo "no zstd file to try with"; exit 1; }
ok() { echo "ok     $1"; }; mis() { echo "FOUT   $1"; f=1; }
printf '#!/bin/sh\n[ "$1" = zet ] && { cat %s/keus; exit 0; }\nexec python3 -I %s/overlay/usr/local/sbin/anodizedos-initrd-pak "$@"\n' $T $V > $T/bin/anodizedos-initrd-pak
# like Debian's: called by a package without anything special it only takes a note, and the file is made when nobody looks any more
printf '#!/bin/sh\n[ -z "$DPKG_MAINTSCRIPT_PACKAGE" ] || { echo "deferring update"; exit 0; }\necho x >> %s/gemaakt\n. %s/maker\n' $T $T > $T/bin/update-initramfs; chmod +x $T/bin/*
nieuw() { rm -rf $T/boot $T/lib $T/etc $T/gemaakt; mkdir -p $T/boot $T/lib/anodizedos $T/lib/initramfs-tools $T/etc/initramfs-tools/hooks $T/etc/initramfs-tools/conf.d; cp i.img $T/boot/initrd.img-7-a6; cp i.img $T/boot/initrd.img-7-a5; ln -s boot/initrd.img-7-a6 $T/initrd.img 2>/dev/null
 echo installed > $T/etc/anodizedos-disk; echo hook1 > $T/etc/initramfs-tools/hooks/zz-anodizedos-klein; echo zstd > $T/keus; echo "cp $PWD/z.img $T/boot/initrd.img-7-a6" > $T/maker; }
awk '/^# on a disk inside the Mac/{a=1} /grub.cfg/{a=0} a' $V/uitgave/postinst | sed -e "s#/boot/#$T/boot/#g; s#/var/lib/initramfs-tools#$T/lib/initramfs-tools#g; s#/etc/#$T/etc/#g; s#/initrd.img)#$T/initrd.img)#; s#/usr/#$T/usr/#g" > $T/stuk
doe() { (S=$T/lib/anodizedos; export PATH=$T/bin:$PATH S ANODIZEDOS_IMAGE DPKG_MAINTSCRIPT_PACKAGE=anodizedos-system; $SH -c ". $T/stuk") > $T/uit 2>&1; }
soort() { python3 -I $V/overlay/usr/local/sbin/anodizedos-initrd-pak kijk $T/boot/initrd.img-7-a6 2>&1 | cut -d' ' -f1; }; keren() { cat $T/gemaakt 2>/dev/null | wc -l; }; rest() { ls $T/boot | grep -c voor; }
# the update program (anodizedos-pakket) starts apt without /usr/local in PATH: the script has to set it itself, before the first of our own tools
p=$(grep -n '^PATH=/usr/local/sbin:' $V/uitgave/postinst | head -1 | cut -d: -f1); t=$(grep -n 'anodizedos-initrd-pak zet' $V/uitgave/postinst | head -1 | cut -d: -f1); [ -n "$p" ] && [ "$p" -lt "$t" ] && ok "our own tools are found from the update program too" || mis "PATH is not set before our own tools are used"
nieuw; doe; [ "$(soort) $(keren) $(rest)" = "zstd 1 0" ] && [ -s $T/lib/anodizedos/initrd.stand ] && ok "first update: made once, zstd, no copies left" || { mis "first: $(soort) $(keren) $(rest)"; cat $T/uit; }
doe; [ "$(keren)" = 1 ] && ok "second update with nothing changed: not made again" || mis "second: $(keren)"
echo xz > $T/keus; doe; [ "$(soort) $(keren)" = "xz+powerpc 1" ] && ok "disk moved to a USB case: packed as xz, not made again" || { mis "moved: $(soort) $(keren)"; cat $T/uit; }
nieuw; echo "head -c 3000000 $PWD/z.img > $T/boot/initrd.img-7-a6" > $T/maker; echo xz > $T/keus; doe; cmp -s i.img $T/boot/initrd.img-7-a6 && [ ! -e $T/lib/anodizedos/initrd.stand ] && [ "$(rest)" = 0 ] && ok "new file cut off: the old one is back, tried again next time" || { mis "cut off"; cat $T/uit; }
nieuw; echo xz > $T/keus; echo "exit 1" > $T/maker; doe; cmp -s i.img $T/boot/initrd.img-7-a6 && [ ! -e $T/lib/anodizedos/initrd.stand ] && ok "making fails: old file untouched, tried again next time" || mis "making fails"
nieuw; echo xz > $T/keus; cp i.img $T/boot/initrd.img-7-a6.voor; head -c 3000000 i.img > $T/boot/initrd.img-7-a6; echo "exit 1" > $T/maker; doe; cmp -s i.img $T/boot/initrd.img-7-a6 && ok "update cut off earlier: the good copy is put back" || { mis "earlier cut off"; cat $T/uit; }
nieuw; echo xz > $T/keus; printf '#!/bin/sh\nfor a; do l=$a; done; head -c 1000 "$2" > "$l"; echo "No space left on device" >&2; exit 1\n' > $T/bin/cp; chmod +x $T/bin/cp; doe; rm $T/bin/cp; cmp -s i.img $T/boot/initrd.img-7-a6 && [ "$(keren) $(rest)" = "0 0" ] && ok "disk full: nothing made, nothing left behind" || { mis "disk full: $(keren) $(rest)"; cat $T/uit; }
cmp -s i.img $T/boot/initrd.img-7-a5 && ok "file of the previous kernel untouched" || mis "previous kernel"
nieuw; ANODIZEDOS_IMAGE=1 doe; cmp -s i.img $T/boot/initrd.img-7-a6 && [ "$(keren)" = 0 ] && [ -s $T/lib/anodizedos/initrd.stand ] && ok "image build, first time: nothing made, choice left alone" || mis "image: $(soort) $(keren)"
[ $f = 0 ] && echo "ALL GOOD ($SH)" || echo "NOT GOOD ($SH)"; cd /; rm -rf "$T"; exit $f
