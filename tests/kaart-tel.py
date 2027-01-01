import struct,sys
d=open("/tmp/oaproef/tel","rb").read(); n=struct.unpack("=Q",d[:8])[0]; t=struct.unpack(f"={n}Q",d[8:8+8*n]); f=1e6 if t[-1]>1e14 else 1e3 if t[-1]>1e11 else 1e6
v=[(b-a)/1e6 for a,b in zip(t,t[1:])]; v=v[len(v)//5:]; s=sorted(v); m=sum(v)/len(v)
print("%d pictures, %.1f per second, middle %.1f ms, 99%% under %.1f ms, longest %.0f ms, longer than 25 ms: %d"%(len(v),1000/m,s[len(s)//2],s[int(.99*len(s))],s[-1],sum(x>25 for x in v)))
