#!/bin/bash
# pakket.sh: the package anodizedos-tailscale -> uit/pakket. First bouw-tailscale.sh, balk/bouw.sh and pakket/licenties.py uit/licenties.txt. HERZIENING: raise it when only our part changes.
cd "$(dirname "$0")" && . ./omgeving.sh; V=$(cat tailscale/VERSION.txt)-${HERZIENING:-1}; mkdir -p uit/pakket uit/icoon; for n in 16 24 32 48 64 128 256; do rsvg-convert -w $n -h $n balk/icoon.svg -o uit/icoon/$n.png || exit 1; done
podman run --rm --name ats-pak --network none -v "$PWD":/ts -e V=$V localhost/poweros-build bash -c '
set -e; T=/tmp/p; S=/ts/pakket; I=$T/usr/share/icons/hicolor; D=$T/usr/share/doc/anodizedos-tailscale; X=usr/lib/powerpc64-linux-gnu/xfce4/panel/plugins
install -Dm755 /ts/uit/g5/tailscaled $T/usr/sbin/tailscaled; mkdir -p $T/usr/bin; ln -s ../sbin/tailscaled $T/usr/bin/tailscale; install -Dm644 /ts/tailscale/cmd/tailscaled/tailscaled.service $T/usr/lib/systemd/system/tailscaled.service; install -Dm644 /ts/tailscale/cmd/tailscaled/tailscaled.defaults $T/etc/default/tailscaled
install -Dm644 /ts/uit/g5/libanodtailscale.so $T/$X/libanodtailscale.so; install -Dm644 /ts/balk/anodtailscale.desktop $T/usr/share/xfce4/panel/plugins/anodtailscale.desktop; for f in tailscale-balk tailscale-eerst tailscale-eigenaar tailscale-stuur; do install -Dm755 $S/$f $T/usr/lib/anodizedos/$f; done
install -Dm644 $S/anodizedos-tailscale.desktop $T/usr/share/applications/anodizedos-tailscale.desktop; install -Dm644 $S/autostart.desktop $T/etc/xdg/autostart/anodizedos-tailscale.desktop; install -Dm644 $S/org.anodizedos.tailscale.policy $T/usr/share/polkit-1/actions/org.anodizedos.tailscale.policy
install -Dm644 /ts/balk/icoon.svg $I/scalable/apps/anodizedos-tailscale.svg; install -Dm644 /ts/balk/symbolisch.svg $I/symbolic/apps/anodizedos-tailscale-symbolic.svg; install -Dm644 /ts/balk/via.svg $I/symbolic/apps/anodizedos-tailscale-via-symbolic.svg; for m in /ts/uit/icoon/*.png; do n=$(basename $m .png); install -Dm644 $m $I/${n}x$n/apps/anodizedos-tailscale.png; done
install -Dm644 $S/LEESMIJ.md $D/README.md; install -Dm644 $S/copyright $D/copyright; gzip -9nc /ts/uit/licenties.txt > $D/licenties.txt.gz; chmod 644 $D/*; mkdir -p $T/DEBIAN; for f in postinst prerm postrm; do install -m755 $S/$f $T/DEBIAN/$f; sh -n $S/$f; done; echo /etc/default/tailscaled > $T/DEBIAN/conffiles; echo /etc/xdg/autostart/anodizedos-tailscale.desktop >> $T/DEBIAN/conffiles
cat > $T/DEBIAN/control <<C
Package: anodizedos-tailscale
Version: $V
Architecture: ppc64
Maintainer: AnodizedOS <anodizedos@proton.me>
Bugs: https://github.com/firehawk-86/anodizedos/issues
Installed-Size: $(du -sk $T/usr | cut -f1)
Section: net
Priority: optional
Depends: libc6 (>= 2.38), libgtk-3-0t64, libjson-glib-1.0-0, libxfce4panel-2.0-4, xfce4-panel, libqrencode4, python3-gi, gir1.2-gtk-3.0, xfconf, polkitd, init-system-helpers, ca-certificates
Provides: tailscale
Conflicts: tailscale
Replaces: tailscale
Homepage: https://tailscale.com
Description: your own computers connected, wherever they are
 Tailscale with an icon in the bar: other computers and phones, sending files
 and the internet of another computer. Built for the Power Mac G5. Not an
 official build of Tailscale Inc.
C
F=/ts/uit/pakket/anodizedos-tailscale_${V}_ppc64.deb; dpkg-deb --root-owner-group -Zxz -b $T $F >/dev/null; ls -la $F; dpkg-deb -c $F | cut -c1-11,24-'
