# D8で流れを追い、年平均の流量と、川の理論上の力（ρgQΔh）を出す
import numpy as _n
if not hasattr(_n,"in1d"): _n.in1d=_n.isin
import numpy as np,time
from pysheds.sview import Raster,ViewFinder
from pysheds.grid import Grid
from affine import Affine
d=np.load('grid2.npz');Z=d['Z'];R=d['R'];lat=d['lat'];x0=int(d['x0']);y0=int(d['y0'])
ET=600.0  # 年間の蒸発散量（mm）を全国一律と仮定
res=2*np.pi*6378137/(2**8*256)
aff=Affine(res,0,-np.pi*6378137+x0*128*res,0,-res,np.pi*6378137-y0*128*res)
land=~np.isnan(Z)
dem=np.where(land,Z,-9999).astype(np.float64)
vf=ViewFinder(affine=aff,shape=Z.shape,nodata=-9999.0,crs=__import__('pyproj').Proj('EPSG:3857'))
g=Grid(viewfinder=vf)
r=Raster(dem,viewfinder=vf)
t=time.time()
f=g.fill_pits(r);f=g.fill_depressions(f);f=g.resolve_flats(f);print('fill',time.time()-t)
fd=g.flowdir(f,nodata_out=np.int64(0));print('fdir',time.time()-t)
area=(res*np.cos(np.radians(lat)))**2  # 行ごとのセル面積 m2
Qc=np.where(land,np.maximum(R-ET,0)/1000*area[:,None]/31.536e6,0)  # セルで生まれる流量 m3/s
acc=g.accumulation(fd,weights=Raster(Qc,viewfinder=vf),nodata_out=0.0);print('acc',time.time()-t)
ac2=g.accumulation(fd,weights=Raster(np.where(land,area[:,None]/1e6,0),viewfinder=vf),nodata_out=0.0);print('area',time.time()-t)
np.savez_compressed('route2.npz',F=np.asarray(f,np.float32),D=np.asarray(fd,np.int16),Q=np.asarray(acc,np.float32),A=np.asarray(ac2,np.float32))
print('done',float(np.max(acc)),float(np.max(ac2)))
