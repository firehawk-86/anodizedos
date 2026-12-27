#!/bin/bash
# jitproef-pc.sh [VM] LISTS...: start jitproef.sh in the emulator and wait for the end; logs go to build/ff153jit/proef/
cd "$(dirname "$0")/../.."; export VM=$1; shift; tests/vssh 'cat > /tmp/pgo-w/jitproef.sh' < tests/pgo/jitproef.sh; tests/vssh "cd /tmp/pgo-w; (setsid nohup bash jitproef.sh $* < /dev/null > /dev/null 2>&1 &); sleep 1"
while podman container exists $VM; do sleep 20; timeout 15 tests/vssh 'tail -1 /tmp/pgo-w/jitproef.log' 2>/dev/null | grep -q "ALLES KLAAR" && break; done; mkdir -p build/ff153jit/proef; timeout 40 tests/vssh 'cd /tmp/pgo-w; tar cf - jitproef.log jit-*.log ff-*.log' | tar xf - -C build/ff153jit/proef; cat build/ff153jit/proef/jitproef.log
