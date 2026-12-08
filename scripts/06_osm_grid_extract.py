import osmium,json,sys,re
src,dst=sys.argv[1],sys.argv[2]
def kv(v):
    if not v: return None
    try: return max(int(float(x)) for x in re.split(r'[;,]',v) if x.strip().replace('.','',1).isdigit())//1000
    except ValueError: return None
subs=[];lines=[]
fp=osmium.FileProcessor(src).with_locations().with_areas().with_filter(osmium.filter.KeyFilter('power'))
for o in fp:
    t=dict(o.tags); p=t.get('power')
    if p=='substation':
        if o.is_node(): la,lo=o.location.lat,o.location.lon
        elif o.is_area():
            pts=[n for r in o.outer_rings() for n in r]
            if not pts: continue
            la=sum(q.lat for q in pts)/len(pts); lo=sum(q.lon for q in pts)/len(pts)
        else: continue
        subs.append([round(la,5),round(lo,5),t.get('name',''),kv(t.get('voltage')),t.get('operator',''),t.get('substation','')])
    elif p in('line','minor_line','cable') and o.is_way():
        pts=[(round(n.location.lat,4),round(n.location.lon,4)) for n in o.nodes if n.location.valid()]
        if len(pts)<2: continue
        lines.append([p,kv(t.get('voltage')),t.get('name',''),pts])
json.dump({'s':subs,'l':lines},open(dst,'w'),ensure_ascii=False)
print(src,len(subs),len(lines))
