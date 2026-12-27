# what each thread of the game waits for: 4 s of looking every 2 ms
import os, time, collections, subprocess
p = subprocess.run(["pgrep", "-x", "dhewm3"], capture_output=True, text=True).stdout.split()[0]; T = {}
for t in os.listdir(f"/proc/{p}/task"):
    n = open(f"/proc/{p}/task/{t}/comm").read().strip()
    if n in ("dhewm3", "dhewm3:gl0", "dhewm3:rcs0"): T[t] = n
c = collections.defaultdict(collections.Counter); e = time.time() + 4
def cpu(t): f = open(f"/proc/{p}/task/{t}/stat").read().rsplit(")", 1)[1].split(); return int(f[11]), int(f[12])
a = {t: cpu(t) for t in T}
while time.time() < e:
    for t in T:
        try: s = open(f"/proc/{p}/task/{t}/syscall").read().split(); w = open(f"/proc/{p}/task/{t}/wchan").read()
        except OSError: continue
        if s[0] == "running": k = "running"
        else: k = {"54": "ioctl " + (s[2] if len(s) > 2 else ""), "221": "futex", "167": "poll"}.get(s[0], "call " + s[0]) + " " + w
        c[t][k] += 1
    time.sleep(.002)
for t in T:
    b = cpu(t); n = sum(c[t].values()); print(T[t], t, "user %d%% kernel %d%%" % ((b[0]-a[t][0])/4, (b[1]-a[t][1])/4)); [print("   %5.1f%% %s" % (100*v/n, k)) for k, v in c[t].most_common(6)]
