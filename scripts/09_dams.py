# 国土数値情報「ダムデータ」(W01-14) を整形し、最寄りの既設発電所までの距離を付ける
# 入手: https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-W01.html （非商用）
import shapefile,json,math
P={'1':'洪水調節','2':'不特定・維持用水','3':'灌漑','4':'上水','5':'工水','6':'発電','7':'消流雪','8':'レク'}
T={'1':'アーチ','2':'バットレス','3':'アース','4':'アスファルトフェイシング','5':'アスファルトコア','6':'可動堰','7':'重力式','8':'重力式アーチ','9':'重力式・フィル複合','10':'中空重力式','11':'マルティプルアーチ','12':'ロックフィル','13':'台形CSG'}
I={'1':'国交省','2':'沖縄開発庁','3':'農水省','4':'都道府県','5':'市区町村','6':'水資源機構','7':'公共企業体','8':'土地改良区','9':'利水・用水組合','10':'電力会社','11':'企業','12':'個人','13':'その他'}
E=json.load(open('data/plants.json'))
def dist(a,b):
    dy=(a[0]-b[0])*111195; dx=(a[1]-b[1])*111195*math.cos(math.radians(a[0])); return math.hypot(dx,dy)
r=shapefile.Reader('dl/w01/x/W01-14-g_Dam.shp',encoding='cp932')
out=[]
for s,rec in zip(r.shapes(),r.records()):
    rec=list(rec); lo,la=s.points[0]
    pur=[P.get(x.strip(),'') for x in str(rec[5]).split(',') if x.strip()]
    c=[(dist((la,lo),(e[4],e[5])),e[1]) for e in E if abs(e[4]-la)<0.1 and abs(e[5]-lo)<0.12]
    near=min(c) if c else (None,'')
    out.append([rec[0],rec[2],rec[3],T.get(str(rec[4]),''),'・'.join(pur),rec[6] if rec[6]>0 else None,rec[7] if rec[7]>0 else None,rec[9] if rec[9]>0 else None,I.get(str(rec[10]),''),rec[11] if rec[11] not in('-','') else '',rec[12],round(la,5),round(lo,5),1 if '発電' in pur else 0, round(near[0]) if near[0] is not None else None, near[1]])
json.dump(out,open('data/dams.json','w'),ensure_ascii=False,separators=(',',':'))
