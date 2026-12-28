import os, sys, time, json, re, math
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np, soundfile as sf
import sherpa_onnx as so
from num2words import num2words
base=Path(__file__).resolve().parent
model=base.parent/'work'
pack=base/'JarvisVoice'
def make(threads=4):
    d=model/'sherpa-onnx-zipvoice-distill-int8-zh-en-emilia'
    cfg=so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(zipvoice=so.OfflineTtsZipvoiceModelConfig(
        tokens=str(d/'tokens.txt'),encoder=str(d/'encoder.int8.onnx'),decoder=str(d/'decoder.int8.onnx'),
        lexicon=str(d/'lexicon.txt')+','+str(model/'lexicon-en-us.txt')+','+str(base/'extra-en.txt'),vocoder=str(model/'vocos_24khz.onnx')),num_threads=threads,provider='cpu'))
    if not cfg.validate():raise RuntimeError('Check the ZipVoice files.')
    return so.OfflineTts(cfg)
def clean(t):
    t=t.replace('’',"'").replace('—',', ').replace('–',', ').replace('°C',' degrees Celsius').replace('%',' percent').replace('·',', ')
    t=re.sub(r'https?://\S+','link',t)
    for k,v in {'GPU':'G P U','CPU':'C P U','VRAM':'video memory','RAM':'ram','GB':'gigabytes','MiB':'megabytes','RTX':'R T X','AI':'A I','API':'A P I','PC':'P C','Jarvis':'Jarvis'}.items():
        t=re.sub(r'\b'+k+r'\b',v,t)
    t=re.sub(r'\d+(?:\.\d+)?',lambda m:num2words(m[0]) if len(m[0])<9 else ' '.join(num2words(int(c)) for c in m[0] if c.isdigit()),t)
    t=re.sub("[^A-Za-z ,.!?;:'-]+",' ',t)
    return ' '.join(t.split()).strip(" ,")
def config(ref,txt,speed=1.,steps=4):
    c=so.GenerationConfig()
    c.reference_audio=ref.astype('float32')
    c.reference_sample_rate=24000
    c.reference_text=clean(txt)
    c.speed=float(speed)
    c.num_steps=steps
    return c
def synth(engine,text,c):
    result=engine.generate(clean(text),c)
    x=np.asarray(result.samples,dtype='float32')
    if len(x)<3000 or not np.isfinite(x).all() or np.max(abs(x))<.001:raise RuntimeError('Empty voice output')
    return x
