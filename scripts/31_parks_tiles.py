# 自然公園の細かい版：元の図形ごとに軽く簡略化し、重心の1度タイルに振り分ける
import shapefile,glob,json,os,collections,math
from shapely.geometry import shape,mapping
from shapely import make_valid
T=collections.defaultdict(list)
for f in glob.glob('x/*/*.shp'):
    r=shapefile.Reader(f,encoding='cp932')
    for s,rec in zip(r.shapes(),r.records()):
        k={11:'all',12:'sp',13:'spp'}.get(rec[6])
        if not k or not s.points:continue
        try:g=make_valid(shape(s.__geo_interface__)).simplify(0.0002,preserve_topology=True)
        except Exception:continue
        if g.is_empty or g.area<1e-8:continue
        c=g.representative_point();key=f'{math.floor(c.y)}_{math.floor(c.x)}'
        m=mapping(g)
        if m['type'] not in('Polygon','MultiPolygon'):
            ps=[p for p in getattr(g,'geoms',[]) if p.geom_type in('Polygon','MultiPolygon')]
            if not ps:continue
            from shapely.geometry import MultiPolygon
            m=mapping(MultiPolygon([q for p in ps for q in (p.geoms if p.geom_type=='MultiPolygon' else [p])]))
        def rnd(x):return [rnd(y) for y in x] if isinstance(x[0],(list,tuple)) else [round(x[0],5),round(x[1],5)]
        b=g.bounds
        T[key].append({'type':'Feature','properties':{'z':k},'bbox':[round(v,3) for v in b],'geometry':{'type':m['type'],'coordinates':rnd(m['coordinates'])}})
os.makedirs('t',exist_ok=True);idx={};tot=0
order={'all':0,'sp':1,'spp':2}
for key,fs in T.items():
    fs.sort(key=lambda f:order[f['properties']['z']])
    fn=f't/{key}.json';json.dump({'type':'FeatureCollection','features':fs},open(fn,'w'),separators=(',',':'))
    tot+=os.path.getsize(fn)
    bb=[min(f['bbox'][0] for f in fs),min(f['bbox'][1] for f in fs),max(f['bbox'][2] for f in fs),max(f['bbox'][3] for f in fs)]
    idx[key]=bb
json.dump(idx,open('t/index.json','w'))
print(len(idx),tot,max(os.path.getsize('t/'+k+'.json') for k in idx))
