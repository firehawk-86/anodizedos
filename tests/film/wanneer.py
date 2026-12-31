import sys
V=1e3/59.95
for p in sys.argv[1:]:
    st={}; draw=0; last=None; out=[]
    for l in open(p):
        w=l.split(maxsplit=2)
        if len(w)<2: continue
        t=int(w[0])/1e6
        if w[1]=="start": st[w[2].strip()]=t
        elif w[1]=="end":
            n=w[2].strip()
            if n=="video-draw": draw=t-st.get(n,t)
            if n=="video-flip":
                if last and t-last>1.5*V and t>5000: out.append((last,st["video-draw"]-last,draw,t-st[n]))
                last=t
    print(p.split("/")[-1]); 
    for a in out: print("  at %.2f s: waited %.1f ms before drawing, drawing %.1f, flip %.1f"%(a[0]/1e3,a[1],a[2],a[3]))
