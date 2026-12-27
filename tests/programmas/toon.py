import sys, numpy as np, subprocess
for f in sys.argv[1:]:
    b=subprocess.run(["ffmpeg","-v","error","-i",f,"-f","s16le","-ac","2","-ar","44100","-"],capture_output=True).stdout
    a=np.frombuffer(b,"<i2").reshape(-1,2).astype(float)
    if len(a)<8192: print(f[-6:],"too short",len(a)); continue
    x=a[len(a)//3:len(a)//3+32768]; 
    for c in (0,1):
        s=np.abs(np.fft.rfft(x[:,c]*np.hanning(len(x)))); k=s.argmax(); h=s[max(0,k-6):k+7]; print(f[-5:],"LR"[c],"peak %.1f Hz"%(k*44100/len(x)),"share of the tone %.1f%%"%(100*(h**2).sum()/(s**2).sum()),"level %d"%np.abs(x[:,c]).max())
