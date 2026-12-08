# 標高タイル z9 をつなぎ、雨量メッシュから年間の流出量を各セルに置く
import numpy as np,glob,json,math
from PIL import Image
fs=glob.glob('dem/*.png');xy=[tuple(map(int,f[4:-4].split('_'))) for f in fs]
x0,x1=min(a for a,b in xy),max(a for a,b in xy);y0,y1=min(b for a,b in xy),max(b for a,b in xy)
W=(x1-x0+1)*256;H=(y1-y0+1)*256;Z=np.full((H,W),np.nan,np.float32)
for f,(x,y) in zip(fs,xy):
    a=np.asarray(Image.open(f).convert('RGB')).astype(np.int64);v=a[...,0]*65536+a[...,1]*256+a[...,2]
    h=np.where(v<2**23,v*0.01,(v-2**24)*0.01).astype(np.float32);h[v==2**23]=np.nan
    Z[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=h
n=2**9*256
lon=(x0*256+np.arange(W)+0.5)/n*360-180
lat=np.degrees(np.arctan(np.sinh(np.pi*(1-2*(y0*256+np.arange(H)+0.5)/n))))
P=json.load(open('precip.json'))
def mesh(la,lo):
    p=int(la*1.5);u=int(lo-100);q=int((la*1.5-p)*8);r=int((lo-100-u)*8)
    v=int(((la*1.5-p)*8-q)*10);w=int(((lo-100-u)*8-r)*10);return f'{p:02d}{u:02d}{q}{r}{v}{w}'
R=np.full((H,W),np.nan,np.float32)
land=~np.isnan(Z)
for i in range(H):
    js=np.where(land[i])[0]
    for j in js: R[i,j]=P.get(mesh(lat[i],lon[j]),np.nan)
# 雨量が無いセル（離島など）は近くの値で埋める
from scipy import ndimage
miss=land&np.isnan(R);print('land',land.sum(),'precip missing',miss.sum())
idx=ndimage.distance_transform_edt(np.isnan(R),return_distances=False,return_indices=True)
R=np.where(miss,R[idx[0],idx[1]],R)
np.savez_compressed('grid.npz',Z=Z,R=R,lat=lat,lon=lon,x0=x0,y0=y0)
print(Z.shape,np.nanmax(Z))
