#!/bin/bash
# installeer.sh [LOCALE]: install the running live system on the empty test disk without the window, report the steps
cd ~/Work/poweros; U=$(cut -d: -f1 tests/testaccount); D=$(tests/vssh "lsblk -dbnpo NAME,SIZE,TYPE | awk '\$3==\"disk\" && \$2>20000000000 && \$2<22000000000{print \$1}'"); [ -n "$D" ] || { echo "no test disk"; exit 1; }
s=$SECONDS; cut -d: -f2 tests/testaccount | tr -d '\n' | tests/vssh "sudo env PATH=/usr/sbin:/usr/bin:/sbin:/bin:/root/bin /usr/local/sbin/anodizedos-install --disk $D --user $U --fullname 'Test User' --host powermac --lang ${1:-en_US.UTF-8} --look ${LOOK:-donker} --ssh --password-stdin --yes" 2>&1 | tail -12; echo "install: ${PIPESTATUS[0]} after $((SECONDS-s)) s"
