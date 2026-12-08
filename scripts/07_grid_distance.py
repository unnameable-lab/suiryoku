import json,glob,math
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
from shapely.ops import nearest_points
G=[json.load(open(f)) for f in glob.glob('/home/claude/dl/osm/*.grid.json')]
S=[s for g in G for s in g['s']]; Lr=[l for g in G for l in g['l']]
# dedupe substations
seen=set();S2=[]
for s in S:
    k=(round(s[0],3),round(s[1],3))
    if k in seen: continue
    seen.add(k);S2.append(s)
S=S2
C=math.cos(math.radians(37))
def P(la,lo): return (lo*C,la)
lines=[l for l in Lr if l[0]=='line']
geoms=[LineString([P(a,b) for a,b in l[3]]) for l in lines]
tree=STRtree(geoms)
hv=[i for i,l in enumerate(lines) if (l[1] or 0)>=66]
tree66=STRtree([geoms[i] for i in hv])
sp=[Point(P(s[0],s[1])) for s in S]; stree=STRtree(sp)
def km(a,b): # a,b in projected deg
    return math.hypot((a[0]-b[0])/C*111.195*math.cos(math.radians(a[1])),(a[1]-b[1])*111.195)
def near(la,lo):
    p=Point(P(la,lo))
    i=stree.nearest(p); s=S[i]; ds=km((p.x,p.y),(sp[i].x,sp[i].y))
    j=tree.nearest(p); q=nearest_points(p,geoms[j])[1]; dl=km((p.x,p.y),(q.x,q.y))
    k=tree66.nearest(p); g=geoms[hv[k]]; q=nearest_points(p,g)[1]; d66=km((p.x,p.y),(q.x,q.y))
    return [round(ds,1),s[2] or '（名称なし）',s[3],round(dl,1),lines[j][1],round(d66,1)]
for fn,base in (('plants.json',19),('dams.json',16),('fit.json',12)):
    A=json.load(open('/home/claude/map/'+fn))
    for a in A:
        la,lo={'plants.json':(a[4],a[5]),'dams.json':(a[11],a[12]),'fit.json':(a[9],a[10])}[fn] if False else ((a[4],a[5]) if fn=='plants.json' else (a[11],a[12]) if fn=='dams.json' else (a[9],a[10]))
        a[base:]=[]; a+=near(la,lo)
    json.dump(A,open('/home/claude/map/'+fn,'w'),ensure_ascii=False,separators=(',',':'))
    print(fn,A[0][base:])
# display layer: lines >=66kV + substations >=66kV
out={'l':[],'s':[]}
for l,g in zip(lines,geoms):
    if (l[1] or 0)>=66:
        gg=LineString([(lo,la) for la,lo in l[3]]).simplify(0.002)
        out['l'].append([l[1],[[round(y,3),round(x,3)] for x,y in gg.coords]])
out['s']=[[s[0],s[1],s[2],s[3]] for s in S if (s[3] or 0)>=66 or s[5] in('transmission',)]
json.dump(out,open('/home/claude/map/grid.json','w'),ensure_ascii=False,separators=(',',':'))
import os;print('grid',os.path.getsize('/home/claude/map/grid.json'),len(out['l']),len(out['s']),len(S),len(lines),len(hv))
