#!/bin/bash
# ublock-skel.sh: take uBlock's finished lists from the emulator (/tmp/warm, made by ublock-klaar.sh) and turn them into the start profile for every new user (overlay/etc/skel/.mozilla).
# Only uBlock, its storage and the few settings that tie them together; no history, no ids, nothing personal.
set -e; cd ~/Work/poweros; export VM=${VM:-pwr-stick}; K=overlay/etc/skel/.mozilla/firefox; P=$K/poweros.default
tests/vssh 'tail -1 /tmp/warm.log' | grep -q READY || { echo "not ready yet"; exit 1; }
rm -rf overlay/etc/skel/.mozilla; mkdir -p $P/storage/default; tests/vssh 'cd /tmp/warm; tar cf - storage/default/moz-extension* extensions extension-preferences.json extension-settings.json storage/permanent/.metadata-v2 2>/dev/null || :; true' | tar xf - -C $P || :
# the newest data can still be in the -wal files (without them uBlock finds no ready-made lists and makes them again): merge them
python3 -I -c "import sqlite3,sys
for f in sys.argv[1:]:
 c=sqlite3.connect(f); c.execute('pragma wal_checkpoint(truncate)'); c.execute('pragma journal_mode=delete'); assert c.execute('pragma integrity_check').fetchone()==('ok',); print(f[-40:], c.execute('select count(*) from object_data').fetchone()[0], 'records'); c.close()" $(find $P/storage/default -name '*.sqlite'); find $P/storage/default -name '*-wal' -o -name '*-shm' | xargs -r rm -f
tests/vssh 'grep -E "\"(extensions.webextensions.uuids|extensions.webextensions.ExtensionStorageIDB.migrated.uBlock0@raymondhill.net|extensions.webextensions.ExtensionStorageIDB.enabled|extensions.ui.*uBlock.*|extensions.activeThemeID)\"" /tmp/warm/prefs.js' > $P/prefs.js
# Mozilla's public lists (revoked certificates, tracker lists, password rules: 9000 lines). Without them Firefox builds this 18 MB database for every new user = every live start, minutes of slow JavaScript.
D=storage/permanent/chrome; mkdir -p $P/$D/idb; tests/vssh "cd /tmp/warm; tar cf - $D/idb/3870112724rsegmnoittet-es.sqlite* $D/.metadata-v2 security_state 2>/dev/null; true" | tar xf - -C $P
python3 -I -c "import sqlite3,sys; c=sqlite3.connect(sys.argv[1]); c.execute('pragma wal_checkpoint(truncate)'); c.execute('pragma journal_mode=delete'); assert c.execute('pragma integrity_check').fetchone()==('ok',); print('lists:', c.execute('select count(*) from object_data').fetchone()[0])" $P/$D/idb/3870112724rsegmnoittet-es.sqlite; rm -f $P/$D/idb/*-wal $P/$D/idb/*-shm
tests/vssh 'grep -E "\"services\.settings\.(last_etag|last_update_seconds|[a-z-]+\.[a-z0-9-]+\.last_check)\"" /tmp/warm/prefs.js' >> $P/prefs.js
# 14 = add-ons that lie in the profile itself are on at once (default 15 switches them off, then uBlock does nothing)
echo 'user_pref("extensions.autoDisableScopes", 14);' >> $P/prefs.js
printf '[Profile0]\nName=default\nIsRelative=1\nPath=poweros.default\nDefault=1\n\n[General]\nStartWithLastProfile=1\nVersion=2\n\n[Install5D5C214BF757E3EC]\nDefault=poweros.default\nLocked=1\n' > $K/profiles.ini; printf '[5D5C214BF757E3EC]\nDefault=poweros.default\nLocked=1\n' > $K/installs.ini
# always the original, signed add-on (tests/ublock-stap.sh works with a changed copy)
cp build/ublock.xpi $P/extensions/uBlock0@raymondhill.net.xpi
chmod 700 overlay/etc/skel/.mozilla $K $P; cut -c1-150 $P/prefs.js; du -sh $P/*; find $P/storage -type f | sed 's/.*moz-extension/moz-extension/' | cut -c1-110 | head -12; grep -rlE 'home/|/tmp/warm' $P | head
