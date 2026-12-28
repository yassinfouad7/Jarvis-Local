"""Independent mono capture with adaptive source selection, no device setting changes."""
import numpy as np, queue,time,re
class Array:
    def __init__(self,emit):
        self.sources=[];self.emit=emit;self.current=0;self.mark=0
    def __enter__(self):
        import sounddevice as sd
        cards=sd.query_devices()
        candidates=[i for i,x in enumerate(cards) if x['max_input_channels'] and sd.query_hostapis(x['hostapi'])['name']=='MME' and not re.search(r'(?i)mapper|stereo mix|loopback|what u hear|virtual cable|sound capture',x['name'])]
        for i in candidates:
            q=queue.Queue(22)
            def audio(data,n,info,status,q=q):
                if q.full():
                    try:q.get_nowait()
                    except queue.Empty:pass
                q.put_nowait((time.monotonic(),bytes(data)))
            try:
                stream=sd.RawInputStream(device=i,samplerate=16000,channels=1,dtype='int16',blocksize=1280,callback=audio,latency='low')
                stream.start()
            except Exception:continue
            name=cards[i]['name']
            name='Redragon headset' if 'Redragon' in name else 'Realtek array' if 'Realtek' in name else name
            self.sources.append(dict(stream=stream,name=name,q=q,noise=50.,snr=0.,peak=1.,gain=1.,last=time.monotonic()))
        if not self.sources:raise RuntimeError('No microphone available')
        self.emit('device',[d['name'] for d in self.sources])
        return self
    def __exit__(self,*args):
        for d in self.sources:
            try:d['stream'].abort();d['stream'].close()
            except Exception:pass
    def clear(self):
        for d in self.sources:
            with d['q'].mutex:d['q'].queue.clear()
    def read(self,locked):
        first=self.sources[self.current]
        data=[]
        try:block=first['q'].get(timeout=.16)
        except queue.Empty:block=None
        for d in self.sources:
            try:pair=block if d is first else d['q'].get_nowait()
            except queue.Empty:pair=None
            if pair is None:
                data.append(None);continue
            t,x=pair;d['last']=t
            y=np.frombuffer(x,'<i2').astype('f')
            y-=y.mean()
            rms=float(np.sqrt(np.mean(y*y)))
            peak=float(np.max(abs(y)))
            d['noise']+= (.16 if rms<d['noise'] else .007)*(rms-d['noise'])
            d['peak']=max(d['peak']*.94,peak)
            score=20*np.log10((rms+10)/(d['noise']+20))-(10 if peak>32300 else 0)
            d['snr']=max(d['snr']*.73,score,0)
            gain=np.clip(15500/max(d['peak'],1),.65,3.) if rms>max(55,d['noise']*1.6) else 1.
            d['gain']=min(31000/(peak+1),.64*d['gain']+.36*gain)
            data.append((y*d['gain']).astype('int16'))
        if all(a is None for a in data):
            if time.monotonic()-max(d['last'] for d in self.sources)>3:raise RuntimeError('Microphones disconnected. Toggle listening to reconnect.')
            return None
        best=max((i for i,a in enumerate(data) if a is not None),key=lambda i:self.sources[i]['snr'])
        if data[self.current] is None or (not locked and self.sources[best]['snr']>first['snr']+4):
            self.current=best
        if time.monotonic()-self.mark>1:
            self.emit('source',self.sources[self.current]['name'])
            self.mark=time.monotonic()
        return data[self.current]

