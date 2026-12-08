import osmium,json,sys,math
src,dst=sys.argv[1],sys.argv[2]
def L(pts):
    s=0
    for a,b in zip(pts,pts[1:]):
        dy=(b[0]-a[0])*111195; dx=(b[1]-a[1])*111195*math.cos(math.radians(a[0])); s+=math.hypot(dx,dy)
    return s
out=[]
fp=osmium.FileProcessor(src).with_locations().with_filter(osmium.filter.KeyFilter('waterway','man_made','usage','pipeline'))
for o in fp:
    if not o.is_way(): continue
    t=dict(o.tags)
    pen = t.get('waterway')=='pressurised' or t.get('usage')=='penstock' or t.get('pipeline')=='penstock' or (t.get('man_made')=='pipeline' and t.get('substance')=='water')
    if not pen: continue
    pts=[(n.location.lat,n.location.lon) for n in o.nodes if n.location.valid()]
    if len(pts)<2: continue
    keep={k:v for k,v in t.items() if k in('waterway','man_made','usage','substance','tunnel','name','operator','location','layer','diameter','pipeline','intermittent','bridge')}
    out.append([o.id,round(L(pts),1),[round(x,5) for x in pts[0]],[round(x,5) for x in pts[-1]],keep])
json.dump(out,open(dst,'w'),ensure_ascii=False)
print(src,len(out))
