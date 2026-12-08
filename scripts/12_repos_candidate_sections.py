import shapefile,glob,json,math
from shapely.geometry import LineString,Point,shape
from shapely.strtree import STRtree
from shapely import make_valid
R='/home/claude/dl/repos/all/'
L={}
for f in sorted(glob.glob(R+'*/仮想発電所リンクデータ.shp')):
    r=shapefile.Reader(f,encoding='cp932')
    for s,rec in zip(r.shapes(),r.records()):
        if rec[0] in L or len(s.points)<2: continue
        L[rec[0]]=(rec,s.points)
SC={}
for sn,price in (('2',20),('1',24),('3',29),('4',34)):
    for f in glob.glob(R+f'*/シナリオ別導入可能量_シナリオ{sn}.shp'):
        for rec in shapefile.Reader(f,encoding='cp932').iterRecords():
            SC.setdefault(rec[0],{'p':price,'kwh':rec[2]})
            if price<SC[rec[0]]['p']: SC[rec[0]]['p']=price
print(len(L),len(SC))
# prefecture
pref=json.load(open('/home/claude/map/pref.json'))
PG=[(shape(f['geometry']),f['properties']['n']) for f in pref['features']];pt=STRtree([g for g,_ in PG])
def prefof(p):
    for i in pt.query(p):
        if PG[i][0].contains(p): return PG[i][1]
    return PG[pt.nearest(p)][1]
# parks (2015 polygons, no union)
PZ=[];PZk=[]
for f in glob.glob('/home/claude/dl/a10/x*/*.shp'):
    r=shapefile.Reader(f,encoding='cp932')
    for s,rec in zip(r.shapes(),r.records()):
        k={11:1,12:2,13:3}.get(rec[6])
        if not k or not s.points: continue
        try: PZ.append(make_valid(shape(s.__geo_interface__))); PZk.append(k)
        except Exception: pass
ptz=STRtree(PZ)
ZN={0:'なし',1:'普通地域',2:'特別地域',3:'特別保護地区'}
def zone(geom):
    best=0
    for i in ptz.query(geom):
        if PZk[i]>best and PZ[i].intersects(geom): best=PZk[i]
    return best
# existing plants (public)
E_=json.load(open('/home/claude/suiryoku/data/plants.json'))
ept=STRtree([Point(e[5],e[4]) for e in E_])
out=[]
for lid,(rec,pts) in L.items():
    ls=LineString(pts); mid=ls.interpolate(0.5,normalized=True)
    simp=ls.simplify(0.0006)
    coords=[[round(y,4),round(x,4)] for x,y in simp.coords]
    z=zone(ls)
    j=ept.nearest(mid); e=E_[j]
    dE=math.hypot((e[5]-mid.x)*91.0,(e[4]-mid.y)*111.0)
    sc=SC.get(lid)
    out.append([lid,round(rec[1],1),round(rec[5]) if rec[5] else None,rec[3] or '',rec[4] or '',prefof(mid),z,sc['p'] if sc else None,round(sc['kwh']/1000) if sc else None,round(dE,1),e[1],round(mid.y,5),round(mid.x,5),coords])
json.dump(out,open('/home/claude/dl/repos/vlinks.json','w'),ensure_ascii=False,separators=(',',':'))
import collections,os
print(len(out),os.path.getsize('/home/claude/dl/repos/vlinks.json'))
print(collections.Counter(o[6] for o in out),collections.Counter(o[7] for o in out))
