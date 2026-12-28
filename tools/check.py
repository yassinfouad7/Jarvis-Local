"""Offline dependency and model checks, followed by one request to the configured server."""
import sys,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'app'))
import desktop,studio,connection,win32com.client,pythoncom,uiautomation
from setup import LISTEN,WORK,ASR,digest
print("Windows UI imports passed.",flush=True)
worker=WORK/'voice/Scripts/python.exe'
subprocess.run([str(worker),'-I','-c',
    "import sounddevice,sherpa_onnx,onnxruntime,winrt.windows.devices.geolocation,winrt.windows.media.ocr,ddgs,PIL,soundfile,scipy; print('Worker imports passed.')"],check=True)
if (WORK/'ears').exists():
    for name,url,expected in LISTEN[:-1]:
        if not (WORK/name).exists() or digest(WORK/name)!=expected:sys.exit('Incomplete listening files. Run Setup.cmd --voice.')
    subprocess.run([str(worker),'-I','-c',
        'import sys;sys.path.insert(0,sys.argv[1]);import ears;ears.Listener();print("Wake detection, Whisper and VAD loaded.")',str(root/'app')],check=True)
else:print("Listening models skipped. Typed mode is available.")
if (WORK/'vocos_24khz.onnx').exists():
    from speech import Speech
    voice=Speech(lambda *args:None)
    try:
        if not voice.render("Ready, sir.").startswith(b"RIFF"):sys.exit("Speech could not be generated.")
        print("JARVIS speech generation passed.",flush=True)
    finally:voice.close()
print("Checking local chat. No microphone, screenshot or personal history is used.",flush=True)
try:connection.probe(connection.load())
except Exception as exc:sys.exit(str(exc)+' See docs/MODELS.md.')
print("Ready. Start Jarvis.cmd opens the assistant.")

