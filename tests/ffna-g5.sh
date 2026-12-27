#!/bin/bash
# ffna-g5.sh PROFILE FIREFOX [SECONDS]: (on the G5) what Firefox is still doing after its window is there: processor time per second and per thread
while IFS= read -r -d '' e; do export "$e"; done < /proc/$(pgrep -x xfce4-panel | head -1)/environ; cd /tmp/kan; pgrep -x firefox >/dev/null && { echo "Firefox is open: not now"; exit; }
exec 2>/dev/null; $2 --no-remote --profile /tmp/kan/$1 about:blank >/dev/null 2>&1 & f=$!; python3 - $f ${3:-22} <<'P'
import os, sys, time
root, n = int(sys.argv[1]), int(sys.argv[2]); old, tot, s = {}, {}, time.time()
def kids(p):
    r = [p]
    for t in os.listdir(f'/proc/{p}/task'):
        for k in open(f'/proc/{p}/task/{t}/children').read().split(): r += kids(k)
    return r
for i in range(n):
    time.sleep(max(0, s + i + 1 - time.time())); row = {}
    for p in kids(root):
        try:
            for t in os.listdir(f'/proc/{p}/task'):
                a = open(f'/proc/{p}/task/{t}/stat').read(); nm = a[a.index('(') + 1:a.rindex(')')]; b = a[a.rindex(')') + 2:].split(); c = int(b[11]) + int(b[12]); d = c - old.get((p, t), 0); old[p, t] = c
                if d: k = ('main ' if str(p) == str(root) else open(f'/proc/{p}/comm').read().strip() + ' ') + nm; row[k] = row.get(k, 0) + d; tot[k] = tot.get(k, 0) + d
        except (OSError, ValueError): pass
    print('%2d s %4d%%  %s' % (i + 1, sum(row.values()), ', '.join('%s %d' % (k, v) for k, v in sorted(row.items(), key=lambda x: -x[1])[:4])))
print('total', ', '.join('%s %.1f s' % (k, v / 100) for k, v in sorted(tot.items(), key=lambda x: -x[1])[:14]))
P
wmctrl -lp | awk -v p=$f '$3==p{print $1}' | xargs -r -n1 wmctrl -ic; sleep 2; kill $f
