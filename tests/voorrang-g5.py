#!/usr/bin/python3
# voorrang-g5.py NICE [REGEX]: (root, on the G5) gives the threads that show pictures and sound in Firefox priority over the page's own work, until stopped
import os,re,sys,time
N=int(sys.argv[1]); R=re.compile(sys.argv[2] if len(sys.argv)>2 else r'Renderer|SwComposite|Compositor|WRRende|WRScene|RemVid|MediaSu|MediaDe|MediaPD|MediaTimer|av:|ImageBridge|VideoBridge|VideoParent|AudioIPC|IPC I/O|Timer'); seen={}
while True:
    for p in os.listdir('/proc'):
        if not p.isdigit(): continue
        try:
            if 'firefox' not in open('/proc/%s/cmdline'%p).read(): continue
            for t in os.listdir('/proc/%s/task'%p):
                n=open('/proc/%s/task/%s/comm'%(p,t)).read().strip()
                if seen.get(t)==n: continue
                seen[t]=n
                if R.search(n): os.setpriority(os.PRIO_PROCESS,int(t),N)
        except OSError: pass
    time.sleep(1)
