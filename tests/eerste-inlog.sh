# eerste-inlog.sh VM: log in as if for the first time (bar settings gone), then midden.py
cd ~/Work/poweros; export VM=$1 VU=$(cut -d: -f1 tests/testaccount); W=$(cut -d: -f2 tests/testaccount)
echo "$W" | tests/vssh 'sudo -S -p "" sh -c "systemctl stop lightdm; sleep 1; pkill -u tester xfconfd; rm -f /home/tester/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml /home/tester/.config/anodizedos/balk-18 /home/tester/.config/anodizedos/bel-27; systemctl start lightdm"' >/dev/null 2>&1
timeout 40 tests/vssh 'until pgrep -f lightdm-gtk-greeter >/dev/null; do sleep 1; done; sleep 9'; bash tests/typ.sh $VM password ret >/dev/null 2>&1
timeout 60 tests/vssh 'export DISPLAY=:0; until [ "$(pgrep -u tester -fc wrapper-2.0)" -ge 4 ]; do sleep 1; done; python3 -' < tests/midden.py || echo "no bar"
