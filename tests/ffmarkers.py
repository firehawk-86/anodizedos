#!/usr/bin/env python3
# ffmarkers.py FILE [MIN_MS] [FROM TO]: time line of the main thread from the markers in a recording of Firefox's own profiler (for builds where the samples stay empty): long events in order, and totals per kind
import json,sys,collections
d=json.load(open(sys.argv[1])); m0=float(sys.argv[2]) if len(sys.argv)>2 else 60; a=float(sys.argv[3]) if len(sys.argv)>3 else 0; b=float(sys.argv[4]) if len(sys.argv)>4 else 1e9
t=[t for t in d['threads'] if t['name']=='GeckoMain'][0]; S=t['stringTable']; tot=collections.Counter(); n=collections.Counter(); r=[]
def txt(x): return ' '.join(str(S[v] if k in('name','filename') and isinstance(v,int) and v<len(S) else v)[:90] for k,v in (x or {}).items() if k not in('type','stack','cause','innerWindowID','category') and not isinstance(v,(dict,list)))
for name,s,e,ph,cat,data in ([*x,None][:6] for x in t['markers']['data']):
    if ph!=1 or e is None or s<a or s>b: continue
    w=e-s; tot[S[name]]+=w; n[S[name]]+=1
    if w>=m0: r.append((s,w,S[name],txt(data)))
for s,w,x,y in sorted(r): print('%7.0f %6.0f ms  %-28s %s'%(s,w,x[:28],y[:150]))
print('\n== totals'); [print('%7.0f ms %5d x %s'%(w,n[k],k)) for k,w in tot.most_common(22)]
