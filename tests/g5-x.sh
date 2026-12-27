C=/etc/X11/xorg.conf.d/20-anodizedos-gpu.conf
printf 'Section "OutputClass"\n  Identifier "AnodizedOS radeon"\n  MatchDriver "radeon"\n  Driver "radeon"\n  Option "AccelMethod" "glamor"\n  Option "DRI3" "on"\n  Option "Monitor-S-video" "AnodizedOS no TV"\nEndSection\nSection "Monitor"\n  Identifier "AnodizedOS no TV"\n  Option "Ignore" "true"\nEndSection\n' > $C
echo radeon > /run/anodizedos-gpu; systemctl reset-failed lightdm; systemctl start lightdm; sleep 16
export DISPLAY=:0 XAUTHORITY=$(ls /home/power/.Xauthority /run/user/1000/.Xauthority 2>/dev/null | head -1)
runuser -u power -- env DISPLAY=:0 xrandr | grep -E 'connected|\*'; runuser -u power -- env DISPLAY=:0 glxinfo -B 2>&1 | grep -E 'renderer|Accelerated|version string|Video memory|rror'
grep -E '\(EE\)|glamor|Acceleration|DRI' /var/log/Xorg.0.log | cut -c1-120 | tail -14; pgrep -x xfwm4 plank | tr '\n' ' '; pgrep -ax plank
