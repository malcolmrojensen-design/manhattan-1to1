# slutligt byggnadsraster for Manhattan: bid (id), roof (dm over marknollan +100), base
import numpy as np,json,pickle,cv2
from geo import *
from prep_common import *
M=np.load('match.npz');att=json.load(open('att.json'));top=np.load('r_top.npy');bot=np.load('r_bot.npy');tid=np.load('r_tid.npy');fid=np.load('r_fid.npy')
keepT,new,fh=M['keepT'],M['new'],M['fh'];nt=len(att)
# DA13/DA12-ytor utan TUM-hus men med 2026-fot: anvand anda formen om hojden stammer
bid=np.where(keepT[tid],tid,0).astype(np.int32)
fre=(bid==0)&new[fid];bid[fre]=nt+fid[fre]
# terrang ur byggnadsbottnar: median per hus -> glest falt -> utjamnat
bT=M['bT'].astype(np.float32);f=8;h2,w2=H//f,W//f
v=np.zeros((h2,w2),np.float32);w=np.zeros((h2,w2),np.float32)
for r in range(0,H,1024):
    t=tid[r:r+1024];g=bT[t];ok=(t>0)&np.isfinite(g);g=np.where(ok,g,0).astype(np.float32);k=t.shape[0]//f
    v[r//f:r//f+k]=cv2.resize(g,(w2,k),interpolation=cv2.INTER_AREA);w[r//f:r//f+k]=cv2.resize(ok.astype(np.float32),(w2,k),interpolation=cv2.INTER_AREA)
np.savez('terr0.npz',v=v,w=w)
np.save('r_bid.npy',bid);print('hus-rutor',(bid>0).sum(),'av dem utan CityGML-topp',((bid>0)&(bid<nt)&(top==0)).sum())
# hogsta punkter
big=[]
for t in range(1,nt):
    pass
im=(top.astype(np.float32)-1000)/10;im[(bid==0)|(top==0)]=0
fh=fh.astype(np.float32)
for r in range(0,H,1024):
    q=bid[r:r+1024];n=q>=nt;im[r:r+1024][n]=fh[q[n]-nt]+10
def shade(z0,z1,x0,x1,fn,s=1):
    a=im[z0-Z0:z1-Z0,x0-X0:x1-X0].astype(np.float32)
    gx=np.clip((np.roll(a,1,1)-a)*.05+(np.roll(a,1,0)-a)*.05,-.5,.5)
    c=cv2.applyColorMap(np.clip(np.sqrt(a/420)*255,0,255).astype(np.uint8),cv2.COLORMAP_INFERNO).astype(np.float32)
    c=np.clip(c*(1-gx[...,None]),0,255).astype(np.uint8);c[(bid[z0-Z0:z1-Z0,x0-X0:x1-X0]>=nt)]=(c[(bid[z0-Z0:z1-Z0,x0-X0:x1-X0]>=nt)]*.6+np.array([90,60,0])).clip(0,255)
    if s!=1:c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    cv2.imwrite(fn,c)
shade(-2200,200,-1500,1200,'v_mid.png',.6);shade(3900,5900,-700,1700,'v_down.png',.6)

