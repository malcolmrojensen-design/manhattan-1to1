# Geometri -> raster. Koordinater: meter i EPSG:32118 (kallan EPSG:2263 fot), roterat sa att avenyerna gar rakt i Z-led
import numpy as np,gzip,json,base64,struct,math,time,os
from pyproj import Transformer
FT=1200/3937
T=Transformer.from_crs(4326,2263,always_xy=True)
rings=[]
t=time.time()
off=[0];xs=[]
for fn in('DA12','DA13'):
    for l in gzip.open(f'src/nyc-buildings/models/{fn}_3D_Buildings.linearrings.gz','rt'):
        a=np.array(l.split(),dtype=np.float64)
        a=a[:len(a)//3*3];xs.append(a);off.append(off[-1]+len(a)//3)
P=np.concatenate(xs).reshape(-1,3);off=np.array(off)
print(P.shape,len(off),time.time()-t)
P*=FT
np.save('P.npy',P);np.save('off.npy',off)
# vaggriktningar -> vinkel
d=np.diff(P[:,:2],axis=0);ln=np.hypot(d[:,0],d[:,1]);ok=(ln>8)&(ln<120)
m=np.ones(len(d),bool);m[off[1:-1]-1]=False;ok&=m
ang=np.degrees(np.arctan2(d[ok,1],d[ok,0]))%90
h,e=np.histogram(ang,bins=900,range=(0,90),weights=ln[ok]);i=h.argmax();print('vinkel',e[i],h[i-3:i+4].astype(int))
sel=abs(ang-e[i]-.05)<1.0;print('median',np.average(ang[sel],weights=ln[ok][sel]))
