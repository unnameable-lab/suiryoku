# 川の理論上の力（ρgQΔh）をセルごとに出し、都道府県と流域（海への出口）ごとに足す
import numpy as np,json,math
from PIL import Image,ImageDraw
r=np.load('route2.npz');F=r['F'].astype(np.float64);D=r['D'];Q=r['Q'].astype(np.float64);A=r['A']
g=np.load('grid2.npz');lat=g['lat'];lon=g['lon'];x0=int(g['x0']);y0=int(g['y0'])
H,W=F.shape;land=np.isfinite(g['Z'])
# 下流のセル
dmap={64:(-1,0),128:(-1,1),1:(0,1),2:(1,1),4:(1,0),8:(1,-1),16:(0,-1),32:(-1,-1)}
dy=np.zeros((H,W),np.int64);dx=np.zeros((H,W),np.int64);has=np.zeros((H,W),bool)
for k,(a,b) in dmap.items():
    m=D==k;dy[m]=a;dx[m]=b;has|=m
ii,jj=np.indices((H,W));di=np.clip(ii+dy,0,H-1);dj=np.clip(jj+dx,0,W-1)
down_land=has&land[di,dj]
drop=np.where(down_land,F-F[di,dj],np.where(has,F-0.0,0))   # 海へ出るセルは標高0まで
drop=np.maximum(drop,0)
river=A>=1.0   # 集水面積1km2以上を「川」とみなす
P=np.where(land&river,1000*9.80665*Q*drop,0)  # W
print('川の理論上の力 合計',P.sum()/1e9,'GW', '年間',P.sum()*8760/1e12,'TWh')
# 都道府県
pf=json.load(open('/home/claude/suiryoku/data/pref.json'))
n=2**8*256
def px(lo,la):
    x=(lo+180)/360*n-x0*128;y=(1-math.log(math.tan(math.radians(la))+1/math.cos(math.radians(la)))/math.pi)/2*n-y0*128;return (x,y)
im=Image.new('I',(W,H),0);dr=ImageDraw.Draw(im);names=[]
for k,f in enumerate(pf['features'],1):
    names.append(f['properties']['n'])
    gm=f['geometry'];polys=gm['coordinates'] if gm['type']=='MultiPolygon' else [gm['coordinates']]
    for poly in polys:dr.polygon([px(*c) for c in poly[0]],fill=k)
PR=np.asarray(im)
# 都道府県に入らないセル（海岸のずれ）は最寄りへ
from scipy import ndimage
miss=(PR==0)&land
idx=ndimage.distance_transform_edt(PR==0,return_distances=False,return_indices=True)
PR=np.where(miss,PR[idx[0],idx[1]],PR)
pref={names[k-1]:float(P[PR==k].sum()/1e6) for k in range(1,len(names)+1)}
# 流域：海への出口でラベル付け（ポインタを倍々にたどる）
L=np.flatnonzero(land.ravel());pos=-np.ones(H*W,np.int64);pos[L]=np.arange(len(L))
nxt_flat=(di*W+dj).ravel()[L];ok=down_land.ravel()[L]
nxt=np.where(ok,pos[nxt_flat],np.arange(len(L)))
for _ in range(25):nxt=nxt[nxt]
outlet=np.full(H*W,-1,np.int64);outlet[L]=L[nxt]
np.save('outlet.npy',outlet.reshape(H,W).astype(np.int64))
np.save('power.npy',P.astype(np.float32));np.save('prefgrid.npy',PR.astype(np.int16))
json.dump({'pref_MW':pref,'names':names,'total_GW':P.sum()/1e9},open('power_summary.json','w'),ensure_ascii=False)
for k,v in sorted(pref.items(),key=lambda x:-x[1])[:10]:print(k,round(v))
