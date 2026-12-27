#!/usr/bin/python3
"""vlekproef-g5.py [ROUNDS] [SEED]: (on the G5 or in the emulator, FF=browser) does the browser draw enough again? A page changes at random (parts come, go, move, turn, blur, clip, scroll);
after each round the screen is compared with the same page after everything was drawn again (gfx.webrender.debug.force-picture-invalidation). A large difference = old remains on the screen; a few loose pixels with a small difference are rounding (blur, gradients, edges of skewed boxes) and do not count."""
import ctypes as C, json, os, random, socket, subprocess, sys, tempfile, time, shutil
rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 40; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
P = tempfile.mkdtemp(prefix="vlek", dir="/var/tmp")
open(P + "/user.js", "w").write('user_pref("browser.shell.checkDefaultBrowser",false);user_pref("browser.startup.page",0);user_pref("browser.aboutwelcome.enabled",false);user_pref("datareporting.policy.dataSubmissionEnabled",false);user_pref("toolkit.cosmeticAnimations.enabled",false);user_pref("ui.prefersReducedMotion",1);user_pref("widget.gtk.overlay-scrollbars.enabled",false);user_pref("remote.prefs.recommended",false);\n')
env = dict(os.environ, DISPLAY=os.environ.get("DISPLAY", ":0")); f = subprocess.Popen([os.environ.get("FF", "/usr/bin/firefox"), "--no-remote", "--marionette", "--remote-allow-system-access", "--profile", P], env=env, stdout=open(P + "/log", "w"), stderr=subprocess.STDOUT)
X = C.CDLL("libX11.so.6"); X.XOpenDisplay.restype = C.c_void_p; X.XDefaultRootWindow.restype = C.c_ulong; X.XDefaultRootWindow.argtypes = [C.c_void_p]
class Im(C.Structure): _fields_ = [("w", C.c_int), ("h", C.c_int), ("xo", C.c_int), ("fmt", C.c_int), ("data", C.c_void_p), ("bo", C.c_int), ("bu", C.c_int), ("bbo", C.c_int), ("pad", C.c_int), ("depth", C.c_int), ("bpl", C.c_int)]
X.XGetImage.restype = C.POINTER(Im); X.XGetImage.argtypes = [C.c_void_p, C.c_ulong, C.c_int, C.c_int, C.c_uint, C.c_uint, C.c_ulong, C.c_int]; X.XDestroyImage.argtypes = [C.c_void_p]
d = X.XOpenDisplay(None); root = X.XDefaultRootWindow(d)
def grab(x, y, w, h):
    i = X.XGetImage(d, root, x, y, w, h, 0xffffffff, 2); r = C.string_at(i.contents.data, i.contents.bpl * h), i.contents.bpl; X.XDestroyImage(i); return r
PAGE = r'''<!doctype html><title>vlekproef</title><style>html,body{margin:0;height:100%;overflow:hidden;background:#f4f1ea;font:15px sans-serif}#s{position:absolute;left:0;top:0;right:0;bottom:0;overflow:hidden}
#s>div{position:absolute;box-sizing:border-box;padding:4px;overflow:hidden}#r{position:absolute;right:10px;top:10px;width:260px;height:70%;overflow:scroll;background:#fff;border-radius:14px}#r p{margin:6px;padding:8px;background:linear-gradient(90deg,#cde,#fed);border-radius:8px}
#l{position:absolute;left:10px;bottom:10px;width:300px}#t{position:fixed;right:0;bottom:0;width:4px;height:4px;background:#000}</style><div id=s></div><div id=r></div><div id=l></div><div id=t></div><script>
let q=1;const R=(n=1)=>{q=(q*48271)%2147483647;return q/2147483647*n},I=n=>Math.floor(R(n)),K=()=>`hsla(${I(360)} 70% ${30+I(50)}% / ${R()<.7?1:.6})`,E=a=>a[I(a.length)];
const s=document.getElementById("s"),r=document.getElementById("r"),l=document.getElementById("l");
const put=e=>{e.style.left=R(innerWidth-120)+"px";e.style.top=R(innerHeight-80)+"px"};
const M=[()=>{const e=document.createElement("div");put(e);e.style.width=30+R(260)+"px";e.style.height=20+R(160)+"px";e.style.background=K();e.textContent=E(["Anode","gegevens","quick brown fox","ij ij ij","0123456789"]).repeat(1+I(5));s.insertBefore(e,s.children[I(s.children.length+1)]||null)},
()=>{s.children.length>12&&E([...s.children]).remove()},()=>{const e=E([...s.children]);e&&put(e)},()=>{const e=E([...s.children]);e&&(e.style.transform=E(["","rotate("+R(90)+"deg)","translate("+R(9)+"px,"+R(9)+"px)","scale("+(.6+R(.9))+")","skewX("+R(30)+"deg)","perspective(400px) rotateY("+R(50)+"deg)"]))},
()=>{const e=E([...s.children]);e&&(e.style.opacity=E([1,.5,.8]))},()=>{const e=E([...s.children]);e&&(e.style.borderRadius=E(["0","9px","50%","30px 4px"]))},()=>{const e=E([...s.children]);e&&(e.style.boxShadow=E(["","0 0 "+I(30)+"px "+I(8)+"px #0008","inset 0 0 12px #f00a","6px 9px 0 #06c"]))},
()=>{const e=E([...s.children]);e&&(e.style.filter=E(["","blur("+I(6)+"px)","drop-shadow(4px 6px 5px #000a)","grayscale(1)","hue-rotate(80deg)"]))},()=>{const e=E([...s.children]);e&&(e.style.clipPath=E(["","circle(40%)","inset("+R(9)+"px round 9px)","polygon(50% 0,100% 100%,0 100%)"]))},
()=>{const e=E([...s.children]);e&&(e.style.mixBlendMode=E(["normal","multiply","difference"]))},()=>{const e=E([...s.children]);e&&(e.style.backdropFilter=E(["","blur(4px)","invert(1)"]))},()=>{const e=E([...s.children]);e&&(e.style.background=E([K(),`linear-gradient(${I(360)}deg,${K()},${K()})`,`radial-gradient(${K()},${K()})`]))},
()=>{const e=E([...s.children]);e&&(e.style.border=E(["","3px solid "+K(),"2px dashed #000","5px double #084"]))},()=>{const e=E([...s.children]);e&&(e.style.zIndex=I(5))},()=>{const e=E([...s.children]);e&&(e.style.width=30+R(300)+"px")},()=>{const e=E([...s.children]);e&&(e.textContent+=" "+I(999))},
()=>{const p=document.createElement("p");p.textContent="Voorgestelde film "+I(999);r.insertBefore(p,R()<.5?null:r.children[I(r.children.length)]||null)},()=>{r.children.length>9&&E([...r.children]).remove()},()=>{r.scrollTop=R(r.scrollHeight)},()=>{l.style.height=R(200)+"px";l.style.background=K()},()=>{l.style.overflow=E(["hidden","visible"]);l.innerHTML="<b>lijst</b> ".repeat(I(60))},()=>{s.style.bottom=R(60)+"px";s.style.borderRadius=E(["0","20px"])}];
window.go=(seed,n)=>{q=seed*7919+1;for(let i=0;i<5;i++)q=(q*48271)%2147483647;const o=[];for(let i=0;i<n;i++){const k=I(M.length);M[k]();o.push(k)}return o.join(",")};window.tik=c=>{document.getElementById("t").style.background=c};</script>'''
open(P + "/p.html", "w").write(PAGE); bad = 0
try:
    for i in range(240):
        try: s = socket.create_connection(("127.0.0.1", 2828)); break
        except OSError: time.sleep(.25)
    b = s.makefile("rb"); n = [0]
    def rd():
        l = b""
        while (c := b.read(1)) != b":": l += c
        return json.loads(b.read(int(l)))
    rd()
    def cmd(c, **a):
        n[0] += 1; m = json.dumps([0, n[0], c, a]).encode(); s.sendall(b"%d:" % len(m) + m)
        while True:
            r = rd()
            if r[0] == 1 and r[1] == n[0]:
                if r[2]: raise SystemExit("error: " + str(r[2])[:300])
                return r[3]
    js = lambda t, *a: cmd("WebDriver:ExecuteScript", script=t, args=list(a), newSandbox=False)["value"]
    wait = "const done=arguments[arguments.length-1];requestAnimationFrame(()=>requestAnimationFrame(()=>setTimeout(done,%d)))"
    paint = lambda ms=250: cmd("WebDriver:ExecuteAsyncScript", script=wait % ms, args=[])
    def still(ms):   # the picture when it no longer changes: the G5 can need more than half a second for a large change
        paint(ms); g = grab(x, y, w, h)
        for _ in range(8):
            time.sleep(.2); n_ = grab(x, y, w, h)
            if n_ == g: break
            g = n_
        return g
    def force(on): cmd("Marionette:SetContext", value="chrome"); js("Services.prefs.setBoolPref('gfx.webrender.debug.force-picture-invalidation',arguments[0])", on); cmd("Marionette:SetContext", value="content")
    cmd("WebDriver:NewSession", capabilities={}); cmd("WebDriver:Navigate", url="file://" + P + "/p.html"); time.sleep(3)
    x, y, w, h = js("return [Math.round(mozInnerScreenX),Math.round(mozInnerScreenY),innerWidth,innerHeight]"); print("page %dx%d at %d,%d" % (w, h, x, y))
    js("(window.wrappedJSObject||window).go(arguments[0],60)", seed); t0 = time.time()
    for k in range(rounds):
        w_ = js("return (window.wrappedJSObject||window).go(arguments[0],arguments[1])", seed * 1000 + k, random.Random(seed * 99 + k).choice([1, 1, 2, 4, 9])); A, bpl = still(500)
        force(True); js("(window.wrappedJSObject||window).tik('#fff')"); paint(120); js("(window.wrappedJSObject||window).tik('#000')"); B, bpl = still(400); force(False)
        if A != B:
            ys = [j for j in range(h) if A[j * bpl:(j + 1) * bpl] != B[j * bpl:(j + 1) * bpl]]; px = [(i // 4, j, max(abs(A[j * bpl + i + c] - B[j * bpl + i + c]) for c in range(4))) for j in ys for i in range(0, w * 4, 4) if A[j * bpl + i:j * bpl + i + 4] != B[j * bpl + i:j * bpl + i + 4]]
            m = max(p[2] for p in px); wrong = m > 48 or sum(p[2] > 8 for p in px) > 60; bad += wrong; print("round %d (%s): %d pixels differ, most %d, area x %d-%d y %d-%d" % (k, w_, len(px), m, min(p[0] for p in px), max(p[0] for p in px), ys[0], ys[-1]), flush=True)
            if wrong and bad <= 3: [open("/tmp/vlek-%d%s.ppm" % (k, q), "wb").write(b"P6 %d %d 255\n" % (w, h) + b"".join(bytes(v for i in range(0, w * 4, 4) for v in D[j * bpl + i + 1:j * bpl + i + 4]) for j in range(h))) for q, D in (("a", A), ("b", B))]
    print("%s: %d of %d rounds left old remains (%.0f s)" % ("FAIL" if bad else "good", bad, rounds, time.time() - t0))
finally:
    f.terminate(); f.wait(20); shutil.rmtree(P, ignore_errors=True)
