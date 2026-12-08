import shapefile,glob,json
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
from shapely import make_valid
G=[];A=[]
PH={1:'土石流',2:'急傾斜地',3:'地すべり'}; ZN={1:'警戒区域',2:'特別警戒区域'}
for f in glob.glob('/home/claude/dl/a33/x*/*Polygon.shp'):
    r=shapefile.Reader(f,encoding='cp932')
    for s,rec in zip(r.shapes(),r.records()):
        try: g=make_valid(shape(s.__geo_interface__))
        except Exception: continue
        G.append(g); A.append((rec[0],rec[1]))
tr=STRtree(G); print(len(G))
def cls(la,lo):
    p=Point(lo,la); hits=[A[i] for i in tr.query(p) if G[i].contains(p)]
    near=[A[i] for i in tr.query(p.buffer(0.0025)) if G[i].distance(p)<0.0025]
    if hits:
        z=max(h[1] for h in hits); return '・'.join(sorted({PH[h[0]] for h in hits if h[1]==z}))+'の'+ZN[z]
    if near: return '区域まで250m以内'
    return 'なし'
PREFS=('青森県','岩手県','秋田県')
E=json.load(open('/home/claude/map/plants.json'))
n=0
for e in E:
    e[31:]=[]; e.append(cls(e[4],e[5]) if e[25] in PREFS else '')
    n+=e[31] not in('','なし')
json.dump(E,open('/home/claude/map/plants.json','w'),ensure_ascii=False,separators=(',',':'))
F=json.load(open('/home/claude/map/fit.json'))
for f in F:
    f[18:]=[]; f.append(cls(f[9],f[10]) if any(f[3].startswith(p) for p in PREFS) else '')
json.dump(F,open('/home/claude/map/fit.json','w'),ensure_ascii=False,separators=(',',':'))
import collections
print(n, collections.Counter(e[31] for e in E if e[25] in PREFS).most_common(8))
