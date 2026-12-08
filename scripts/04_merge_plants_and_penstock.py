import json,glob,math,re,openpyxl,unicodedata
H='/home/claude/dl'
def dist(a,b):
    dy=(a[0]-b[0])*111195; dx=(a[1]-b[1])*111195*math.cos(math.radians(a[0])); return math.hypot(dx,dy)
def kw(s):
    if not s or s in('yes',): return None
    s=s.replace(',','').strip(); m=re.match(r'([\d.]+)\s*(kW|kw|KW|MW|mw|W)?',s)
    if not m: return None
    v=float(m.group(1)); u=(m.group(2) or 'kW').lower()
    return v*1000 if u=='mw' else (v/1000 if u=='w' else v)
# ---- existing: P03
P=[]
for o in json.load(open('/home/claude/dl/p03.json')):
    d=dict(src='国土数値情報2013',k=o[0],n=o[1],op=o[2],ad=o[3],la=o[4],lo=o[5],kw=o[6],yr=o[7],rv=o[8])
    if o[0]=='p': d['he']=o[9]; d['tb']=o[10]
    P.append(d)
# ---- OSM
O=[x for f in glob.glob(H+'/osm/*.pbf.json') for x in json.load(open(f))]
plants=[x for x in O if x[4].get('power')=='plant']
gens=[x for x in O if x[4].get('power')=='generator']
# generators near a plant are parts of it
gens=[g for g in gens if all(dist((g[2],g[3]),(p[2],p[3]))>400 for p in plants)]
cand=plants+gens
def nm(s): return re.sub(r'(水力|発電所|発電|第|\s|株式会社|\(株\))','',unicodedata.normalize('NFKC',s or ''))
added=0;matched=0
for x in cand:
    t=x[4]; n=t.get('name') or t.get('name:ja') or ''
    best=min(P,key=lambda p:dist((p['la'],p['lo']),(x[2],x[3])))
    d=dist((best['la'],best['lo']),(x[2],x[3]))
    same = d<600 or (d<3000 and n and nm(n)[:2]==nm(best['n'])[:2])
    if same:
        matched+=1; best.setdefault('osm',[]).append((x[2],x[3]))
        if not best.get('kw') and kw(t.get('plant:output:electricity') or t.get('generator:output:electricity')): best['kw']=kw(t.get('plant:output:electricity') or t.get('generator:output:electricity'))
        continue
    if not n and not t.get('operator') and x[4].get('power')=='generator' and not kw(t.get('generator:output:electricity')): 
        pass
    k='p' if (t.get('plant:storage')=='pumped' or 'pumped' in (t.get('generator:type','')+t.get('plant:method',''))) else 'g'
    d=dict(src='OSM',k=k,n=n or '（名称未登録）',op=t.get('operator',''),ad='',la=x[2],lo=x[3],kw=kw(t.get('plant:output:electricity') or t.get('generator:output:electricity')),yr=(t.get('start_date') or '')[:7],rv='',osmid=f"{'node' if x[0]=='n' else ('relation' if x[0]=='ar' else 'way')}/{x[1]}")
    P.append(d); added+=1
print('OSM matched',matched,'added',added)
# ---- Mitsubishi Materials corrections (Akita pref. list 2025-11, MMC press)
def find(n): return [p for p in P if p['n']==n]
for p in P:
    if p['n'] in('永田発電所',) and '三菱' in p['op']: p['kw']=721; p['note']='2015年更新で600→721kW'
    if p['n']=='碇発電所': p.update(op='三菱マテリアル株式会社',kw=1873,yr='1907-02',rv='米代川',ad='秋田県鹿角市八幡平字小豆沢碇69-2')
    if p['n']=='森吉ダム' and p['src']=='OSM': p.update(n='小又川第四発電所',op='三菱マテリアル株式会社',kw=6808,yr='1953-12',rv='小又川',ad='秋田県北秋田市森吉字大印3-4',note='OSM上は「森吉ダム」の名で登録')
    if p['n'] in('小又川第一発電所','小又川第二発電所') and p['src']=='OSM': p['gone']=1
    if p['src']=='OSM' and '三菱マテリアル' in p['op'] and abs(p['la']-40.274)<0.01: p['gone']=1  # =大湯（P03と重複）
P=[p for p in P if not p.get('gone')]
P.append(dict(src='手入力',k='g',n='小又川新発電所',op='三菱マテリアル株式会社',ad='秋田県北秋田市森吉字桐内沢外',la=40.0468,lo=140.5234,kw=10326,yr='2022-12',rv='小又川',note='位置は概略（旧小又川第一発電所付近に仮置き）。2022年12月運開、小又川第一・第二は同年10月廃止'))
for p in P:
    if '三菱マテリアル' in (p['op'] or ''): p['op']='三菱マテリアル株式会社'
print('MM:',[(p['n'],p['kw']) for p in P if '三菱マテリアル' in p['op']])
# ---- penstocks
W=[x for f in glob.glob(H+'/osm/*.pipe.json') for x in json.load(open(f))]
from collections import defaultdict
for x in W:
    t=x[4]
    strong = t.get('usage')=='penstock' or t.get('pipeline')=='penstock'
    tun0 = t.get('tunnel') in('yes','flooded','culvert') or t.get('location')=='underground' or t.get('layer','0').startswith('-')
    if not strong and not (t.get('waterway')=='pressurised' and not tun0): continue
    ends=[tuple(x[2]),tuple(x[3])]
    best=None;bd=9e9
    for p in P:
        if abs(p['la']-ends[0][0])>0.05 or abs(p['lo']-ends[0][1])>0.06: continue
        pts=[(p['la'],p['lo'])]+p.get('osm',[])
        d=min(dist(e,q) for e in ends for q in pts)
        if d<bd: bd,best=d,p
    lim=1200 if strong else 300
    if best is None or bd>lim: continue
    tun = t.get('tunnel') in('yes','flooded','culvert') or (t.get('location') in('underground',)) or t.get('layer','0').startswith('-')
    key='tun' if tun else 'pen'
    best[key]=best.get(key,0)+x[1]; best['nw']=best.get('nw',0)+1
    if t.get('diameter'): best.setdefault('dia',set()).add(t['diameter'])
n=sum(1 for p in P if p.get('pen') or p.get('tun')); print('plants with pipes',n, 'total pen m',round(sum(p.get('pen',0) for p in P)), 'tun', round(sum(p.get('tun',0) for p in P)))
# ---- output existing
E_=[]
for p in P:
    E_.append([p['k'],p['n'],p['op'] or '',p.get('ad',''),round(p['la'],5),round(p['lo'],5),p['kw'] and round(p['kw'],1),p.get('yr',''),p.get('rv',''),
      {'国土数値情報2013':'K','OSM':'O','手入力':'M'}[p['src']], round(p.get('pen',0)) or None, round(p.get('tun',0)) or None, p.get('nw') or None,
      ','.join(sorted(p.get('dia',[]))) or '', p.get('he'), p.get('tb',''), p.get('note',''), p.get('osmid','')])
json.dump(E_,open('/home/claude/map/plants.json','w'),ensure_ascii=False,separators=(',',':'))
print('existing',len(E_))
