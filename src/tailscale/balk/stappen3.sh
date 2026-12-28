sed '/^X=/,$d' /ts/balk/stappen.sh > /tmp/a.sh; . /tmp/a.sh; X=${BX:-817}
klik $X 13 1; klik 740 ${KY:-121} 2.5; U=$(ts status | grep -oE "http://[^ ]*auth[^ ]*" | head -1); python3 -c "import urllib.request,sys;print(urllib.request.urlopen(sys.argv[1]).read())" "$U"; sleep 2.5
klik 863 52 1.5; als 'xdotool mousemove 300 400'; sleep .5; foto 11-uit; echo "off: $(ts status | head -1)"; klik 863 52 2; echo "on: $(ts status | head -1)"
klik 839 247 .5; foto 12-zeker; klik 839 247 2.5; foto 13-af; echo "after logging out: $(ts status | head -1)"
pkill -x tailscaled -u 0 -n; pkill -f 'tailscaled --tun=userspace-networking --no-logs-no-support$'; sleep 1.5; foto 14-geendienst; echo "service gone, bar: $(pgrep -c xfce4-panel)"
