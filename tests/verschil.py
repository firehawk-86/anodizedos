# verschil.py OLD.png NEW.png...: counts the pixels that differ between pairs of pictures (needs ImageMagick)
import subprocess, sys, numpy as np
def rd(f): return np.frombuffer(subprocess.run(['magick',f,'-depth','8','rgb:-'],capture_output=True,check=True).stdout,np.uint8).astype(np.int16)
for o,n in zip(sys.argv[1::2],sys.argv[2::2]):
    d=np.abs(rd(o)-rd(n)).reshape(-1,3).max(1); w=np.nonzero(d>4)[0]
    print(f'{n}: {d.size} pixels, different {int((d>0).sum())}, by more than 1: {int((d>1).sum())}, more than 4: {w.size}, largest {int(d.max())} of 255', [(int(i%1920),int(i//1920)) for i in w[:6]])
