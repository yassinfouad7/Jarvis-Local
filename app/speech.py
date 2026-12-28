"""Local speech pipeline: persistent CPU worker, bounded sentence queue, interruptible audio."""
import base64,ctypes,json,queue,subprocess,threading,re,io,wave,time,textwrap
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PY=ROOT.parent/'work/voice/Scripts/python.exe'
def chunks(text):
    text=re.sub(r'\[\d+\]','',text)
    text=re.sub(r'(?<=\d),(?=\d{3}\b)','',text)
    text=re.sub(r'\b(USD|EGP|EUR|GBP|CAD|AUD|AED|SAR|GPU|CPU|USB|HDMI|SSD|AI|API|UI|PC|PDF|URL|HTML|HTTP|DNS|GB|MB|RAM|FPS|VRAM|RTX)\b',lambda m:{'USD':'US dollars','EGP':'Egyptian pounds','EUR':'euros','GBP':'British pounds','CAD':'Canadian dollars','AUD':'Australian dollars','GB':'gigabytes','MB':'megabytes','RAM':'ram','VRAM':'video memory'}.get(m[0],' '.join(m[0])),text)
    text=text.replace('°C',' degrees Celsius').replace('°F',' degrees Fahrenheit').replace('&',' and ').replace('=', ' equals ')
    text=re.sub(r'\b(\d\d?):(\d\d)\b',lambda m:m[1]+(' oh ' if m[2].startswith('0') else ' ')+str(int(m[2])),text)
    text=re.sub(r'[\x60]{3}.*?[\x60]{3}',' Code is shown on screen. ',text[:1200],flags=re.S)
    text=re.sub(r'[*#_<>|]',' ',text)
    text=re.sub(r'\s*\n+\s*','. ',text)
    text=re.sub(r'\.{2,}','.',text).strip()
    for part in re.split(r'(?<=[.!?])\s+',text):
        pieces=textwrap.wrap(part,92,break_long_words=False,break_on_hyphens=False)
        if len(pieces)>1 and pieces[-1].lower().rstrip('?.')=='sir':
            last=pieces.pop();pieces[-1]+=' '+last
        for piece in pieces:
            if re.search('[A-Za-z0-9]',piece):yield piece
class Speech:
    def __init__(self,error):
        self.error=error
        self.work=queue.Queue()
        self.play=queue.Queue(3)
        self.generation=0
        self.pending=0
        self.profile='Jarvis'
        self.cache={}
        self.worker=None
        self.audio=None
        self.lock=threading.Lock()
        self.sound=ctypes.windll.winmm.PlaySoundW
        self.sound.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_uint]
        for task in (self.generate,self.playback):threading.Thread(target=task,daemon=True).start()
    def start(self):
        self.work.put((self.generation,None))
    def cancel(self):
        with self.lock:
            self.generation+=1
            self.pending=0
            if self.audio is not None:self.sound(None,None,0)
            self.audio=None
    def say(self,text):
        self.cancel()
        parts=list(chunks(text))
        self.pending=len(parts)
        for piece in parts:self.work.put((self.generation,piece))
    def done(self,gen):
        with self.lock:
            if gen==self.generation:self.pending=max(0,self.pending-1)
    def close(self):
        self.cancel()
        if self.worker and self.worker.poll() is None:self.worker.terminate()
    def render(self,line):
        key=(self.profile,line)
        if key in self.cache:return self.cache[key]
        if not self.worker or self.worker.poll() is not None:
            self.worker=subprocess.Popen([str(PY),'-I','-u','-c',"import runpy,sys;sys.path.insert(0,sys.argv[1]);runpy.run_module('voice_worker',run_name='__main__')",str(ROOT)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        if line is None:return
        self.worker.stdin.write((json.dumps([self.profile,line])+'\n').encode('ascii'))
        self.worker.stdin.flush()
        data=self.worker.stdout.readline().strip()
        if not data or data.startswith(b'ERROR'):raise RuntimeError('Local voice unavailable')
        audio=base64.b64decode(data,validate=True)
        if len(self.cache)>=32:self.cache.pop(next(iter(self.cache)))
        self.cache[key]=audio
        return audio
    def generate(self):
        while True:
            gen,line=self.work.get()
            if gen!=self.generation:continue
            try:
                wav=self.render(line)
                if wav and gen==self.generation:self.play.put((gen,line,wav))
            except Exception:
                if line:self.done(gen)
                if gen==self.generation:self.error(line,gen)
    def playback(self):
        while True:
            gen,line,wav=self.play.get()
            if gen!=self.generation:continue
            try:
                with wave.open(io.BytesIO(wav)) as obj:duration=obj.getnframes()/obj.getframerate()
                with self.lock:
                    if gen!=self.generation:continue
                    self.audio=ctypes.create_string_buffer(wav)
                    if not self.sound(self.audio,None,7):raise RuntimeError()
                end=time.monotonic()+duration+.09
                while gen==self.generation and time.monotonic()<end:time.sleep(.03)
            except Exception:
                if gen==self.generation:self.error(line,gen)
            finally:self.done(gen)
