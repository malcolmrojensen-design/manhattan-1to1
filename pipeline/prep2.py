import numpy as np,ctypes,json,base64,struct,math,time,re,gzip
from geo import *
X0,X1,Z0,Z1=-3584,4096,-16384,8704;W,H=X1-X0,Z1-Z0
L=ctypes.CDLL('./rast.so');D=ctypes.c_double;I=ctypes.c_int64
def ptr(a):return a.ctypes.data_as(ctypes.c_void_p)
t=time.time()
P=np.load('P.npy');off=np.load('off.npy')
x,z=m2w(P[:,0],P[:,1]);x=np.ascontiguousarray(x);z=np.ascontiguousarray(z);y=np.ascontiguousarray(P[:,2])
top=np.zeros((H,W),np.uint16);bot=np.full((H,W),65535,np.uint16)
L.surfaces(ptr(top),ptr(bot),I(W),I(H),D(X0),D(Z0),ptr(x),ptr(z),ptr(y),ptr(off),I(len(off)-1))
np.save('r_top.npy',top);np.save('r_bot.npy',bot);print('ytor',time.time()-t,(top>0).sum())
def fill(fn,g,rings,v,extra):
    xs=np.concatenate([r[0] for r in rings]).astype(float);zs=np.concatenate([r[1] for r in rings]).astype(float)
    ro=np.cumsum([0]+[len(r[0]) for r in rings]).astype(np.int64)
    fn(ptr(g),I(W),I(H),D(X0),D(Z0),ptr(xs),ptr(zs),I(len(xs)),ptr(ro),len(rings),v,extra)
# TUM: attribut + fotavtryck
tid=np.zeros((H,W),np.int32);att=[None]
G=lambda b,n:(re.search(r'name="'+n+r'">\s*<gen:value>([^<]*)',b) or [0,''])[1]
buf=[]
for l in gzip.open('src/nyc-buildings/models/manhattan.tum.gml.gz','rt'):
    if '<bldg:Building ' in l:buf=[]
    buf.append(l)
    if '</bldg:Building>' in l:
        b=''.join(buf);r=[np.array(q.split(),float).reshape(-1,3) for q in re.findall(r'<gml:posList[^>]*>([^<]*)',b)]
        g=[q for q in r if abs(q[:,2]).max()<.01]
        if not g:continue
        h=float((re.search(r'measuredHeight[^>]*>([^<]*)',b) or [0,'0'])[1])
        att.append(dict(y=G(b,'PLUTO_year_built'),c=G(b,'PLUTO_building_class'),f=G(b,'PLUTO_number_of_floors'),a=G(b,'PLUTO_lot_address'),h=h,bin=G(b,'Adress_bin'),ret=G(b,'PLUTO_retail_area')))
        fill(L.fill_i32,tid,[m2w(q[:,0],q[:,1]) for q in g],len(att)-1,0);buf=[]
np.save('r_tid.npy',tid);json.dump(att,open('att.json','w'));print('tum',len(att),time.time()-t)
# 2026 ars fotavtryck
d=json.load(open('src/manhattan-3d/data/manhattan_payload.json'));m=d['meta'];b=base64.b64decode(d['b64']);p=4;n=struct.unpack_from('<I',b)[0]
fid=np.zeros((H,W),np.int32);fh=[0]
R=111320.0
src=open('src/manhattan-3d/scripts/build_payload.py').read();print(re.findall(r'.*(?:cos|1113|1105|lat0).*',src)[:8])
for i in range(n):
    h,k=struct.unpack_from('<HB',b,p);p+=3;rs=[]
    for _ in range(k):
        c=struct.unpack_from('<H',b,p)[0];p+=2;a=np.frombuffer(b,'<i2',c*2,p).reshape(-1,2);p+=c*4;rs.append(a.astype(float))
    fh.append(h/10);globals().setdefault('FR',[]).append(rs)
import pickle;pickle.dump((m,fh,FR),open('foot.pkl','wb'));print('fot',n,time.time()-t)
