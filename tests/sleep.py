# how smooth is dragging and the dock: move a terminal window and the mouse, count CPU per program, and time a window move until it is on the screen
import subprocess,time,glob,os
def snap():
    o={}
    for p in glob.glob('/proc/[0-9]*/stat'):
        try: s=open(p).read(); a=s.rsplit(')',1)[1].split(); o[p.split('/')[2]]=(s[s.index('(')+1:s.rindex(')')],int(a[11])+int(a[12]),int(a[12]))
        except OSError: pass
    return o
def run(n,f,steps):
    a=snap(); t=time.time(); f(steps); subprocess.run(['xdotool','sync'],stderr=subprocess.DEVNULL); subprocess.run(['xprop','-root','_NET_ACTIVE_WINDOW'],stdout=subprocess.DEVNULL); d=time.time()-t; c=snap()
    l=sorted(((v[1]-a[p][1],v[2]-a[p][2],v[0]) for p,v in c.items() if p in a),reverse=True)[:5]
    print('%-22s %d steps in %.2f s = %5.1f ms per step; CPU: '%(n,steps,d,d/steps*1000)+', '.join('%s %.0f%% (kernel %.0f%%)'%(m,k/d,y/d) for k,y,m in l if k))
w=subprocess.run("xdotool search --name '^sleepproef$' | head -1",shell=True,capture_output=True,text=True).stdout.strip()
def drag(n):
    s=''.join('windowmove --sync %s %d %d\n'%(w,300+i*8,150+i*4) for i in range(n)); subprocess.run(['xdotool','-'],input=s,text=True)
def dock(n):
    s=''.join('mousemove --sync %d 1165\nsleep 0.016\n'%(620+i*6) for i in range(n)); subprocess.run(['xdotool','-'],input=s,text=True)
run('drag window 900x600',drag,60); run('mouse over dock',dock,110)
