#!/bin/bash
# dry run: would these packages install on top of the base system?
A=/tmp/a; mkdir -p $A/{state/lists/partial,cache/archives/partial,etc/apt.conf.d,etc/preferences.d,etc/sources.list.d,etc/trusted.gpg.d,dpkg}; tar xf /work/build/rootfs-base.tar -C /tmp ./var/lib/dpkg/status ./usr/share/keyrings; cp /tmp/var/lib/dpkg/status $A/dpkg/status; cp -r /tmp/usr/share/keyrings/* /usr/share/keyrings/ 2>/dev/null
cp /work/overlay/etc/apt/sources.list.d/anodizedos.sources $A/etc/sources.list.d/; cp /work/overlay/etc/apt/preferences.d/anodizedos $A/etc/preferences.d/
O="-o Dir::State=$A/state -o Dir::State::status=$A/dpkg/status -o Dir::Cache=$A/cache -o Dir::Etc=$A/etc -o APT::Architecture=ppc64 -o APT::Architectures=ppc64"
apt-get $O update -qq 2>&1 | tail -3; ok=""
for p in "$@"; do if apt-get $O -s install --no-install-recommends $ok $p >/tmp/o 2>&1 && ! grep -qE '^Remv' /tmp/o; then ok="$ok $p"; else echo "NIET $p: $(grep -E 'Depends|Remv|unable|E:' /tmp/o | head -2 | tr '\n' ' ' | cut -c1-200)"; fi; done
apt-get $O -s install --no-install-recommends $ok | grep -cE '^Inst'; apt-get $O --assume-no install --no-install-recommends $ok 2>&1 | grep -E 'Need to|After this|Download size|Space needed'; echo "OK$ok"; for p in thunderbird gimp; do apt-cache $O policy $p | sed -n 1,3p; done
