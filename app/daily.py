"""Key-free, on-demand lookups. Only named places, coordinates or currency codes go out."""
import re,datetime as dt,urllib.request as http,urllib.parse as url,json,time
from zoneinfo import ZoneInfo
cache={}
recent=None
WEATHER='Weather data by Open-Meteo · https://open-meteo.com/  •  Places by GeoNames'
currencies=set('AED AFN ALL AMD ANG AOA ARS AUD AWG AZN BAM BBD BDT BGN BHD BIF BMD BND BOB BRL BSD BTN BWP BYN BZD CAD CDF CHF CLP CNY COP CRC CUP CVE CZK DJF DKK DOP DZD EGP ERN ETB EUR FJD FKP GBP GEL GHS GIP GMD GNF GTQ GYD HKD HNL HTG HUF IDR ILS INR IQD IRR ISK JMD JOD JPY KES KGS KHR KMF KPW KRW KWD KYD KZT LAK LBP LKR LRD LSL LYD MAD MDL MGA MKD MMK MNT MOP MRU MUR MVR MWK MXN MYR MZN NAD NGN NIO NOK NPR NZD OMR PAB PEN PGK PHP PKR PLN PYG QAR RON RSD RUB RWF SAR SBD SCR SDG SEK SGD SHP SLE SOS SRD SSP STN SYP SZL THB TJS TMT TND TOP TRY TTD TWD TZS UAH UGX USD UYU UZS VES VND VUV WST XAF XCD XCG XOF XPF YER ZAR ZMW ZWG'.split())
names={'dollar':'USD','us dollar':'USD','american dollar':'USD','euro':'EUR','pound':'GBP','british pound':'GBP','yen':'JPY','japanese yen':'JPY','dirham':'AED','uae dirham':'AED','moroccan dirham':'MAD','egyptian pound':'EGP','saudi riyal':'SAR','indian rupee':'INR','canadian dollar':'CAD','australian dollar':'AUD','swiss franc':'CHF','tunisian dinar':'TND','algerian dinar':'DZD','yuan':'CNY'}
def code(s):
    s=s.lower().strip().replace('.','')
    return names.get(s,names.get(s.removesuffix('s'),s.upper() if s.upper() in currencies else ''))
def parse(q):
    s=re.sub(r'^(?:(?:can|could|would) you |please |tell me |show me |check |give me )+','',q.lower().strip().replace('’',"'").rstrip('.?! '))
    if recent and time.monotonic()<recent[1] and s in ('what about tomorrow','and tomorrow','how about tomorrow','tomorrow','what about today'):
        return ('weather',recent[0],'weather',int('tomorrow' in s),1)
    s=re.sub(r'([$€£])([0-9.,]+)',lambda m:m[2]+' '+{'$':'dollars','€':'euros','£':'pounds'}[m[1]],s)
    m=re.fullmatch(r'(?:convert |how much (?:is|are) )?([\d,.]+) ([a-z. ]{2,28}) (?:in|to|into) ([a-z. ]{2,28})',s)
    if m and code(m[2]) and code(m[3]):return ('fx',m[1].replace(',',''),code(m[2]),code(m[3]))
    m=re.fullmatch(r'(?:set (?:my |the )?(?:default )?weather city to )(.+)',s)
    if m:return ('set',m[1])
    if s in ('clear weather city','forget weather city'):return ('forget',)
    m=re.fullmatch(r'(?:what time is it|what is the time|what\'s the time|local time|time) (?:in|at) (.+)',s)
    if m:return ('clock',m[1])
    m=re.fullmatch(r"(?:(?:what's|what is|how is|how's|what will|when is|when does|what time is|what time does|will it|is it) )?(?:the )?(?:(?:current|local|today's|tomorrow's|three day|3 day) )?(weather(?: forecast)?|forecast|temperature|sunrise|sunset|sun rise|sun set|rain|raining)(?: like| be like| be)?(?: (?:today|now|right now|tomorrow|this week))?(?: (?:in|at|for) (.+?))?(?: (?:today|tomorrow|right now|now|this week))?",s)
    if not m:return None
    place=m[2] or ''
    if place in ('today','tomorrow','this week','here','my location'):place=''
    return ('weather',place,m[1].replace(' ',''),1 if 'tomorrow' in s else 0,3 if 'forecast' in s or 'three day' in s or '3 day' in s else (7 if 'this week' in s else 1))
def fetch(endpoint,params,ttl):
    uri=endpoint+'?'+url.urlencode(params) if params else endpoint
    cached=cache.get(uri)
    if cached and time.monotonic()<cached[0]:return cached[1]
    with http.urlopen(uri,timeout=7) as r:d=json.loads(r.read(200000))
    if len(cache)>=48:cache.clear()
    cache[uri]=(time.monotonic()+ttl,d)
    return d
def city(s):
    if not re.fullmatch(r"[\wÀ-ž .,'-]{2,55}",s) or len(s.split())>6 or any(x.isdigit() for x in s):
        raise ValueError('Please use a city name, optionally followed by a country code.')
    p,country,*_=s.split(',')+['']
    data={'name':p.strip(),'count':5,'language':'en'}
    if len(country.strip())==2:data['countryCode']=country.strip().upper()
    results=fetch('https://geocoding-api.open-meteo.com/v1/search',data,86400).get('results',[])
    if len(country.strip())>2:results=[r for r in results if country.strip() in [r.get('country','').lower(),r.get('admin1','').lower()]]
    if not results:raise ValueError('I could not match the city. Try a city and country code.')
    return results[0]
def sky(n):
    for limit,t in [(0,'clear'),(1,'mostly clear'),(2,'partly cloudy'),(3,'overcast'),(48,'foggy'),(55,'drizzle'),(57,'freezing drizzle'),(65,'rain'),(67,'freezing rain'),(77,'snow'),(82,'showers'),(86,'snow showers'),(99,'thunderstorms')]:
        if n<=limit:return t
    return 'conditions unavailable'
def run(req,allow,data,use_location=False):
    global recent
    f=data/'weather-city.json'
    kind=req[0]
    if kind=='forget':
        recent=None;f.unlink(missing_ok=True);cache.clear();return 'Weather city cleared.','Local settings'
    if not allow:return 'Online services are off. Enable Web and weather for this request.','Offline'
    if kind in ('fx','rates'):
        import intent
        return intent.rates(req)
    place=req[1]
    if not place and not f.exists():
        if not use_location:return 'Which city? Try weather in Giza or enable Windows location.','Location off'
        import intent
        item=intent.geo()
    else:item=city(place) if place else json.loads(f.read_text('utf8'))
    label=item['name']+(', '+item['country_code'] if item['country_code'] else '')
    if kind=='set':
        f.write_text(json.dumps({k:item[k] for k in ['name','country_code','latitude','longitude','timezone']}),encoding='utf8')
        return 'Default weather city set to '+label+'.',WEATHER
    if kind=='clock':return dt.datetime.now(ZoneInfo(item['timezone'])).strftime(f'In {label} it is %H:%M on %A, %B %d.'),'GeoNames via Open-Meteo · https://open-meteo.com/'
    _,_,what,offset,days=req
    args=dict(latitude=round(item['latitude'],3),longitude=round(item['longitude'],3),timezone='auto',current='temperature_2m,weather_code,wind_speed_10m',daily='temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code,sunrise,sunset',forecast_days=8)
    d=fetch('https://api.open-meteo.com/v1/forecast',args,600);daily=d['daily'];now=d['current']
    if abs((dt.datetime.now(dt.timezone.utc).date()-dt.date.fromisoformat(daily['time'][0])).days)>1:raise ValueError('The forecast is out of date. Please try again later.')
    text=[label+'.']
    if what in ('sunrise','sunset'):
        text.append(what.title()+(' tomorrow' if offset else ' today')+' is at '+daily[what][offset][-5:]+' local time.')
    else:
        if not offset and days==1:text.append(f"{now['temperature_2m']:g}°C, {sky(now['weather_code'])}. High {daily['temperature_2m_max'][0]:g}°C, low {daily['temperature_2m_min'][0]:g}°C. Rain chance {daily['precipitation_probability_max'][0]}%.")
        for n in range(offset,offset+days if offset or days>1 else 0):
            day=dt.date.fromisoformat(daily['time'][n]).strftime('%A')
            chance=daily['precipitation_probability_max'][n]
            text.append(f"{day}: {sky(daily['weather_code'][n])}, low {daily['temperature_2m_min'][n]:g}°C, high {daily['temperature_2m_max'][n]:g}°C."+(f' Precipitation chance {chance}%.' if chance is not None else ''))
    recent=(place,time.monotonic()+90)
    return ' '.join(text),'Open-Meteo  /  GeoNames   ·   '+now['time'].replace('T',' ')+' local'

