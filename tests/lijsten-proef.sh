#!/bin/bash
# lijsten-proef.sh [SKELDIR...]: does the protection against dangerous sites and trackers work from the start with the ready-made lists? A new home from the start profile; asks Firefox's own classifier about Mozilla's
# and Google's harmless test addresses and a few well-known trackers. Nothing is visited. The control port normally switches the protection off by itself (remote.prefs.recommended), so that is off here. Google's update is held back during the test, so only what we bring along can answer.
cd ~/Work/poweros; export VM=${VM:-pwr-kaart}; timeout 10 tests/vssh 'pkill -9 -x firefox; rm -rf /tmp/pr; mkdir /tmp/pr'; for o in ${*:-overlay overlay-prive}; do [ -d $o/etc/skel ] && tar cf - -C $o/etc/skel . | timeout 30 tests/vssh 'tar xf - -C /tmp/pr'; done
timeout 15 tests/vssh 'cat > /tmp/pr.py; cat > /tmp/pr.sh <<V
export HOME=/tmp/pr; cd /tmp/pr; echo "user_pref(\\"remote.prefs.recommended\\",false);user_pref(\"browser.safebrowsing.provider.google4.nextupdatetime\",\"\$((\$(date +%s)+9000))000\");" > .mozilla/firefox/poweros.default/user.js
firefox --headless --marionette -remote-allow-system-access about:blank > /tmp/pr.log 2>&1 & f=\$!; python3 -I /tmp/pr.py; echo DONE; kill \$f
V
setsid nohup bash /tmp/pr.sh > /tmp/pr.uit 2>&1 < /dev/null & sleep 1' <<'P'
import socket,json,time
for i in range(150):
    try: s=socket.create_connection(('127.0.0.1',2828),120); break
    except OSError: time.sleep(1)
b=b''
def rd():
    global b
    while b':' not in b: b+=s.recv(65536)
    n,b=b.split(b':',1); n=int(n)
    while len(b)<n: b+=s.recv(65536)
    r,b=b[:n],b[n:]; return json.loads(r)
k=0
def cmd(c,p={}):
    global k
    k+=1; m=json.dumps([0,k,c,p]).encode(); s.sendall(b'%d:'%len(m)+m); r=rd()
    if r[2]: raise SystemExit('ERROR '+str(r[2])[:300])
    return r[3]
rd(); cmd('WebDriver:NewSession',{'capabilities':{'alwaysMatch':{}}}); cmd('Marionette:SetContext',{'value':'chrome'}); cmd('WebDriver:SetTimeouts',{'script':90000})
r=cmd('WebDriver:ExecuteAsyncScript',{'args':[],'script':'''
 const done=arguments[arguments.length-1]; const C=Cc["@mozilla.org/url-classifier/dbservice;1"].getService(Ci.nsIURIClassifier); const out=[]; const U=x=>Services.io.newURI(x);
 const names={}; for(const n of ["NS_ERROR_PHISHING_URI","NS_ERROR_MALWARE_URI","NS_ERROR_UNWANTED_URI","NS_ERROR_HARMFUL_URI"]) names[Cr[n]]=n; names[0]="clean";
 const sb=u=>new Promise(r=>{const p=Services.scriptSecurityManager.createContentPrincipal(U(u),{}); if(!C.classify(p,(e,l,pr)=>r((names[e]||e)+" list "+(l||"-")+" from "+(pr||"-")))) r("not checked");});
 const tr=(u,f)=>new Promise(r=>C.asyncClassifyLocalWithFeatures(U(u),[C.getFeatureByName(f)],Ci.nsIUrlClassifierFeature.blocklist,x=>r(x.length?"tracker, list "+x[0].list:"clean")));
 (async()=>{ const P=Services.prefs; out.push("switched on: "+["malware","phishing","downloads"].map(x=>x+" "+P.getBoolPref("browser.safebrowsing."+x+".enabled")).join(", ")+", updates "+P.getBoolPref("browser.safebrowsing.update.enabled",true));
 const info=Cc["@mozilla.org/url-classifier/dbservice;1"].getService(Ci.nsIUrlClassifierInfo);
 for(const u of ["https://itisatrap.org/firefox/its-a-trap.html","https://itisatrap.org/firefox/its-an-attack.html","https://itisatrap.org/firefox/unwanted.html","http://malware.testing.google.test/testing/malware/","https://testsafebrowsing.appspot.com/s/phishing.html","https://testsafebrowsing.appspot.com/s/malware.html","https://example.org/"]) out.push(u+"  ->  "+await sb(u));
 for(const u of ["https://itisatracker.org/x.js","https://www.google-analytics.com/analytics.js","https://ad.doubleclick.net/x.js","https://example.org/x.js"]) out.push(u+"  ->  "+await tr(u,"tracking-protection"));
 done(out.join("\\n")); })().catch(e=>done("ERROR "+e+"\\n"+out.join("\\n")));
'''}); print(r['value'])
P
for i in $(seq ${MAX:-45}); do sleep 4; tests/vssh 'cat /tmp/pr.uit' | grep -q DONE && break; done; tests/vssh 'cat /tmp/pr.uit'
