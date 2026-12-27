#!/usr/bin/python3
# ronde.py NAME LIST [MAX SECONDS]: (on the G5 or in the emulator) opens the pages of LIST in the Firefox under /tmp/pgo-m/ff and works with them (scrolls, types, clicks); used to record (counting build) and to try ordinary pages.
# A line in LIST: URL SECONDS [ACTIONS]   actions: w = wheel up and down, k = keys (page down/up), t = type in the first text field, c = click in the middle, m = move the mouse, r = resize the window, x = open and close a tab, K = wait for a title or text with KLAAR/done
# FF = other Firefox, HOU=1 = keep the profile of the last round, PREFS = extra user.js lines
import socket,json,subprocess,time,os,sys,threading,http.server,functools,shutil,signal,re
naam,lijst=sys.argv[1],sys.argv[2]; MAX=float(sys.argv[3]) if len(sys.argv)>3 else 1e9
B='/tmp/pgo-w'; M='/tmp/pgo-m'; P=B+'/prof'; FF=os.environ.get('FF',M+'/ff/firefox'); os.makedirs(B,exist_ok=True); os.makedirs('/tmp/pgo',exist_ok=True)
T0=time.time(); el=lambda:time.time()-T0
if not os.environ.get('HOU') or not os.path.exists(P+'/prefs.js'): shutil.rmtree(P,ignore_errors=True); subprocess.run('sudo cp -a /etc/skel/.mozilla/firefox/poweros.default %s && sudo chown -R $(id -u):$(id -g) %s'%(P,P),shell=True,check=True)
U={'browser.startup.page':0,'media.autoplay.default':0,'browser.sessionstore.resume_from_crash':False,'toolkit.startup.max_resumed_crashes':-1,'remote.prefs.recommended':False,'intl.accept_languages':'en-US, en',
 'toolkit.shutdown.fastShutdownStage':0,'toolkit.asyncshutdown.crash_timeout':900000,'dom.ipc.tabs.shutdownTimeoutSecs':0,'dom.max_script_run_time':0,'dom.max_chrome_script_run_time':0,'dom.disable_open_during_load':False,'privacy.reduceTimerPrecision':False}
open(P+'/user.js','w').write(''.join('user_pref("%s",%s);\n'%(k,json.dumps(v)) for k,v in U.items())+os.environ.get('PREFS','')+'\n')
class S(http.server.SimpleHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a): pass
    def do_GET(s):
        if s.path.startswith('/meet'): s.send_response(204); s.end_headers(); return
        try: super().do_GET()
        except (BrokenPipeError,ConnectionResetError): pass
    def do_POST(s): d=s.rfile.read(int(s.headers['Content-Length'])); print('   ',d.decode(errors='replace').strip().replace('\n',' | ')[:300],flush=True); s.send_response(204); s.end_headers()
    def handle(s):
        try: super().handle()
        except (BrokenPipeError,ConnectionResetError): pass
class HS(http.server.ThreadingHTTPServer):
    daemon_threads=True
if os.path.isdir(M+'/www'):
    for port,d in ((8888,M+'/www'),(8000,M+'/www/webkit/PerformanceTests/Speedometer3')): threading.Thread(target=HS(('127.0.0.1',port),functools.partial(S,directory=d)).serve_forever,daemon=True).start()
env=dict(os.environ,DISPLAY=':0',DBUS_SESSION_BUS_ADDRESS='unix:path=/run/user/1000/bus',XDG_RUNTIME_DIR='/run/user/1000',LLVM_PROFILE_FILE='/tmp/pgo/rust-%m.profraw',RADEON_DEBUG='nocmask',MOZ_CRASHREPORTER_DISABLE='1')
f=subprocess.Popen([FF,'--no-remote','--marionette','--profile',P],env=env,stdout=open(B+'/ff.log','w'),stderr=subprocess.STDOUT,start_new_session=True,preexec_fn=lambda: open('/proc/self/oom_score_adj','w').write('900'))   # when memory runs out this Firefox goes first, never the owner's programs
def geheugen():
    while f.poll() is None:
        m=int(re.search(r'MemAvailable: +(\d+)',open('/proc/meminfo').read())[1])//1024+int(re.search(r'SwapFree: +(\d+)',open('/proc/meminfo').read())[1])//1024
        if m<int(os.environ.get('MINMEM','200')): print('only %d MB free: stopped'%m,flush=True); os.killpg(f.pid,signal.SIGKILL); return
        time.sleep(.5)
threading.Thread(target=geheugen,daemon=True).start()
def weg(*a): sys.exit(1)
for s_ in (signal.SIGTERM,signal.SIGHUP,signal.SIGPIPE): signal.signal(s_,weg)
tidy=False
try:
    n=[0]
    def rd():
        l=b''
        while True:
            c=b.read(1)
            if not c: raise EOFError('Firefox closed the connection, code %s'%f.poll())
            if c==b':': break
            l+=c
        return json.loads(b.read(int(l)))
    while True:   # a first start after a build change may restart itself: then connect again
        try: s=socket.create_connection(('127.0.0.1',2828)); b=s.makefile('rb'); rd(); break
        except (OSError,EOFError) as e:
            time.sleep(.3)
            if f.poll() is not None: print('Firefox stopped by itself, code',f.returncode); print(open(B+'/ff.log').read()[-1500:]); sys.exit(2)
    def cmd(c,**a):
        n[0]+=1; m=json.dumps([0,n[0],c,a]).encode(); s.sendall(b'%d:'%len(m)+m)
        while True:
            r=rd()
            if r[0]==1 and r[1]==n[0]: return {'error':str(r[2])[:160]} if r[2] else r[3]
    js=lambda x: (lambda r: r.get('value') if isinstance(r,dict) and 'error' not in r else r)(cmd('WebDriver:ExecuteScript',script=x,args=[]))
    r=cmd('WebDriver:NewSession',capabilities={'alwaysMatch':{'pageLoadStrategy':'none'}}); cmd('WebDriver:SetTimeouts',script=600000); print('%4.0f s started'%el(),str(r)[:160] if 'error' in r else '',flush=True)
    KEY={'pgdn':'\ue00f','pgup':'\ue00e','end':'\ue010','home':'\ue011','tab':'\ue004'}
    def act(k,i):
        W=js('return [innerWidth,innerHeight]'); w,h=W if isinstance(W,list) else (900,600)
        if k=='w': cmd('WebDriver:PerformActions',actions=[{'type':'wheel','id':'w','actions':[{'type':'scroll','x':w//2,'y':h//2,'deltaX':0,'deltaY':(1 if i%8<5 else -1)*240,'duration':300}]}])
        elif k=='m': cmd('WebDriver:PerformActions',actions=[{'type':'pointer','id':'m','parameters':{'pointerType':'mouse'},'actions':[{'type':'pointerMove','x':(i*137+j*61)%max(1,w-20)+5,'y':(i*89+j*43)%max(1,h-20)+5,'duration':60} for j in range(6)]}])
        elif k=='c': cmd('WebDriver:PerformActions',actions=[{'type':'pointer','id':'m','parameters':{'pointerType':'mouse'},'actions':[{'type':'pointerMove','x':w//2,'y':h//2,'duration':30},{'type':'pointerDown','button':0},{'type':'pointerUp','button':0}]}])
        elif k=='k': key=KEY[['pgdn','pgdn','pgup','end','home'][i%5]]; cmd('WebDriver:PerformActions',actions=[{'type':'key','id':'k','actions':[{'type':'keyDown','value':key},{'type':'keyUp','value':key}]}])
        elif k=='t': js('const e=[...document.querySelectorAll("input:not([type]),input[type=text],input[type=search],textarea,[contenteditable]")].find(x=>x.offsetWidth);if(e)e.focus()'); cmd('WebDriver:PerformActions',actions=[{'type':'key','id':'k','actions':[y for ch in 'power mac g5 '[:13] for y in ({'type':'keyDown','value':ch},{'type':'keyUp','value':ch})]}])
        elif k=='r': cmd('WebDriver:SetWindowRect',width=900+(i%4)*180,height=700+(i%3)*120)
        elif k=='x':
            h=cmd('WebDriver:GetWindowHandle').get('value'); q=cmd('WebDriver:NewWindow',type='tab',focus=True); cmd('WebDriver:SwitchToWindow',handle=q.get('handle')); time.sleep(.5); cmd('WebDriver:CloseWindow'); cmd('WebDriver:SwitchToWindow',handle=h)
    for l in open(lijst):
        l=l.split('#!')[0].strip()
        if not l or l[0]=='#': continue
        if el()>MAX: print('no time for',l); continue
        a=l.split(); sec=min(float(a[1])*float(os.environ.get('MAAL','1')),MAX-el()); acts=a[2] if len(a)>2 else ''; t=time.time(); r=cmd('WebDriver:Navigate',url=a[0]); i=0; time.sleep(min(sec,1.5))
        while time.time()-t<sec:
            if 'K' in acts:
                v=js('return document.title+" "+(document.body?document.body.innerText.slice(0,3000):"")'); 
                if isinstance(v,str) and re.search(r'KLAAR|^done|Score:|Arithmetic Mean|Results Summary',v): print('    ',v[:150].replace('\n',' ')); break
                time.sleep(2)
            k=acts.replace('K','')
            if k: act(k[i%len(k)],i)
            elif 'K' not in acts: time.sleep(.5)
            i+=1; time.sleep(.1)
        print('%4.0f s  %-70s %s'%(el(),a[0][-70:],str(js('return document.title'))[:70]),flush=True)
    t=time.time(); cmd('Marionette:Quit',flags=['eForceQuit']); f.wait(1200); tidy=True; print('%4.0f s closed after %.0f s, code %s'%(el(),time.time()-t,f.returncode),flush=True)
    for _ in range(600):   # the page processes write their counters after the main process is gone
        if subprocess.run(['pgrep','-f',os.path.dirname(FF)+'/'],stdout=subprocess.DEVNULL).returncode: break
        time.sleep(.5)
    q=[os.path.join('/tmp/pgo',x) for x in os.listdir('/tmp/pgo')]; print('%4.0f s  %d counter files, %.0f MB'%(el(),len(q),sum(os.path.getsize(x) for x in q)/1e6))
finally:
    if not tidy:
        for s_ in (signal.SIGTERM,signal.SIGHUP,signal.SIGPIPE): signal.signal(s_,signal.SIG_IGN)   # clean up completely, also when the connection is cut
        try: os.killpg(f.pid,signal.SIGTERM); f.wait(4)
        except Exception: pass
        subprocess.run(['pkill','-9','-f',os.path.dirname(FF)+'/'])
