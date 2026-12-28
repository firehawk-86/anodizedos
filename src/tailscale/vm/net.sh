#!/bin/bash
# net.sh, in container ats-gui: start the invented network again, with nothing left of the last one
for p in $(pgrep -f '^/ts/uit/pc/(net.test|tailscaled)'); do kill -9 $p; done; sleep .5; [ -e /ts/uit/pc/net2.test ] && mv /ts/uit/pc/net2.test /ts/uit/pc/net.test; rm -rf /ts/uit/vol/net; mkdir -p /ts/uit/vol/net
D=/ts/uit/vol/net NET_IP=10.9.9.1 W=/ts setsid /ts/uit/pc/net.test -test.run TestNet -test.v -test.timeout 5h > /ts/uit/vol/net.log 2>&1 &
for i in $(seq 80); do [ -e /ts/uit/vol/net/klaar ] && { echo "network ready"; exit; }; sleep .3; done; tail -3 /ts/uit/vol/net.log
