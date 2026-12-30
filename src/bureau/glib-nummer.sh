#!/bin/bash
# glib-nummer.sh IN.deb OUT.deb (in the build container): give our GLib a version of its own. With Debian's own number apt put Debian's slower one over it at the first update.
# Eight packages want exactly Debian's number (= x), so ours says that it provides that too; a newer one from Debian still replaces it.
set -e; W=$(mktemp -d); dpkg-deb -R "$1" $W/p; C=$W/p/DEBIAN/control; V=$(sed -n 's/^Version: //p' $C); case $V in *+poweros*) echo "already $V"; exit 1;; esac
sed -i "s/^Version: .*/Version: $V+poweros${NR:-2}/; s/^Provides: /Provides: libglib2.0-0t64 (= $V), /" $C; grep -q "^Provides: libglib2.0-0t64 (= $V)" $C; dpkg-deb --root-owner-group -Zxz -b $W/p "$2" >/dev/null; dpkg-deb -W --showformat='${Package} ${Version}\n' "$2"; rm -rf $W
