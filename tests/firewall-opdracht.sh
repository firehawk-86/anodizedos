#!/bin/bash
# firewall-opdracht.sh [FOLDER WITH overlay]   the command anodizedos-firewall on the PC, in a closed network namespace with the real nft (no root needed, the firewall of the PC is not touched); systemctl is a stand-in that does what our unit says. Every line: ok or WRONG.
[ "$1" = binnen ] || exec timeout 50 unshare -Urnm bash "$(realpath "$0")" binnen "$(realpath "${1:-$(dirname "$0")/..}")"; O=$2/overlay
mount -t tmpfs none /run; mkdir -p /run/{b,d,x}; ip link set lo up; X=/run/x; D=/run/d; F=/run/b/fw; UN=$O/etc/systemd/system/anodizedos-firewall.service
v() { sed "s#/etc/anodizedos/firewall.d#$D#g; s#/usr/share/anodizedos/firewall.nft#$X/firewall.nft#g; s#/run/anodizedos-firewall-fout#$X/fout#g; s#^export PATH=#export PATH=/run/b:#" "$1"; }
v $O/usr/local/sbin/anodizedos-firewall > $F; v $O/usr/share/anodizedos/firewall.nft > $X/firewall.nft; chmod +x $F
cat > /run/b/systemctl <<S
#!/bin/bash
[ "\$1" = --quiet ] && shift; case \$1 in is-active) [ -e $X/aan ];; enable) touch $X/altijd;; disable) rm -f $X/altijd;; stop) rm -f $X/aan; nft delete table inet anodizedos;; reload) nft -f $X/firewall.nft 2>>$X/journaal;; restart|start) nft delete table inet anodizedos 2>/dev/null; $F load 2>>$X/journaal && touch $X/aan;; reload-or-restart) if [ -e $X/aan ]; then \$0 reload; else \$0 restart; fi;; esac
S
chmod +x /run/b/systemctl; G=0
regel() { nft list chain inet anodizedos in 2>/dev/null | grep -q "$1 accept"; }
t() { w=$1; shift; if "$@"; then echo "ok     $w"; else echo "WRONG  $w   [$U]"; G=1; fi; }
d() { U=$("$F" "$@" 2>&1); C=$?; }   # do a command, keep what it says and its code
open() { regel "tcp dport $1"; }; dicht() { ! regel "tcp dport $1"; }; fout() { [ $C != 0 ]; }; goed() { [ $C = 0 ]; }; zegt() { [[ "$U" == *"$1"* ]]; }; zwijgt() { [[ "$U" != *"$1"* ]]; }
schoon() { rm -f $D/* $X/fout; d on; }
schoon; t "on" goed; t "on: rules there" regel "tcp dport 22"
d allow 8080; t "allow opens" open 8080; d block 8080; t "block closes" dicht 8080; t "and says so" zegt "closed again"
echo "-- a mistake in another file, then block"; d allow 8080; echo "nonsense" > $D/mijn.nft; d block 8080; t "block does not say closed while it is open" bash -c "! nft list chain inet anodizedos in | grep -q 'dport 8080 accept' || [[ '${U//\'/}' != *'closed again'* ]]"; t "and has an error code" fout; rm $D/mijn.nft; d on; t "closed after the mistake is gone" dicht 8080
echo "-- a rule of your own opens the same port"; schoon; echo "tcp dport 8080 accept" > $D/mijn.nft; d allow 8080; d block 8080; t "block says that it is still open" zegt "still open"; t "and has an error code" fout
echo "-- block with the firewall off"; schoon; d allow 8080; d off; d block 8080; t "does not say closed" zwijgt "closed again"; t "says that the firewall is off" zegt "off"; t "code 0" goed
echo "-- allow twice, with a mistake in between"; schoon; d allow 8080; echo "nonsense" > $D/mijn.nft; d allow 8080; t "the port of before stays in its file" [ -s $D/port-8080-tcp.nft ]; d allow 8081; t "a new one is not kept" [ ! -e $D/port-8081-tcp.nft ]; t "and it says why" zegt "mistake"
echo "-- starting with that mistake"; systemctl() { /run/b/systemctl "$@"; }; systemctl restart; t "firewall is there" regel "tcp dport 22"; t "the port opened with allow stays open" open 8080; t "the window can see it" [ -e $X/fout ]; d status; t "status says on" zegt "on"; t "and names the mistake" zegt "mistake"
rm $D/mijn.nft; d on; t "after the repair the mark is gone" [ ! -e $X/fout ]
echo "-- a rule for a network that is not there yet"; schoon; d allow 8080; echo 'iif "wg0" accept' > $D/mijn.nft; systemctl restart; t "the port opened with allow stays open" open 8080
echo "-- a mistake in the small file itself"; schoon; echo "nonsense" > $D/port-1-tcp.nft; systemctl restart; t "still a firewall" regel "tcp dport 22"
echo "-- full disk"; schoon; mount -t tmpfs -o size=4k none $D; head -c 4096 /dev/zero > $D/vol; d allow 8088; t "allow does not say open" fout; t "no empty file left" [ ! -e $D/port-8088-tcp.nft ]; umount $D
echo "-- wrong input"; for p in 0 65536 abc "80;reboot" 8080/sctp "" ../../x 080 "1 2" 80/udp/udp; do d allow "$p"; [ $C = 2 ] || { echo "WRONG  allow '$p' [$U]"; G=1; }; done; t "nothing made" [ -z "$(ls $D)" ]
[ $G = 0 ] && echo "ALL GOOD" || echo "NOT GOOD"; exit $G
