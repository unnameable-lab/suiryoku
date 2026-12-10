import openpyxl,csv,re,json,collections,statistics as st
wb=openpyxl.load_workbook('dai5ji.xlsx',read_only=True);ws=wb['第5次発電水力調査データ']
rows=[r for r in ws.iter_rows(min_row=6,values_only=True) if r[0] or r[2]]
print(len(rows))
G=list(csv.reader(open('/home/claude/dl2/latest.csv',encoding='utf-8')))[1:]
city=collections.defaultdict(list);oaza=collections.defaultdict(list)
for r in G:
    pf,c,o=r[1],r[5],r[8]
    try:la,lo=float(r[-2]),float(r[-1])
    except ValueError:continue
    city[(pf,c)].append((la,lo))
    stem=re.sub(r'^(大字|字)','',o)
    oaza[(pf,stem)].append((la,lo,c))
PFS=sorted({k[0] for k in city},key=len,reverse=True)
def cen(pts):return (round(st.median(p[0] for p in pts),5),round(st.median(p[1] for p in pts),5))
cities_by_pf=collections.defaultdict(list)
for (pf,c) in city:cities_by_pf[pf].append(c)
OLD=json.load(open('/home/claude/n03/old_mun.json'))
def geo(addr):
    a=str(addr or '').replace('　','').replace(' ','')
    pf=next((p for p in PFS if a.startswith(p)),None)
    if not pf:return None,'不明'
    rest=a[len(pf):]
    # 市区町村まで（郡を含む）
    m=re.match(r'^(.+?郡)?(.+?[市町村])',rest)
    if not m:return cen(sum((city[(pf,c)] for c in cities_by_pf[pf]),[])),'県'
    gun,mun=m.group(1) or '',m.group(2)
    if pf+'|'+gun+mun in OLD:return tuple(OLD[pf+'|'+gun+mun]),'市町村（2000年）'
    ks=[k for k in OLD if k.startswith(pf+'|') and (k.endswith(mun) or k.split('|')[1].startswith(mun))]
    if len(ks)==1:return tuple(OLD[ks[0]]),'市町村（2000年）'
    for cand in (gun+mun,mun):
        if (pf,cand) in city:return cen(city[(pf,cand)]),'市町村'
    # 政令市の区など：mun で始まる市
    N=lambda x:x.translate(str.maketrans('鯵ケ桧澤篭嶋','鰺ヶ檜沢籠島'))
    cs=[c for c in cities_by_pf[pf] if N(c).startswith(N(mun)) or N(c).endswith(N(mun))]
    if cs:return cen(sum((city[(pf,c)] for c in cs),[])),'市町村'
    # 旧町村：大字名に残っている
    stem=re.sub(r'[町村市]$','',mun)
    hits=[(la,lo) for (p2,o),v in oaza.items() if p2==pf and N(o).startswith(N(stem)) for la,lo,c in v if (not gun or c.startswith(gun) or True)]
    if hits:return cen(hits),'旧町村（大字）'
    return (None,None),'県'
out=[];q=collections.Counter()
for r in rows:
    ll,lev=geo(r[3]);q[lev]+=1
    v=lambda i:(None if r[i] in (None,'','-','－') else r[i])
    out.append([r[0],r[1],r[2],r[3],v(4),v(8),r[9],r[10],v(11),v(12),v(13),v(17),v(22),v(23),r[27],r[28],r[29],ll[0] if ll else None,ll[1] if ll else None,lev])
print(q)
bad=[o for o in out if o[-1] in('県','不明')][:15];print([o[3] for o in bad])
json.dump(out,open('dai5.json','w'),ensure_ascii=False,separators=(',',':'))
