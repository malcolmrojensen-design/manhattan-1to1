import numpy as np,json,pickle,cv2,osmium,shapefile,math,time,re
from collections import defaultdict
from geo import *
from prep_common import *
PBF='src/Manhattan/osm/nyc.osm.pbf';t0=time.time()
def lg(*a):print(round(time.time()-t0),*a,flush=True)
# ---------- land
surf=np.zeros((H,W),np.uint8);mn=np.zeros((H,W),np.uint8)
s=shapefile.Reader('src/Manhattan/shp/nybb_15b/nybb')
for r,q in zip(s.records(),s.shapes()):
    if r[1]=='Staten Island':continue
    p=np.array(q.points);parts=list(q.parts)+[len(p)];rings=[]
    for a,b in zip(parts,parts[1:]):
        x,z=m2w(p[a:b,0]*FT,p[a:b,1]*FT)
        if x.max()<X0 or x.min()>X1 or z.max()<Z0 or z.min()>Z1:continue
        rings.append((x[:-1],z[:-1]))
    if rings:
        fill(L.fill_u8,surf,rings,1,None)
        if r[1]=='Manhattan':fill(L.fill_u8,mn,rings,1,None)
lg('land',(surf>0).sum()/1e6,'manhattan',mn.sum()/1e6)
# ---------- OSM
import warnings
AK=[('leisure','park',7),('leisure','common',7),('leisure','recreation_ground',7),('landuse','recreation_ground',7),('landuse','cemetery',19),('landuse','construction',24),('landuse','brownfield',24),
 ('landuse','grass',7),('landuse','meadow',7),('landuse','forest',9),('natural','wood',9),('natural','scrub',9),('leisure','garden',7),('amenity','parking',13),('highway','pedestrian',20),('highway','footway',20),('highway','service',2),('highway','residential',2),
 ('leisure','track',17),('leisure','pitch',10),('leisure','playground',12),('leisure','dog_park',15),('landuse','railway',14),('man_made','pier',16),('railway','platform',20),
 ('natural','water',18),('waterway','riverbank',18),('landuse','basin',18),('natural','wetland',7),('leisure','swimming_pool',23),('natural','sand',15),('natural','beach',15)]
order={k:i for i,k in enumerate(AK)}
areas=[];blds=[];ways=[];pts=[];nodeuse=defaultdict(int)
class HH(osmium.SimpleHandler):
    def node(s,n):
        t=n.tags
        if t.get('natural')=='tree':pts.append(('tree',n.location.lon,n.location.lat,''))
        elif t.get('railway')=='subway_entrance':pts.append(('sub',n.location.lon,n.location.lat,t.get('name','')))
    def way(s,w):
        t=w.tags;h=t.get('highway');r=t.get('railway')
        if (h or r) and t.get('area')!='yes':
            try:c=[(n.ref,n.lon,n.lat) for n in w.nodes]
            except Exception:return
            ways.append((h,r,{k:t.get(k) for k in('name','lanes','oneway','bridge','tunnel','layer','surface') if k in t},c))
    def area(s,a):
        t=a.tags
        try:
            rs=[]
            for o in a.outer_rings():
                rs.append([(n.lon,n.lat) for n in o]);rs+= [[(n.lon,n.lat) for n in i] for i in a.inner_rings(o)]
        except Exception:return
        if 'building' in t:
            blds.append((t.get('height'),t.get('building:levels'),t.get('building'),t.get('name'),rs));return
        for k,v,c in AK:
            if t.get(k)==v and not(k=='highway' and t.get('area')!='yes'):areas.append((order[(k,v,c)],c,t.get('sport',''),t.get('name',''),rs));break
HH().apply_file(PBF,locations=True)
lg('osm',len(areas),len(blds),len(ways),len(pts))
def w2(rs):
    out=[]
    for r in rs:
        a=np.array(r);x,z=ll2w(a[:,0],a[:,1]);out.append((x[:-1],z[:-1]))
    return out
land=np.ones(256,np.uint8);land[0]=0
sz=lambda rs:(max(q[0] for q in rs[0])-min(q[0] for q in rs[0]))*(max(q[1] for q in rs[0])-min(q[1] for q in rs[0]))
areas=[a for a in areas if a[4] and all(len(r)>=4 for r in a[4])];blds=[b for b in blds if b[4] and all(len(r)>=4 for r in b[4])]
areas.sort(key=lambda a:(a[0] if a[1] not in(7,9,19) else -1,-sz(a[4])))
allow_all=None
for o,c,sp,nm,rs in areas:
    if c==10 and ('tennis' in sp or 'basketball' in sp or 'handball' in sp):c=11
    if c==18 and sz(rs)>.002 and 'eservoir' not in nm:continue            # Hudson/East River ligger redan som vatten
    fill(L.fill_u8,surf,w2(rs),c,None if c==16 else land)
lg('ytor')
np.save('r_land.npy',(surf>0))
nov=defaultdict(int)
def hw(h,t):
    try:l=float(re.split('[;,]',t.get('lanes','0'))[0])
    except:l=0
    if h=='motorway':return max(l,2)*1.8+.8
    if h in('motorway_link','trunk_link','primary_link','secondary_link','tertiary_link'):return max(l*1.7,2.6)
    if h=='trunk':return max(l,3)*1.7+.6
    if h in('primary','secondary'):return 8.6 if l==0 else (l*1.6+.9 if l<=3 else min(l*1.55+2.4,10.5))
    if h=='tertiary':return 6 if l<4 else 7.5
    if h in('residential','unclassified','living_street','road'):return 4.6 if l<4 else 7
    if h=='service':return 2.4
    if h=='track':return 1.6
    return {'pedestrian':3.6,'footway':1.3,'cycleway':1.6,'path':1.2,'steps':1.4,'bridleway':1.6}.get(h,0)
ST={'primary','secondary','tertiary','residential','unclassified','living_street'}
W2=[]
for h,r,t,c in ways:
    a=np.array([(q[1],q[2]) for q in c]);x,z=ll2w(a[:,0],a[:,1])
    if x.max()<X0-20 or x.min()>X1+20 or z.max()<Z0 or z.min()>Z1:continue
    W2.append((h,r,t,[q[0] for q in c],x,z))
isbr=lambda t:t.get('bridge') not in(None,'no') 
istn=lambda t:t.get('tunnel') not in(None,'no')
flat=[w for w in W2 if not isbr(w[2]) and not istn(w[2])]
pr=np.zeros((H,W),np.uint8)
aw=np.zeros(256,np.uint8);aw[1]=1;aw[20]=1;aw[24]=1;aw[6]=1
for h,r,t,n,x,z in flat:
    if h in ST:line(surf,pr,x,z,hw(h,t)+(4.6 if h not in('primary','secondary') else 5.6),6,0,aw)
par=np.zeros(256,np.uint8);par[[1,6,7,9,10,12,13,15,16,19,20,24]]=1
for h,r,t,n,x,z in flat:
    if h in('footway','path','cycleway','bridleway','steps','track'):
        line(surf,pr,x,z,hw(h,t),{'cycleway':22,'steps':21,'bridleway':15}.get(h,8),1,par)
    elif h=='pedestrian':line(surf,pr,x,z,3.6,20,1,par)
for r_ in(0,):
    for h,r,t,n,x,z in flat:
        if r in('rail','light_rail') :line(surf,pr,x,z,2.0,14,2,land)
allr=land.copy();allr[18]=0
for h,r,t,n,x,z in flat:
    if h and hw(h,t)>0 and h not in('footway','path','cycleway','bridleway','steps','track','pedestrian'):line(surf,pr,x,z,hw(h,t),2,3 if h=='service' else 4,allr)
lg('gator')
# korsningar
deg=defaultdict(list)
for i,(h,r,t,n,x,z) in enumerate(flat):
    if h in ST or h=='trunk':
        for k in range(len(n)):
            if k>0:deg[n[k]].append((i,k,k-1))
            if k+1<len(n):deg[n[k]].append((i,k,k+1))
asph=np.zeros(256,np.uint8);asph[[2,3,4]]=1
cross=[];INT={}
for nd,l in deg.items():
    if len(l)<3:continue
    dirs=[]
    for i,k,j in l:
        h,r,t,n,x,z=flat[i];dx,dz=x[j]-x[k],z[j]-z[k];q=math.hypot(dx,dz)
        if q>.5:dirs.append((dx/q,dz/q,hw(h,t),q,x[k],z[k]))
    for a in dirs:
        o=[b[2] for b in dirs if abs(a[0]*b[0]+a[1]*b[1])<.8]
        if o:cross.append((a,max(o)));INT[nd]=1
# linjemalning
def dash(x,z,off,on,gap,v,skip):
    seg=np.hypot(np.diff(x),np.diff(z));cum=np.concatenate([[0],np.cumsum(seg)]);T=cum[-1]
    if T<2*skip+4:return
    p=skip
    while p<T-skip:
        q=min(p+on,T-skip);k=min(np.searchsorted(cum,p,'right')-1,len(seg)-1);d=seg[k] or 1;ux,uz=(x[k+1]-x[k])/d,(z[k+1]-z[k])/d
        xx=np.interp([p,q],cum,x)-uz*off;zz=np.interp([p,q],cum,z)+ux*off
        line(surf,pr,xx,zz,.5,v,5,asph);p+=on+gap
nodeInt=set(INT)
for h,r,t,n,x,z in flat:
    w=hw(h,t)
    if w<5.5 or h in('service',):continue
    # dela vid korsningar
    cut=[0]+[k for k in range(1,len(n)-1) if n[k] in nodeInt]+[len(n)-1]
    ow=t.get('oneway') in('yes','1','-1') or h=='motorway'
    for a,b in zip(cut,cut[1:]):
        sx,sz_=x[a:b+1],z[a:b+1]
        if ow:
            nl=max(2,int(round(2*w/3.6)));
            for q in range(1,nl):dash(sx,sz_,-w+2*w*q/nl,3,6,3,9)
        else:
            dash(sx,sz_,0,60,0,4,9)
            if w>7:
                for o in(-w/2,w/2):dash(sx,sz_,o,3,6,3,9)
for (dx,dz,w,q,x,z),ow in cross:
    a=ow+1.2
    if q<a+1 and q<6:continue
    o=-w+.8
    while o<w:
        line(surf,pr,[x+dx*a-dz*o,x+dx*(a+3)-dz*o],[z+dz*a+dx*o,z+dz*(a+3)+dx*o],.5,5,6,asph);o+=2
lg('markering',len(cross))
np.save('r_surf.npy',surf);np.save('r_mn.npy',mn)
pickle.dump(dict(W2=W2,pts=pts,flat=[(h,t,x,z,hw(h,t),n) for h,r,t,n,x,z in flat],nodeInt=nodeInt),open('osm.pkl','wb'))
# ---------- hus utanfor Manhattan
oid=np.zeros((H,W),np.int32);oat=[None]
for hh,lv,bt,nm,rs in blds:
    q=w2(rs);x,z=q[0]
    if x.max()<X0 or x.min()>X1 or z.max()<Z0 or z.min()>Z1:continue
    cx,cz=int(x.mean()-X0),int(z.mean()-Z0)
    if 0<=cx<W and 0<=cz<H and mn[cz,cx]:continue
    try:v=float(re.findall(r'[\d.]+',hh)[0])
    except:v=0
    if v<=0:
        try:v=float(lv)*3.3
        except:v=7
    oat.append((v,bt,nm));fill(L.fill_i32,oid,q,len(oat)-1,1)
oid[~np.load('r_land.npy')]=0
lg('osm-hus',len(oat));np.save('r_oid.npy',oid);json.dump(oat,open('oat.json','w'))
