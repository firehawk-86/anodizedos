#!/bin/bash
# firewallproef.sh: two made-up computers in a closed network on the PC (no root needed, nothing outside is touched): does our firewall let in the answers to "who is there" (Windows computers, NAS, media servers)
# and nothing else? The last line is the counter-test: the same packet without the firewall has to get in.
[ "$1" = binnen ] || exec timeout 50 unshare -Urnm bash "$(realpath "$0")" binnen "$(dirname "$(realpath "$0")")/../overlay/usr/share/anodizedos/firewall.nft"; shift
mount -t tmpfs none /run; mkdir -p /run/netns; ip link set lo up; ip netns add ander; ip link add m0 type veth peer name a0 netns ander; ip addr add 10.9.0.1/24 dev m0; ip link set m0 up; ip route add 224.0.0.0/4 dev m0
ip netns exec ander sh -c 'ip link set lo up; ip addr add 10.9.0.2/24 dev a0; ip link set a0 up; ip route add 224.0.0.0/4 dev a0'; sleep 2.5
cat > /run/ander.py <<'P'
import socket,struct,select,time
def m(g,p):
    s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); s.bind(("",p)); s.setsockopt(socket.IPPROTO_IP,socket.IP_ADD_MEMBERSHIP,struct.pack("4s4s",socket.inet_aton(g),socket.inet_aton("10.9.0.2"))); return s
w=m("239.255.255.250",3702); u=m("239.255.255.250",1900); p=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); p.bind(("",161)); e=time.time()+35
while time.time()<e:
    for s in select.select([w,u,p],[],[],1)[0]: d,a=s.recvfrom(2000); s.sendto(b"here I am",a)
P
cat > /run/vraag.py <<'P'
import socket,sys
for n,p in (("WS-Discovery (Windows, NAS)",3702),("SSDP (media servers)",1900)):
    s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.settimeout(1.5); s.setsockopt(socket.IPPROTO_IP,socket.IP_MULTICAST_IF,socket.inet_aton("10.9.0.1")); s.sendto(b"who is there",("239.255.255.250",p))
    try: print("  ",n,"answer:",s.recvfrom(2000)[0].decode())
    except OSError as e: print("  ",n,"NO ANSWER")
s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.settimeout(1.5); s.setsockopt(socket.SOL_SOCKET,socket.SO_BROADCAST,1); s.sendto(b"who is there",("10.9.0.255",161))
try: print("   SNMP (printers) answer:",s.recvfrom(2000)[0].decode())
except OSError as e: print("   SNMP (printers) NO ANSWER")
h=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); h.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
P
ip netns exec ander python3 -I /run/ander.py & sleep .6; echo "without firewall"; python3 -I /run/vraag.py
mkdir -p /run/d; sed "s#/etc/anodizedos/firewall.d/#/run/d/#" $1 > /run/f.nft; nft -f /run/f.nft && echo "with firewall: $1"; python3 -I /run/vraag.py
python3 -I -c "
import socket,threading,time
s=socket.socket(); s.setsockopt(1,2,1); s.bind(('',8080)); s.listen(); time.sleep(4)" & u=$!; sleep .3; ip netns exec ander python3 -I -c "
import socket
s=socket.socket(); s.settimeout(1.5)
try: s.connect(('10.9.0.1',8080)); print('   port 8080 from outside: OPEN')
except OSError as e: print('   port 8080 from outside: refused')"
kill %1; sleep .3
o() { python3 -I -c "
import socket
s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.bind(('',45000)); s.settimeout(1.5)
try: s.recvfrom(99); print('   $1: GETS IN')
except OSError: print('   $1: stopped')" & l=$!; sleep .3; ip netns exec ander python3 -I -c "
import socket
s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.bind(('10.9.0.2',3702)); s.sendto(b'unasked',('10.9.0.1',45000)); print('   (sent)')"; wait $l; }
o "unasked packet from port 3702, with firewall"; nft delete table inet anodizedos; o "the same without firewall"
kill $u 2>/dev/null
