import sys,os,time,math,threading,datetime,html
from PySide6.QtCore import Qt,QTimer,QSize,QPointF,QRectF,Signal,QObject,QEvent
from PySide6.QtGui import QPainter,QPainterPath,QLinearGradient,QRadialGradient,QColor,QPen,QBrush,QFont,QIcon,QPixmap,QKeySequence,QShortcut,QTextCursor,QTextCharFormat
from PySide6.QtWidgets import *
from core import DATA,ROOT,MODEL
from intent import plain
style="""
QWidget{color:#f1f1f5;font:14px 'Segoe UI';background:transparent;}
QMainWindow,QDialog{background:#121317}
#rail{background:#191a20;border-right:1px solid #292b32}
#brand{font:600 21px 'Segoe UI';letter-spacing:1px}
#meta{color:#a1a4b3;font:12px 'Segoe UI'}
#section{color:#868997;font:600 11px 'Segoe UI';letter-spacing:1.5px}
#title{font:600 32px 'Segoe UI';letter-spacing:-1px}
#subtitle{font:15px 'Segoe UI';color:#aaadbb}
#strong{font:600 15px 'Segoe UI'}
#accent{color:#a7bcff;font:600 13px 'Segoe UI'}
#live{color:#8bd9c5;font:12px 'Segoe UI'}
#compose{background:#202127;border:1px solid #3e414e;border-radius:22px}
QPushButton{border:none;text-align:left;padding:9px 12px;border-radius:10px;color:#d1d3dc;min-height:20px}
QPushButton:hover{background:#2d2f39;color:white}
QPushButton:pressed{background:#444756}
#new{background:#2c3041;color:#d0d9ff;font-weight:600}
#new:hover{background:#393e54}
#chip{background:#1a1b21;border:1px solid #30323c;border-radius:16px;font-size:13px;padding:7px 13px}
#chip:hover{background:#252835;border-color:#636d91}
#send{background:#bacaff;color:#151824;border-radius:15px;text-align:center;padding:0}
#send:hover{background:#dae2ff}
#small{background:#282a32;padding:6px 10px;text-align:center;font-size:13px}
#small:hover{background:#363942}
#round{border-radius:15px;background:#30323c;text-align:center;padding:0}
#round:hover{background:#474b5d}
#tile{background:#202128;border-radius:12px;border:1px solid #30313b}
QTextEdit,QPlainTextEdit{border:none;font:15px 'Segoe UI';selection-background-color:#485c98}
QPlainTextEdit{font:16px 'Segoe UI'}
QListWidget,QLineEdit,QComboBox{background:#22232b;border:1px solid #343641;border-radius:9px;padding:8px}
QListWidget::item{padding:10px;border-radius:6px}
QListWidget::item:selected{background:#393f59}
QScrollBar:vertical{background:transparent;width:7px}
QScrollBar::handle:vertical{background:#464955;border-radius:3px;min-height:35px}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0px}
QCheckBox{padding:7px 0;spacing:10px}
QCheckBox::indicator{width:17px;height:17px;border:1px solid #636673;border-radius:5px}
QCheckBox::indicator:checked{background:#b1c6ff;border:4px solid #465a94;width:11px;height:11px}
QToolTip{background:#272937;color:white;padding:6px;border:1px solid #4f5260}
"""
def icon(g,color='#bac0d2',size=18):
    px=QPixmap(2*size,2*size);px.fill(Qt.transparent);p=QPainter(px);p.setRenderHint(QPainter.TextAntialiasing)
    f=QFont('Segoe Fluent Icons');f.setPixelSize(int(size*1.8));p.setFont(f);p.setPen(QColor(color));p.drawText(px.rect(),Qt.AlignCenter,chr(g));p.end()
    px.setDevicePixelRatio(2);return QIcon(px)
def box(layout,margin=0,gap=6):
    b=layout();b.setContentsMargins(margin,margin,margin,margin);b.setSpacing(gap);return b
def frame(name,layout):
    x=QFrame();x.setObjectName(name);x.setLayout(layout);return x
def label(text='',name='meta'):
    x=QLabel(text);x.setTextFormat(Qt.PlainText);x.setObjectName(name);return x
def btn(text,fn,g=0,name='',tip=None):
    a=QPushButton(('  ' if g and text else '')+text);a.setObjectName(name)
    a.clicked.connect(lambda checked=False:fn());a.setCursor(Qt.PointingHandCursor)
    if g:a.setIcon(icon(g,'#171b29' if name=='send' else '#bccaff'));a.setIconSize(QSize(18,18))
    if tip:a.setToolTip(tip);a.setAccessibleName(tip)
    if name in ('round','send'):a.setFixedSize(36,36)
    return a
class Halo(QWidget):
    def __init__(self,side):
        super().__init__();self.setFixedSize(side,side);self.phase=.1;self.active=False
        self.logo=QPixmap(str(ROOT/'Jarvis.png'))
    def paintEvent(self,e):
        p=QPainter(self);p.setRenderHint(QPainter.Antialiasing);p.translate(self.width()/2,self.height()/2);p.scale(self.width()/160,self.width()/160)
        if not self.logo.isNull():
            p.setRenderHint(QPainter.SmoothPixmapTransform)
            r=78+1.8*math.sin(self.phase)
            p.drawPixmap(QRectF(-r,-r,r*2,r*2),self.logo,QRectF(self.logo.rect()))
            p.end();return
        glow=QRadialGradient(0,0,80);glow.setColorAt(0,QColor(75,81,163,30));glow.setColorAt(.58,QColor(112,130,255,44));glow.setColorAt(1,QColor(82,102,255,0))
        p.setPen(Qt.NoPen);p.setBrush(glow);p.drawEllipse(QPointF(),80,80);p.setBrush(Qt.NoBrush)
        g=QLinearGradient(-42,42,48,-36)
        for pos,c in [(0,'#c098f7'),(.43,'#748dff'),(.73,'#92d4ff'),(1,'#b0ffee')]:g.setColorAt(pos,QColor(c))
        for j in range(26):
            path=QPainterPath()
            for i in range(129):
                t=i*math.pi/64;h=self.phase
                r=47+8*math.sin(3*t+h+j*.085)+7*math.cos(2*t-h-j*.1)+j*.29
                pt=QPointF(math.cos(t)*r,math.sin(t)*r)
                if i:path.lineTo(pt)
                else:path.moveTo(pt)
            p.setOpacity(.34 if j%5 else .88);p.setPen(QPen(QBrush(g),1.15 if self.width()>50 else 2.5));p.drawPath(path)
        p.end()
class Input(QPlainTextEdit):
    submitted=Signal()
    def keyPressEvent(self,e):
        if e.key() in (Qt.Key_Return,Qt.Key_Enter) and not e.modifiers()&Qt.ShiftModifier:self.submitted.emit()
        else:super().keyPressEvent(e)
class Bridge(QObject):
    call=Signal(object)
    def __init__(self):
        super().__init__();self.call.connect(self.dispatch,Qt.QueuedConnection)
    def dispatch(self,f):f()
    def after(self,ms,fn,*args):
        cb=lambda:fn(*args)
        if threading.current_thread() is threading.main_thread():QTimer.singleShot(ms,cb)
        else:self.call.emit(lambda:QTimer.singleShot(ms,cb) if ms else cb())
    def bell(self):QApplication.beep()
class Panel(QMainWindow):
    def __init__(self,cmd):
        super().__init__();self.cmd=cmd;self.setWindowTitle('Jarvis Local • 0.9.0-beta.2');self.resize(1120,776);self.setMinimumSize(830,615)
        logo=QIcon(str(ROOT/'Jarvis.png')) if (ROOT/'Jarvis.png').exists() else QIcon(Halo(128).grab())
        QApplication.setWindowIcon(logo);self.setWindowIcon(logo)
        self.source='';self.devices=[];self.saved=[];self.title='';self.active=False;self.last='';self.newline=True
        main=box(QHBoxLayout,0,0);self.setCentralWidget(frame('shell',main))
        rail=box(QVBoxLayout,16,5);self.rail=frame('rail',rail);self.rail.setFixedWidth(226);main.addWidget(self.rail)
        brand=box(QHBoxLayout,3,8);brand.addWidget(Halo(38));brand.addWidget(label('Jarvis','brand'));brand.addStretch();rail.addLayout(brand);rail.addSpacing(12)
        rail.addWidget(btn('New conversation',lambda:cmd('clear'),0xe710,'new','Ctrl+N'))
        for title,key,code in [('Command library','library',0xe8f1),('Memory','memory',0xe7b8),('Windows','windows',0xe737),('My notes','notes',0xe8b7)]:
            rail.addWidget(btn(title,lambda k=key:cmd(k),code))
        rail.addSpacing(8);rail.addWidget(label('  YOUTUBE','section'))
        playback=box(QHBoxLayout,0,6)
        playback.addWidget(btn('Play / pause',lambda:cmd('query','Toggle YouTube'),0xe768,'small','Play or pause YouTube'))
        playback.addWidget(btn('Skip ad',lambda:cmd('query','Skip ad on YouTube'),0,'small','Press the YouTube Skip button'))
        rail.addLayout(playback)
        rail.addSpacing(20);rail.addWidget(label('  THIS SESSION','section'));self.recents=box(QVBoxLayout,0,2);rail.addLayout(self.recents);self.rebuild()
        rail.addStretch();rail.addWidget(btn('Settings',lambda:cmd('settings'),0xe713))
        device=box(QVBoxLayout,12,5);self.engine=label('Connecting…','live');device.addWidget(self.engine);caption=label('JARVIS   /   On device' if MODEL else 'Run Connect Model.cmd');caption.setToolTip(MODEL);device.addWidget(caption);rail.addWidget(frame('tile',device))
        body=box(QVBoxLayout,0,0);main.addLayout(body,1)
        head=box(QHBoxLayout,16,8)
        head.addWidget(btn('',lambda:self.rail.setVisible(not self.rail.isVisible()),0xe700,'','Show or hide sidebar'))
        self.head=label('Conversation','strong');head.addWidget(self.head);head.addStretch()
        self.mic=btn('Starting',lambda:cmd('mic'),0xe720,'small','Mute or enable microphones');head.addWidget(self.mic)
        head.addWidget(btn('',lambda:cmd('settings'),0xe713,'','Settings'));body.addLayout(head)
        self.stack=QStackedWidget();body.addWidget(self.stack,1)
        welcome=box(QVBoxLayout,0,9);welcome.addStretch(5);self.halo=Halo(145)
        welcome.addWidget(self.halo,0,Qt.AlignCenter)
        hour=datetime.datetime.now().hour
        welcome.addWidget(label('Good '+('morning' if hour<12 else 'afternoon' if hour<18 else 'evening')+'.','title'),0,Qt.AlignCenter)
        self.greeting=label('What can I help you with?','subtitle');welcome.addWidget(self.greeting,0,Qt.AlignCenter)
        welcome.addSpacing(19);chips=box(QHBoxLayout,0,8);chips.addStretch()
        for title,q,i in [('Weather','Weather',0xe706),('Exchange rates','Common conversion rates today',0xe8ab),('PC status','PC status',0xe7f4)]:
            chips.addWidget(btn(title,lambda q=q:cmd('query',q),i,'chip'))
        chips.addStretch();welcome.addLayout(chips);welcome.addStretch(7);self.stack.addWidget(frame('home',welcome))
        self.chat=QTextBrowser();self.chat.setOpenLinks(False);self.chat.setReadOnly(True);self.chat.document().setDocumentMargin(21)
        thread=box(QVBoxLayout,0,2);thread.setContentsMargins(26,0,26,8);thread.addWidget(self.chat)
        acts=box(QHBoxLayout,0,7);acts.addStretch()
        for title,code,fn in [('Copy',0xe8c8,'copy'),('Read aloud',0xe767,'repeat'),('Stop',0xe71a,'stop')]:
            acts.addWidget(btn(title,lambda x=fn:cmd(x),code,'',title))
        thread.addLayout(acts);self.stack.addWidget(frame('thread',thread))
        pad=box(QVBoxLayout,0,9);pad.setContentsMargins(36,0,36,17);body.addLayout(pad)
        self.ask=box(QHBoxLayout);self.confirm=frame('tile',self.ask);self.ask.setContentsMargins(10,6,10,6)
        self.ask.addWidget(label('Pending action','accent'));self.ask.addStretch()
        self.ask.addWidget(btn('Cancel',lambda:cmd('stop')));self.ask.addWidget(btn('Confirm',lambda:cmd('query','Confirm action'),0xe73e,'new'));pad.addWidget(self.confirm);self.confirm.hide()
        composer=box(QVBoxLayout,14,6);self.entry=Input();self.entry.setFixedHeight(57);self.entry.setPlaceholderText('Message Jarvis or say “Hey Jarvis”…');self.entry.submitted.connect(lambda:cmd('send'))
        composer.addWidget(self.entry)
        tools=box(QHBoxLayout,0,8)
        tools.addWidget(btn('',lambda:cmd('library'),0xe710,'round','Explore commands  ·  Ctrl+K'))
        self.web=btn('Web',lambda:cmd('web'),0xe774,'small','Toggle online services');tools.addWidget(self.web)
        self.voice=btn('Jarvis',lambda:cmd('voices'),0xe767,'small','Speech settings');tools.addWidget(self.voice)
        tools.addStretch();self.state=label('');tools.addWidget(self.state)
        tools.addWidget(btn('',lambda:cmd('dictate'),0xe720,'round','Dictate one message'))
        self.sendbtn=btn('',lambda:cmd('send'),0xe74a,'send','Send  ·  Enter');tools.addWidget(self.sendbtn)
        composer.addLayout(tools);pad.addWidget(frame('compose',composer))
        self.info=label('Enter to send    ·    Shift + Enter for a new line    ·    Esc to stop')
        pad.addWidget(self.info,0,Qt.AlignCenter)
        for seq,k in [('Ctrl+N','clear'),('Ctrl+K','library'),('Escape','stop'),('Ctrl+M','mic'),('Ctrl+,','settings')]:
            QShortcut(QKeySequence(seq),self,activated=lambda k=k:cmd(k))
        self.entry.setFocus()
    def rebuild(self):
        while self.recents.count():self.recents.takeAt(0).widget().deleteLater()
        if not self.saved:self.recents.addWidget(label('  No earlier chats'))
        for i,(name,*_) in enumerate(self.saved[:4]):
            self.recents.addWidget(btn(name[:20]+('…' if len(name)>20 else ''),lambda i=i:self.cmd('restore',i),0xe8bd,'',name))
    def fresh(self,hist,i=None):
        old=self.saved.pop(i) if i is not None else None
        if self.title:self.saved.insert(0,(self.title,self.chat.toHtml(),hist[:],self.last))
        self.saved=self.saved[:4];self.rebuild();self.chat.clear();self.stack.setCurrentIndex(int(bool(old)));self.title='';self.last='';hist.clear()
        if old:
            self.title,content,saved,self.last=old;self.chat.setHtml(content);hist.extend(saved)
        self.head.setText(self.title[:38] or 'Conversation');self.entry.clear();self.entry.setFocus()
    def append(self,t,tag):
        self.stack.setCurrentIndex(1)
        if tag=='you':self.last=''
        if tag=='text':
            self.last+=t
            if not self.title:self.title=t.strip().replace('\n',' ');self.head.setText(self.title[:38])
        cur=self.chat.textCursor();cur.movePosition(QTextCursor.End)
        fmt=QTextCharFormat()
        color={'bot':'#abc2ff','hint':'#9da7bf','you':'#97d6c8'}.get(tag,'#e7e9f1')
        fmt.setForeground(QColor(color));font=QFont('Segoe UI');font.setPixelSize(16 if tag=='text' else 13)
        if tag in ('bot','you'):
            font.setWeight(QFont.DemiBold);cur.insertText('\n' if not self.chat.document().isEmpty() else '');self.last=''
        fmt.setFont(font);cur.insertText(t,fmt);self.chat.setTextCursor(cur);self.chat.ensureCursorVisible()
    def dialog(self,title):
        dlg=QDialog(self);dlg.setWindowTitle(title);dlg.resize(535,420);v=box(QVBoxLayout,24,11);dlg.setLayout(v);v.addWidget(label(title,'strong'));return dlg,v
    def closeEvent(self,e):self.cmd('quit');e.accept()

