#!/usr/bin/env python3
# profiel153.py FILE [FROM TO]: what the main thread of the main process does in a recording of Firefox's own profiler: time per JavaScript module and per function (with everything it calls), and the time line
import json,sys,re,collections
d=json.load(open(sys.argv[1])); a=float(sys.argv[2]) if len(sys.argv)>2 else 0; b=float(sys.argv[3]) if len(sys.argv)>3 else 1e9
def tab(t): return t['schema'],t['data']
th=[t for t in d['threads'] if t['name']=='GeckoMain'][0]; S=th['stringTable']
fs,fd=tab(th['frameTable']); ss,sd=tab(th['stackTable']); ps,pd=tab(th['samples'])
loc=[S[f[fs['location']]] for f in fd]
def frames(i):
    r=[]
    while i is not None: x=sd[i]; r.append(loc[x[ss['frame']]]); i=x[ss['prefix']]
    return r
memo={}; fn=collections.Counter(); mod=collections.Counter(); leaf=collections.Counter(); line=collections.Counter(); tot=0; prev=None; cpu=ps.get('threadCPUDelta')
for p in pd:
    t=p[ps['time']]; dt=(t-prev) if prev is not None else 1; prev=t
    if t<a or t>b: continue
    w=(p[cpu]/1e6 if cpu is not None and len(p)>cpu and p[cpu] is not None else dt)   # processor time (ns) when it was recorded
    st=p[ps['stack']] if len(p)>ps['stack'] else None
    if st is None: continue
    if st not in memo:
        fr=[f for f in frames(st) if not re.match(r'^0x[0-9a-f]+$',f)]; js=[f for f in fr if re.search(r'\.(sys\.mjs|mjs|js|jsm|xhtml|html)',f)]
        ms=[]; 
        for f in js:
            m=re.search(r'([\w.-]+\.(?:sys\.mjs|mjs|jsm|js|xhtml|html))',f); ms.append(m.group(1))
        memo[st]=(set(re.sub(r'\?[^:)]*','',f)[:150] for f in fr),set(ms),ms[0] if ms else (fr[0][:70] if fr else 'native'))
    f,m,l=memo[st]; tot+=w; line[int(t//1000)]+=w
    for x in f: fn[x]+=w
    for x in m: mod[x]+=w
    leaf[l]+=w
print('processor time %.0f ms'%tot); print('per second:',' '.join('%d:%.0f'%(k,v) for k,v in sorted(line.items())))
for n,c,k in (('innermost module',leaf,40),('module, with what it calls',mod,60),("function, with what it calls",fn,int(__import__("os").environ.get("TOP","110")))):
    print('\n== '+n)
    for x,v in c.most_common(k): print('%6.0f  %s'%(v,x))
