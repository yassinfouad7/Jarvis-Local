"""Spoken and symbolic Windows key chords."""
import re,string
mapping={'backspace':8,'tab':9,'clear':12,'enter':13,'shift':16,'ctrl':17,'alt':18,'pause':19,'caps lock':20,'escape':27,'space':32,'page up':33,'page down':34,'end':35,'home':36,'left':37,'up':38,'right':39,'down':40,'print screen':44,'insert':45,'delete':46,'win':91,'right win':92,'menu':93,'num multiply':106,'num plus':107,'num minus':109,'num decimal':110,'num divide':111,'num lock':144,'scroll lock':145,'left shift':160,'right shift':161,'left ctrl':162,'right ctrl':163,'left alt':164,'right alt':165,'browser back':166,'browser forward':167,'refresh page':168,'browser home':172,'mute':173,'volume down':174,'volume up':175,'next track':176,'previous track':177,'media stop':178,'play pause':179,'semicolon':186,'equals':187,'comma':188,'minus':189,'period':190,'slash':191,'backtick':192,'left bracket':219,'backslash':220,'right bracket':221,'quote':222}
mapping.update({i:ord(i.upper()) for i in string.ascii_lowercase+string.digits})
mapping.update({f'f{i}':111+i for i in range(1,25)})
mapping.update({f'num {i}':96+i for i in range(10)})
aliases={'space bar':'space','the space bar':'space','spacebar':'space','space button':'space','return':'enter','esc':'escape','del':'delete','ins':'insert','pageup':'page up','pagedown':'page down','pgup':'page up','pgdn':'page down','back space':'backspace','capslock':'caps lock','full stop':'period','apostrophe':'quote','hyphen':'minus','dash':'minus','forward slash':'slash','equal':'equals','back slash':'backslash','printscreen':'print screen','context menu':'menu','break':'pause','play':'play pause','pause video':'play pause','pause media':'play pause','play media':'play pause','next song':'next track','previous song':'previous track','mute volume':'mute','plus':'equals',**dict(zip(";,./\u0060[\\]'=-",['semicolon','comma','period','slash','backtick','left bracket','backslash','right bracket','quote','equals','minus']))}
shifted=dict(zip('!@#$%^&*()','1234567890'));shifted.update({'+':'equals','?':'slash','_':'minus','<':'comma','>':'period',':':'semicolon','"':'quote','{':'left bracket','}':'right bracket','|':'backslash','~':'backtick','exclamation mark':'1','question mark':'slash','at sign':'2','underscore':'minus'})
phrases={'select all':'ctrl a','copy':'ctrl c','copy selection':'ctrl c','paste':'ctrl v','paste as plain text':'ctrl shift v','cut':'ctrl x','undo':'ctrl z','redo':'ctrl y','save':'ctrl s','save as':'ctrl shift s','find':'ctrl f','find on page':'ctrl f','bold':'ctrl b','italic':'ctrl i','underline':'ctrl u','open a new tab':'ctrl t','new tab':'ctrl t','close tab':'ctrl w','reopen closed tab':'ctrl shift t','next tab':'ctrl tab','previous tab':'ctrl shift tab','switch tabs':'ctrl tab','switch apps':'alt tab','refresh':'ctrl r','refresh page':'ctrl r','fullscreen':'f11','full screen':'f11','address bar':'ctrl l','zoom in':'ctrl equals','zoom out':'ctrl minus','reset zoom':'ctrl 0','show desktop':'win d','go back':'alt left','go forward':'alt right','play pause':'play pause','pause video':'play pause','pause the video':'play pause','resume video':'play pause','play video':'play pause','pause music':'play pause','resume music':'play pause','mute audio':'mute','volume up':'volume up','volume down':'volume down','next track':'next track','previous track':'previous track','skip track':'next track'}
modifiers={'ctrl':17,'alt':18,'shift':16,'win':91}
def canonical(t):
    t=t.strip().lower().replace('control','ctrl').replace('windows','win').replace('option','alt').replace('numpad','num').replace('number pad','num')
    t=re.sub(r'\b(?:the |letter |key named )','',t)
    t=re.sub(r' (?:key|button)$','',t)
    t=re.sub(r'\b(?:arrow )?(left|right|up|down)(?: arrow)?\b',r'\1',t)
    t=re.sub(r'^(?:function |f )(\d+)$',r'f\1',t)
    t=re.sub(r'^(?:hotkey |shortcut )','',t)
    if t not in mapping:t=phrases.get(t,t)
    mods=[]
    while True:
        m=re.match(r'^(ctrl|shift|alt|win)(?:\s*\+\s*|\s*-\s*|\s+(?:plus |and |key )?)(.+)$',t)
        if not m:break
        if m[1] not in mods:mods.append(m[1])
        t=m[2].strip()
    if t in shifted or t=='plus' and not mods:
        t=shifted.get(t,'equals')
        if 'shift' not in mods:mods.append('shift')
    t=aliases.get(t,t)
    if t not in mapping:raise ValueError('I missed the key name. Try “press space bar” or “press control plus shift plus T”.')
    if {'ctrl','alt'}.issubset(mods) and t=='delete':raise ValueError('Windows handles that system shortcut directly.')
    return ' '.join(mods+[t])
def codes(t):
    v=canonical(t);chord=[]
    while v not in mapping:
        m,v=v.split(' ',1);chord.append(modifiers[m])
    return chord+[mapping[v]]
extended={33,34,35,36,37,38,39,40,44,45,46,91,92,93,111,144,163,165,*range(166,180)}

