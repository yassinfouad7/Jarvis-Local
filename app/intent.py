import re,time,datetime as dt,json,subprocess
from decimal import Decimal
from pathlib import Path
import daily
emoji=re.compile('[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D\u20E3]+')
def plain(s):
    return re.sub(r'!+(?=\s|$)','.',emoji.sub('',s)).strip()
def address(s):
    text=plain(s)
    if not text:return ''
    if text.endswith('\x60\x60\x60') or re.search(r'https?://\S+$',text):
        return text+'\nThere you are, sir.'
    end='?' if text.endswith('?') else '.'
    body=re.sub(r'(?i)(?:[,\s]+sir)+[.!?]*$','',text).rstrip(' ,.!?')
    if not body or body.lower()=='sir':return 'Sir'+end
    return body+', sir'+end
def fix(q):
    q=q.strip()
    if re.match(r'(?i)^(type|dictate|note|remember|write|search|look up|/|on my screen)\b',q):return q
    s=q.lower().replace('’',"'").rstrip('.,!? ')
    s=re.sub(r"^((?:(?:please |tell me |give me |show me |check |what's |what is |how is |how's |the |today's |current )*))weathering\s+",r'\1weather in ',s)
    s=re.sub(r"^((?:(?:please |tell me |give me |show me |check |what's |what is |how is |how's |the |today's |current )*))(?:whether|wether|weither)(?= (?:in|at|for|like|tomorrow|today|here|now|forecast)\b|$)",r'\1weather',s)
    if re.search(r'\b(weather|temperature|forecast|sunrise|sunset|time in)\b',s):
        s=re.sub(r'\b(?:geeza|giza|gizah|geezah|el giza|gizeh|geza)\b','giza',s)
        s=re.sub(r'\bweather (?:and|inn) ','weather in ',s)
        s=re.sub(r'^weather (?!in |like |today|tomorrow|forecast|at |for |here|this |now|near )([a-z ]{2,35})$',r'weather in \1',s)
        s=s.replace('weather near me','weather here').replace('weather here','weather').replace('the weather right now','weather')
        return s
    if re.match(r'^(press|hit|tap|push) ',s):
        s=re.sub(r'\b(?:space far|space par|space barre|space bars|space bar|space-bar|spacebar)\b','space',s)
        s=re.sub(r'\b(see|sea|vee|bee|dee|eff|tee|zed|zee|jay|kay|pee|are|why|you|eye|oh)$',lambda m:dict(see='c',sea='c',vee='v',bee='b',dee='d',eff='f',tee='t',zed='z',zee='z',jay='j',kay='k',pee='p',are='r',why='y',you='u',eye='i',oh='o')[m[1]],s)
        return s if s!=q.lower().rstrip('.,!? ') else q
    return q
def rate_intent(q):
    t=q.lower().strip(' ?!.').replace('’',"'")
    if t.startswith(('/','search ','look up ','write ','note ','type ','remember ','explain ','what is an ')):return
    common=re.search(r'\b(?:common |today.s |current |latest |live |foreign )*(?:(?:conversion|forex|currency|exchange|fx|dollar|euro|money) rates?|currencies|forex)\b',t)
    p=re.sub(r"^(?:(?:show me|what is|what's|give me|how much is|how many|convert|the|current|today's|exchange rate|rate|for|of|one|a|an) )+",'',t)
    p=re.sub(r' (?:today|now|right now|exchange rate)$','',p)
    m=re.fullmatch(r'(?:(\d[\d,.]*)\s*)?([a-z. ]{2,26})\s*(?: to | in | into | against |/)\s*([a-z. ]{2,26})',p)
    if m and daily.code(m[2]) and daily.code(m[3]):
        return ('fx',(m[1] or '1').replace(',',''),daily.code(m[2]),daily.code(m[3]))
    if common or re.fullmatch(r'(?:show )?rates (?:in|against|to) [a-z ]+',t) or re.search(r'\b(?:dollar|euro|pound|usd|egp|eur|gbp) (?:price|today|rate|worth)\b',t):
        m=re.search(r'(?: in | against | to )(egp|usd|eur|gbp|cad|aud|sar|aed|egyptian pounds?|dollars?|euros?)\b',t)
        return ('rates',daily.code(m[1]) if m else 'EGP')
def rates(req):
    unit=req[-1]
    symbols=[req[2]] if req[0]=='fx' else [c for c in ['USD','EUR','GBP','CAD','AUD','EGP'] if c!=unit]
    if not re.fullmatch('[A-Z]{3}',unit) or not all(re.fullmatch('[A-Z]{3}',c) for c in symbols):raise ValueError('Use three-letter currency codes.')
    if req[0]=='fx' and not re.fullmatch(r'\d{1,10}(?:\.\d{1,4})?',req[1]):raise ValueError('Use a numeric amount.')
    if req[0]=='fx' and req[2]==unit:return f'{req[1]} {unit} = {req[1]} {unit}','Same currency'
    today=dt.datetime.now(dt.timezone.utc).date()
    try:
        rows=daily.fetch('https://api.frankfurter.dev/v2/rates',{'base':unit,'quotes':','.join(symbols)},300)
        vals={r['quote']:(1/Decimal(str(r['rate'])),dt.date.fromisoformat(r['date'])) for r in rows if r['base']==unit and r['quote'] in symbols and r['rate']>0}
        if any(k not in vals or not 0<=(today-vals[k][1]).days<=4 for k in symbols):raise ValueError()
        src='Frankfurter  /  frankfurter.dev'
    except Exception:
        d=daily.fetch('https://open.er-api.com/v6/latest/'+unit,{},300)
        day=dt.datetime.fromtimestamp(d['time_last_update_unix'],dt.timezone.utc).date()
        if d['base_code']!=unit or not 0<=(today-day).days<=3:raise ValueError('No recent reference rate is available.')
        vals={k:(1/Decimal(str(d['rates'][k])),day) for k in symbols}
        src='Rates by ExchangeRate-API  /  https://www.exchangerate-api.com'
    amount=Decimal(req[1]) if req[0]=='fx' else Decimal(1)
    lines=[]
    for k in symbols:
        value,day=vals[k];n=value*amount
        num=f'{n:,.2f}' if n>=1 else f'{n:.6g}'
        lines.append(f'{amount} {k} = {num} {unit}   ·   {day:%d %b %Y}')
    return '\n'.join(lines),src+'   /   Dated reference rates'
def geo():
    path=Path(__file__).resolve().parent
    p=subprocess.run([str(path.parent/'work/voice/Scripts/python.exe'),'-I',str(path/'locate.py')],capture_output=True,timeout=12,creationflags=subprocess.CREATE_NO_WINDOW)
    info=json.loads(p.stdout)
    if 'error' in info:raise ValueError('Windows location is unavailable. Try “weather in Giza” or set a weather city.')
    return info
def quick(q):
    s=q.lower().strip(' ?!.')
    match=re.fullmatch(r'(?:set |start )?(?:a )?(?:timer for )?(\d+) ?(?:-| )?(seconds?|minutes?|hours?|mins?|secs?)(?: timer)?',s)
    if match:return ('timer',str(int(match[1])*{'s':1,'m':60,'h':3600}[match[2][0]]))
    if s in ('focus timer','focus time','start focus timer','pomodoro','start pomodoro'):return ('timer','1500')
    match=re.fullmatch(r'(?:what is |calculate )?([0-9.]+)% (?:of )?([0-9.]+)',s)
    if match:return ('math',match[1]+'*'+match[2]+'/100')
    match=re.fullmatch(r'(?:what is |calculate )?([-0-9.]+) (plus|minus|times|multiplied by|divided by|over) ([-0-9.]+)',s)
    if match:return ('math',match[1]+{'plus':'+','minus':'-','times':'*','multiplied by':'*','divided by':'/','over':'/'}[match[2]]+match[3])
def convert(q):
    s=q.lower().strip(' ?!.')
    m=re.fullmatch(r'(?:convert |how much is )?(-?\d+(?:\.\d+)?)\s*([a-z]+) (?:to|in|into) ([a-z]+)',s)
    if not m:return
    n=float(m[1]);a,b=m[2],m[3]
    units=[{'mile':1609.344,'miles':1609.344,'km':1000,'kilometers':1000,'meters':1,'m':1,'ft':.3048,'feet':.3048,'inches':.0254,'cm':.01,'mm':.001},{'kg':1000,'kilograms':1000,'lb':453.59237,'lbs':453.59237,'pounds':453.59237,'g':1,'grams':1,'oz':28.3495},{'seconds':1,'minutes':60,'hours':3600,'days':86400,'weeks':604800}]
    for group in units:
        if a in group and b in group:return f'{n:g} {a} = {n*group[a]/group[b]:.6g} {b}'
    if a in ('c','celsius') and b in ('f','fahrenheit'):return f'{n*1.8+32:g} degrees Fahrenheit'
    if b in ('c','celsius') and a in ('f','fahrenheit'):return f'{(n-32)/1.8:g} degrees Celsius'

