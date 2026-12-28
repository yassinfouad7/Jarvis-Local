"""Install into this checkout only. Download data from pinned upstream releases."""
from pathlib import Path
import hashlib, os, shutil, subprocess, sys, tarfile, urllib.request, time

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work'
ASR='sherpa-onnx-whisper-base.en'
TTS='sherpa-onnx-zipvoice-distill-int8-zh-en-emilia'
SHERPA='https://github.com/k2-fsa/sherpa-onnx/releases/download/'
WAKE='https://github.com/dscripka/openWakeWord/releases/download/v0.5.1/'
LISTEN=[
 ('ears/embedding_model.onnx', WAKE+'embedding_model.onnx','70D164290C1D095D1D4EE149BC5E00543250A7316B59F31D056CFF7BD3075C1F'),
 ('ears/hey_jarvis_v0.1.onnx', WAKE+'hey_jarvis_v0.1.onnx','94A13CFE60075B132F6A472E7E462E8123EE70861BC3FB58434A73712EE0D2CB'),
 ('ears/melspectrogram.onnx',WAKE+'melspectrogram.onnx','BA2B0E0F8B7B875369A2C89CB13360FF53BAC436F2895CCED9F479FA65EB176F'),
 ('silero_vad.onnx',SHERPA+'asr-models/silero_vad.onnx','9E2449E1087496D8D4CABA907F23E0BD3F78D91FA552479BB9C23AC09CBB1FD6'),
 ('base.tar.bz2',SHERPA+'asr-models/'+ASR+'.tar.bz2','475BC7052CE299C007F6D5D5407BA8601F819A2867F6EECEE510ED17DF581542')]
NEURAL=[
 ('vocos_24khz.onnx',SHERPA+'vocoder-models/vocos_24khz.onnx','BCB3B970E384161C4D634F0BB9E999FF1C471B34C9BC0B1049A5014065ED3CC0'),
 ('lexicon-en-us.txt',SHERPA+'tts-models/lexicon-en-us.txt','8B67AE549A465EEE78F92ECB74644AD90C3C58CE65F19C68BAF85878A10EF73A'),
 ('zipvoice.tar.bz2',SHERPA+'tts-models/'+TTS+'.tar.bz2','77219C8B40F4EE8D73A7F902305FF6C1128EF9B54461C41B4CA6ED890B6C2803')]
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest().upper()
def download(name,url,expected):
    out=WORK/name
    out.parent.mkdir(exist_ok=True,parents=True)
    if out.is_file() and digest(out)==expected:return out
    temp=out.with_suffix(out.suffix+'.part')
    for i in range(3):
        try:
            print('Downloading',name,flush=True)
            with urllib.request.urlopen(url,timeout=90) as r,temp.open('wb') as f:
                shutil.copyfileobj(r,f,1024*1024)
            if digest(temp)!=expected:raise ValueError(f'Checksum mismatch for {name}. Refusing this file.')
            temp.replace(out)
            return out
        except OSError:
            if i==2:raise
            time.sleep(1+i)
def assets(items):
    for row in items:
        path=download(*row)
        if row[0].endswith('.tar.bz2'):
            folder,files=(ASR,['base.en-encoder.int8.onnx','base.en-decoder.int8.onnx','base.en-tokens.txt']) if items is LISTEN else (TTS,['encoder.int8.onnx','decoder.int8.onnx','lexicon.txt','tokens.txt'])
            dest=WORK/folder
            dest.mkdir(exist_ok=True)
            print('Installing',folder,flush=True)
            pending=set(files)
            with tarfile.open(path,'r|bz2') as tf:
                for member in tf:
                    filename=member.name.rsplit('/',1)[-1]
                    if member.isfile() and filename in pending and member.name in (folder+'/'+filename,'./'+folder+'/'+filename):
                        tmp=dest/(filename+'.part')
                        with tf.extractfile(member) as src,tmp.open('wb') as dst:shutil.copyfileobj(src,dst)
                        tmp.replace(dest/filename)
                        pending.remove(filename)
            if pending:raise RuntimeError(f'Missing files: {pending}')
def setup():
    os.chdir(ROOT)
    flags=sys.argv[1:]
    if any(arg not in ('--text-only','--voice','--neural') for arg in flags):raise SystemExit('Options: --text-only, --voice, --neural')
    if not flags:flags=['--voice','--neural']
    print('Default setup enables Hey Jarvis and the JARVIS voice. Personal, noncommercial use. See THIRD_PARTY.md.')
    if '--text-only' in flags and len(flags)>1:raise SystemExit('Use --text-only by itself.')
    WORK.mkdir(exist_ok=True)
    for env,version,requirements in [('runtime','3.14','requirements-ui.txt'),('voice','3.11','requirements-workers.txt')]:
        p=WORK/env/'Scripts/python.exe'
        if not p.exists():subprocess.run(['uv','venv','--python',version,str(WORK/env)],check=True)
        subprocess.run(['uv','pip','install','--python',str(p),'-r',requirements],check=True)
    if '--voice' in flags:assets(LISTEN)
    if '--neural' in flags:
        assets(NEURAL)
        ref=download('jarvis-reference.mp3','https://raw.githubusercontent.com/FlynnCruse/openpeon-jarvis/main/sounds/input_26.mp3','84C76D46C5FCA834CADC9BD24320900360E6A7F052EFFBA0F9A54FBB71D1C738')
        subprocess.run([str(WORK/'voice/Scripts/python.exe'),'-I',str(ROOT/'tools/reference.py'),str(ref),str(WORK/'jarvis-reference.wav')],check=True)
    print('Installation finished. Settings and model selection stay on this device.')
if __name__=='__main__':setup()

