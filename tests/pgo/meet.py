#!/usr/bin/python3
# meet.py FOLDER PAGE [SECONDS]: (on the G5) one start of the Firefox in FOLDER with a used test profile of its own and PAGE from /tmp/snelheid (file) or an address.
# Prints: seconds until the window is there, the title the page ends with, and the seconds of processor time per thread name (all processes of this Firefox)
import subprocess,sys,os,time,glob,shutil,threading,http.server,functools
D,page=sys.argv[1].rstrip('/'),sys.argv[2]; M=float(sys.argv[3]) if len(sys.argv)>3 else 60; N=os.path.basename(D); P='/tmp/pgo-w/m-'+N; os.makedirs('/tmp/pgo-w',exist_ok=True)
env=dict(os.environ,DISPLAY=':0',DBUS_SESSION_BUS_ADDRESS='unix:path=/run/user/1000/bus',XDG_RUNTIME_DIR='/run/user/1000',RADEON_DEBUG='nocmask')
U='user_pref("browser.startup.page",0);user_pref("security.fileuri.strict_origin_policy",false);user_pref("browser.sessionstore.resume_from_crash",false);user_pref("toolkit.startup.max_resumed_crashes",-1);user_pref("media.autoplay.default",0);user_pref("privacy.reduceTimerPrecision",false);\n'
uit=[]
class H(http.server.SimpleHTTPRequestHandler):   # the pages send their result to /uit
    def log_message(s,*a): pass
    def do_GET(s):
        if s.path.startswith('/meet'): s.send_response(204); s.end_headers()
        else: super().do_GET()
    def do_POST(s): uit.append(s.rfile.read(int(s.headers['Content-Length'])).decode(errors='replace').strip().replace('\n',' | ')); s.send_response(204); s.end_headers()
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory='/tmp/snelheid')); threading.Thread(target=sv.serve_forever,daemon=True).start(); BASIS='http://127.0.0.1:%d/'%sv.server_port
def threads():
    r={}
    for f in glob.glob('/proc/[0-9]*/task/[0-9]*/stat'):
        try:
            s=open(f).read(); p=f.split('/')[2]
            if not os.readlink('/proc/%s/exe'%p).startswith(D): continue
        except OSError: continue
        a=s[s.rindex(')')+2:].split(); r[f]=(s[s.index('(')+1:s.rindex(')')],(int(a[11])+int(a[12]))/100)
    return r
def stop(f):
    f.terminate()
    try: f.wait(12)
    except subprocess.TimeoutExpired: f.kill(); f.wait()
def go(url,secs):
    subprocess.run(['sync']); t0=time.time(); f=subprocess.Popen([D+'/firefox','--no-remote','--kiosk','--profile',P,url],env=env,stdout=open(P+'.log','w'),stderr=subprocess.STDOUT); w=None; t=''; last={}
    try:
        while time.time()-t0<secs:
            o=subprocess.run(['xdotool','search','--onlyvisible','--class','firefox','getwindowname'],env=env,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL).stdout.decode().strip().split('\n')[0]
            if o and w is None: w=time.time()-t0
            if f.poll() is not None: return w,'ENDED BY ITSELF, code %s'%f.returncode,last
            if uit or o.startswith('KLAAR'): t=(uit or [o])[-1]; break
            time.sleep(.1 if w is None else .5); 
            if w is not None: last.update(threads())
        last.update(threads())
    finally: stop(f)
    return w,t,last
if not os.path.exists(P+'/klaar'):   # first start: Firefox makes its caches for this build, does not count
    shutil.rmtree(P,ignore_errors=True); subprocess.run('sudo cp -a /etc/skel/.mozilla/firefox/poweros.default %s && sudo chown -R $(id -u):$(id -g) %s'%(P,P),shell=True,check=True); open(P+'/user.js','w').write(U); go(BASIS+'leeg.html',35); open(P+'/klaar','w').close(); print(N,'warmed up'); sys.exit()
w,t,th=go(page if ':' in page else BASIS+page,M); s={}
for n,v in th.values(): s[n]=s.get(n,0)+v
print('%-8s %-12s window %.2f s | work %.1f s: %s | %s'%(N,page[-12:],w or -1,sum(s.values()),', '.join('%s %.1f'%x for x in sorted(s.items(),key=lambda x:-x[1])[:6]),t),flush=True)
