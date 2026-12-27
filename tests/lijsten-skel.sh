#!/bin/bash
# lijsten-skel.sh: take the finished lists of dangerous sites and trackers from the emulator (/tmp/lwarm, made by lijsten-af.sh) into the start profile for every new user.
# Without them Firefox fetches and builds them again for every new user = every live start. All protection stays on and the normal update schedule stays; an update then only brings the differences.
# Mozilla's own lists go in the public overlay; Google's in overlay-prive only, because it is not certain that they may be passed on to others (a public system fetches them itself, once).
# No update times go along: Firefox then asks for the differences at its usual moment, 3 to 63 s after the start.
set -e; cd ~/Work/poweros; export VM=${VM:-pwr-kaart}; N=etc/skel/.cache/mozilla/firefox/poweros.default/safebrowsing
tests/vssh 'tail -1 /tmp/lwarm.log' | grep -q READY || { echo "not ready yet"; exit 1; }
rm -rf overlay/etc/skel/.cache overlay-prive/etc/skel/.cache; mkdir -p overlay/$N overlay-prive/$N; tests/vssh 'cd /tmp/lwarm/safebrowsing; tar cf - *.sbstore *.vlpset' | tar xf - -C overlay/$N; tests/vssh 'cd /tmp/lwarm/safebrowsing; tar cf - google4' | tar xf - -C overlay-prive/$N
for o in overlay overlay-prive; do find $o/etc/skel/.cache -type d -exec chmod 700 {} +; find $o/etc/skel/.cache -type f -exec chmod 600 {} +; done
[ $(ls overlay-prive/$N/google4/*.metadata | wc -l) = 5 ] && [ $(ls overlay/$N/*.sbstore | wc -l) -ge 15 ] && [ $(ls overlay/$N/*.sbstore | wc -l) = $(ls overlay/$N/*.vlpset | wc -l) ] || { echo "INCOMPLETE"; exit 1; }
python3 -I tests/lijsten-crc.py overlay/etc/skel/.cache overlay-prive/etc/skel/.cache
echo "Mozilla $(du -sk --apparent-size overlay/$N | cut -f1) KB, Google $(du -sk --apparent-size overlay-prive/$N | cut -f1) KB"; date +%F > build/lijsten.datum
