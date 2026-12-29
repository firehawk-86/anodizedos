#!/bin/bash
# inlogscherm.sh NAME: in the emulated Mac pwr-NAME at its login screen: the screen goes off by itself (60 s here instead of ten minutes), a key brings it back, and after logging in nothing switches it off any more. Puts our three files in the Mac first.
cd "$(dirname "$0")/.."; export VU=$(cut -d: -f1 tests/testaccount) VM=$1; W=$(cut -d: -f2- tests/testaccount); f=0
w() { timeout 25 tests/vssh "sudo -S -p '' sh -c '$1'" <<< "$W" 2>/dev/null; }; q() { w 'DISPLAY=:0 XAUTHORITY=$(ls /var/run/lightdm/root/:0) xset q' | grep -E "Standby|DPMS is|Monitor is" | xargs; }
goed() { if [[ $2 == $3 ]]; then echo "  ok    $1: $2"; else echo "  WRONG $1: $2"; f=1; fi; }
if [ "$2" = klaar ]; then
  tar cf - -C overlay usr/local/sbin/anodizedos-inlog-scherm usr/local/sbin/anodizedos-inlog-kleur etc/lightdm/lightdm.conf.d/50-anodizedos.conf | timeout 25 tests/vssh 'cat > /tmp/inlog.tar'
  # the emulator has neither radeon nor nouveau: the script gets its way round for tests here
  w 'cd / && tar xf /tmp/inlog.tar --no-same-owner && mkdir -p /etc/anodizedos && echo 60 > /etc/anodizedos/inlog-scherm-uit && sed -i "s#^/usr/local/sbin/anodizedos-inlog-scherm uit#SAVER_UIT=1 &#" /usr/local/sbin/anodizedos-inlog-kleur && systemctl restart lightdm && echo restarted'; exit
fi
case $2 in
aan) goed "at the login screen" "$(q)" "*Off: 60*DPMS is Enabled*Monitor is On*";;
uit) goed "a minute later" "$(q)" "*Monitor is Off*";;
toets) podman exec $VM sh -c 'echo "sendkey shift" | socat - unix-connect:/work/tests/run/mon-'$VM >/dev/null 2>&1; sleep 2; goed "after a key" "$(q)" "*Monitor is On*";;
binnen) goed "logged in" "$(q)" "*Off: 0*DPMS is Disabled*"; goed "session" "$(timeout 20 tests/vssh 'pgrep -c xfce4-session' 2>/dev/null)" "[1-9]*";;
esac; exit $f
