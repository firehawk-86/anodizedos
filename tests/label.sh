#!/bin/bash
# boot picker label "AnodizedOS" instead of "grub"
B=/work/overlay/usr/share/anodizedos/boot; which grub-render-label >/dev/null || (apt-get update -qq; apt-get install -y -qq --no-install-recommends grub-common) >/dev/null 2>&1
F=$(find / -name 'DejaVuSans.pf2' -o -name unicode.pf2 2>/dev/null | grep -v '^/work' | head -1); echo "font $F"; grub-render-label -f $F -t AnodizedOS -b white -c black -o $B/.disk_label; ls -la $B/.disk_label; sed -i 's/^grub 2\.14$/AnodizedOS 1.0/' $B/BootX; strings $B/BootX | sed -n 5,7p; cat $B/SystemVersion.plist
