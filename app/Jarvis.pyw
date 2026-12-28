from core import *
import handsfree as hf, desktop as desk, daily, intent,ctypes,pythoncom,tasks
from studio import Panel,Bridge,style,QApplication,QMessageBox,QDialog,QTimer,QListWidget,QCheckBox,QComboBox,QLineEdit,Qt,box,QHBoxLayout,btn,label
from speech import Speech
import sys
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('JarvisLocal.Beta.Assistant')
app=QApplication(sys.argv);app.setStyle('Fusion');app.setStyleSheet(style)
root=Bridge()
ui=Panel(lambda *a:command_ui(*a))
mic=hf.Mic()
mic_pref=DATA/'microphone-off'
desktop_pref=DATA/'desktop-off'
web_pref=DATA/'web-off'
geo_pref=DATA/'location-off'
standard_wake=DATA/'standard-wake'
first=DATA/'initialized'
if not first.exists():
    for flag in (desktop_pref,web_pref,geo_pref):flag.touch()
    first.touch()
voice_file=DATA/'selected-voice'
work=ROOT.parent/'work'
can_listen=(work/'ears/hey_jarvis_v0.1.onnx').exists() and (work/'sherpa-onnx-whisper-base.en/base.en-tokens.txt').exists()
mode='Off' if voice_file.exists() and voice_file.read_text().strip()=='Off' else 'Jarvis'
def sensitivity(enabled):
    preference(standard_wake,not enabled)
    mic.tell('sensitive' if enabled else 'standard')
ticket=None
ticket_lock=threading.Lock()
def take_ticket(new=None):
    global ticket
    with ticket_lock:
        old,ticket=ticket,new
        return old
def setinfo(text):
    root.after(0,ui.info.setText,text[:96])
def add(t,tag='text'):
    clean=intent.emoji.sub('',t).replace('!','.') if tag=='text' else t
    if clean:root.after(0,ui.append,clean,tag)
def say(t,tag='text'):add((intent.address(t) if tag=='text' else t)+'\n\n',tag)
def stream_answer(pieces):
    # Hold the last few words so punctuation stays natural as the answer streams.
    raw='';shown=0
    for piece in pieces:
        raw+=piece
        end=raw.rfind(' ',shown,max(0,len(raw)-14))
        if end>shown:add(raw[shown:end]);shown=end
    tail=raw[shown:]
    add((' ' if shown else '')+intent.address(tail)+'\n\n')
    return raw
def preference(path,off):
    if off:path.touch()
    else:path.unlink(missing_ok=True)
def ask(title,text,**kwargs):
    done=threading.Event();result=[]
    def show():
        if not cancel.is_set():
            q=QMessageBox(ui);q.setWindowTitle(title);q.setTextFormat(Qt.PlainText);q.setText(text);q.setStandardButtons(QMessageBox.Yes|QMessageBox.No);q.setDefaultButton(QMessageBox.No)
            result.append(q.exec()==QMessageBox.Yes)
        done.set()
    root.after(0,show)
    while not done.wait(.15):
        if cancel.is_set():return False
    return bool(result and result[0] and not cancel.is_set())
def settings():
    dialog,v=ui.dialog('Settings')
    def check(name,flag,fn):
        x=QCheckBox(name);x.setChecked(flag);x.toggled.connect(fn);v.addWidget(x);return x
    micbox=check('Listen for “Hey Jarvis” on available microphones',bool(mic.p),lambda _:toggle_mic())
    if not can_listen:micbox.setEnabled(False);micbox.setText('Run Setup.cmd --voice to enable microphones')
    check('Enhanced wake detection with local phrase verification',not standard_wake.exists(),sensitivity)
    v.addWidget(label('Inputs   /   '+(', '.join(ui.devices) or 'Muted')))
    v.addWidget(label('Selected   /   '+(ui.source or 'Waiting for speech')))
    check('Desktop keyboard, mouse and screen commands',not desktop_pref.exists(),lambda yes:(stop(),preference(desktop_pref,not yes)))
    check('Web search, weather and currency data',not web_pref.exists(),lambda yes:(preference(web_pref,not yes),sync()))
    check('Use Windows location for weather without a saved city',not geo_pref.exists(),lambda yes:preference(geo_pref,not yes))
    detail=label('Weather uses coordinates rounded to 0.1°. A saved weather city takes priority.');detail.setWordWrap(True);v.addWidget(detail)
    v.addWidget(label('VOICE','section'))
    check('Speak replies in the JARVIS voice',mode=='Jarvis',lambda on:choose('Jarvis' if on else 'Off'))
    row=box(QHBoxLayout);row.addWidget(btn('Test voice',preview,0xe767,'small'));row.addWidget(label('JARVIS   /   Voice 3'));row.addStretch();v.addLayout(row)
    bottom=box(QHBoxLayout);bottom.addWidget(btn('Reconnect model',lambda:start(boot),0xe72c));bottom.addStretch();bottom.addWidget(btn('Done',dialog.accept,0xe73e,'new'));v.addLayout(bottom);dialog.exec()
def choose(s):
    global mode
    silence();mode=s;voice_file.write_text(s);sync()
def sync():
    ui.voice.setText('  '+mode)
    ui.web.setText('  '+('Web off' if web_pref.exists() else 'Web on'))
def picker(kind):
    dialog,v=ui.dialog({'memory':'Memory','windows':'Open windows','library':'Command library'}[kind])
    search=QLineEdit();search.setPlaceholderText('Filter…');v.addWidget(search)
    listing=QListWidget();v.addWidget(listing)
    samples=['Weather in Giza','Weather near me','Common conversion rates today','Convert 50 dollars to Egyptian pounds','Time in Tokyo','Forecast in Rome','Sunset in Paris','Search for local language models','PC status','Open Notepad','Press space bar','Play pause','Next track','Volume up','Press control shift T','Switch tabs','Zoom in','Press F11','Read my screen','List screen labels','Click item two','Scroll down','Type good morning','Set a timer for 5 minutes','Focus timer','Cancel timer','Convert 12 miles to km','15% of 360','Remember I prefer short summaries','Note Buy coffee','What time is it','List windows','/chat Explain this in detail']
    samples[0:0]=['Skip ad on YouTube','Play YouTube','Pause YouTube','Press spacebar on YouTube','Click here']
    samples[0:0]=['Open Google and search for lunar eclipses','Open Notepad and type meeting notes','Press Control L then press Escape','Find and click the video settings','Summarize my screen','Maximize this window','Snap window left']
    data=memory() if kind=='memory' else windows() if kind=='windows' else list(enumerate(samples))
    for _,name in data:listing.addItem(name.replace('\n',' '))
    if not data:search.setPlaceholderText('No entries yet')
    def filt(t):
        for i,(_,name) in enumerate(data):listing.item(i).setHidden(t.casefold() not in name.casefold())
    search.textChanged.connect(filt)
    def select(task):
        i=listing.currentRow()
        if i<0 or listing.item(i).isHidden():return
        h,text=data[i]
        if kind=='library':dialog.accept();ui.entry.setPlainText(text);ui.entry.setFocus();return
        if kind=='memory':
            if QMessageBox.question(dialog,'Memory','Forget this selected fact?',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)==QMessageBox.Yes:memory('delete',h);dialog.accept()
            return
        dialog.accept()
        if not gui.IsWindow(h) or gui.GetWindowText(h)!=text:return
        try:
            if task=='summary':
                if QMessageBox.question(ui,'Read Notepad','Read up to 3,000 characters from this tab locally?')==QMessageBox.Yes:start(lambda:respond('Summarize this briefly.',h))
            else:control(h,task)
        except Exception:say('Could not control that window.','hint')
    row=box(QHBoxLayout)
    actions=['Focus','Minimize','Maximize','Restore','Summary'] if kind=='windows' else ['Forget'] if kind=='memory' else ['Use command']
    for t in actions:row.addWidget(btn(t,lambda t=t:select(t.lower()),0,'small'))
    v.addLayout(row)
    if kind!='memory':listing.itemDoubleClicked.connect(lambda _:select('focus'))
    dialog.exec()
def command_ui(k,arg=None):
    if k=='quit':shutdown();return
    if k=='send':
        if busy:stop()
        else:send()
    elif k=='query':send(arg)
    elif k=='stop':stop()
    elif k=='mic':toggle_mic()
    elif k=='dictate':manual()
    elif k=='web':preference(web_pref,not web_pref.exists());sync()
    elif k in ('settings','voices'):settings()
    elif k=='windows' and desktop_pref.exists():setinfo('Enable desktop controls in Settings first.')
    elif k in ('library','windows','memory'):picker(k)
    elif k=='notes':os.startfile(str(DATA))
    elif k=='copy':app.clipboard().setText(ui.last.strip());setinfo('Copied to clipboard')
    elif k=='repeat' and not busy:cancel.clear();silence();speak(ui.last)
    elif k in ('clear','restore') and not busy:
        stop();ui.fresh(history,arg);setinfo('Enter to send    ·    Ctrl+K for commands    ·    Esc to stop')
def heartbeat():
    ui.confirm.setVisible(ticket is not None)
    ui.mic.setText('  '+('Muted' if not mic.p else {'standby':'Listening','wake':'Listening…','follow':'Follow-up','manual':'Dictating','decoding':'Transcribing'}.get(mic_state,'Starting…')))
    ui.mic.setToolTip(('Active input: '+ui.source+'  /  Click to mute') if mic.p else 'Enable microphones')
    talking=bool(neural.pending)
    ui.state.setText('Working…' if busy else 'Speaking' if talking else 'Listening for a follow-up' if mic_state=='follow' else '')
    ui.engine.setText('Model connected' if ready else 'Connecting…' if busy else 'Model offline')
    ui.greeting.setText('Listening for “Hey Jarvis”' if mic.p else 'What can I help you with?')
    if busy!=ui.active:
        from studio import icon
        ui.active=busy;ui.sendbtn.setIcon(icon(0xe71a if busy else 0xe74a,'#171b29'))
    if ui.halo.isVisible() and not ui.isMinimized() and (busy or talking or mic_state in ('wake','follow','decoding')):
        ui.halo.phase+=.12;ui.halo.update()
    root.after(110,heartbeat)
timer=None
deadline=0
def schedule(seconds):
    global timer,deadline
    deadline=time.monotonic()+seconds
    if timer:timer.stop();timer.deleteLater()
    timer=QTimer(root);timer.setSingleShot(True);timer.timeout.connect(lambda:alarm(seconds));timer.start(seconds*1000)
def shortcut(q):
    t=q.lower().strip(' .,?!')
    if t in ('stop timer','cancel timer','cancel the timer'):
        if deadline>time.monotonic():root.after(0,unschedule);return 'Timer cancelled.'
        return 'No timer is running.'
    if t in ('time left','how much time is left','timer status'):
        left=int(deadline-time.monotonic()+.999)
        return f'{left//60} minutes and {left%60} seconds left.' if left>0 else 'No timer is running.'
    return intent.convert(q)
def unschedule():
    global deadline
    deadline=0
    if timer:timer.stop()

def voice_error(line,gen):
    if gen==neural.generation:setinfo('JARVIS voice unavailable. Run Check Setup.cmd to verify the local files.')
neural=Speech(lambda line,gen:root.after(0,voice_error,line,gen))
def silence():neural.cancel()
def speak(text):
    if not cancel.is_set() and mode=='Jarvis':neural.say(intent.address(text))
def preview():
    if busy:return
    cancel.clear();mic.tell('standby')
    silence()
    if mode=='Off':choose('Jarvis')
    speak('Your local assistant is ready, sir.')
def shutdown():
    cancel.set();mic.close();neural.close();app.quit()
def stop():
    global follow,pending_question
    take_ticket()
    follow=False;pending_question=None
    mic.tell('standby')
    cancel.set();silence()
def control(i,k):
    if k=='focus':
        if gui.IsIconic(i):gui.ShowWindow(i,9)
        gui.SetForegroundWindow(i)
    else:gui.ShowWindow(i,{'minimize':6,'maximize':3,'restore':9}[k])
busy=False;cancel=threading.Event();history=[];ready=False
follow=False;pending_question=None;quiet_since=0;mic_state='starting'
def toggle_mic():
    if not can_listen:setinfo('Run Setup.cmd --voice, then restart Jarvis.');return
    global follow,mic_state,pending_question
    take_ticket()
    follow=False;pending_question=None
    if mic.p:
        mic.close();mic_state='off'
        preference(mic_pref,True)
    else:
        mic_state='starting';ui.devices.clear()
        try:
            mic.start();mic.tell('standard' if standard_wake.exists() else 'sensitive');preference(mic_pref,False)
        except Exception as ex:
            say(str(ex),'hint')
def manual():
    if not can_listen:setinfo('Run Setup.cmd --voice, then restart Jarvis.');return
    if busy:return
    stop()
    if not mic.p:
        start(dictate);return
    mic.tell('manual')
def poll_mic():
    global follow,quiet_since,mic_state,pending_question
    try:
        if ticket and (time.monotonic()>ticket.expires or ctypes.windll.user32.GetAsyncKeyState(27)&0x8000):
            take_ticket();say('Desktop request expired or cancelled.','hint')
        for kind,v in mic.read():
            if kind=='device':ui.devices=v
            elif kind=='source':ui.source=v
            elif kind=='error':
                toggle_mic();say('Microphone: '+v,'hint')
            elif kind=='state':
                mic_state=v
            elif kind=='wake':
                follow=False;pending_question=None
                cancel.set();silence()
            elif kind=='sleep':
                stop()
            elif kind=='manual':ui.entry.insertPlainText(v)
            elif kind=='command':
                pending_question=v
        if pending_question and not busy:
            q=pending_question;pending_question=None;send(q,True)
        if follow and mic.p:
            if busy or neural.pending:
                quiet_since=0
            elif not quiet_since:quiet_since=time.monotonic()
            elif time.monotonic()-quiet_since>.30:
                follow=False;mic.tell('follow')
    finally:root.after(40,poll_mic)
def finish():
    global busy
    busy=False;ui.entry.setFocus()
def start(fn):
    global busy
    if busy:return
    busy=True;cancel.clear();silence();setinfo('Working…')
    def work():
        pythoncom.CoInitialize()
        try:fn()
        except Exception as e:
            if not cancel.is_set():say(str(e) or type(e).__name__,'hint')
        finally:
            pythoncom.CoUninitialize();root.after(0,finish)
    threading.Thread(target=work,daemon=True).start()
def boot():
    global ready
    ready=False
    try:connect()
    except Exception as e:
        setinfo('Run Connect Model.cmd, then restart Jarvis.');say(str(e),'hint');return
    ready=True;setinfo('Ctrl+K for commands    ·    Ctrl+M to mute    ·    Esc to stop')
def dictate():
    setinfo('Listening…')
    t=listen(cancel)
    if not cancel.is_set():
        if t:root.after(0,ui.entry.insertPlainText,t)
        else:say('No speech recognized. Try the headset microphone.','hint')
def alarm(seconds):
    mic.tell('standby');root.bell();speak('Your timer is up.');say('Your timer is up.')
def action(k,v):
    v=v.strip()
    if k=='status':return stats()
    if k=='time':return datetime.datetime.now().strftime('%A, %d %B %Y  •  %H:%M')
    if k=='math':return v+' = '+calc(v)
    if k=='windows':return '\n'.join(title for _,title in windows()) or 'No other windows.'
    if k in ('open','focus','note') and desktop_pref.exists():raise ValueError('Desktop controls are off.')
    if k=='open':launch(v);return 'Requested '+v+'.'
    if k=='remember':
        if not 0<len(v)<=500:raise ValueError('Save a fact of 1–500 characters.')
        memory('save',v);return 'Saved in local memory.'
    if k=='focus':
        choices=[h for h,t in windows() if v and v.lower() in t.lower()]
        if len(choices)!=1:raise ValueError('Use Windows to select the exact window.')
        control(choices[0],'focus');return 'Switched windows.'
    if k=='note':
        path=save_note(v);subprocess.Popen([str(SYS/'notepad.exe'),str(path)]);return 'Saved and opened '+path.name
    if k=='timer':
        n=int(v)
        if not 1<=n<=86400:raise ValueError('Choose a duration from 1 second to 24 hours.')
        root.after(0,schedule,n);return f'Timer set for {n} seconds. Keep Jarvis open.'
    raise ValueError('Unknown tool.')
def desktop_reply(q,enabled,spoken,web):
    old=take_ticket()
    try:
        action=tasks.route(q,enabled,web,cancel)
        if action is not None:
            answer,pending=action
            if cancel.is_set():return True
            add('DESKTOP   /   LOCAL\n','bot')
            if pending:
                take_ticket(pending)
                text='Confirm '+pending.description()+'?'
                say(text);setinfo('Say “confirm action” or “cancel”')
                root.after(0,speak,'Please check the proposed action on screen.')
            else:
                say(answer);setinfo('Completed')
                if len(answer)>45:root.after(0,speak,answer)
            return True
    except Exception as ex:
        text=str(ex) if isinstance(ex,ValueError) else 'The desktop task stopped. Check the active window.'
        if not cancel.is_set():
            add('DESKTOP   /   LOCAL\n','bot');say(text);setinfo('Stopped');root.after(0,speak,text)
        return True
    req=desk.parse(q)
    yes=q.strip(' .,!?').lower() in ('confirm','confirm action','confirm the action','yes confirm','yes confirm action')
    if not req and not yes and not (old and q.lower() in ('no','cancel','cancel action')):return False
    try:
        if not enabled:raise ValueError('Desktop controls are off.')
        if yes:
            if not old:raise ValueError('There is no pending desktop action.')
            text=desk.execute(old,cancel)
        elif not req:text='Cancelled.'
        elif req[0] in ('read','summary','labels'):
            text=desk.screen(gui.GetForegroundWindow(),*req,cancel)
        else:
            job=desk.prepare(*req)
            if desk.instant(job):
                result=desk.execute(job,cancel)
                add('DESKTOP   /   LOCAL\n','bot');say(result)
                setinfo('Completed    ·    Local desktop controls')
                return True
            if cancel.is_set():return True
            take_ticket(job)
            text='Confirm '+job.description()+'?'
    except Exception as ex:
        text=str(ex) if isinstance(ex,ValueError) else 'I could not verify the active window. Keep the target in front and try again.'
    if not cancel.is_set():
        add('DESKTOP   /   LOCAL\n','bot');say(text)
        setinfo('Say “confirm action” or “cancel”' if ticket else 'Local desktop controls')
        safe=re.sub(r'(?i)\b(?:hey|hi)[, ]+jarvis\b','assistant',text)
        root.after(0,speak,safe)
    return True
def respond(q,doc=None,web_allowed=False,enabled=False,spoken=False):
    starttime=time.monotonic()
    if not doc and desktop_reply(q,enabled,spoken,web_allowed):return
    if not doc and re.fullmatch(r"(?:/chat )?(?:who are you|what(?:'s| is) your name|what are you|are you (?:jarvis|qwen)|introduce yourself|who am i talking to)[?.! ]*",q,re.I):
        text="I'm Jarvis, your local desktop assistant."
        add('JARVIS\n','bot');say(text);root.after(0,speak,text);setinfo('Ready');return
    note=shortcut(q) if not doc else None
    if note:
        add('JARVIS\n','bot');say(note);root.after(0,speak,note);return
    service=(intent.rate_intent(q) or daily.parse(q)) if not doc else None
    if service:
        try:text,source=daily.run(service,web_allowed,DATA,not geo_pref.exists())
        except ValueError as ex:text,source=str(ex),'No estimate substituted.'
        except Exception:text,source='The live service is unavailable. Please try again later.','No current data retrieved.'
        if not cancel.is_set():
            add('JARVIS\n','bot');say(text);say(source,'hint')
            history.extend([('user',q),('assistant',text)]);del history[:-4]
            setinfo(source)
            root.after(0,speak,text.replace('   ·   ',' as of ') if service[0]!='rates' else 'Latest reference rates in '+service[1]+'. '+'. '.join(x.split('   ·')[0] for x in text.splitlines()) if '=' in text else text)
        return
    lookup=hf.query(q) if not doc else None
    if lookup:
        if not web_allowed:
            say('Web access is off. Enable Web and weather to use this command.','hint');return
        add('WEB SEARCH   /   '+lookup+'\n','bot')
        rows=hf.search(lookup,cancel)
        if cancel.is_set():return
        if not rows:
            text='I could not retrieve search results. Please try a different search phrase.'
            say(text);root.after(0,speak,text);return
        text=''
        try:
            text=stream_answer(hf.answer(api,MODEL,lookup,rows,cancel))
        except Exception:
            text='I found sources, but the local summary is unavailable.'
            say(text)
        if cancel.is_set():return
        add('\n\n')
        for i,(title,body,url) in enumerate(rows,1):say(f'[{i}] {title}\n{url}','hint')
        history.extend([('user',lookup),('assistant',text)]);del history[:-4]
        setinfo('Web results • summarized locally • select a URL to copy it')
        root.after(0,speak,re.sub(r'\[\d+\]','',text));return
    if doc:context='\nDocument:\n'+read_notepad(doc)
    else:context=''
    quick=intent.quick(q)
    steps=[] if doc or q.startswith('/chat ') else [quick] if quick else plan(q)
    if not enabled and any(k in ('open','focus','note','windows') for k,v in steps):raise ValueError('Desktop controls are off.')
    if cancel.is_set():return
    add('JARVIS\n','bot')
    if steps:
        if any(k in ('open','note','focus','remember','timer') for k,v in steps) and not (quick and quick[0]=='timer' and deadline<=time.monotonic()):
            preview='\n\n'.join(f'{k.upper()}   {v}' for k,v in steps)
            if len(preview)>1500:raise ValueError('Plan too long. Ask for a shorter task.')
            if not ask('Approve local actions?',preview,parent=root,default='no'):
                say('Cancelled.');return
        result=[]
        for k,v in steps:
            if cancel.is_set():break
            part=action(k,v);result.append(part)
        text='\n'.join(result)
        say(text)
    else:
        text=''
        text=stream_answer(chat(q.removeprefix('/chat '),[] if doc else history,cancel,context))
    if cancel.is_set():say('Stopped.','hint');return
    if not doc and not steps:
        history.extend([('user',q),('assistant',text)]);del history[:-4]
    setinfo(f'{time.monotonic()-starttime:.1f}s    ·    Local only    ·    Esc to stop    ·    /chat skips actions')
    if not any(k=='windows' for k,v in steps):root.after(0,speak,text)
def send(p=None,hands_free=False):
    global follow,quiet_since
    if busy:return
    q=(p if p is not None else ui.entry.toPlainText()).strip()
    if not q:return
    if not re.match(r'(?i)^(?:(?:can|could|would) you |please )*(?:open|launch|start|google|go to|search) ',q):q=intent.fix(q)
    if len(q)>1800:say('Please use 1,800 characters or fewer.','hint');return
    if p is None:ui.entry.clear()
    mic.tell('standby');follow=hands_free;quiet_since=0
    allow=not web_pref.exists();enabled=not desktop_pref.exists()
    parsed=desk.parse(q)
    if enabled and parsed and parsed[0]=='player' and gui.GetForegroundWindow()==int(ui.winId()):
        try:
            target=desk.locate('YouTube')
            if desk.identity(target)[1] in desk.player.browsers:control(target,'focus')
        except Exception:pass
    add('YOU\n','you');root.after(0,ui.append,q+'\n\n','text');start(lambda:respond(q,web_allowed=allow,enabled=enabled,spoken=hands_free))
ui.show()
sync()
if mic_pref.exists() or not can_listen:mic_state='off'
else:toggle_mic()
root.after(60,lambda:start(boot))
if mode=='Jarvis':root.after(180,neural.start)
root.after(70,poll_mic)
heartbeat()
sys.exit(app.exec())
