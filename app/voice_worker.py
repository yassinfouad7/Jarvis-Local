"""Serve only the trained JARVIS voice. Keep the model warm across requests."""
from voice_engine import *
from voice_fit import adapt,pace
import io,base64
class LocalVoice:
    def __init__(self):
        self.e=make()
        self.p=dict(np.load(pack/'adapter.npz',allow_pickle=False))
        self.ref,sr=sf.read(model/'jarvis-reference.wav')
        if sr!=24000:raise ValueError('Reinstall the 24 kHz reference.')
        self.prompt=json.loads((pack/'manifest.json').read_text('utf8'))[0]['text']
    def render(self,text):
        p=self.p
        t=np.asarray(pace(text))
        seconds=len(self.ref)/24000
        speed=np.clip((seconds+t@p['baseline'])/(seconds+max(.5,t@p['duration'])),.9,1.02)
        final=bool(re.search(r'\bsir[.?]?\s*$',text,re.I))
        # Keep the address attached to the phrase at the same pitch and pace.
        if final and not re.search(r'(?:s|z|ce|se|sh|ch),\s+sir[.?]?$',text,re.I):
            text=re.sub(r',\s+sir([.?]?)\s*$',r' sir\1',text,flags=re.I)
        x=synth(self.e,text,config(self.ref,self.prompt,speed,4 if final else 3))
        x=adapt(x,p)
        x[-180:]*=np.linspace(1,0,180)
        return np.pad(x,(360,10560 if final else 3200))
if __name__=='__main__':
    voice=LocalVoice()
    for line in sys.stdin:
        try:
            payload=json.loads(line)
            data=voice.render(payload[-1] if isinstance(payload,list) else payload)
            f=io.BytesIO()
            sf.write(f,data,24000,format='WAV',subtype='PCM_16')
            print(base64.b64encode(f.getvalue()).decode(),flush=True)
        except Exception as e:print('ERROR '+str(e).encode('ascii','replace').decode(),flush=True)

