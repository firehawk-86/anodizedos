#!/bin/bash
# ublock-log.sh: uBlock's own report of its start with the ready-made profile (emulator): does it load the ready-made lists ("selfie") or make them again?
# KEEP=1 = go on with the profile that is there
cd ~/Work/poweros; export VM=${VM:-pwr-kaart}; [ -n "$KEEP" ] || tar cf - -C overlay/etc/skel .mozilla | timeout 25 tests/vssh 'for p in $(pgrep -x firefox); do kill $p; done; sleep 2; rm -rf /tmp/nh; mkdir /tmp/nh; tar xf - -C /tmp/nh'
timeout 20 tests/vssh 'cat > /tmp/ulog.sh; rm -f /tmp/ulog.txt; setsid nohup bash /tmp/ulog.sh > /tmp/ulog.part 2>&1 < /dev/null & sleep 1' <<'V'
export HOME=/tmp/nh; cd /tmp; [ -f /tmp/policies.org ] || cp /etc/firefox/policies/policies.json /tmp/policies.org
python3 -c "
import json; d=json.load(open('/tmp/policies.org')); d['policies']['3rdparty']['Extensions']['uBlock0@raymondhill.net']['advancedSettings'].append(['consoleLogLevel','info']); json.dump(d,open('/tmp/policies.log','w'))"
sudo cp /tmp/policies.log /etc/firefox/policies/policies.json
printf 'user_pref("devtools.console.stdout.content", true);\nuser_pref("devtools.console.stdout.chrome", true);\nuser_pref("browser.dom.window.dump.enabled", true);\nuser_pref("extensions.webextensions.remote", false);\n' > /tmp/nh/.mozilla/firefox/poweros.default/user.js
s=$(date +%s); setsid firefox --headless about:blank > /tmp/nh3.log 2>&1 &
for i in $(seq 60); do sleep 1; grep -qE 'Tab processing|All ready' /tmp/nh3.log && { sleep 5; break; }; done; echo "after $(($(date +%s)-s)) s:"; grep -aiE 'uBO|ublock|selfie|error' /tmp/nh3.log | cut -c1-170 | head -40; for p in $(pgrep -x firefox); do kill $p; done; sudo cp /tmp/policies.org /etc/firefox/policies/policies.json
mv /tmp/ulog.part /tmp/ulog.txt
V
for i in $(seq ${T:-9}); do sleep 6; timeout 6 tests/vssh 'cat /tmp/ulog.txt' 2>/dev/null | grep . && exit; done; echo 'not finished yet; later: tests/vssh cat /tmp/ulog.txt'
