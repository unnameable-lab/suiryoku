import re,json,unicodedata
L=open('/home/claude/dl/rep/mirai.txt').read().split('\n')
start=next(i for i,l in enumerate(L) if '〔付録〕' in l and i>6000)
CATS=['河川維持用水利用発電','利水放流水利用発電','農業用水利用発電','砂防えん堤利用発電','農業用水路利用発電','上水道利用発電','工業用水道利用発電','下水道利用発電']
DAM={'河川維持用水利用発電','利水放流水利用発電','農業用水利用発電','砂防えん堤利用発電'}
cur=None;undev=False;rows=[];maxno={}
num=re.compile(r'^-?[\d,]+(\.\d+)?$')
pref=re.compile(r'^(北海道|.{2,3}[都府県])$')
for l in L[start:]:
    s=l.strip()
    m=re.match(r'^(\S+利用発電)\s*〔(未開発|既開発)〕',s)
    if m: cur=m.group(1); undev=m.group(2)=='未開発'; continue
    if not cur or not undev: continue
    t=s.split()
    if len(t)<8 or not t[0].isdigit(): continue
    cand=[i for i,x in enumerate(t) if pref.match(x) and i>5 and i+1<len(t) and not pref.match(t[i+1])]
    pi=cand[-1] if cand else None
    if pi is None or pi+1>=len(t): continue
    city=t[pi+1]; mgr=t[pi-1]; note=' '.join(t[pi+2:])
    nums=[];j=pi-2
    while j>=0 and num.match(t[j]) and len(nums)<5: nums.insert(0,t[j]); j-=1
    f=lambda x: float(x.replace(',',''))
    if cur in DAM:
        if len(nums)<5: continue
        H,Q,He,kW,MWh=map(f,nums[-5:]); body=t[2:j+1]
        if len(body)<3: continue
        sys_,riv,name=body[0],body[1],''.join(body[2:])
    else:
        if len(nums)<4: continue
        Q,He,kW,MWh=map(f,nums[-4:]); H=None; body=t[2:j+1]
        if not body: continue
        sys_,riv=body[0],''; name=''.join(body[1:]) or body[0]
    no=int(t[0]); maxno[cur]=max(maxno.get(cur,0),no)
    rows.append(dict(cat=cur,no=no,area=t[1],sys=sys_,riv=riv,name=name,H=H,Q=Q,He=He,kW=kW,MWh=MWh,mgr=mgr,pref=t[pi],city=city,note=note))
import collections
c=collections.Counter(r['cat'] for r in rows)
for k in CATS: print(k,c.get(k,0),'/',maxno.get(k))
json.dump(rows,open('/home/claude/dl/rep/mirai_rows.json','w'),ensure_ascii=False,indent=0)
print(rows[0]); print([r for r in rows if r['cat']=='農業用水路利用発電'][:2]); print(sum(r['kW'] for r in rows))
