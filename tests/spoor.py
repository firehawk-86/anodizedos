"""spoor.py: 3D state at the first draws in tests/run/spoor.txt (what X/glamor really sends), next to what tests/teken3d.c writes"""
import re,sys
want=int(sys.argv[1]) if len(sys.argv)>1 else 1
st={};src={};us=[];pvs=[];n=0;idx=None
for l in open('tests/run/spoor.txt'):
    f=l.split()
    if f[0] in 'WM' and len(f)==3:
        a,v=int(f[1],16),int(f[2],16)
        if a==0x4250: idx=v; continue
        if a==0x4254: us.append((idx,v)); continue
        if a==0x2200: pi=v; continue
        if a in(0x2208,0x2204,0x220c,0x2210,0x2214): pvs.append((pi,v)); continue
        st[a]=v;src[a]=f[0]
    elif f[0]=='P' and f[1] in('28','29','2a','34','35','36'):
        n+=1
        if n==want: draw=l; break
print('draw',n,':',draw.strip()[:400]); print('US words:',[f'{i:x}:{v:08x}' for i,v in us][-24:]); print('PVS words:',len(pvs),[f'{i:x}:{v:08x}' for i,v in pvs][-16:])
import json; json.dump({f'{a:04x}':f'{v:08x}' for a,v in st.items()},open('tests/run/spoor-staat.json','w'))
row=[f"{a:04x}{'*' if src[a]=='M' else ''}={st[a]:08x}" for a in sorted(st) if st[a] or a in (0x2084,)]
print('nonzero state (* = kernel):'); 
for i in range(0,len(row),8): print('  '+' '.join(row[i:i+8]))
print('written as zero:',' '.join(f'{a:04x}' for a in sorted(st) if not st[a] and src[a]=='W'))
