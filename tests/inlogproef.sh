# in the emulator, as root: what does anodizedos-inlog-kleur write? USER is the test account
U=$1; H=/home/$U; C=$H/.config/anodizedos; K=/etc/lightdm/lightdm-gtk-greeter.conf.d/kleur.conf; V=/var/lib/anodizedos; f=0; M=$(cat $C/uiterlijk); [ "$M" = auto ] && M=donker
D=/usr/share/backgrounds/anodizedos-$M.jpg
cp -a $C /root/bewaar.$$
proef() { s=$(date +%s%N); sh /usr/local/sbin/anodizedos-inlog-kleur; e=$(( ($(date +%s%N)-s)/1000000 )); w=$(sed -n 's/^background=//p' $K); if [ "$w" = "$2" ] && [ $(wc -l < $K) = 5 ]; then echo "good  $1 (${e} ms)"; else echo "WRONG $1: $w"; f=1; fi; }
zet() { su $U -s /bin/sh -c "printf '%b' '$1' > $C/achtergrond-$M"; }
rm -f $C/achtergrond-$M; proef "nothing chosen" $D
zet '/usr/share/backgrounds/anodizedos/Kanagawa.jpg\n'; proef "one of ours" /usr/share/backgrounds/anodizedos/Kanagawa.jpg
zet '/usr/share/backgrounds/anodizedos/Weg.jpg\n'; proef "ours, but gone" $D
zet '/usr/share/../../etc/shadow\n'; proef "a way out with .." $D
zet '/usr/share/backgrounds/x\n[greeter]\nscreensaver-timeout=9\n'; proef "extra lines" $D
su $U -s /bin/sh -c "mkdir -p '$H/Mijn foto’s'; cp /usr/share/backgrounds/anodizedos/Nokken.jpg '$H/Mijn foto’s/een plaatje.jpg'"
zet "$H/Mijn foto’s/een plaatje.jpg\n"; proef "own picture, new" $V/inlog.jpg; a=$(stat -c %Y.%i $V/inlog.jpg); proef "own picture, again" $V/inlog.jpg; [ "$a" = "$(stat -c %Y.%i $V/inlog.jpg)" ] && echo "good  not copied twice" || { echo "WRONG copied twice"; f=1; }
ls -l $V/inlog.jpg; file -b $V/inlog.jpg | cut -c1-120
zet '/etc/shadow\n'; proef "a file the user may not read" $D
su $U -s /bin/sh -c "ln -sfn /etc/shadow $H/list.jpg"; zet "$H/list.jpg\n"; proef "a link to such a file" $D
zet '/etc/passwd\n'; proef "no picture" $D
su $U -s /bin/sh -c "rm -f $C/achtergrond-$M; mkfifo $C/achtergrond-$M"; proef "a pipe that never answers" $D
rm -f $C/achtergrond-$M $H/list.jpg; grep -c root: $V/inlog.jpg $V/inlog.nieuw 2>/dev/null; cp -a /root/bewaar.$$/. $C/; rm -rf /root/bewaar.$$
[ $f = 0 ] && echo "ALL GOOD" || echo "NOT good"
