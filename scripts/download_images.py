"""Download openly licensed Wikimedia photographs for EasyPolitics."""
import json, re, time, urllib.request, urllib.parse, html
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets'
OUT.mkdir(exist_ok=True)
DATA=json.loads(re.search(r'const DATA=(\{.*\});', (ROOT/'index.html').read_text(encoding='utf-8')).group(1))
UA='EasyPolitics/1.0 (https://github.com/gteamin331-dot/EasyPolitics; educational Wikimedia media mirror)'
KO={'김성수':'김성수 (1891년)','송진우':'송진우 (1890년)','유림':'유림 (1894년)'}
def get(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA}),timeout=25) as r:
                return r.read(8_000_001)
        except Exception:
            if i==2: raise
            time.sleep(2*(i+1))
def wiki(host,**params):
    u='https://'+host+'/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',formatversion=2,**params))
    return json.loads(get(u))['query']['pages'][0]
def clean(v):return ' '.join(html.unescape(re.sub(r'<[^>]*>',' ',v or '')).split())
def download(title,stem,width):
    p=wiki('commons.wikimedia.org',prop='imageinfo',iiprop='url|mime|size|extmetadata',iiurlwidth=width,iiextmetadatafilter='Artist|Credit|Attribution|LicenseShortName|LicenseUrl|Restrictions',titles='File:'+title,redirects=1)
    info=p.get('imageinfo',[{}])[0]; m=info.get('extmetadata',{})
    val=lambda k:clean(m.get(k,{}).get('value',''))
    license=val('LicenseShortName')
    if not re.search(r'public domain|cc0|cc.by|pdm',license,re.I) or re.search(r'\b(?:NC|ND)\b',license,re.I) or val('Restrictions'):
        return None
    credit=val('Attribution') or val('Artist') or val('Credit')
    if re.search(r'cc.by',license,re.I) and (not credit or not val('LicenseUrl')): return None
    urls=[info.get('thumburl'),info.get('url') if info.get('size',9e6)<8e6 else None]
    for u in urls:
        if not u or urllib.parse.urlsplit(u).hostname not in ('upload.wikimedia.org','thumb.wikimedia.org'): continue
        try:
            b=get(u)
            ext='jpg' if b.startswith(b'\xff\xd8\xff') else 'png' if b.startswith(b'\x89PNG\r\n\x1a\n') else 'webp' if b[:4]==b'RIFF' and b[8:12]==b'WEBP' else None
            if not ext or len(b)>8_000_000: continue
            name=stem+'.'+ext
            (OUT/name).write_bytes(b)
            return {'src':'assets/'+name,'page':info['descriptionurl'],'credit':credit,'license':license,'licenseUrl':val('LicenseUrl'),'title':title,'resized':u!=info.get('url')}
        except Exception: pass
    return None
def portrait(n,p,i):
    titles=[('ko.wikipedia.org',KO.get(n,n)),('en.wikipedia.org',p['en'])] if re.search(r'^(김|이|박|전|노|조|송|장|민|신|유|함)',n) and not n.startswith(('이오','이마','장바','장 보','조제')) else [('en.wikipedia.org',p['en']),('ko.wikipedia.org',KO.get(n,n))]
    for host,title in titles:
        try:
            page=wiki(host,prop='pageimages|pageprops',piprop='name',pilicense='free',redirects=1,titles=title)
            if not page.get('pageimage') or 'disambiguation' in page.get('pageprops',{}):continue
            result=download(page['pageimage'],f'person-{i:03}',320)
            if result:return result
        except Exception as e:print(n, str(e)[:160],flush=True)
    return None
def save(name,data):
    (OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
portraits={}
for i,(n,p) in enumerate(DATA['people'].items(),1):
    r=portrait(n,p,i)
    if r:portraits[n]=r
    print(n,'OK' if r else 'NO LICENSED FILE',flush=True)
    time.sleep(.3)
save('portraits.json',portraits)
photos={}
for key,title in [('14-0','Yakov Guminer - Arithmetic of a counter-plan poster (1931).jpg'),('14-1','Bundesarchiv Bild 183-R85625, Sowjetunion, Hüttenkombinat in Magnitogorsk.jpg'),('38-0','Demonstration of facial recognition software.jpg')]:
    try:
        r=download(title,'question-'+key,640)
        if r:photos[key]=r
    except Exception as e:print(key,str(e)[:160],flush=True)
save('question-photos.json',photos)
print(f'Downloaded {len(portraits)} portraits and {len(photos)} question photographs',flush=True)
