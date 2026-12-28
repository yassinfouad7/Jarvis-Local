"""A search runs only with the explicit prefix, in a short-lived process with no local context."""
import sys,urllib.parse as url,urllib.request as req,xml.etree.ElementTree as ET,json,html,re
def query(t):
    m=re.match(r"^(?:(?:(?:could|can|would) you |please )*(?:search(?: (?:the )?(?:internet|web|online))?(?: for)?|look up|google|find online)|/(?:web|search))\s*[:,]?\s+(.+)$",t.strip(),re.I)
    return m[1].strip() if m else None
def results(q):
    from ddgs import DDGS
    def tidy(t):return ' '.join(html.unescape(re.sub('<[^>]*>',' ',t)).split())
    def bing():
        uri='https://www.bing.com/search?'+url.urlencode({'format':'rss','q':q,'setlang':'en-us'})
        with req.urlopen(uri,timeout=6) as response:raw=response.read(500000)
        return [dict(title=i.findtext('title'),href=i.findtext('link'),body=i.findtext('description')) for i in ET.fromstring(raw).findall('.//item')]
    found=[]
    for run in [lambda:DDGS(timeout=6).text(q,max_results=6,backend='yahoo,startpage,wikipedia'),bing]:
        try:
            for x in run():
                u=x['href'];parse=url.urlsplit(u)
                if parse.scheme not in ('http','https') or not parse.hostname or any(c.isspace() for c in u) or len(u)>420:continue
                title,body=tidy(x['title'])[:105],tidy(x['body'])[:430]
                if title and body and u not in [r[2] for r in found]:found.append((title,body,u))
                if len(found)>=4:break
        except Exception:pass
        if found:break
    return found
if __name__=='__main__':
    q=json.loads(sys.stdin.readline())
    print(json.dumps(results(q)))

