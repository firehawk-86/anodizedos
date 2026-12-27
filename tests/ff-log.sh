#!/bin/bash
# ff-log.sh URL (on the G5): wait until the owner has closed Firefox, then start it again on their screen with the messages of pages in /tmp/ff-console.log
export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000 RADEON_DEBUG=nocmask
for i in $(seq 1200); do pgrep -x firefox >/dev/null || break; sleep .5; done; sleep 1
echo 'user_pref("devtools.console.stdout.content", true);' > ~/.mozilla/firefox/poweros.default/user.js
exec /usr/bin/firefox "$1" > /tmp/ff-console.log 2>&1
