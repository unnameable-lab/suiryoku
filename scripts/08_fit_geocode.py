import json,urllib.request,urllib.parse,time,re,unicodedata,sys,concurrent.futures as cf
D=json.load(open('/home/claude/dl/fit/fit_hydro.json'))
cache={}
try: cache=json.load(open('/home/claude/dl/fit/gcache.json'))
except Exception: pass
def clean(a):
    a=unicodedata.normalize('NFKC',a or '')
    a=re.sub(r'(地内|地先|国有林.*|外\d+筆.*|ほか.*|他.*)$','',a)
    return a
def q(a):
    if a in cache: return cache[a]
    url='https://msearch.gsi.go.jp/address-search/AddressSearch?q='+urllib.parse.quote(a)
    for t in range(3):
        try:
            r=json.load(urllib.request.urlopen(url,timeout=20))
            break
        except Exception: time.sleep(2); r=[]
    res=[r[0]['geometry']['coordinates'][1],r[0]['geometry']['coordinates'][0],r[0]['properties']['title']] if r else None
    cache[a]=res; return res
addrs=sorted({clean(d[3]) for d in D})
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(q,addrs))
json.dump(cache,open('/home/claude/dl/fit/gcache.json','w'),ensure_ascii=False)
ok=sum(1 for a in addrs if cache.get(a)); print(len(addrs),ok)
