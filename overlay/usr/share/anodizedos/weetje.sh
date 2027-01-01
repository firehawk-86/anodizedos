#!/bin/sh
# weetje.sh leeftijd|mac|koeling|team : what fastfetch cannot tell itself (OS age, model year, Cooling, the figures of team.sh); prints nothing when it does not know. Only reads.
# bash.sh reads this file and calls __ao_weetje itself, the answer is in R: no program per line (that took 5 times as long). So: plain sh, nothing started but stat
__ao_weetje() {
 R=; case $1 in
 vechter|maat)   # for the greeting: one line each, the name in the colour of the team and its sentence (that one not in a narrow window, __ao_smal)
  command -v __ao_team >/dev/null || . /usr/share/anodizedos/team.sh; __ao_team; [ -n "$TN" ] || return; __ao_b=${TZ%%. *}; __ao_b=${__ao_b%.}; __ao_u="{#1;90}"
  if [ $1 = vechter ]; then R=$TN; else [ -n "$TM" ] || return; R=$TM; __ao_b=${TZ#*. }; __ao_b=${__ao_b%.}; case $TK in 9*|x*) __ao_u="{#1;31}";; *) __ao_u="{#1;32}";; esac; fi
  while [ ${#R} -lt ${#TN} ] || [ ${#R} -lt ${#TM} ]; do R="$R "; done; R="$__ao_u$R{#}"; [ -n "$__ao_smal" ] || R="$R  $__ao_b";;
 team)       # the two figures of this Mac, without the name of the card: that one is in the list already
  command -v __ao_team >/dev/null || . /usr/share/anodizedos/team.sh; __ao_team; R="$TN${TD:+ + $TD}";;
 leeftijd)   # since the file system of / was made; not on the live stick
  [ -d /run/live ] && return; __ao_b=$(stat -c %W / 2>/dev/null); [ "${__ao_b:-0}" -gt 0 ] || return; __ao_nu %s; __ao_b=$(((R - __ao_b) / 86400))
  if [ $__ao_b -lt 1 ]; then R="installed today"; elif [ $__ao_b = 1 ]; then R="1 day"; elif [ $__ao_b -lt 730 ]; then R="$__ao_b days"; else R="$((__ao_b / 365)) years, $((__ao_b % 365)) days"; fi;;
 mac)        # when Apple brought out this model
  set -- "$MODEL"; [ -n "$1" ] || { [ -r /proc/device-tree/model ] && if [ -n "$BASH_VERSION" ]; then read -r __ao_b < /proc/device-tree/model; else __ao_b=$(tr -d '\0' < /proc/device-tree/model); fi; set -- "$__ao_b"; }
  case $1 in PowerMac7,2) set -- 2003 6;; RackMac3,1) set -- 2004 1;; PowerMac7,3) set -- 2004 6;; PowerMac8,1) set -- 2004 8;; PowerMac9,1) set -- 2004 10;; PowerMac8,2) set -- 2005 5;; PowerMac11,2|PowerMac12,1) set -- 2005 10;; *) return;; esac
  __ao_nu '%Y %m'; __ao_b=${R#* }; __ao_b=$((${R% *} - $1 - (${__ao_b#0} < $2))); R=$1; [ $__ao_b -lt 0 ] || R="$1, $__ao_b years old";;   # a clock before that month is wrong (empty battery): only the year
 koeling)    # hottest processor and the fans, from the fan control of the G5 (windfarm; cpu-diode-temp on the G5s of 2003 and 2004)
  set -- ${WF:-/sys/devices/platform/windfarm*} 0 0 99999 0   # folder, temperature, number of fans, slowest, fastest
  for __ao_b in "$1"/cpu-temp* "$1"/cpu-diode-temp*; do { read -r R < "$__ao_b"; } 2>/dev/null || continue; R=${R%.*}; [ "$R" -gt $2 ] 2>/dev/null && set -- "$1" $R 0 99999 0; done
  for __ao_b in "$1"/*fan*; do { read -r R __ao_u < "$__ao_b"; } 2>/dev/null || continue; [ "$__ao_u" = RPM ] && [ "$R" -gt 0 ] 2>/dev/null || continue; set -- "$1" $2 $(($3 + 1)) $((R < $4 ? R : $4)) $((R > $5 ? R : $5)); done
  R=; [ $2 -gt 0 ] || return; R="$2 °C"; [ $3 = 0 ] && return; set -- "$1" $2 $3 $((($4 + 5) / 10 * 10)) $((($5 + 5) / 10 * 10)); R="$R, $3 fans at $4"; [ $4 = $5 ] || R="$R to $5"; R="$R rpm";;
 esac
}
__ao_nu() { if [ -n "$BASH_VERSION" ]; then printf -v R "%($1)T" -1; else R=$(date "+$1"); fi; }
case $0 in *weetje.sh) [ "$1" = -c ] && shift; __ao_weetje "$1"; [ -z "$R" ] || echo "$R";; esac   # fastfetch calls it as a shell: weetje.sh -c mac
