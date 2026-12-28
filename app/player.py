"""Control a visible YouTube player through Windows accessibility, without browser extensions."""
import re,time
from urllib.parse import urlsplit
browsers={'chrome.exe','msedge.exe','brave.exe','vivaldi.exe','opera.exe','firefox.exe'}
def request(t):
    t=re.sub(r'[\s,]+',' ',t.replace('you tube','youtube')).removesuffix(' please').strip(' ,.')
    # Whisper can hear "ad" as "out" or "at". Only infer this for a YouTube request.
    t=re.sub(r'^skip (?:the )?(?:out|at|ed)(?= (?:on|in) youtube$)','skip ad',t)
    t=re.sub(r'^(?:on |in )?youtube[, ]+','',t) if t.startswith(('youtube ','youtube,','on youtube','in youtube')) else t
    if re.fullmatch(r'(?:(?:click|press|hit|tap)(?: on)? (?:the )?)?skip(?: (?:this |the |these )?(?:youtube )?(?:ads?|adds?|advertisements?|commercials?|advert|button))?(?: button)?(?: (?:on|in|for) youtube)?',t):
        return 'skip'
    if t in ('play pause youtube','toggle youtube','toggle youtube playback'):return 'toggle'
    if t in ('play youtube','resume youtube','play youtube video','play on youtube','click play on youtube'):return 'play'
    if t in ('pause youtube','pause youtube video','pause on youtube','click pause on youtube'):return 'pause'
    if t in ('press space on youtube','press spacebar on youtube','press space bar on youtube'):return 'space'
def valid_url(s):
    try:
        u=urlsplit(s)
        return (u.scheme=='https' and u.hostname in ('www.youtube.com','youtube.com','m.youtube.com')
                and (u.path in ('/watch','/live','/watch/') or u.path.startswith(('/live/','/shorts/'))))
    except ValueError:return False
def button_type(name):
    s=re.sub(r'[\u064b-\u065f\u200e\u200f]','',name.casefold()).strip()
    s=' '.join(s.split())
    if s in ('skip','skip ad','skip ads','skip advertisement','skip advertisements','تخطي','تخطى','تخطي الإعلان','تخطي الاعلان','تخطي الإعلانات','تخطي الاعلانات'):return 'skip'
    s=re.sub(r'\s*(?:\(k\)|keyboard shortcut k|اختصار لوحة المفاتيح k)$','',s)
    if s in ('play','تشغيل'):return 'play'
    if s in ('pause','إيقاف مؤقت','ايقاف مؤقت'):return 'pause'
def find(ui,parent,prop,val,many=False):
    from uiautomation.uiautomation import _AutomationClient
    client=_AutomationClient.instance().IUIAutomation
    cond=client.CreatePropertyCondition(prop,val)
    wrap=ui.Control.CreateControlFromElement
    if many:
        arr=parent.Element.FindAll(4,cond)
        return [wrap(arr.GetElement(i)) for i in range(min(arr.Length,120))]
    el=parent.Element.FindFirst(4,cond)
    return wrap(el) if el else None
def locate(ui,h):
    win=ui.ControlFromHandle(h)
    p=ui.PropertyId
    doc=find(ui,win,p.AutomationIdProperty,'RootWebArea')
    if not doc:doc=find(ui,win,p.ControlTypeProperty,ui.ControlType.DocumentControl)
    if not doc or doc.IsOffscreen:raise ValueError('Open a YouTube video in the active tab.')
    def url():
        try:return doc.GetValuePattern().Value
        except Exception:return doc.GetLegacyIAccessiblePattern().Value
    original=url()
    if not valid_url(original):raise ValueError('I could not verify the YouTube video address.')
    player=find(ui,doc,p.AutomationIdProperty,'movie_player')
    if not player or player.IsOffscreen:raise ValueError('Keep the YouTube player visible.')
    def unchanged():
        if url()!=original or player.IsOffscreen:raise ValueError('The video changed. Try again.')
    return player,unchanged
def run(h,action,guard,cancel,press_space):
    import uiautomation as ui
    with ui.UIAutomationInitializerInThread():
        guard()
        player,verify=locate(ui,h)
        if action=='space':
            verify();guard()
            return press_space()
        deadline=time.monotonic()+(5.8 if action=='skip' else .55)
        while True:
            guard();verify()
            options=find(ui,player,ui.PropertyId.ControlTypeProperty,ui.ControlType.ButtonControl,True)
            hits=[]
            for b in options:
                k=button_type(b.Name)
                if not k or (k=='skip') != (action=='skip'):continue
                if b.IsEnabled and not b.IsOffscreen and b.BoundingRectangle.width()>0 and b.BoundingRectangle.height()>0:
                    hits.append((b,k))
            if len(hits)>1:raise ValueError('I found more than one matching player button.')
            if hits:
                b,k=hits[0]
                if action not in ('toggle',k):return 'Already paused.' if action=='pause' else 'Already playing.'
                invoke=b.GetInvokePattern()
                if not invoke:raise ValueError('This player button is unavailable.')
                verify();guard()
                if b.IsOffscreen or not b.IsEnabled or button_type(b.Name)!=k:raise ValueError('The player button changed.')
                invoke.Invoke(0)
                return {'play':'Play pressed.','pause':'Pause pressed.','skip':'Skip pressed.'}[k]
            if time.monotonic()>=deadline:break
            if cancel.wait(.19):raise ValueError('Cancelled.')
        if action=='skip':raise ValueError('No Skip button is available yet.')
        raise ValueError('I could not find the playback button.')

