"""Local 16 kHz microphone worker. Only events and recognized text cross the pipe."""
from pathlib import Path
import queue,sys,os,time,json,re,threading,collections
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
import onnxruntime as ort
import sherpa_onnx as sh
ROOT=Path(__file__).resolve().parent.parent/'work'
MODELS=ROOT/'ears'
class Detector:
    def __init__(self):
        o=ort.SessionOptions();o.intra_op_num_threads=1;o.inter_op_num_threads=1
        def load(name):
            model=ort.InferenceSession(str(MODELS/(name+'.onnx')),o,providers=['CPUExecutionProvider'])
            key=model.get_inputs()[0].name
            return lambda x:model.run(None,{key:x})[0]
        self.mel,self.embed,self.wake=map(load,['melspectrogram','embedding_model','hey_jarvis_v0.1'])
        self.tail=np.zeros(480,'f')
        self.frames=np.ones((76,32),'f')
        self.vec=np.zeros((1,16,96),'f')
        self.n=0
    def score(self,x):
        y=np.concatenate((self.tail,x.astype('f')))
        self.tail=y[-480:]
        f=self.mel(y[None]).reshape(-1,32)[-8:]/10+2
        self.frames=np.concatenate((self.frames[len(f):],f))
        self.vec[0,:-1]=self.vec[0,1:].copy()
        self.vec[0,-1]=self.embed(self.frames[None,:,:,None]).reshape(96)
        self.n+=1
        return float(self.wake(self.vec).ravel()[0]) if self.n>=16 else 0.
def recognizer():
    d=ROOT/'sherpa-onnx-whisper-base.en'
    return sh.OfflineRecognizer.from_whisper(encoder=str(d/'base.en-encoder.int8.onnx'),decoder=str(d/'base.en-decoder.int8.onnx'),tokens=str(d/'base.en-tokens.txt'),num_threads=3,tail_paddings=1200)
def transcribe(asr,samples):
    s=asr.create_stream()
    s.accept_waveform(16000,np.asarray(samples,dtype='float32'))
    asr.decode_stream(s)
    text=s.result.text.strip()
    if not text or re.search(r"\b(\w+)(?:\s+\1){2,}\b",text,re.I):
        if not hasattr(transcribe,'backup'):
            d=ROOT/'sherpa-onnx-whisper-base.en'
            transcribe.backup=sh.OfflineRecognizer.from_whisper(encoder=str(d/'base.en-encoder.int8.onnx'),decoder=str(d/'base.en-decoder.int8.onnx'),tokens=str(d/'base.en-tokens.txt'),num_threads=3,tail_paddings=2500)
        a=transcribe.backup;st=a.create_stream();st.accept_waveform(16000,np.asarray(samples,dtype='float32'));a.decode_stream(st)
        text=st.result.text.strip()
    return text
def vad():
    cfg=sh.VadModelConfig()
    cfg.silero_vad.model=str(ROOT/'silero_vad.onnx')
    cfg.silero_vad.threshold=.48
    cfg.silero_vad.min_silence_duration=.44
    cfg.silero_vad.min_speech_duration=.20
    cfg.silero_vad.max_speech_duration=20
    cfg.sample_rate=16000
    return sh.VoiceActivityDetector(cfg,buffer_size_in_seconds=35)
def emit(kind,value=''):
    print(json.dumps([kind,value]),flush=True)



class Listener:
    def __init__(self,out=emit):
        self.det=Detector();self.asr=recognizer();self.vad=vad()
        self.ring=collections.deque(maxlen=32)
        self.sensitive=True
        self.prev=0.
        self.checker=vad()
        self.head=0
        self.cooldown=0
        self.state='standby';self.ticks=0;self.next_wake=0;self.out=out
    def set(self,mode):
        self.vad.reset()
        self.checker.reset();self.head=0
        self.catch=[]
        self.state=mode;self.deadline=self.ticks+125
        self.out('state',mode)
    def retry_wake(self,pcm):
        # Check just the beginning of a missed utterance with local Whisper.
        if not self.sensitive or self.ticks<self.cooldown:return False
        self.checker.accept_waveform(pcm)
        if not self.head and self.checker.is_speech_detected():self.head=self.ticks
        if not self.head:
            if not self.checker.empty():self.checker.reset()
            return False
        if self.checker.empty() and self.ticks-self.head<16:return False
        length=min(31,self.ticks-self.head+11)
        self.head=0;self.checker.reset();self.cooldown=self.ticks+26
        clip=np.concatenate(list(self.ring)[-length:])
        if np.max(abs(clip))<.005:return False
        result=transcribe(self.asr,np.pad(clip,(800,1600)))
        return bool(re.match(r"^\s*(?:hey|hay|he[y]?a|hi|ay|okay|ok|hei)[, .!:-]+(?:jarvis|jarves|jervis|jarvus|jarvish|jarvice|jarvys|jarvises|jar vis|travis)\b",result,re.I))
    def block(self,x):
        self.ticks+=1
        pcm=x.astype('float32')/32768
        self.ring.append(pcm)
        score=self.det.score(x)
        strong=score>.5 or (self.sensitive and (score>.32 or min(score,self.prev)>.115))
        self.prev=score
        if self.state in ('standby','follow') and self.ticks>=self.next_wake and (strong or (self.state=='standby' and self.retry_wake(pcm))):
            self.next_wake=self.ticks+22
            self.out('wake',round(score,3))
            self.set('wake')
            self.catch=list(self.ring)[-22:] if strong else list(self.ring)
            for frame in self.catch:self.vad.accept_waveform(frame)
        elif self.state not in ('wake','follow','manual'):return
        else:
            if self.state!='wake' and not self.vad.is_speech_detected():
                self.catch=self.catch[-11:]
            self.catch.append(pcm)
            self.vad.accept_waveform(pcm)
        if self.vad.is_speech_detected():self.deadline=self.ticks+125
        if not self.vad.empty():
            audio=np.concatenate(self.catch)
            self.vad.pop()
            mode=self.state
            self.out('state','decoding')
            text=transcribe(self.asr,audio)
            match=re.search(r'\b(?:hey[ ,]+)?(?:jarvis|jarves|jervis|jarvus|jarvish|jarvice|javas|jarvys|jarvises|jar vis|hey[ ,]+travis)\b[ ,.!?:-]*',text,re.I) if mode!='manual' else None
            if match:text=text[match.end():]
            text=text.strip(' .,?!-')
            if mode=='wake' and not match and len(text.split())<=2:text=''
            if not text or text.lower() in ('hey','you','thank you for watching','thanks for watching') or text.startswith(('(','[')):
                self.set('manual' if mode=='manual' else 'follow')
            elif mode=='manual':
                self.set('standby');self.out('manual',text)
            elif text.lower() in ('go to sleep','stop listening','goodbye','that is all',"that's all",'cancel','stop','never mind','nevermind'):
                self.set('standby');self.out('sleep')
            elif mode=='wake' and not match:
                self.set('follow')
            else:
                self.set('standby');self.out('command',text)
        elif self.ticks>=self.deadline:self.set('standby')

def main():
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from inputs import Array
    controls=queue.Queue()
    def read():
        for row in sys.stdin:controls.put(row.strip())
        controls.put('quit')
    threading.Thread(target=read,daemon=True).start()
    listener=Listener()
    with Array(emit) as mic:
        listener.set('standby')
        while True:
            while not controls.empty():
                m=controls.get()
                if m=='quit':return
                if m in ('standard','sensitive'):listener.sensitive=m=='sensitive'
                if m in ('manual','standby','follow'):
                    listener.set(m);mic.clear()
            frame=mic.read(listener.state=='wake' or listener.vad.is_speech_detected() or bool(listener.head))
            if frame is not None:listener.block(frame)
if __name__=='__main__':
    try:main()
    except Exception as e:emit('error',str(e)[:180])
