#!/bin/bash
# aan.sh: log the test system out and in again in the invented network, without the window
cd "$(dirname "$0")/.."; export VM=ats-gui VU=$(cut -d: -f1 ~/Work/poweros/tests/testaccount); S=~/Work/poweros/tests/vssh
timeout 25 $S 'timeout 8 tailscale logout; (timeout 60 tailscale up --login-server=http://10.9.9.1:18080 --operator=$(id -un) > /tmp/up.log 2>&1 &); for i in $(seq 40); do grep -q auth/ /tmp/up.log && break; sleep .3; done; grep -o "http.*auth.*" /tmp/up.log' | tail -1 > uit/vol/adres; podman exec ats-gui python3 -c "import urllib.request;print(urllib.request.urlopen(open('/ts/uit/vol/adres').read().strip()).read())"; sleep 5
