# wifi-nagebootst.sh: as root in an emulator: two imitated wireless cards (mac80211_hwsim), one is the station, the other joins with a password. 2027-01-01: WPA2 right password good, wrong one refused; a station with WPA3 only did not start.
export LC_ALL=C; modprobe mac80211_hwsim radios=2 || exit 1; sleep 3; rfkill unblock wifi 2>/dev/null; D=($(nmcli -t -f DEVICE,TYPE device | sed -n 's/:wifi$//p')); echo "cards: ${D[*]}"
p() { # name key-mgmt
  nmcli -w 10 con add type wifi ifname ${D[0]} con-name ap-$1 autoconnect no ssid "Test $1" 802-11-wireless.mode ap 802-11-wireless.band bg 802-11-wireless.channel 6 wifi-sec.key-mgmt $2 wifi-sec.psk "Proef-wachtw00rd" ${3:+wifi-sec.pmf $3} ipv4.method disabled ipv6.method disabled >/dev/null
  nmcli -w 15 con up ap-$1 >/dev/null 2>&1 && echo "$1: station is up" || echo "$1: station FAILED"
  sleep 2; nmcli -w 10 device wifi rescan ifname ${D[1]} 2>/dev/null; sleep 3
  nmcli -w 10 con add type wifi ifname ${D[1]} con-name sta-$1 autoconnect no ssid "Test $1" wifi-sec.key-mgmt $2 wifi-sec.psk "$4" ipv4.method disabled ipv6.method disabled >/dev/null
  echo "$1, $5: $(nmcli -w 20 con up sta-$1 2>&1 | tail -1 | cut -c1-90)"; nmcli con delete sta-$1 ap-$1 >/dev/null; }
p wpa2 wpa-psk "" "Proef-wachtw00rd" "right password"
p wpa3 sae "" "Proef-wachtw00rd" "right password"
p wrong wpa-psk "" "verkeerd-wachtwoord" "wrong password"
