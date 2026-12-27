import http.server,subprocess,threading,time,glob,os
def threads():
    r={}
    for f in glob.glob('/proc/[0-9]*/task/[0-9]*/stat'):
        try: s=open(f).read(); e=open('/proc/'+f.split('/')[2]+'/cmdline').read()
        except OSError: continue
        if 'firefox' in e or 'Xorg' in e or 'xfwm4' in e: a=s[s.rindex(')')+2:].split(); r[f]=(s[s.index('(')+1:s.rindex(')')]+('*' if 'Xorg' in e else ''),int(a[11])+int(a[12]))
    return r
def meet(n):
    a=threads(); time.sleep(4.5); b=threads(); d=sorted(((b[k][1]-a.get(k,(0,0))[1])/4.5,b[k][0]) for k in b)[::-1][:9]; open('/tmp/kan/meet.txt','a').write(n+': '+', '.join('%s %d%%'%(x,p) for p,x in d if p>2)+'\n')
class S(http.server.SimpleHTTPRequestHandler):
    def do_GET(s):
        if s.path.startswith('/meet'): open('/tmp/kan/meetstart','w').close(); threading.Thread(target=meet,args=(s.path[6:],)).start(); s.send_response(204); s.end_headers(); return
        super().do_GET()
    def do_POST(s): open('/tmp/kan/uit.txt','wb').write(s.rfile.read(int(s.headers['Content-Length']))); s.send_response(204); s.end_headers()
    def log_message(s,*a): pass
http.server.ThreadingHTTPServer(('127.0.0.1',8078),S).serve_forever()
