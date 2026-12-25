import numpy as np,json,pickle,cv2,math,time,re
from collections import defaultdict
from geo import *
from prep_common import *
from blocks import B,IX
t0=time.time()
def lg(*a):print(round(time.time()-t0),*a,flush=True)
O=pickle.load(open('osm.pkl','rb'));Q=pickle.load(open('p6.pkl','rb'));vox=Q['vox'];nt,nf,no=Q['nt'],Q['nf'],Q['no']
gy=np.load('f_gy.npy');surf=np.load('f_surf.npy');bid=np.load('f_bid.npy',mmap_mode='r');roof=np.load('f_roof.npy',mmap_mode='r')
def at(a,x,z,d=0):
    c,r=int(math.floor(x))-X0,int(math.floor(z))-Z0
    return a[r,c] if 0<=c<W and 0<=r<H else d
# ---------------- broar
deck=np.zeros((H,W),np.uint16);ds=np.zeros((H,W),np.uint8);pil=np.zeros((H,W),np.uint8)
HW=lambda h,t:{'motorway':max(int((t.get('lanes') or '2').split(';')[0] or 2),2)*1.8+.8,'trunk':5.7,'primary':6.5,'secondary':6.5,'tertiary':6,'residential':5,'unclassified':5,'service':2.6,'footway':1.7,'cycleway':1.7,'path':1.6,'steps':1.6,'pedestrian':3}.get(h,3.2)
br=[];flatn=set()
for h,r,t,n,x,z in O['W2']:
    b=t.get('bridge') not in(None,'no');tn=t.get('tunnel') not in(None,'no')
    if b and not tn and (h or r in('rail','subway','light_rail')):br.append((h,r,t,n,x,z))
    elif h and not tn:flatn.update(n)
par={}
def fd(a):
    while par.setdefault(a,a)!=a:par[a]=par[par[a]];a=par[a]
    return a
adj=defaultdict(list);pos={};wayn=defaultdict(int)
for h,r,t,n,x,z in br:
    for i in range(len(n)):
        pos[n[i]]=(x[i],z[i]);wayn[n[i]]+=1 if i in(0,len(n)-1) else 2
        if i:
            d=math.hypot(x[i]-x[i-1],z[i]-z[i-1])+.01;adj[n[i]].append((n[i-1],d));adj[n[i-1]].append((n[i],d));par[fd(n[i])]=fd(n[i-1])
BIG={'Brooklyn Bridge':(41,.055),'Manhattan Bridge':(43,.05),'Williamsburg Bridge':(43,.05),'Queensboro':(42,.05),'George Washington':(64,.09),'Kennedy':(40,.045),'Henry Hudson Bridge':(43,.2),'High Bridge':(20,.2),'Washington Bridge':(16,.1),'Pulaski':(14,.06),'Hell Gate':(40,.04),'Roosevelt Island Bridge':(14,.05)}
comp=defaultdict(list)
for i,w in enumerate(br):comp[fd(w[3][0])].append(i)
import heapq
Y={}
for c,ws in comp.items():
    nodes=set(a for i in ws for a in br[i][3]);names=' '.join((br[i][2].get('name') or '') for i in ws)
    lay=max([int(re.sub(r'\D','',br[i][2].get('layer') or '1') or 1) for i in ws]+[1]);hm,sl=min(6.5*lay,13),.085
    for k,v in BIG.items():
        if k in names and v[0]>hm:hm,sl=v
    anc=[a for a in nodes if a in flatn or len(adj[a])==1] or [next(iter(nodes))]
    g={a:float(at(gy,*pos[a],64)) for a in anc}
    D_={a:0. for a in anc};src={a:g[a] for a in anc};hq=[(0.,a) for a in anc];heapq.heapify(hq)
    while hq:
        d,a=heapq.heappop(hq)
        if d>D_[a]:continue
        for b,l in adj[a]:
            if d+l<D_.get(b,1e18):D_[b]=d+l;src[b]=src[a];heapq.heappush(hq,(d+l,b))
    base=dict(src)
    for _ in range(60):
        for a in nodes:
            if a in g:continue
            s=w=0
            for b,l in adj[a]:s+=base[b]/l;w+=1/l
            base[a]=s/w
    for a in nodes:Y[a]=base[a]+(1 if a in g else 0)*0+min(hm,sl*D_[a])
lg('brokomponenter',len(comp))
def dens(x,z,y,st=6.):
    s=np.concatenate([[0],np.cumsum(np.hypot(np.diff(x),np.diff(z)))]);k=np.unique(np.concatenate([s,np.arange(0,s[-1],st)]));return np.interp(k,s,x),np.interp(k,s,z),np.interp(k,s,y),k
AX=defaultdict(list)
for h,r,t,n,x,z in br:
    y=np.array([Y[a] for a in n])
    # svacka mellan ankare: hoj mitt i langa segment
    X_,Z_,Y_,S_=dens(x,z,y);
    if len(n)>1 and S_[-1]>30:
        hm,sl=6.5,.085
        for k,v in BIG.items():
            if k in (t.get('name') or ''):hm,sl=v
        m=np.minimum(S_,S_[-1]-S_)*sl;lift=np.minimum(hm,m);lin=np.interp(S_,[0,S_[-1]],[y[0],y[-1]]);Y_=np.maximum(Y_,np.minimum(lin+lift,max(y.max(),62+hm+2)))
    w=HW(h,t) if h else 2.6;v=2 if h and h not in('footway','cycleway','path','steps','pedestrian') else(14 if not h else 20)
    X_=np.ascontiguousarray(X_);Z_=np.ascontiguousarray(Z_);Y_=np.ascontiguousarray(Y_)
    L.deck_line(ptr(deck),ptr(ds),I(W),I(H),D(X0),D(Z0),ptr(X_),ptr(Z_),ptr(Y_),I(len(X_)),D(w),v)
    nm=t.get('name') or ''
    for k in('Brooklyn Bridge','Manhattan Bridge','Williamsburg Bridge','Queensboro','George Washington Bridge'):
        if k in nm and h:AX[k].append((X_,Z_))
    k=12.
    while k<S_[-1]-6:
        px,pz=np.interp(k,S_,X_),np.interp(k,S_,Z_)
        if at(surf,px,pz,0)!=0 and at(surf,px,pz,0) not in(2,3,4,5):
            c,r_=int(px)-X0,int(pz)-Z0
            if 1<c<W-2 and 1<r_<H-2:pil[r_:r_+2,c:c+2]=1
        k+=22
# ---------------- stora broarnas torn och kablar
b=lambda n:n
def frame(k):
    P=np.concatenate([np.c_[a,b_] for a,b_ in AX[k]]);c=P.mean(0);u,s,vt=np.linalg.svd(P-c,full_matrices=False);d=vt[0]
    if d[0]<0:d=-d
    s=(P-c)@d;ks=np.arange(s.min(),s.max(),2.);p=np.array([-d[1],d[0]])
    off=(P-c)@p;wd=np.percentile(abs(off-np.median(off)),90)
    w=np.array([at(surf,*(c+d*q),0)==0 for q in ks]);return c,d,p,ks,w,np.median(off)
def put(x,y,z,n):vox.append((int(math.floor(x)),int(y),int(math.floor(z)),n))
def solid(c,d,p,s0,test,ra,rb,ylo,yhi):
    o=c+d*s0;R=int(math.hypot(ra,rb))+2
    for ix in range(int(o[0])-R,int(o[0])+R+1):
        for iz in range(int(o[1])-R,int(o[1])+R+1):
            q=np.array([ix+.5,iz+.5])-o;a,bb=q@d,q@p
            if abs(a)>ra or abs(bb)>rb:continue
            for y in range(ylo,yhi+1):
                n=test(a,bb,y)
                if n:vox.append((ix,y,iz,n))
def cable(P0,P1,f,n,hang,step=.5,hn='iron_bars'):
    Ln=math.hypot(P1[0]-P0[0],P1[1]-P0[1]);m=int(Ln/step);last=-99
    for i in range(m+1):
        t=i/m;x=P0[0]+(P1[0]-P0[0])*t;z=P0[1]+(P1[1]-P0[1])*t;y=f(t);put(x,round(y),z,n)
        if hang and t*Ln-last>=hang:
            last=t*Ln;dk=int(at(deck,x,z,0)) or int(max(at(deck,x+2,z),at(deck,x-2,z),at(deck,x,z+2),at(deck,x,z-2)))
            if dk:
                for yy in range(dk+1,int(round(y))):put(x,yy,z,hn)
def susp(k,span,side,th,wd,col,brick=False,cabs=(-1,1)):
    if k not in AX:print('saknar',k);return
    c,d,p,ks,w,off=frame(k);c=c+p*off
    run=ks[w];
    # storsta vattenstracka
    best=(0,0);st=None
    for i,q in enumerate(w):
        if q and st is None:st=i
        if (not q or i==len(w)-1) and st is not None:
            if ks[i]-ks[st]>best[1]-best[0]:best=(ks[st],ks[i])
            st=None
    mid=(best[0]+best[1])/2;print(k,'vatten',round(best[1]-best[0]),'spann',span,'mitt',(c+d*mid).round())
    dy=lambda q:int(at(deck,*(c+d*q),0)) or 105
    tops=62+th
    for sg in(-1,1):
        s0=mid+sg*span/2;yd=dy(s0)
        if brick:
            def T(a,bb,y):
                if y>yd-1 and y<yd+36:
                    q=abs(abs(bb)-7.2);wdt=4.6 if y<yd+22 else 4.6*(1-((y-yd-22)/14)**1.6)
                    if q<=wdt:return None
                taper=1 if y>yd else 1.12
                if abs(a)>8*taper or abs(bb)>18*taper:return None
                return 'stone_bricks' if y>tops-4 or (y*7+int(a)*3+int(bb)*5)%11 else 'polished_andesite'
            solid(c,d,p,s0,T,9.2,20.5,50,tops)
        else:
            def T(a,bb,y):
                q=abs(abs(bb)-wd)
                if abs(a)<=2.5 and q<=2.2:return col
                if abs(a)<=1.5 and abs(bb)<wd and y>yd+8:
                    m=(y-yd)%26
                    if m<3 or y>tops-4:return col
                    if abs(abs(bb)-abs((m-14.5)/11.5*wd))<1.2:return col
                if y<66 and abs(a)<6 and abs(bb)<wd+5:return 'stone_bricks'
                return None
            solid(c,d,p,s0,T,6,wd+5,50,tops)
    ym=dy(mid)+4
    for cb in cabs:
        o=c+p*(wd*cb if not brick else cb*14)
        A,B_=o+d*(mid-span/2),o+d*(mid+span/2);cn='iron_block' if not brick else 'light_gray_concrete'
        cable(A,B_,lambda t:ym+(tops-ym)*(2*t-1)**2,cn,8)
        for sg,Pp in((-1,A),(1,B_)):
            E=Pp+d*sg*side;ye=dy(mid+sg*(span/2+side))+2;cable(Pp,E,lambda t:tops+(ye-tops)*(t*1.25-.25*t*t),cn,8)
            if brick:
                for q in range(25,135,15):
                    for s2 in(-1,1):
                        E2=Pp+d*s2*q;y2=dy(mid+sg*span/2+s2*q)+1;cable(Pp,E2,lambda t:tops-3+(y2-tops+3)*t,'iron_bars',0,1.)
susp('Brooklyn Bridge',486,280,84,13,'',True,(-1,-.33,.33,1))
susp('Manhattan Bridge',448,221,102,17,'light_blue_terracotta',False,(-1,-.35,.35,1))
susp('Williamsburg Bridge',488,180,102,17,'light_gray_terracotta')
susp('George Washington Bridge',1067,190,184,17,'light_gray_concrete')
if 'Queensboro' in AX:
    c,d,p,ks,w,off=frame('Queensboro');c=c+p*off;edges=[ks[i] for i in range(1,len(w)) if w[i]!=w[i-1]];print('Queensboro kanter',[round(e) for e in edges])
    if len(edges)>=2:
        a0,a1=edges[0]-20,edges[-1]+20;prs=sorted(edges)[:4];prs=[prs[0]-8,prs[1]+6,prs[2]-6,prs[3]+8] if len(prs)==4 else prs
        q=a0-130
        while q<a1+130:
            o=c+d*q;yd=int(at(deck,*o,0))
            if yd:
                near=min(abs(q-e) for e in prs);hh=12+26*max(0,1-near/110)**1.4
                for sg in(-1,1):
                    P_=o+p*sg*13
                    for y in(yd+int(hh),yd+1):put(P_[0],y,P_[1],'brown_terracotta')
                    k=int(round(q-a0))%16
                    if k<1:
                        for y in range(yd+1,yd+int(hh)):put(P_[0],y,P_[1],'brown_terracotta')
                    y=yd+1+(hh-1)*(k/16);put(P_[0],int(y),P_[1],'light_gray_terracotta')
            q+=.5
        for e in prs:
            yd=int(at(deck,*(c+d*e),0)) or 104
            solid(c,d,p,e,lambda a,bb,y:('stone_bricks' if y<yd-1 else ('brown_terracotta' if abs(abs(bb)-13)<1.6 and abs(a)<1.6 else None)) if (y>=yd-1 or not(abs(bb)<7 and 72<y<yd-8)) else None,4,17,52,yd+46)
            for y in range(yd+46,yd+56):
                for sg in(-1,1):P_=c+d*e+p*sg*13;put(P_[0],y,P_[1],'iron_bars')
lg('bro-voxlar',len(vox))
# ---------------- Frihetsgudinnan
sx,sz=[float(v) for v in ll2w(-74.0445,40.68925)];sx,sz=math.floor(sx),math.floor(sz);g0=int(at(gy,sx,sz,66));print('Liberty',sx,sz,'mark',g0,'yta',at(surf,sx,sz),'tak',at(roof,sx,sz))
base=0 and max(g0,int(at(roof,sx,sz)))if at(roof,sx,sz)<95 else g0
def S(dx,y,dz,n):vox.append((sx+dx,y,sz+dz,n))
P1=62+47;g0=78
for y in range(g0,P1+1):
    r=10-(y-g0)*3.2/47
    if y>P1-3 or y in(g0+20,g0+21):r+=1.2
    R=int(r)
    for dx in range(-R,R+1):
        for dz in range(-R,R+1):
            if max(abs(dx),abs(dz))==R or y==P1:S(dx,y,dz,'smooth_sandstone' if not(abs(dx)<3 and g0+26<y<g0+38 and abs(dz)==R) else 'gray_terracotta')
OXC='oxidized_copper'
for k in range(1,47):       # 46 m figur, vand mot sydost
    y=P1+k
    if k<=30:rx,rz=5.2-k*.075,4.6-k*.07
    elif k<=34:rx,rz=3.2-(k-30)*.35,2.8-(k-30)*.3
    elif k<=41:rx=rz=2.2 if k not in(35,) else 1.4
    else:continue
    for dx in range(-6,7):
        for dz in range(-6,7):
            q=(dx/rx)**2+(dz/rz)**2
            fold=((dx*5+dz*3)%4==0) and q>.75 and k<28
            if q<=1 and not fold:S(dx,y,dz,OXC if (dx+dz+k)%5 else 'oxidized_cut_copper')
for a in range(7):
    q=math.pi*(a/6);
    for m in(3,4,5):S(round(m*math.cos(q)),P1+41+round((m-2)*.8*math.sin(q)),round(-.0),OXC)
for k in range(0,17):
    for dx in(0,1):
        for dz in(0,1):S(-3-k//6+dx,P1+30+k,dz,OXC)
for dx in range(-2,3):
    for dz in range(-2,3):
        if dx*dx+dz*dz<=5:S(-5+dx,P1+47,dz,OXC)
for y in(48,49,50):S(-5,P1+y,0,'gold_block');S(-4,P1+min(y,49),0,'gold_block');S(-5,P1+min(y,49),1,'gold_block')
S(-5,P1+51,0,'ochre_froglight')
for y in range(22,29):
    for dx in(3,4,5):S(dx,P1+y,3,'oxidized_cut_copper')
# ---------------- stilar
att=json.load(open('att.json'));oat=json.load(open('oat.json'));fh=np.load('match.npz')['fh'];N=no+len(oat)
rng=np.random.default_rng(1626);ST=np.zeros((N+1,12),np.uint8)
ix=lambda s:IX[s]
OLDLOW=[('bricks',.30,'smooth_sandstone'),('brown_terracotta',.22,'brown_terracotta'),('terracotta',.10,'smooth_sandstone'),('mud_bricks',.13,'cut_sandstone'),('granite',.08,'white_terracotta'),('white_terracotta',.07,'light_gray_terracotta'),('red_terracotta',.05,'smooth_sandstone'),('resin_bricks',.05,'cut_sandstone')]
LOFT=[('white_terracotta',.26,'calcite'),('smooth_sandstone',.2,'cut_sandstone'),('stone_bricks',.12,'polished_andesite'),('bricks',.22,'smooth_sandstone'),('mud_bricks',.12,'cut_sandstone'),('light_gray_terracotta',.08,'white_terracotta')]
TOW=[('smooth_sandstone',.28,'cut_sandstone'),('white_terracotta',.2,'light_gray_terracotta'),('mud_bricks',.2,'smooth_sandstone'),('light_gray_terracotta',.1,'cut_sandstone'),('calcite',.08,'polished_diorite'),('bricks',.14,'smooth_sandstone')]
PWR=[('bricks',.32,'smooth_stone'),('smooth_quartz',.2,'light_gray_concrete'),('mud_bricks',.2,'smooth_stone'),('white_terracotta',.13,'smooth_stone'),('terracotta',.15,'light_gray_concrete')]
CUR=[('light_gray_concrete','light_blue_stained_glass'),('polished_deepslate','gray_stained_glass'),('iron_block','cyan_stained_glass'),('gray_terracotta','brown_stained_glass'),('polished_andesite','light_gray_stained_glass'),('black_concrete','black_stained_glass'),('white_concrete','blue_stained_glass'),('light_gray_concrete','cyan_stained_glass')]
SG=['red_concrete','blue_concrete','green_concrete','orange_concrete','white_concrete','black_concrete','yellow_concrete','purple_concrete','light_blue_concrete','lime_concrete','magenta_concrete']
def pick(T):
    q=rng.random();
    for w,p,a in T:
        q-=p
        if q<=0:return w,a
    return T[0][0],T[0][2]
def style(i,h,yr,cl,ret):
    c=(cl or '?')[0];pat,fh_,gl,fl,rf,gr=0,3,'glass',12,'light_gray_concrete',0
    if c=='M' or cl=='church':w,a=('stone_bricks','smooth_sandstone') if rng.random()<.6 else ('bricks','smooth_sandstone');pat=4;gl='blue_stained_glass';rf='gray_terracotta'
    elif h>=60 and yr<1946:
        w,a=pick(TOW);pat=1 if h>95 or c=='O' else 0;fh_=4
    elif h>=60 and yr<1978 and c in 'OHKLSUYWI':
        w,gl=CUR[rng.integers(0,8)];a='gray_concrete' if rng.random()<.5 else w;pat=2 if rng.random()<.7 else 1;fh_=4;fl=8
    elif yr<1980 and yr>=1946 and c in 'CDRSB':w,a=pick(PWR);pat=0 if rng.random()<.6 else 3
    elif h>=45 or (yr>=1980 and h>=25):
        if c in 'DRCSH' and rng.random()<.5:w,a=pick(PWR);pat=3 if rng.random()<.5 else 0
        else:w,gl=CUR[rng.integers(0,8)];a=w;pat=2 if rng.random()<.75 else 5;fh_=4;fl=8
    elif c in 'EFGLKOTVZUQY' and h>=9 :
        w,a=pick(LOFT) if yr<1946 else pick(PWR);pat=0;fh_=4
        if c in 'EFG':pat=3
    else:
        w,a=pick(OLDLOW) if yr<1950 or rng.random()<.6 else pick(PWR);pat=0
        if (c=='C' or c=='S') and 13<=h<=26 and yr<1932 and w!='brown_terracotta':fl|=1
    if c in 'KSOLH' or ret or (c in 'CDR' and rng.random()<.25):gr=1
    if pat==2 and h>60:gr=2
    ST[i]=(pat,ix(w),ix(a),ix(gl),fh_,ix(rf if rng.random()<.6 else ('gray_concrete' if rng.random()<.6 else 'smooth_stone')),gr,ix(SG[rng.integers(0,len(SG))]),rng.integers(0,256),fl,rng.integers(0,256),0)
yrs=np.zeros(N+1,int)
for i,a in enumerate(att):
    if i:
        y=int(float(a['y'] or 0)) or 1925;yrs[i]=y;style(i,a['h'],y,a['c'],float(a['ret'] or 0)>50)
for i in range(1,nf):
    j=nt+i;y=1920 if Q['use'][i] and rng.random()<.6 else 2015;yrs[j]=y;style(j,float(fh[i]),y,'O' if fh[i]>150 else('D' if fh[i]>28 else 'C'),rng.random()<.3)
for i,a in enumerate(oat):
    if i:
        h,bt,nm=a;y=1925 if h<45 else 1995;yrs[no+i]=y;style(no+i,h,y,'church' if bt in('church','cathedral') else('E' if bt in('warehouse','industrial') else('D' if h>28 else 'C')),rng.random()<.15)
def LM(lat,lon,pat,w,a,gl,fh_=4,gr=2,rf='light_gray_concrete',fl=8):
    x,z=ll2w(lon,lat);i=int(at(bid,x,z));
    if not i:print('ingen byggnad',lat,lon);return
    s=ST[i].copy();s[:7]=(pat,ix(w),ix(a),ix(gl),fh_,ix(rf),gr);s[9]=fl;ST[i]=s
    return i
for q in [(40.74843,-73.98566,1,'smooth_sandstone','light_gray_terracotta','gray_stained_glass'),(40.75162,-73.97553,1,'white_terracotta','gray_concrete','gray_stained_glass'),(40.7587,-73.97920,1,'smooth_sandstone','cut_sandstone','gray_stained_glass'),
 (40.7533,-73.97665,5,'light_gray_terracotta','light_gray_terracotta','gray_stained_glass'),(40.74106,-73.98968,0,'smooth_sandstone','cut_sandstone','glass'),(40.71235,-74.00820,1,'white_terracotta','oxidized_cut_copper','light_gray_stained_glass'),
 (40.75847,-73.97220,1,'gray_terracotta','gray_terracotta','brown_stained_glass'),(40.74935,-73.96790,2,'white_concrete','light_gray_concrete','green_stained_glass'),(40.76240,-73.97385,2,'black_concrete','black_concrete','brown_stained_glass'),
 (40.75835,-73.97035,3,'iron_block','iron_block','blue_stained_glass'),(40.71335,-74.01210,2,'light_gray_concrete','light_gray_concrete','light_blue_stained_glass'),(40.76663,-73.98360,2,'iron_block','iron_block','cyan_stained_glass')]:LM(*q)
def SI(i,pat,w,a,gl,fh_=4,rf='light_gray_concrete'):s=ST[nt+i];s[:7]=(pat,ix(w),ix(a),ix(gl),fh_,ix(rf),2);s[9]=8
SI(43193,2,'light_blue_stained_glass','light_gray_concrete','light_blue_stained_glass');SI(44770,2,'white_concrete','light_gray_concrete','light_blue_stained_glass');SI(43380,5,'white_concrete','white_concrete','gray_stained_glass',5);SI(44346,2,'iron_block','light_gray_concrete','light_blue_stained_glass');SI(12845,1,'white_terracotta','waxed_cut_copper','gray_stained_glass');SI(43478,2,'iron_block','light_gray_concrete','blue_stained_glass')
for i,v in((77866,(2,'white_concrete','light_gray_concrete','green_stained_glass',4,'light_gray_concrete',2)),(37615,(4,'granite','polished_granite','granite',4,'smooth_stone',3))):
    ST[i][:7]=(v[0],ix(v[1]),ix(v[2]),ix(v[3]),v[4],ix(v[5]),v[6]);ST[i][9]=8
ST.tofile('style.bin')
# ---------------- saker
props=[]
def ok(x,z,sset):
    c,r=int(math.floor(x))-X0,int(math.floor(z))-Z0
    return 0<=c<W and 0<=r<H and surf[r,c] in sset and not bid[r,c] and not deck[r,c]
def add(x,z,t,p=0,r=0):props.append((int(math.floor(x)),int(math.floor(z)),t,p,r))
occ=set()
def free(x,z,r=1):
    k=[(int(x)+a,int(z)+b_) for a in range(-r,r+1) for b_ in range(-r,r+1)]
    if any(q in occ for q in k):return False
    occ.update(k);return True
STR={'primary','secondary','tertiary','residential','unclassified'}
for h,t,x,z,w,n in O['flat']:
    if h not in STR:continue
    seg=np.hypot(np.diff(x),np.diff(z));cum=np.concatenate([[0],np.cumsum(seg)]);T=cum[-1]
    if T<14:continue
    cuts=[cum[k] for k in range(len(n)) if n[k] in O['nodeInt']]
    s=4.
    while s<T-3:
        k=min(np.searchsorted(cum,s,'right')-1,len(seg)-1);dx,dz=(x[k+1]-x[k])/(seg[k] or 1),(z[k+1]-z[k])/(seg[k] or 1);px,pz=np.interp(s,cum,x),np.interp(s,cum,z)
        near=min([abs(s-c) for c in cuts]+[99]);i=int(s/7)
        for sg in(-1,1):
            ox,oz=-dz*sg,dx*sg;q=w+1.3
            if near>9:
                X,Z=px+ox*q,pz+oz*q
                if (i+(sg>0)*2)%5==0:
                    if ok(X,Z,{6}) and free(X,Z):add(X,Z,3)
                elif rng.random()<(.5 if h in('residential','unclassified') else .3) and ok(X,Z,{6}) and free(X,Z,2):add(X,Z,1,int(rng.integers(0,4)))
            ax=abs(dx)>.97 or abs(dz)>.97
            if ax and near>13 and h!='service':
                lane=w-1.15;X,Z=px+ox*lane,pz+oz*lane
                if rng.random()<.55 and ok(X,Z,{2,3}) and free(X,Z,2):add(X,Z,5,int(rng.choice([0,0,0,1,1,2,2,3,4,5,6,9])),int(abs(dz)>abs(dx)))
                elif w>5.5 and rng.random()<.16:
                    X,Z=px+ox*w*.35,pz+oz*w*.35
                    if ok(X,Z,{2,3}) and free(X,Z,2):add(X,Z,5,int(rng.choice([9,9,9,9,0,1,2,10])),int(abs(dz)>abs(dx)))
        if 7<near<14 and (int(s)%2==0):
            for sg in(-1,1):
                X,Z=px-dz*sg*(w+1.1),pz+dx*sg*(w+1.1)
                if rng.random()<.6 and ok(X,Z,{6}) and free(X,Z,3):add(X,Z,4,0,int(abs(dz)>abs(dx)))
        s+=7
lg('gata',len(props))
for k,lo,la,nm in O['pts']:
    x,z=[float(v) for v in ll2w(lo,la)]
    if k=='tree' and ok(x,z,{1,6,7,8,9,20,10}):add(x,z,2,int(rng.integers(0,4)))
    if k=='sub':
        for a,b_ in((0,0),(2,0),(-2,0),(0,2),(0,-2),(4,0),(-4,0),(0,4),(0,-4)):
            if ok(x+a,z+b_,{1,6,20}) :add(x+a,z+b_,9);break
for r in range(0,H,2048):       # parktrad
    s=surf[r:r+2048]
    for v,dn in((7,1/150),(9,1/42),(19,1/200),(8,0)):
        if not dn:continue
        m=(s==v)&(bid[r:r+2048]==0)&(deck[r:r+2048]==0);rr_,cc=np.nonzero(m)
        if not len(rr_):continue
        k=rng.choice(len(rr_),int(len(rr_)*dn),replace=False)
        for a,b_ in zip(rr_[k],cc[k]):
            X,Z=b_+X0,a+r+Z0
            if free(X,Z,2):add(X,Z,2,int(rng.choice([0,0,0,1,2,2,3,4])))
lg('trad',len(props))
# vattentorn och takaggregat
n=9_000_000;r=rng.integers(4,H-4,n);c=rng.integers(4,W-4,n);b_=np.asarray(bid)[r,c];k=b_>0;r,c,b_=r[k],c[k],b_[k];rf=np.asarray(roof)
y=rf[r,c].astype(int);fl=np.ones(len(r),bool)
for a in(-3,3):
    for q in(-3,3):fl&=(rf[r+a,c+q]==y)&(np.asarray(bid)[r+a,c+q]==b_)
r,c,b_,y=r[fl],c[fl],b_[fl],y[fl];o=np.lexsort((y,b_));r,c,b_,y=r[o],c[o],b_[o],y[o];last=np.r_[b_[1:]!=b_[:-1],True];g=np.asarray(gy)[r,c];h=y-g
nt_=0
for i in np.nonzero(last)[0]:
    if yrs[b_[i]]<1962 and 19<=h[i]<=140 and rng.random()<(.75 if h[i]>30 else .3):add(c[i]+X0,r[i]+Z0,7,int(rng.integers(0,3)));nt_+=1;occ.add((int(c[i]+X0),int(r[i]+Z0)))
    elif h[i]>=12:add(c[i]+X0,r[i]+Z0,8,int(rng.integers(0,3)))
k=np.nonzero(~last&(h>=12)&(rng.random(len(r))<.05))[0]
for i in k:
    if free(c[i]+X0,r[i]+Z0,4):add(c[i]+X0,r[i]+Z0,8,int(rng.integers(0,3)))
lg('props',len(props),'vattentorn',nt_)
P=np.array(props,np.int32);P[np.lexsort((P[:,0],P[:,1]))].tofile('props.bin')
V=np.array([(x,y,z,IX[b_]) for x,y,z,b_ in vox if X0<=x<X1 and Z0<=z<Z1 and 17<y<640],np.int32);V.tofile('vox.bin')
np.save('f_deck.npy',deck);np.save('f_ds.npy',ds);np.save('f_pil.npy',pil)
lg('klart',len(V),'tak',(deck>0).sum())
