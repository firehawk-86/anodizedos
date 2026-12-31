#!/bin/bash
# firewall-vm.sh VM   the command anodizedos-firewall in a running emulator with an installed system: open and close ports, wrong input, a mistake in a rule of your own, and starting with that mistake. Reads the two parts below as root there; leaves the firewall on, without own ports.
cd "$(dirname "$0")/.."; P=$HOME/Work/poweros; export VM=$1 VU=$(cut -d: -f1 $P/tests/testaccount); W=$(cut -d: -f2- $P/tests/testaccount)
$P/tests/vssh 'cat > /tmp/p.sh' <<'P'
F=/usr/local/sbin/anodizedos-firewall; z() { echo "> $*"; "$@" 2>&1; echo "  code $?"; }
r() { nft list chain inet anodizedos in 2>/dev/null | grep -c "dport 8080 accept"; }
z $F status; z $F allow 8080; echo "  rule in use: $(r)"; z $F allow 8080/udp; echo "  rules in use: $(r)"; ls /etc/anodizedos/firewall.d | tr '\n' ' '; echo; z $F block 8080; z $F block 8080/udp; echo "  rules in use: $(r)"; z $F block 8080
for p in 0 65536 abc "80;reboot" 8080/sctp "" ../../x 080 "1 2"; do echo "> allow '$p': $($F allow "$p" 2>&1 | cut -c1-50)"; done; ls /etc/anodizedos/firewall.d | tr '\n' ' '; echo
z $F allow 8083; echo "nonsense here" > /etc/anodizedos/firewall.d/fout.nft; z $F allow 8081; echo "  (block with a mistake elsewhere: has to say still open, code 1)"; z $F block 8083; ls /etc/anodizedos/firewall.d | tr '\n' ' '; echo; echo "  still on: $($F status)"; rm /etc/anodizedos/firewall.d/fout.nft
z $F off; z $F allow 8082; z $F stand; z $F on; nft list chain inet anodizedos in | grep -c "dport 8082 accept"; z $F block 8082; z $F status
echo "=== starting"; a() { echo "$1: $(systemctl is-active anodizedos-firewall), rules $(nft list chain inet anodizedos in 2>/dev/null | grep -cE "accept|reject|drop")"; }
systemctl restart anodizedos-firewall; a "good rules"; anodizedos-firewall allow 8080 >/dev/null; systemctl restart anodizedos-firewall; a "with an own port"
echo "nonsense here" > /etc/anodizedos/firewall.d/fout.nft; systemctl restart anodizedos-firewall; a "with a mistake"; echo "  port 8080 opened with allow, in use: $(r) (want 1); mark for the window: $(ls /run/anodizedos-firewall-fout 2>&1)"; journalctl -u anodizedos-firewall -n 4 --no-pager -o cat | cut -c1-110
rm /etc/anodizedos/firewall.d/fout.nft; anodizedos-firewall block 8080; systemctl restart anodizedos-firewall; a "good again"
P
echo "$W" | $P/tests/vssh "sudo -S -p '' sh /tmp/p.sh"
