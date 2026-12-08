# 国土数値情報「発電施設データ」(P03-13) から一般水力・揚水を取り出す
# 入手: https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-P03.html  (P03-13.zip を dl/p03 に展開)
import shapefile,glob,json
out=[]
for kind,pat in (('g','General'),('p','Pumped')):
    rd=shapefile.Reader(glob.glob(f'dl/p03/P03-13/SHP/*/*{pat}*.shp')[0],encoding='cp932')
    for s,r in zip(rd.shapes(),rd.records()):
        r=list(r); x,y=s.points[0]
        if kind=='g': kw=r[5] if r[5]>0 else (max(r[7],r[9]) if max(r[7],r[9])>0 else None)   # kW
        else: kw=r[5]*1000 if r[5]>0 else None                                                  # MW -> kW
        riv=r[10].replace('\u3000','・') if r[10] not in('原典資料に記載なし','') else ''
        yr=r[4][:7] if r[4] and not r[4].startswith('9999') else ''
        o=[kind,r[1],r[0],r[2],round(y,5),round(x,5),kw,yr,riv]
        if kind=='p': o+=[r[12] if r[12]>0 else None,r[16]]
        out.append(o)
json.dump(out,open('dl/p03.json','w'),ensure_ascii=False)
print(len(out))
