# meet.py FILE...: loudest sample of every quarter second, and the difference with pc.wav in the same folder
import subprocess,sys,array
def s(f): 
    a=array.array('h'); a.frombytes(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','s16le','-ac','2','-ar','44100','-'],capture_output=True).stdout); return a
b=s('pc.wav')
for f in sys.argv[1:]:
    a=s(f); n=len(a)//2; print(f,n,'frames; L',[max(map(abs,a[2*i:2*(i+11025)][0::2])) for i in range(0,n-11024,11025)],'R max',max(map(abs,a[1::2])))
    k=2*44100
    print('  first second against the original, largest difference:',max(abs(x-y) for x,y in zip(a[:k],b[:k])),'; last second:',max(abs(x-y) for x,y in zip(a[-k:],b[-k:])))
