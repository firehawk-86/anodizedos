#!/usr/bin/python3
# gelijk.py [24|25|30] FILE...   how evenly did mpv show a film of so many pictures a second (30) on a screen of 60? Reads mpv --dump-stats.
# 30: every picture should stay 2 refreshes; 24: two after each other 5 (2 and 3); 25: five after each other 12.
import sys, statistics as st
V=1e3/59.95; A=sys.argv[1:]; FPS=int(A.pop(0)) if A[0].isdigit() else 30; K,SOM={30:(1,2),24:(2,5),25:(5,12)}[FPS]   # K pictures together stay SOM refreshes
for p in A:
    start={}; dur={}; ends=[]; drops=0
    for l in open(p):
        w=l.split(maxsplit=2)
        if len(w)<2: continue
        t=int(w[0])/1e6
        if w[1]=="start": start[w[2].strip()]=t
        elif w[1]=="end":
            n=w[2].strip()
            if n in start: dur.setdefault(n,[]).append(t-start[n])
            if n=="video-flip": ends.append((start[n],t))
        elif w[1]=="drop-vo": drops+=1
    ends=[e for e in ends if e[0]>ends[0][0]+4000]; b=[e[0] for e in ends]; e=[x[1] for x in ends]
    iv=[y-x for x,y in zip(b,b[1:])]; ie=[y-x for x,y in zip(e,e[1:])]
    def oneven(t):   # the picture appears at the first refresh after the flip; the phase of the screen is unknown, so take the mean and the best over all phases
        r=[]
        for k in range(24):
            q=[int((x-t[0]+k*V/24)//V) for x in t]; d=[y-x for x,y in zip(q,q[1:])]; r.append(sum(1 for i in range(0,len(d)-K+1,K) if sum(d[i:i+K])!=SOM)*K)
        return st.mean(r), min(r), max(r)
    m,l,h=oneven(b); m2,l2,h2=oneven(e); s=lambda v:"median %.1f, 95%% %.1f, max %.1f ms"%(st.median(v),sorted(v)[int(.95*len(v))],max(v))
    if st.median(iv)<25:   # tied to the screen: mpv flips at every refresh
        late=sum(max(0,round(x/V)-1) for x in ie); print(f"{p.split('/')[-1]}: tied to the screen, {len(b)} refreshes, left out {drops}, refreshes missed {late} = {100*late/len(ie)*SOM/K:.1f}% of the pictures"); 
        for n in ("video-draw","video-flip"): print(f"  {n}: {s(dur[n][240:])}")
        continue
    print(f"{p.split('/')[-1]}: {len(b)} pictures, left out {drops}\n  between two pictures: spread {st.pstdev(iv):.2f} ms, end of flip {st.pstdev(ie):.2f} ms, longer than 1.3 pictures: {sum(1 for x in ie if x>1300/FPS)}\n  not {SOM} refreshes for {K} together: by start of flip {100*m/len(iv):.1f}% (best phase {100*l/len(iv):.1f}%, worst {100*h/len(iv):.1f}%), by end {100*m2/len(iv):.1f}% ({100*l2/len(iv):.1f}%, worst {100*h2/len(iv):.1f}%)")
    for n in ("video-draw","video-flip","draw"): 
        if n in dur: print(f"  {n}: {s(dur[n])}")
