#!/usr/bin/python3
# ytkijk-g5.py URL SECONDS [STEP]: (on the G5) opens a YouTube page in a throw-away test profile and prints for every step the pictures shown/dropped and the busiest threads
import socket,json,subprocess,time,os,sys,glob
url,secs,step=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]) if len(sys.argv)>3 else 3
os.chdir('/tmp/kan'); P='/tmp/kan/yt'
if not os.path.exists(P+'/prefs.js'): subprocess.run('sudo cp -a /etc/skel/.mozilla/firefox/poweros.default yt && sudo chown -R $(id -u):$(id -g) yt',shell=True,check=True)
open(P+'/user.js','w').write('user_pref("media.autoplay.default",0);user_pref("browser.startup.page",0);user_pref("browser.sessionstore.resume_from_crash",false);user_pref("toolkit.startup.max_resumed_crashes",-1);user_pref("remote.prefs.recommended",false);user_pref("intl.accept_languages","en-US, en");\n'+os.environ.get('PREFS','')+'\n')
env=dict(os.environ,DISPLAY=':0',DBUS_SESSION_BUS_ADDRESS='unix:path=/run/user/1000/bus',XDG_RUNTIME_DIR='/run/user/1000')
f=subprocess.Popen([os.environ.get('FF','/usr/bin/firefox'),'--no-remote','--marionette','--profile',P],env=env,stdout=open('ffp.log','w'),stderr=subprocess.STDOUT)
def threads():
    r={}
    for x in glob.glob('/proc/[0-9]*/task/[0-9]*/stat'):
        try: s=open(x).read(); e=open('/proc/'+x.split('/')[2]+'/cmdline').read()
        except OSError: continue
        k='X:' if 'Xorg' in e else 'ff:' if 'firefox' in e else ''; a=s[s.rindex(')')+2:].split(); r[x]=(k+s[s.index('(')+1:s.rindex(')')],int(a[11])+int(a[12]))
    return r
try:
    for i in range(80):
        try: s=socket.create_connection(('127.0.0.1',2828)); break
        except OSError: time.sleep(.25)
    n=[0]; b=s.makefile('rb')
    def rd():
        l=b''
        while True:
            c=b.read(1)
            if c==b':': break
            l+=c
        return json.loads(b.read(int(l)))
    rd()
    def cmd(c,**a):
        n[0]+=1; m=json.dumps([0,n[0],c,a]).encode(); s.sendall(b'%d:'%len(m)+m)
        while True:
            r=rd()
            if r[0]==1 and r[1]==n[0]:
                if r[2]: return {'error':str(r[2])[:150]}
                return r[3]
    cmd('WebDriver:NewSession',capabilities={'alwaysMatch':{'pageLoadStrategy':'none'}}); t0=time.time(); cmd('WebDriver:Navigate',url=url)
    J='''const v=document.querySelector("video"),q=v&&v.getVideoPlaybackQuality(); const r=[...document.querySelectorAll("button")].find(b=>/^(Reject all|Alles afwijzen)$/i.test(b.innerText.trim())||/^(Reject the use|Reject all|Alle.* afwijzen)/i.test(b.ariaLabel||"")); let k=""; if(r&&r.offsetWidth){r.click();k="cookies declined"}
    return {u:location.host+location.pathname,t:v?v.currentTime:-1,n:q?q.totalVideoFrames:0,d:q?q.droppedVideoFrames:0,w:v?v.videoWidth+"x"+v.videoHeight+" in "+v.clientWidth+"x"+v.clientHeight:"",p:v?v.paused:null,ad:!!document.querySelector(".ad-showing"),k}'''
    TOT=float(os.environ.get('TOT','0')); begin=0; v=None # TOT: stop when the film has come this far, so that rounds can be compared
    a=threads(); ta=time.time(); L=(0,0); LQ=[0,0,0]
    todo=[x.split('=',1) for x in os.environ.get('DO','').split('@@') if x] # SECONDS=JAVASCRIPT@@SECONDS=...: things to do at a time, like a click or a jump
    while time.time()-t0<secs:
        while todo and time.time()-t0>=float(todo[0][0]):
            x=todo.pop(0); print('%4.0f s  do: %s -> %s'%(time.time()-t0,x[1][:70],cmd('WebDriver:ExecuteScript',script=x[1],args=[])),flush=True)
        time.sleep(max(0,step-(time.time()-ta))); r=cmd('WebDriver:ExecuteScript',script=J,args=[]); b2=threads(); tb=time.time(); v=r.get('value') if isinstance(r,dict) else r
        # where the pictures were lost: in the decoder, in the clock (sink: too late to show) or in the drawing (compositor)
        q=cmd('WebDriver:ExecuteAsyncScript',sandbox='system',script='const cb=arguments[arguments.length-1],v=document.querySelector("video"); if(!v) cb(null); else v.mozRequestDebugInfo().then(i=>{const r=i.decoder.reader||{},s=(r.frameStats||{});cb([s.droppedDecodedFrames,s.droppedSinkFrames,s.droppedCompositorFrames])},e=>cb(""+e))',args=[]); q=q.get('value') if isinstance(q,dict) else q
        if isinstance(q,list) and len(q)==3 and None not in q: lost=' (decoder %d clock %d drawing %d)'%tuple(x-y for x,y in zip(q,LQ)); LQ=q
        else: lost=' '+str(q)[:80] if q else ''
        c={}
        for x in b2: c[b2[x][0]]=c.get(b2[x][0],0)+(b2[x][1]-a.get(x,(0,0))[1])/(tb-ta)
        top=', '.join('%s %d'%(k,p) for k,p in sorted(c.items(),key=lambda z:-z[1])[:7])
        if v: print('%4.0f s  film %5.1f  +%3d pictures, %3d dropped%s  %s%s%s | all %d%% | %s'%(tb-t0,v['t'],v['n']-L[0],v['d']-L[1],lost,v['w'],' PAUSED' if v['p'] else '',' AD' if v['ad'] else ''+v['k'],sum(c.values()),top),flush=True); L=(v['n'],v['d'])
        else: print('%4.0f s'%(tb-t0),r,top,flush=True)
        a,ta=b2,tb
        if v and v['t']>0.2 and not begin: begin=tb-t0-v['t']
        if v and TOT and v['t']>=TOT: break
    if v: print('TOTAL film began at %.1f s, film %.1f, %d pictures, %d dropped (%.1f%%), %s'%(begin,v['t'],v['n'],v['d'],100*v['d']/max(1,v['n']),v['w']))
finally:
    f.terminate()
    try: f.wait(8)
    except subprocess.TimeoutExpired: f.kill()
