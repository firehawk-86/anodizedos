#!/bin/bash
# kijkproef.sh: only updates that really matter get the red mark. Run: podman run --rm -v $PWD:/work:ro localhost/poweros-build bash /work/tests/kijkproef.sh
# updates-kijk with a pretended apt: important only when the installed version is OLDER than the marked one
mkdir -p /n /var/lib/anodizedos; cat > /n/apt-get <<'X'
#!/bin/sh
case "$*" in *upgrade*) echo "Inst libxi6 [$OUD] (2:1.8.4-1+poweros2 AnodizedOS [ppc64])"; echo "Inst libstdc++6 [15.1] (15.2 x [ppc64])"; echo "Inst nieuw (1.0 x [ppc64])";; esac
X
cat > /n/apt-cache <<'X'
#!/bin/sh
printf 'Package: libxi6\nVersion: 2:1.8.4-1+poweros2\nAnodized-Urgent: 2:1.8.4-1+poweros1\nAnodized-Urgent-En: drag\nAnodized-Urgent-Nl: sleep\n\nPackage: libstdc++6\nVersion: 15.2\n'; [ -z "$PLUS" ] || printf 'Anodized-Urgent: 15.2\nAnodized-Urgent-En: leak\n'; printf '\nPackage: nieuw\nVersion: 1.0\nAnodized-Urgent: 1.0\nAnodized-Urgent-En: new\n\n'
X
chmod +x /n/*; export PATH=/n:$PATH
for g in "2:1.8.4-1 " "2:1.8.4-1+poweros1 " "2:1.8.4-1+poweros1 ja"; do export OUD=${g% *} PLUS=${g#* }; rm -f /var/lib/anodizedos/*; sh /work/overlay/usr/lib/anodizedos/updates-kijk; echo "-- installed $OUD, libstdc++6 marked: ${PLUS:-no} (rc $?)"; cat -A /var/lib/anodizedos/updates; done
# the last round must have marked libstdc++6 and not libxi6, the first one libxi6
grep -qP '^libstdc\+\+6 .*\tleak\tleak$' /var/lib/anodizedos/updates && ! grep -qP '^libxi6.*\t' /var/lib/anodizedos/updates && echo "ok   marks" || { echo "FAIL marks"; exit 1; }
