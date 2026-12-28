# the item in the bar: taken out, put back at login (once), kept out by who removed it, and the menu item
ids() { als 'xfconf-query -c xfce4-panel -p /panels/panel-1/plugin-ids' | tail -n +3 | tr '\n' ' '; als 'xfconf-query -c xfce4-panel -lv -p /plugins' | grep -c anodtailscale; }
cp /ts/pakket/autostart.desktop /tmp/auto.desktop; chmod 644 /tmp/auto.desktop; echo "start: $(ids)"; /usr/lib/anodizedos/tailscale-balk allen weg; sleep 2; echo "taken out by root for all: $(ids) bars: $(pgrep -c xfce4-panel)"
als 'gio launch /tmp/auto.desktop'; sleep 11; echo "after login: $(ids)"; als 'xfconf-query -c xfce4-panel -p /panels/panel-1/plugin-ids -a -t int -s 3 -t int -s 8; xfce4-panel -r'; sleep 2; als 'time gio launch /tmp/auto.desktop' 2>&1 | grep real; sleep 9; echo "removed by hand, next login: $(ids)"
als '/usr/lib/anodizedos/tailscale-balk toon' & sleep 8; foto menu; echo "menu item: $(ids)"
