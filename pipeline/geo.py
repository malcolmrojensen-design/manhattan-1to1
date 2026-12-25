import numpy as np,math
from pyproj import Transformer
FT=1200/3937
A=math.radians(61.0381);C,S=math.cos(A),math.sin(A)   # upptown-riktning
_T=Transformer.from_crs(4326,2263,always_xy=True)
def ll2m(lon,lat):
    x,y=_T.transform(lon,lat);return np.asarray(x)*FT,np.asarray(y)*FT
P0=ll2m(-73.985664,40.748433)       # Empire State Building = 0,0
def m2w(x,y):
    dx,dy=np.asarray(x)-P0[0],np.asarray(y)-P0[1]
    return dx*S-dy*C, -(dx*C+dy*S)   # X osterut tvars, Z negativt uppat stan
def ll2w(lon,lat):return m2w(*ll2m(lon,lat))
