import numpy as np,json,pickle,cv2,math,time,struct
from geo import *
from prep_common import *
t0=time.time()
def lg(*a):print(round(time.time()-t0),*a,flush=True)
surf=np.load('r_surf.npy');mn=np.load('r_mn.npy').astype(bool);bid=np.load('r_bid.npy');oid=np.load('r_oid.npy')
att=json.load(open('att.json'));oat=json.load(open('oat.json'));M=np.load('match.npz');nt=len(att);nf=len(M['fh']);fh=M['fh'].astype(np.float32);mh=M['mh'].astype(np.float32)
# reservoaren i Central Park saknar vattenpolygon: fyll innanfor lopbanan
_r,_c=-4544-Z0,-290-X0;_q=np.s_[_r-700:_r+700,_c-520:_c+520];_a=(surf[_q]==7).astype(np.uint8);_a=cv2.erode(_a,np.ones((3,3),np.uint8))
_n,_l=cv2.connectedComponents(_a,connectivity=4);_m=(_l==_l[700,520]).astype(np.uint8);_m=cv2.dilate(_m,np.ones((3,3),np.uint8));print('reservoar m2',int(_m.sum()),'lbl',_l[700,520]);surf[_q][(_m>0)&(surf[_q]==7)]=18
surf[bid==77821]=20;bid[bid==77821]=0
# --- ta bort land utan data (Bronx/Queens-kanten)
f=8;sm=lambda a:cv2.resize(a.astype(np.uint8),(W//f,H//f),interpolation=cv2.INTER_AREA)
feat=np.zeros((H//f,W//f),np.uint8)
for r in range(0,H,2048):
    q=np.s_[r:r+2048];a=((oid[q]>0)|(bid[q]>0)|np.isin(surf[q],[7,9,13,18])).astype(np.uint8)*255
    feat[r//f:r//f+a.shape[0]//f]=cv2.resize(a,(W//f,a.shape[0]//f),interpolation=cv2.INTER_AREA)>8
dist=cv2.distanceTransform((feat==0).astype(np.uint8),cv2.DIST_L2,5)*f
far=cv2.resize((dist>170).astype(np.uint8),(W,H),interpolation=cv2.INTER_NEAREST).astype(bool)&~mn
surf[far]=0;lg('borttaget tomt land km2',far.sum()/1e6)
surf[(surf==0)&((bid>0))]=16      # hus pa pirer
oid[surf==0]=0
# --- terrang (m)
z=np.load('terr0.npz');v,w=z['v'],z['w']
h2,w2=v.shape
def diffuse(v,w):
    if min(v.shape)<8 :
        return np.where(w>1e-4,v/np.maximum(w,1e-4),v.sum()/max(w.sum(),1e-4))
    vv=cv2.resize(v,(v.shape[1]//2,v.shape[0]//2),interpolation=cv2.INTER_AREA);ww=cv2.resize(w,(w.shape[1]//2,w.shape[0]//2),interpolation=cv2.INTER_AREA)
    c=cv2.resize(diffuse(vv,ww).astype(np.float32),(v.shape[1],v.shape[0]),interpolation=cv2.INTER_LINEAR)
    k=np.clip(w*2.5,0,1);return k*np.where(w>1e-4,v/np.maximum(w,1e-4),0)+(1-k)*c
# grannhus kan ha kallare: anvand 70-percentilaktig utjamning
T=diffuse(v.astype(np.float32),w.astype(np.float32)).astype(np.float32);T=cv2.GaussianBlur(T,(0,0),2.2)
land=(sm((surf>0)*1)>0)
ds=cv2.distanceTransform(land.astype(np.uint8),cv2.DIST_L2,5)*f
mn8=cv2.resize(mn.astype(np.uint8),(w2,h2),interpolation=cv2.INTER_NEAREST).astype(bool);mnb=cv2.GaussianBlur(mn8.astype(np.float32),(0,0),6)
O=1.8+np.minimum(ds*.018,9)
T=np.where(mn8,T,O);T=np.minimum(T,1.6+np.maximum(ds-6,0)*.42);T=np.maximum(T,1.2)
# mjuk kulle/klippor i parker
rng=np.random.default_rng(5);n=cv2.GaussianBlur(rng.standard_normal((h2,w2)).astype(np.float32),(0,0),5);n=n/n.std()
pk=np.zeros((h2,w2),np.float32)
for r in range(0,H,2048):
    a=np.isin(surf[r:r+2048],[7,8,9]).astype(np.float32);pk[r//f:r//f+a.shape[0]//f]=cv2.resize(a,(w2,a.shape[0]//f),interpolation=cv2.INTER_AREA)
pk=cv2.GaussianBlur(pk,(0,0),5);T=np.maximum(T+np.clip(pk-.45,0,1)*2*n*1.5*np.clip(ds/60,0,1),1.2)
gm=cv2.resize(T,(W,H),interpolation=cv2.INTER_LINEAR);gy=(62+np.maximum(1,np.rint(gm))).astype(np.uint8);gy[surf==0]=62
lg('terrang max',gm.max())
# dammar plana
nl,lab,st,_=cv2.connectedComponentsWithStats(np.isin(surf,[18,23]).astype(np.uint8),connectivity=8)
for i in range(1,nl):
    x,y,ww,hh,a=st[i];q=np.s_[y:y+hh,x:x+ww];m=lab[q]==i;gy[q][m]=int(np.percentile(gy[q][m],5))
del lab
lg('dammar',nl)
# --- tak (absolut y)
top=np.load('r_top.npy');bot=np.load('r_bot.npy');roof=np.zeros((H,W),np.int16)
bT=M['bT'].astype(np.float32)
ids=np.arange(nt+nf)
# ny-hus: anvand CityGML-form om hojden stammer
fid=bid-nt
use=np.zeros(nf,bool);cnt=np.zeros(nf);okc=np.zeros(nf);pmax=np.zeros(nf,np.float32);bmin=np.full(nf,9e9,np.float32);gsum=np.zeros(nf);
for r in range(0,H,1024):
    q=np.s_[r:r+1024];b=fid[q];m=b>0;F=b[m];tt=(top[q][m].astype(np.float32)-1000)/10;bb=(bot[q][m].astype(np.float32)-1000)/10;hs=top[q][m]>0
    cnt+=np.bincount(F,minlength=nf);okc+=np.bincount(F,weights=hs,minlength=nf);np.maximum.at(pmax,F[hs],tt[hs]);np.minimum.at(bmin,F[hs],bb[hs]);gsum+=np.bincount(F,weights=gm[q][m],minlength=nf)
use=(okc>.7*cnt)&(abs(pmax-bmin-fh)<np.maximum(6,.18*fh))&(cnt>0);gmean=(gsum/np.maximum(cnt,1)).astype(np.float32)
lg('nya hus med CityGML-form',use.sum(),'enkla',((cnt>0)&~use).sum())
gsT=np.zeros(nt);cT=np.zeros(nt)
for r in range(0,H,1024):
    q=np.s_[r:r+1024];b=bid[q];m=(b>0)&(b<nt);cT+=np.bincount(b[m],minlength=nt);gsT+=np.bincount(b[m],weights=gm[q][m],minlength=nt)
gT=(gsT/np.maximum(cT,1)).astype(np.float32)
for r in range(0,H,1024):
    q=np.s_[r:r+1024];b=bid[q];tt=(top[q].astype(np.float32)-1000)/10;g=gm[q]
    a=np.zeros(b.shape,np.float32);m=(b>0)&(b<nt);h=top[q]>0
    a[m&h]=tt[m&h];mm=m&~h;a[mm]=gT[b[mm]]+mh[b[mm]]
    m2=b>=nt;F=np.maximum(b-nt,0);u=use[F]&m2&h;a[u]=tt[u];e=m2&~u;a[e]=gmean[F[e]]+fh[F[e]]
    y=np.rint(62+a).astype(np.int16);y=np.maximum(y,gy[q].astype(np.int16)+3);y[b==0]=0;roof[q]=y
del top,bot
lg('tak max y',roof.max())
# --- generella avsatser pa nya stora torn utan form
simple=(cnt>0)&~use&(fh>65)&(cnt>900)
import collections
bb={}
for r in range(0,H,1024):
    b=fid[r:r+1024];m=b>0
    m&=simple[np.maximum(b,0)]
    rr_,cc=np.nonzero(m);F=b[rr_,cc]
    for i in np.unique(F):
        k=F==i;c0,c1,r0,r1=cc[k].min(),cc[k].max(),rr_[k].min()+r,rr_[k].max()+r
        if i in bb:o=bb[i];bb[i]=[min(o[0],c0),max(o[1],c1),min(o[2],r0),max(o[3],r1)]
        else:bb[i]=[c0,c1,r0,r1]
for i,(c0,c1,r0,r1) in bb.items():
    q=np.s_[r0-1:r1+2,c0-1:c1+2];m=(fid[q]==i).astype(np.uint8);d=cv2.distanceTransform(m,cv2.DIST_L2,5);dm=d.max();hh=fh[i];g=62+gmean[i]
    inset=min(6,dm*.3);R=np.full(m.shape,g+min(26,hh*.35),np.float32);R[d>inset]=g+hh
    if hh>150:R[(d>inset)&(d<=inset+2.5)]=g+hh*.86
    roof[q][m>0]=np.rint(R)[m>0]
lg('avsatser',len(bb))
# --- handformade skyskrapor
def spot(lat,lon):x,zz=ll2w(lon,lat);return int(np.floor(x))-X0,int(np.floor(zz))-Z0
vox=[]    # (x,y,z,block)
def cells(i):
    c0,c1,r0,r1=bb.get(i) or None;q=np.s_[r0:r1+1,c0:c1+1];return q,(fid[q]==i),c0,c1,r0,r1
def setid(i,fn,g=None):
    if i not in bb:print('saknas',i);return
    q,m,c0,c1,r0,r1=cells(i);xx,zz=np.meshgrid(np.arange(c0,c1+1)+X0+.5,np.arange(r0,r1+1)+Z0+.5);G=62+gmean[i]
    R=fn(xx,zz,m);roof[q][m]=np.rint(G+R)[m]
def box(xx,zz,cx,cz,a,b):return (abs(xx-cx)<=a)&(abs(zz-cz)<=b)
# One WTC: kub 57 m, sedan avfasade horn till roterad kvadrat, 417 m + spira till 541
cx,cz=-129,4567
def owtc(xx,zz,m):
    s=abs(xx-cx)+abs(zz-cz);R=np.where(s<=30.5,417,57+360*(61-s)/30.5);R=np.where(np.maximum(abs(xx-cx),abs(zz-cz))>30.5,20,R);return np.clip(R,20,417)
setid(43193,owtc);G1=62+int(round(gmean[43193]))
for y in range(G1+418,G1+542):
    k=y-G1
    for dx in range(-2,3):
        for dz in range(-2,3):
            lim=2 if k<430 else(1 if k<500 else 0)
            if abs(dx)+abs(dz)<=lim:vox.append((cx+dx,y,cz+dz,'iron_block' if k%12 else 'red_concrete'))
    if k<424:
        for a in range(48):
            q=a*math.pi/24;vox.append((round(cx+9*math.cos(q)),y,round(cz+9*math.sin(q)),'light_gray_concrete'))
# One Vanderbilt
cx,cz=280.5,-732.5
def ov(xx,zz,m):
    d=np.minimum(33-abs(xx-cx),31-abs(zz-cz));R=np.where(d<2,60,60+np.clip(d-2,0,14)/14*330);R=np.where(d>20,397,R);return R
setid(44770,ov);G=62+int(round(gmean[44770]))
for y in range(G+397,G+428):
    for a,b in((0,0),(1,0),(0,1),(1,1)):vox.append((280+a,y,-733+b,'quartz_block'))
# 432 Park
c,r=spot(40.76163,-73.97185);x4,z4=c+X0,r+Z0;print('432',x4,z4)
q,m,c0,c1,r0,r1=cells(43380);x4=int(np.clip(x4,c0+X0+15,c1+X0-14));z4=int(np.clip(z4,r0+Z0+15,r1+Z0-14))
setid(43380,lambda xx,zz,m:np.where(box(xx,zz,x4,z4,14.2,14.2),426,18))
# Central Park Tower
c,r=spot(40.76635,-73.98095);x5=int(np.clip(c+X0,-655,-603));z5=int(np.clip(r+Z0,-1955,-1925));print('CPT',x5,z5)
setid(44346,lambda xx,zz,m:np.where(box(xx,zz,x5,z5,13,20),472,np.where(box(xx,zz,x5,z5,16,23),300,np.where(box(xx,zz,x5,z5,22,26),95,42))))
# 111 W 57th: smalt torn, trappas av at soder
def steinway(xx,zz,m):
    s=zz+1958;R=np.where(abs(xx+290.5)<=9,np.where(s<=14,435,435-(np.floor((s-14)/2)+1)*42),24);R=np.where((s<0)&(s>-6),435,R);return np.maximum(R,24)
setid(12845,steinway)
# 30 Hudson Yards + kopcentret
c,r=spot(40.75385,-74.00095);x6=int(np.clip(c+X0,-1432,-1375));z6=int(np.clip(r+Z0,75,180));print('30HY',x6,z6)
setid(43478,lambda xx,zz,m:np.where(box(xx,zz,x6,z6,27,24),386-np.clip((zz-z6+24)*.55,0,26)-np.clip(abs(xx-x6)-20,0,9)*4,36))
G=62+int(round(gmean[43478]))
for dx in range(27,45):
    for dz in range(-16+(dx-27)//2,17-(dx-27)//2):vox.append((x6+dx,G+335,z6+dz,'light_blue_stained_glass' if (dx>33 and abs(dz)<4) else 'light_gray_concrete'))
# 53W53
setid(44739,lambda xx,zz,m:np.clip(320-np.clip(zz+1638-22,0,99)*7.2-np.clip(abs(xx+165)-6,0,99)*9,45,320))
# 3 WTC
setid(43370,lambda xx,zz,m:np.where((abs(xx-90)<25),324,np.where(abs(xx-90)<33,285,70)))
# 270 Park (JPMorgan Chase, 2025)
c,r=spot(40.75590,-73.97545);x7,z7=c+X0,r+Z0;i7=int(bid[r,c]);print('270 Park',x7,z7,'id',i7,'h',roof[r,c]-gy[r,c])
if i7>0:
    R0,C0=r-70,c-70;q=np.s_[R0:R0+140,C0:C0+140];m=bid[q]==i7;rr2,cc2=np.nonzero(m);mx=(cc2.min()+cc2.max())/2;ww=(cc2.max()-cc2.min())/2+1
    xx=np.arange(140)[None,:]*np.ones((140,1));u=abs(xx-mx)/ww;h7=np.select([u<.24,u<.42,u<.6,u<.78],[423,366,300,226],135);roof[q][m]=(int(np.median(gy[q][m]))+h7)[m].astype(np.int16)
lg('landmarken',len(vox))
# Liberty Island: lag ut on, fortet som 11 m mur
c,r=spot(40.6892,-74.0445);q=np.s_[r-420:r+420,c-420:c+420];d_=surf[q]>0;gy[q][d_]=np.minimum(gy[q][d_],67);roof[q][bid[q]==37615]=79
_z=roof[q];_k=(bid[q]>0)&(bid[q]!=37615);_z[_k]=np.clip(_z[_k],gy[q][_k]+3,gy[q][_k].astype(int)+12)
# --- ihop med OSM-hus
no=nt+nf
osel=(oid>0)&(bid==0)
oh=np.array([0]+[a[0] for a in oat[1:]],np.float32)
for r in range(0,H,1024):
    q=np.s_[r:r+1024];m=osel[q];o=oid[q][m];bid[q][m]=no+o;roof[q][m]=np.maximum(gy[q][m].astype(np.int16)+np.rint(oh[o]).astype(np.int16),gy[q][m]+3)
print('hoga utanfor',sorted(oh)[-5:])
np.save('f_bid.npy',bid);np.save('f_roof.npy',roof);np.save('f_gy.npy',gy);np.save('f_surf.npy',surf)
pickle.dump(dict(vox=vox,nt=nt,nf=nf,no=no,use=use,cnt=cnt),open('p6.pkl','wb'));lg('klart hus',int((roof>0).sum()))
