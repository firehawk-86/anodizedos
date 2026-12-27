# ff153-pgo-profiel.py (in the poweros-firefox container, step "profiel" of ff153-pgo.sh): add up the recordings build/ff153pgo/opname/*.tar(.zst) into build/ff153pgo/prof
# C and C++: own code, because gcov-tool of gcc 15 crashes on big-endian recordings; Rust: llvm-profdata 21, the LLVM version of rustc (in build/ff153pgo/llvm21, from Debian's llvm-21)
# A recording may have a weight in its name: NAME.w3.tar.zst counts three times
import os,subprocess,shutil,re,glob,struct,sys
FUN,SOM,ARC=0x01000000,0xa1000000,0x01a10000; TOPN={3,4}; TIJD=7; IOR=6
def lees(d):
    "file -> head words, summary, [(function words, {counter kind: list})]"
    n=len(d)//4; w=struct.unpack('>%dI'%n,d[:n*4]); 
    if w[0]!=0x67636461: raise ValueError('not a big-endian gcda')
    i=4; som=[0,0]; fs=[]
    while i<n:
        t=w[i]
        if t==0: break
        l=w[i+1]; l=l-(1<<32) if l>>31 else l; i+=2
        if t==SOM: som=list(w[i:i+2]); i+=l//4
        elif t==FUN: fs.append((w[i:i+3],{})) if l else fs.append((None,{})); i+=l//4
        elif t&0xff000000==FUN and (t-ARC)>=0 and (t-ARC)%0x20000==0:
            k=(t-ARC)>>17
            if l<=0 and k not in TOPN: fs[-1][1][k]=-l//8
            else: q=w[i:i+l//4]; fs[-1][1][k]=[a|b<<32 for a,b in zip(q[::2],q[1::2])]; i+=l//4
        else: raise ValueError('unknown tag %x'%t)
    return w[:4],som,fs
S=lambda v: v-(1<<64) if v>>63 else v
def topn(v):
    r=[]; i=0
    while i<len(v): t,n=S(v[i]),v[i+1]; r.append([t,{v[i+2+2*j]:v[i+3+2*j] for j in range(n)}]); i+=2+2*n
    return r
def schrijf(kop,som,fs):
    o=[struct.pack('>4I',*kop),struct.pack('>4I',SOM,8,min(som[0],0x7fffffff),min(som[1],0xffffffff))]
    for f,c in fs:
        if f is None: o.append(struct.pack('>2I',FUN,0)); continue
        o.append(struct.pack('>5I',FUN,12,*f))
        for k in sorted(c):
            v=c[k]; t=ARC+(k<<17)
            if isinstance(v,int): o.append(struct.pack('>Ii',t,-v*8) if v else struct.pack('>II',t,0)); continue
            if k in TOPN:
                q=[]
                for a,m in v:
                    b=sorted(m.items(),key=lambda x:(-x[1],x[0])); 
                    if len(b)>32: b=b[:32]; a=-abs(a)
                    q+=[a&(1<<64)-1,len(b)]+[y for x in b for y in x]
                v=q
            o.append(struct.pack('>II',t,len(v)*8)+struct.pack('>%dI'%(2*len(v)),*[y for x in v for y in (x&0xffffffff,x>>32&0xffffffff)]))
    return b''.join(o)
class Som:
    def __init__(s): s.kop=None
    def bij(s,d,w):
        kop,som,fs=lees(d)
        if s.kop is None: s.kop=kop; s.som=[0,0]; s.fs=[(f,{k:(v if isinstance(v,int) else [[0,{}] for _ in topn(v)] if k in TOPN else len(v)) for k,v in c.items()}) for f,c in fs]
        if kop[1:3]!=s.kop[1:3] or len(fs)!=len(s.fs): return False
        s.som=[s.som[0]+som[0]*w,max(s.som[1],som[1]*w)]
        for (f,c),(f2,c2) in zip(s.fs,fs):
            if f!=f2: return False
            for k,v in c2.items():
                if isinstance(v,int): continue
                if k in TOPN:
                    for a,b in zip(c[k],topn(v)):
                        neg=a[0]<0 or b[0]<0; a[0]=abs(a[0])+abs(b[0])*w; a[0]=-a[0] if neg else a[0]
                        for x,y in b[1].items(): a[1][x]=a[1].get(x,0)+y*w
                    continue
                o=c[k]
                if isinstance(o,int): o=[0]*o
                if k==TIJD: c[k]=[min(x,y) if x and y else x or y for x,y in zip(o,v)]
                elif k==IOR: c[k]=[x|y for x,y in zip(o,v)]
                else: c[k]=[(x+y*w)&(1<<64)-1 for x,y in zip(o,v)]
        return True
    def uit(s): return schrijf(s.kop,s.som,s.fs)
if len(sys.argv)>1:   # test: ff153-pgo-profiel.py IN OUT WEIGHT
    a=Som(); d=open(sys.argv[1],'rb').read(); a.bij(d,1); print('same after reading and writing:',schrijf(a.kop,a.som,a.fs)==d.rstrip(b'\0') or schrijf(a.kop,a.som,a.fs)+b'\0'*4==d); a.bij(d,int(sys.argv[3])-1); open(sys.argv[2],'wb').write(a.uit()); sys.exit()
W='/work/build/ff153'; T='/tmp/som'; os.makedirs(T); alles={}; rust=[]; mis=0
for q in sorted(glob.glob(W+'/opname/*.tar*')):
    n=os.path.basename(q); w=int((re.search(r'\.w(\d+)\.',n) or [0,1])[1]); d=T+'/'+n; os.makedirs(d); subprocess.run(['tar','xf',q,'-C',d],check=True); c=0
    raw=glob.glob(d+'/**/*.profraw',recursive=True); rust+=['--weighted-input=%d,%s'%(w,x) for x in raw]
    for g in glob.glob(d+'/**/*.gcda',recursive=True):
        try: ok=alles.setdefault(os.path.basename(g),Som()).bij(open(g,'rb').read(),w)
        except (ValueError,IndexError,struct.error) as e: ok=False; print('  bad file',os.path.basename(g),e)
        c+=1; mis+=not ok
        if not ok: print('  skipped:',os.path.basename(g))   # as a whole: nothing of it was added
    print(n,'weight',w,':',c,'files,',len(raw),'rust files',flush=True)
shutil.rmtree(W+'/prof',ignore_errors=True); os.makedirs(W+'/prof')
for n,s in alles.items():
    if s.kop: open(W+'/prof/'+n,'wb').write(s.uit())
if rust: subprocess.run([W+'/llvm21/llvm-profdata','merge','-o',W+'/prof/rust.profdata']+rust,check=True,env=dict(os.environ,LD_LIBRARY_PATH=W+'/llvm21'))
print(len(alles),'files together,',mis,'recordings did not fit')
