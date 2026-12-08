import shapefile,glob,json
from shapely.geometry import shape,Point,mapping
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import make_valid
def load(pattern,keyf):
    out={}
    for f in glob.glob(pattern,recursive=True):
        r=shapefile.Reader(f,encoding='cp932')
        for s,rec in zip(r.shapes(),r.records()):
            if not s.points: continue
            try: g=make_valid(shape(s.__geo_interface__))
            except Exception: continue
            k=keyf(f,list(rec))
            if k: out.setdefault(k,[]).append(g)
    return out
z=load('/home/claude/dl/a10/x*/*.shp',lambda f,r:{11:'all',12:'sp',13:'spp'}.get(r[6]))
print({k:len(v) for k,v in z.items()})
t=load('/home/claude/dl/a10c/x*/**/*.shp',lambda f,r:r[2])
print({k:len(v) for k,v in t.items()})
U={k:unary_union(v) for k,v in z.items()}
print('unioned')
trees={k:(STRtree(v),v) for k,v in t.items()}
def classify(la,lo):
    p=Point(lo,la)
    zone=''
    for k,lab in (('spp','特別保護地区'),('sp','特別地域'),('all','普通地域')):
        if U[k].contains(p): zone=lab;break
    typ=''
    if zone:
        for k,lab in (('1','国立'),('2','国定'),('3','県立')):
            tr,gs=trees[k]
            if any(gs[i].contains(p) for i in tr.query(p)): typ=lab;break
    return typ,zone
E=json.load(open('/home/claude/map/plants.json'))
n=0
for e in E:
    typ,zone=classify(e[4],e[5])
    e[18:]=[]; e+= [((typ+'公園・') if typ else '')+zone if zone else '']
    n+=bool(zone)
json.dump(E,open('/home/claude/map/plants.json','w'),ensure_ascii=False,separators=(',',':'))
print('existing in park',n)
# display layer
feat=[]
for k in ('all','sp','spp'):
    g=U[k].simplify(0.003,preserve_topology=True).buffer(0)
    polys=[p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.area>2e-5]
    def rnd(c): return [rnd(x) for x in c] if isinstance(c[0],(list,tuple)) else [round(c[0],3),round(c[1],3)]
    for p in polys:
        m=mapping(p); feat.append({'type':'Feature','properties':{'z':k},'geometry':{'type':m['type'],'coordinates':rnd(m['coordinates'])}})
json.dump({'type':'FeatureCollection','features':feat},open('/home/claude/map/parks.json','w'),separators=(',',':'))
import os;print('parks.json',os.path.getsize('/home/claude/map/parks.json'),len(feat))
