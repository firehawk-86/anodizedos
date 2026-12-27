#!/bin/bash
# ublock-proef.sh: new user with the ready-made profile in the emulator: how much CPU does uBlock still need in the first 100 s?
cd ~/Work/poweros; export VM=${VM:-pwr-stick}; tar cf - -C overlay/etc/skel .mozilla | tests/vssh 'rm -rf /tmp/nh; mkdir /tmp/nh; tar xf - -C /tmp/nh'
timeout 200 tests/vssh 'bash -s' <<'V'
export HOME=/tmp/nh; cd; setsid firefox --headless about:blank >/tmp/nh.log 2>&1 & s=$SECONDS; o=
for i in $(seq 9); do sleep 11; p=$(pgrep -x WebExtensions | head -1); f=$(pgrep -x firefox | head -1); echo "$((SECONDS-s)) s: WebExtensions $(( $(cut -d' ' -f14 /proc/${p:-self}/stat)/100 )) s CPU, firefox $(( $(cut -d' ' -f14 /proc/$f/stat)/100 )) s CPU"; done
cat /tmp/nh/.mozilla/firefox/profiles.ini | grep Path; ls /tmp/nh/.mozilla/firefox; python3 -c "import json; [print('uBlock active:', a['active'], 'userDisabled:', a['userDisabled'], a['version']) for a in json.load(open('/tmp/nh/.mozilla/firefox/poweros.default/extensions.json'))['addons'] if 'uBlock' in a['id']]"; du -sh /tmp/nh/.mozilla/firefox/poweros.default/storage; pkill -f 'firefox --headless about:blank'
V
