import numpy as np,pickle,ctypes,json,math,time
from geo import *
from prep_common import *
m,fh,FR=pickle.load(open('foot.pkl','rb'));att=json.load(open('att.json'))
top=np.load('r_top.npy');bot=np.load('r_bot.npy');tid=np.load('r_tid.npy')
kx=111320*math.cos(math.radians(m['lat0']));fid=np.zeros((H,W),np.int32)
for i,rs in enumerate(FR):
    q=[ll2w(m['lon0']+r[:,0]/kx,m['lat0']+r[:,1]/110540) for r in rs];fill(L.fill_i32,fid,q,i+1,0)
nf=len(FR);nt=len(att)
af=np.bincount(fid.ravel(),minlength=nf+1);at=np.bincount(tid.ravel(),minlength=nt)
ov=(fid>0)&(tid>0);key=fid[ov].astype(np.int64)*nt+tid[ov];u,c=np.unique(key,return_counts=True);fi,ti=u//nt,u%nt
print('par',len(u))
# bas och topp per TUM-hus
v=(tid>0)&(top>0);T=tid[v];hc=(top[v].astype(np.int32)-1000)/10
o=np.lexsort((hc,T));T=T[o];hc=hc[o];s=np.searchsorted(T,np.arange(nt+1));p95=np.zeros(nt);
for i in range(1,nt):
    if s[i+1]>s[i]:p95[i]=hc[s[i]+min(int((s[i+1]-s[i])*.98),s[i+1]-s[i]-1)]
bT=np.full(nt,np.nan);B=(bot[v].astype(np.int32)-1000)/10;B=B[o]
for i in range(1,nt):
    if s[i+1]>s[i]:bT[i]=np.median(B[s[i]:s[i+1]])
hT=p95-bT;mh=np.array([0]+[a['h'] for a in att[1:]]);print('höjd TUM mot modell: median diff',np.nanmedian((hT-mh)[1:]),'inom 3 m',np.nanmean(abs(hT-mh)[1:]<3))
fh=np.array(fh);state=np.zeros(nf+1,np.int32);keepT=np.zeros(nt,bool)
# basta TUM per 2026-hus och tackning
best={};cov=np.zeros(nt)
for f,t,k in zip(fi,ti,c):
    if k>best.get(f,(0,0))[0]:best[f]=(k,t)
    ok=abs(fh[f]-mh[t])<max(5,.15*mh[t])
    if ok:cov[t]+=k
for t in range(1,nt):
    if at[t] and cov[t]/at[t]>.5:keepT[t]=True
print('TUM kvar',keepT.sum(),'av',nt-1)
kc=np.zeros(nf+1);np.add.at(kc,fi,np.where(keepT[ti],c,0))
new=(af>0)&(kc<.5*af);new[0]=False
print('nya/ändrade hus',new.sum(),'höga nya >150m:',[(int(i),round(float(fh[i]))) for i in np.where(new&(fh>150))[0]][:60])
np.savez('match.npz',keepT=keepT,new=new,fh=fh,mh=mh,bT=bT,at=at,af=af)
np.save('r_fid.npy',fid)
