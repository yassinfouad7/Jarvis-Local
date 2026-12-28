"""One-shot Windows OCR. The crop and recognized words stay in memory."""
import sys,asyncio,json,ctypes
from PIL import Image,ImageGrab
from winrt.windows.media.ocr import OcrEngine
from winrt.windows.globalization import Language
from winrt.windows.graphics.imaging import BitmapPixelFormat,SoftwareBitmap
from winrt.windows.storage.streams import Buffer
async def words(im,lang='en-US'):
    engine=OcrEngine.try_create_from_language(Language(lang))
    if not engine:raise RuntimeError('Windows OCR language missing')
    im=im.convert('RGBA')
    scale=min(1.3,2300/max(im.size))
    if abs(scale-1)>.05:im=im.resize((int(im.width*scale),int(im.height*scale)))
    else:scale=1
    raw=im.tobytes('raw','BGRA')
    buf=Buffer(len(raw));buf.length=len(raw)
    memoryview(buf)[:]=raw
    bmp=SoftwareBitmap.create_copy_from_buffer(buf,BitmapPixelFormat.BGRA8,im.width,im.height)
    data=await engine.recognize_async(bmp)
    result=[]
    for l in data.lines:
        line=[]
        for w in l.words:
            r=w.bounding_rect
            line.append([w.text,round(r.x/scale),round(r.y/scale),round(r.width/scale),round(r.height/scale)])
        if line:result.append(line)
    return result
if __name__=='__main__':
    ctypes.windll.user32.SetProcessDPIAware()
    h=int(sys.argv[1]);u=ctypes.windll.user32
    if u.GetForegroundWindow()!=h:raise RuntimeError('Window changed')
    rect=(ctypes.c_long*4)()
    if not u.GetWindowRect(h,ctypes.byref(rect)):raise RuntimeError('Window unavailable')
    im=ImageGrab.grab(bbox=tuple(rect),all_screens=True)
    if u.GetForegroundWindow()!=h:raise RuntimeError('Window changed')
    print(json.dumps(asyncio.run(words(im,sys.argv[2]))))

