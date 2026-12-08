import osmium,json,sys
src,dst=sys.argv[1],sys.argv[2]
def hydro(t):
    return (t.get('power')=='plant' and t.get('plant:source')=='hydro') or (t.get('power')=='generator' and t.get('generator:source')=='hydro')
out=[]
fp=osmium.FileProcessor(src).with_locations().with_areas().with_filter(osmium.filter.KeyFilter('power'))
for o in fp:
    t=dict(o.tags)
    if not hydro(t): continue
    if o.is_node(): lat,lon=o.location.lat,o.location.lon; typ='n'
    elif o.is_way():
        if o.is_closed(): continue  # handled as area
        pts=[n.location for n in o.nodes if n.location.valid()]
        if not pts: continue
        lat=sum(p.lat for p in pts)/len(pts); lon=sum(p.lon for p in pts)/len(pts); typ='w'
    elif o.is_area():
        pts=[n for r in o.outer_rings() for n in r]
        if not pts: continue
        lat=sum(p.lat for p in pts)/len(pts); lon=sum(p.lon for p in pts)/len(pts); typ='a'+('w' if o.from_way() else 'r')
    else: continue
    keep={k:v for k,v in t.items() if k in('name','name:ja','operator','power','plant:output:electricity','generator:output:electricity','plant:method','generator:type','plant:storage','start_date','ref','wikidata','name:en')}
    out.append([typ,o.id if not o.is_area() else o.orig_id(),round(lat,5),round(lon,5),keep])
json.dump(out,open(dst,'w'),ensure_ascii=False)
print(src,len(out))
