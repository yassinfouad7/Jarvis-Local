from pathlib import Path
import math, sys, soundfile as sf,numpy as np
from scipy import signal
path=Path(sys.argv[1])
x,s=sf.read(path)
if x.ndim>1:x=x.mean(axis=1)
x=signal.resample_poly(x,24000//math.gcd(s,24000),s//math.gcd(s,24000))
x=signal.sosfilt(signal.butter(2,55,fs=24000,btype='highpass',output='sos'),x)
y=x[:len(x)//240*240].reshape(-1,240)
rms=(y.__pow__(2).mean(1))**.5
ix=np.where(rms>max(.0001,rms.max()*.017))[0]
a=max(0,ix[0]-8)*240;b=(ix[-1]+14)*240
x=x[a:b]
x=x*min(.91/max(abs(x)),.097/np.sqrt(np.mean(x*x)))
sf.write(sys.argv[2],x,24000)
