# stukken.py RECORDING SONG FROM SECONDS: every played piece in the recording next to the song (start, jumps, likeness)
import wave,subprocess,sys
import numpy as np
F,G,V,T=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4]
w=wave.open(F); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)[:,0].astype(float)
r=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(V),'-i',G,'-t',T,'-ac','2','-ar','44100','-f','s16le','-'],capture_output=True).stdout,'<i2').reshape(-1,2)[:,0].astype(float)
nz=np.nonzero(a)[0]; br=np.nonzero(np.diff(nz)>22050)[0]; st=[nz[0]]+[nz[i+1] for i in br]; en=[nz[i] for i in br]+[nz[-1]]
c=4096; n=1
while n<len(r)+c: n*=2
R=np.fft.rfft(r,n); cs=np.concatenate([[0],np.cumsum(r*r)]); nr=np.sqrt(cs[c:]-cs[:-c])+1
def zoek(k):
    x=np.fft.irfft(R*np.conj(np.fft.rfft(k,n)),n)[:len(r)-c+1]/nr/(np.sqrt((k*k).sum())+1); p=int(x.argmax()); return p,x[p]
for f,l in zip(st,en):
    o=[(i-f,)+zoek(a[i:i+c]) for i in range(f,l-c,5512)]
    if not o: print('short piece',(l-f)/44100); continue
    d=[(p-t)/44100+V for t,p,q in o]
    print('at %5.1f s: %.2f s long, starts at %.3f in the song, jumps %s, lowest likeness %.3f'%(f/44100,(l-f)/44100,d[0],[(round(o[i][0]/44100,2),round((d[i]-d[i-1])*1000,1)) for i in range(1,len(d)) if abs(d[i]-d[i-1])>0.002],min(q for _,_,q in o)),flush=True)
