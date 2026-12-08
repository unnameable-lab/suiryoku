# 都道府県：理論上の力 → 包蔵水力（エネ庁）→ 既開発。流域：理論上の力と既設発電所の最大出力
import numpy as np,json,math,csv,collections
S=json.load(open('power_summary.json'));P=np.load('power.npy');OUT=np.load('outlet.npy');PR=np.load('prefgrid.npy')
g=np.load('grid2.npz');x0=int(g['x0']);y0=int(g['y0']);H,W=P.shape;n=2**8*256
def rc(la,lo):
    x=(lo+180)/360*n-x0*128;y=(1-math.log(math.tan(math.radians(la))+1/math.cos(math.radians(la)))/math.pi)/2*n-y0*128
    return int(y),int(x)
def short(p):return p if p=='北海道' else p[:-1]
pot={r['都道府県']:r for r in csv.DictReader(open('/home/claude/suiryoku/data/potential.csv'))}
rows=[]
for k,v in S['pref_MW'].items():
    r=pot[short(k)];th=v*8.76  # GWh/年
    rows.append([k,round(th),int(r['包蔵水力GWh']),int(r['既開発GWh']),int(r['工事中GWh']),int(r['未開発GWh'])])
tot=[sum(r[i] for r in rows) for i in range(1,6)];print('全国 理論',tot[0],'包蔵',tot[1],'既開発',tot[2],'未開発',tot[4])
for r in sorted(rows,key=lambda r:-r[3]/r[1])[:8]:print(r[0],round(r[3]/r[1]*100,1),'%',round(r[2]/r[1]*100,1))
print('...')
for r in sorted(rows,key=lambda r:r[3]/r[1])[:8]:print(r[0],round(r[3]/r[1]*100,1),'%',round(r[2]/r[1]*100,1))
# 流域
bp=collections.Counter();flat=OUT.ravel();pp=P.ravel()
m=flat>=0;s=np.bincount(flat[m],weights=pp[m]);bid=np.flatnonzero(s>0)
bsum=dict(zip(bid,s[bid]))
dams=json.load(open('/home/claude/suiryoku/data/dams.json'));nm=collections.defaultdict(collections.Counter)
for d in dams:
    try:y,x=rc(d[11],d[12])
    except:continue
    if 0<=y<H and 0<=x<W and OUT[y,x]>=0:nm[OUT[y,x]][d[1]]+=1
plants=json.load(open('/home/claude/suiryoku/data/plants.json'));cap=collections.Counter();cnt=collections.Counter();nk=collections.Counter()
from scipy import ndimage
land=OUT>=0;idx=ndimage.distance_transform_edt(~land,return_distances=False,return_indices=True)
for p in plants:
    if p[0]!='g':continue
    y,x=rc(p[4],p[5])
    if not(0<=y<H and 0<=x<W):continue
    if not land[y,x]:y,x=idx[0][y,x],idx[1][y,x]
    o=OUT[y,x];cnt[o]+=1
    if p[6]:cap[o]+=p[6]/1000
    else:nk[o]+=1
B=[]
for o,v in sorted(bsum.items(),key=lambda x:-x[1])[:60]:
    name=nm[o].most_common(1)[0][0] if nm[o] else '?'
    B.append([name,round(v/1e6),round(cap[o]),cnt[o],nk[o],int(o)])
for b in B[:40]:print(b[0],b[1],'MW 理論 / 既設',b[2],'MW',b[3],'か所（出力不明',b[4],'）',round(b[2]/b[1]*100) if b[1] else 0,'%')
json.dump({'pref':rows,'basins':B,'total':tot},open('compare.json','w'),ensure_ascii=False)
