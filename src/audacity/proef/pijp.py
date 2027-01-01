# pijp.py COMMAND...: send commands to a running Audacity (mod-script-pipe=1 in ~/.config/audacity/audacity.cfg; it goes back to 4 when the module file gets another date). Use python3 -u; a window that asks something blocks Undo and the like.
import os,sys,time
u=os.getuid(); t='/tmp/audacity_script_pipe.to.%d'%u; f='/tmp/audacity_script_pipe.from.%d'%u
for i in range(120):
    if os.path.exists(t): break
    time.sleep(0.5)
else: sys.exit('no pipe')
o=open(t,'w'); r=open(f)
for c in sys.argv[1:]:
    o.write(c+'\n'); o.flush(); out=[]
    while True:
        l=r.readline()
        if l in('\n','') and out: break
        if l.strip(): out.append(l.strip())
        if l=='' : break
    print(c[:70],'->',' '.join(out)[-160:])
