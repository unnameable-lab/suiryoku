import json,re,math,urllib.request,urllib.parse,collections,unicodedata
rows=json.load(open('/home/claude/dl/rep/mirai_rows.json'))
D=json.load(open('/home/claude/suiryoku/data/dams.json'))
nk=lambda s:unicodedata.normalize('NFKC',s).replace('ヶ','ケ').replace('ダム','')
byname=collections.defaultdict(list)
for d in D:
    pf=(re.match(r'^(.+?[都道府県])',d[10]) or [None,''])[1] if d[10] else ''
    byname[(pf,nk(d[0]))].append(d)
cache={}
try: cache=json.load(open('/home/claude/dl/rep/gc.json'))
except Exception: pass
def gq(a):
    if a in cache: return cache[a]
    try: r=json.load(urllib.request.urlopen('https://msearch.gsi.go.jp/address-search/AddressSearch?q='+urllib.parse.quote(a),timeout=20))
    except Exception: r=[]
    cache[a]=[r[0]['geometry']['coordinates'][1],r[0]['geometry']['coordinates'][0]] if r else None; return cache[a]
DAMC={'河川維持用水利用発電','利水放流水利用発電','農業用水利用発電'}
cnt=collections.Counter();out=[];prec=collections.Counter()
SH={'河川維持用水利用発電':'ダムの維持流量','利水放流水利用発電':'ダムの利水放流','農業用水利用発電':'農業用ダム','砂防えん堤利用発電':'砂防えん堤','農業用水路利用発電':'農業用水路','上水道利用発電':'上水道','工業用水道利用発電':'工業用水道','下水道利用発電':'下水道'}
for r in rows:
    g=None;how='市町村'
    if r['cat'] in DAMC:
        for key in (nk(r['name']),re.sub(r'(取水|堰堤|頭首工|調整池|第\d+)$','',nk(r['name']))):
            c=byname.get((r['pref'],key))
            if c: g=[c[0][11],c[0][12]];how='ダム位置';break
    if not g:
        city=re.sub(r'\(.*?\)|（.*?）','',r['city'])
        g=gq(r['pref']+city) or gq(r['pref'])
        if g:
            k=cnt[tuple(g)];cnt[tuple(g)]+=1
            if k: a=k*2.39996;rr=0.006*math.sqrt(k);g=[g[0]+rr*math.sin(a),g[1]+rr*math.cos(a)]
    if not g: continue
    prec[how]+=1
    out.append([SH[r['cat']],r['name'],r['sys'],r['riv'],r['H'],r['Q'],r['He'],r['kW'],r['MWh'],r['mgr'],r['pref']+r['city'],r['note'],round(g[0],5),round(g[1],5),how])
json.dump(cache,open('/home/claude/dl/rep/gc.json','w'),ensure_ascii=False)
json.dump(out,open('/home/claude/dl/rep/mirai.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out),prec,collections.Counter(o[0] for o in out))
