#!/usr/bin/python3 -I
"""startspoor.py [TRACEFILE] [FROM TO]: time line of a start with the menu line "Time the loading and the start" (kernel events of processes and the disk).
Run as root on the machine itself (reads /sys/kernel/tracing/trace), or give a saved copy. Per half second: MB from the stick and which programs began; then the longest lives of short programs."""
import re, sys
a = sys.argv[1:]; f = a.pop(0) if a and not a[0].replace('.', '').isdigit() else '/sys/kernel/tracing/trace'; t0, t1 = (map(float, a) if a else (0, 90))
P = re.compile(r'^\s*(.+?)-(\d+)\s+\[(\d+)\]\s+\S+\s+([\d.]+): (\w+): (.*)'); B = {}; mb = {}; born = {}; name = {}; life = []; n = 0; last = 0
for l in open(f, errors='replace'):
    m = P.match(l)
    if not m: continue
    n += 1; c, p, cpu, t, e, r = m.groups(); t = float(t); last = t; k = int(t * 2)
    if e == 'block_rq_complete':
        x = re.search(r'\+ (\d+)', r); d = r.split()[0]
        if x: mb[k] = mb.get(k, 0) + int(x[1]) / 2048
    elif e == 'sched_process_fork':
        x = re.search(r'child_pid=(\d+)', r); born[x[1]] = t
    elif e == 'sched_process_exec':
        x = re.search(r'filename=(\S+)', r)[1]; name[p] = x; born.setdefault(p, t); B.setdefault(k, []).append((t, x, p))
    elif e == 'sched_process_exit' and p in name:
        life.append((t - born[p], born[p], name[p])); name.pop(p)
print(n, 'events, last at %.1f s' % last)
for k in range(int(t0 * 2), int(min(t1, last) * 2) + 1):
    if k in B or mb.get(k, 0) > .05: print('%5.1f %5.1f MB  %s' % (k / 2, mb.get(k, 0), ' '.join('%s@%.2f' % (x.split('/')[-1], t) for t, x, _ in B.get(k, []))))
print('\nshort programs that took longest:'); [print('%6.2f s from %6.2f  %s' % x) for x in sorted((x for x in life if t0 <= x[1] <= t1), reverse=True)[:25]]
