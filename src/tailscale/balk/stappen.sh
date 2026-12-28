start() { python3 - "$1" <<'P'
import socket,sys
b=sys.argv[1].encode(); s=socket.socket(socket.AF_UNIX); s.connect('/run/tailscale/tailscaled.sock'); s.sendall(b'POST /localapi/v0/start HTTP/1.0\r\nHost: local-tailscaled.sock\r\nContent-Length: %d\r\n\r\n'%len(b)+b); r=b''
while d:=s.recv(9999): r+=d
print(r.split(b'\r\n')[0].decode(), r[-160:].decode() if b' 20' not in r[:20] else '')
P
}
start '{"UpdatePrefs":{"ControlURL":"http://127.0.0.1:18080","Hostname":"power-mac-g5","CorpDNS":true,"NetfilterMode":2}}'
X=${BX:-817}; foto 1-balk; klik $X 13 1; foto 2-uit; klik 740 ${KY:-121} 2.5; foto 3-code
U=$(ts status | grep -oE "http://[^ ]*auth[^ ]*" | head -1); [ -n "$U" ] || { echo "no address"; ts status; grep -iE "login|auth|prefs|control" /tmp/ts.log | tail -12 | cut -c1-200; ls -la /tmp/pk* 2>/dev/null; return; }; echo "address to log in: $U"
python3 -c "import urllib.request,sys;print(urllib.request.urlopen(sys.argv[1]).read())" "$U"; sleep 3; foto 4-lijst
echo "telefoon macbook" > /net/uit; sleep 6; foto 5-weg; ts status
