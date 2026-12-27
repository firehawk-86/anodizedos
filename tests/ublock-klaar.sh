#!/bin/bash
# ublock-klaar.sh: let uBlock process its lists once in the emulated G5 (minutes without a JIT) and keep the result as the start profile for new users
cd ~/Work/poweros; tests/vssh 'sudo tee /etc/firefox/policies/policies.json >/dev/null' < overlay/etc/firefox/policies/policies.json
tests/vssh 'cat > /tmp/warm.sh; nohup setsid bash /tmp/warm.sh > /tmp/warm.log 2>&1 < /dev/null &' <<'V'
P=/tmp/warm; rm -rf $P; mkdir $P; s=$SECONDS; firefox --headless --profile $P about:blank & F=$!
w() { ps -eo pid,args | grep '[f]irefox.*contentproc' | while read p a; do [ "$(cat /proc/$p/comm 2>/dev/null)" = WebExtensions ] && cut -d' ' -f14 /proc/$p/stat; done | head -1; }
q=0; o=0; while [ $((SECONDS-s)) -lt 900 ]; do sleep 5; n=$(w); n=${n:-0}; [ $n -gt 3000 ] && [ $((n-o)) -lt 60 ] && q=$((q+5)) || q=0; o=$n; [ $q -ge 75 ] && break; done
echo "idle after $((SECONDS-s)) s, $((o/100)) s of CPU"; kill -TERM $F; wait $F; du -sh $P/storage; echo READY
V
