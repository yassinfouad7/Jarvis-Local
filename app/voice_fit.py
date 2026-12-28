"""Acoustic feature extraction and inference for the JARVIS adapter."""
from voice_engine import *
from scipy import signal,ndimage
from scipy.spatial.distance import cdist
freqs=np.fft.rfftfreq(1024,1/24000)
centers=700*(np.exp(np.linspace(0,np.log(1+11500/700),30))-1)
bank=np.stack([np.interp(freqs,centers,row) for row in np.eye(len(centers))])
def features(x):
    _,_,z=signal.stft(x,24000,nperseg=960,noverlap=720,nfft=1024)
    power=(abs(z.T)**2)
    bands=10*np.log10(power@bank.T+1e-10)
    vol=10*np.log10(power.sum(1)+1e-10)
    return z,np.c_[bands-vol[:,None],vol]
def pace(text):
    t=clean(text).lower()
    return [1,len(t)/40,len(t.split())/8,len(re.findall('[aeiouy]+',t))/12,t.count(',')+t.count(';'),len(re.findall('[.?!]',t[:-1])),int(t.endswith('?')),t.count("'")]
def pair(a,b):
    _,x=features(a);_,y=features(b)
    x=x[x[:,-1]>-47];y=y[y[:,-1]>-47]
    costs=cdist(x,y)/60
    m,n=costs.shape
    costs+=np.abs(np.linspace(0,1,m)[:,None]-np.linspace(0,1,n))*1.5
    d=np.full((m+1,n+1),np.inf);d[0,0]=0
    for i in range(m):
        for j in range(n):d[i+1,j+1]=costs[i,j]+min(d[i,j],d[i,j+1]+.1,d[i+1,j]+.1)
    i,j=m,n;path=[]
    while i and j:
        path.append((i-1,j-1))
        k=np.argmin([d[i-1,j-1],d[i-1,j]+.1,d[i,j-1]+.1])
        i-=int(k!=2);j-=int(k!=1)
    p,q=np.array(path).T
    return x[p],y[q,:-1]-x[p,:-1]
def project(x,params):
    u=(x-params['mean'])/params['std']
    return np.c_[np.ones(len(x)),u,np.exp(-cdist(u,params['centers'],'sqeuclidean')/30)]
def predict(x,params):
    return np.clip((project(x,params)@params['weights'])*params['strength'],-4,4)
def adapt(a,params):
    z,x=features(a)
    corr=ndimage.gaussian_filter(predict(x,params),(2,.8))
    gains=(corr@bank)*np.clip((x[:,-1:]+55)/20,0,1)
    _,b=signal.istft(z*(10**(gains.T/20)),24000,nperseg=960,noverlap=720,nfft=1024)
    b=b[:len(a)]
    b*=min(.922/max(abs(b)),.103/max(np.mean(b**2)**.5,.001))
    return b
