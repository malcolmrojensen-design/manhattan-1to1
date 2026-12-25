#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <thread>
#include <atomic>
#include <string>
#include <algorithm>
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include "../src/blocks.h"
using namespace std;typedef unsigned char u8;typedef unsigned u32;
static const int W=7680,H=25088,HY=624,BX=960,BZ=3136,BY=78;static const float WL=47; // vattenyta lokalt
static u32*IDX;static u8*BR,*LG;static u8 TX[121][2][16][16][4];static float C[121][2][4];static u8 CM[BZ][BX],TM[BZ/8][BX/8];
struct V{float x,y,z;};static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}static inline V operator*(V a,float k){return{a.x*k,a.y*k,a.z*k};}static inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V nrm(V a){return a*(1/sqrtf(dot(a,a)));}static inline V mix(V a,V b,float t){return a*(1-t)+b*t;}
static inline u32 hs(u32 a,u32 b,u32 c){u32 h=a*374761393u+b*668265263u+c*2147483647u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2246822519u;return h^(h>>13);}
static inline bool isG(int b){return b>=B_GLASS&&b<=B_GREEN_STAINED_GLASS;}static inline bool isL(int b){return b>=B_OAK_LEAVES&&b<=B_SPRUCE_LEAVES;}
static bool cut[121];
struct Hit{int b,f,x,y,z;double t;float u,v;};
static void*mp(const char*n){int f=open(n,O_RDONLY);struct stat s;fstat(f,&s);return mmap(0,s.st_size,PROT_READ,MAP_SHARED|MAP_POPULATE,f,0);}
// mode 0: allt, 1: skugga (glas genomskinligt), prev: hoppa over samma glas
static bool tr(const double*o,V d,double t0,double tm,Hit&h,int mode,int prev){
 double id[3]={d.x?1./d.x:1e18,d.y?1./d.y:1e18,d.z?1./d.z:1e18};const double sz[3]={W,HY,H};double a=t0,b=tm;int ax=1;
 for(int k=0;k<3;k++){double p=(0-o[k])*id[k],q=(sz[k]-o[k])*id[k];if(p>q)swap(p,q);if(p>a){a=p;ax=k;}if(q<b)b=q;}if(a>=b)return false;
 double t=a+1e-4;const float dd[3]={d.x,d.y,d.z};
 for(int it=0;it<6000;it++){if(t>=b)return false;double px=o[0]+d.x*t,py=o[1]+d.y*t,pz=o[2]+d.z*t;int X=(int)px>>3,Y=(int)py>>3,Z=(int)pz>>3;if(px<0||py<0||pz<0||X>=BX||Y>=BY||Z>=BZ)return false;
  int tmv=TM[Z>>3][X>>3];if(Y>tmv){double e=1e18;int s=(Z>>3);double ex=((d.x>0?((X>>3)+1)*64:(X>>3)*64)-o[0])*id[0],ez=((d.z>0?(s+1)*64:s*64)-o[2])*id[2];if(d.x&&ex<e){e=ex;ax=0;}if(d.z&&ez<e){e=ez;ax=2;}if(d.y<0){double ey=((tmv+1)*8-o[1])*id[1];if(ey<e){e=ey;ax=1;}}else if(d.x==0&&d.z==0)return false;t=max(e,t)+1e-4;continue;}
  int cmv=CM[Z][X];if(Y>cmv){double e=1e18;double ex=((d.x>0?(X+1)*8:X*8)-o[0])*id[0],ez=((d.z>0?(Z+1)*8:Z*8)-o[2])*id[2];if(d.x&&ex<e){e=ex;ax=0;}if(d.z&&ez<e){e=ez;ax=2;}if(d.y<0){double ey=((cmv+1)*8-o[1])*id[1];if(ey<e){e=ey;ax=1;}}else if(d.x==0&&d.z==0)return false;t=max(e,t)+1e-4;continue;}
  u32 q=IDX[((size_t)Y*BZ+Z)*BX+X];double ex=((d.x>0?(X+1)*8:X*8)-o[0])*id[0],ey=((d.y>0?(Y+1)*8:Y*8)-o[1])*id[1],ez=((d.z>0?(Z+1)*8:Z*8)-o[2])*id[2];if(!d.x)ex=1e18;if(!d.y)ey=1e18;if(!d.z)ez=1e18;double te=min(ex,min(ey,ez));int ea=te==ex?0:te==ey?1:2;
  if(q==0){prev=0;t=max(te,t)+1e-4;ax=ea;continue;}
  const u8*B=q>=256?BR+(size_t)(q-256)*512:0;int c[3]={min(7,max(0,(int)px-X*8)),min(7,max(0,(int)py-Y*8)),min(7,max(0,(int)pz-Z*8))};int org[3]={X*8,Y*8,Z*8};int st[3];double tn[3],dt[3];for(int k=0;k<3;k++){st[k]=dd[k]>0?1:-1;dt[k]=fabs(id[k]);tn[k]=dd[k]?((org[k]+c[k]+(dd[k]>0?1:0))-o[k])*id[k]:1e18;}
  double tc=t;while(true){int bb=B?B[(c[1]*8+c[2])*8+c[0]]:(int)q;
   if(!bb)prev=0;else if(!(bb==prev&&(isG(bb)||bb==B_WATER))&&!(mode==1&&isG(bb))){
    double hx=o[0]+d.x*tc,hy=o[1]+d.y*tc,hz=o[2]+d.z*tc;float u,v;if(ax==0){u=hz-floor(hz);v=1-(hy-floor(hy));}else if(ax==1){u=hx-floor(hx);v=hz-floor(hz);}else{u=hx-floor(hx);v=1-(hy-floor(hy));}
    bool ok=true;if(cut[bb]&&tc<700)ok=TX[bb][ax==1][min(15,(int)(v*16))][min(15,(int)(u*16))][3]>60;
    if(ok){h.b=bb;h.f=ax;h.x=org[0]+c[0];h.y=org[1]+c[1];h.z=org[2]+c[2];h.t=tc;h.u=u;h.v=v;return true;}}
   int k=tn[0]<tn[1]?(tn[0]<tn[2]?0:2):(tn[1]<tn[2]?1:2);tc=max(tc,tn[k]);if(tc>=b)return false;tn[k]+=dt[k];c[k]+=st[k];ax=k;if(c[k]<0||c[k]>7)break;}
  t=max(tc,t)+1e-4;}
 return false;}
struct Env{V sun,sc,amb,zen,hor,glow;float fog;bool night;}E;
static float vn(float x,float y){int X=floorf(x),Y=floorf(y);float a=x-X,b=y-Y;a=a*a*(3-2*a);b=b*b*(3-2*b);auto r=[&](int i,int j){return (hs(X+i,Y+j,91)&65535)/65535.f;};return (r(0,0)*(1-a)+r(1,0)*a)*(1-b)+(r(0,1)*(1-a)+r(1,1)*a)*b;}
static bool cloud(double x,double z){int X=(int)floor(x/24),Z=(int)floor(z/24);float n=.6f*vn(X*.09f,Z*.09f)+.3f*vn(X*.25f+9,Z*.25f)+.1f*vn(X*.7f,Z*.7f+5);return n>.60f;}
static V sky(const double*o,V d,bool cl){float y=max(d.y,0.f);float k=powf(1-y,5.f);V c=mix(E.zen,E.hor,min(1.f,k*.85f+.15f*powf(1-y,2)));float s=max(0.f,dot(d,E.sun));V g=E.glow*(.28f*powf(s,6)*k+.35f*powf(s,48)+.7f*powf(s,600));c=c+g;
 if(!E.night&&s>.99993f&&d.y>0)c=c+E.sc*20;
 if(E.night&&d.y>.02f){V q=d*(420/ (fabsf(d.x)+fabsf(d.y)+fabsf(d.z)));u32 h=hs((int)floorf(q.x),(int)floorf(q.y),(int)floorf(q.z));if(h%900==0)c=c+V{.35f,.38f,.45f}*((h>>12&255)/255.f*min(1.f,d.y*6));}
 if(cl&&d.y>.012f&&o[1]<684){double t=(690-o[1])/d.y;double x=o[0]+d.x*t,z=o[2]+d.z*t;if(t<30000&&cloud(x,z)){float f=expf(-t/9000.);V cc=E.night?V{.05f,.055f,.08f}:mix(E.amb*1.5f,E.sc*.42f+E.amb*.8f,.6f)+E.glow*(.25f*powf(s,8));c=mix(c,cc,.62f*f);}}
 return c;}
static V fogc(const double*o,V d){V e=nrm(V{d.x,max(d.y,0.f)*.3f+.01f,d.z});return sky(o,e,false);}
struct Rng{u32 s;float f(){s=s*1664525u+1013904223u;u32 x=s;x^=x>>16;x*=0x7feb352du;x^=x>>15;return (x>>8)*(1/16777216.f);}};
static V lin(const float*c){auto g=[](float a){a/=255;return a*a*(.7f*a+.3f);};return {g(c[0]),g(c[1]),g(c[2])};}
static float pix;
static V shade(const double*o,V d,Rng&R,int dep,double t0){V col{0,0,0};float T=1;int prev=0;double ts=t0;
 for(int lay=0;lay<5;lay++){Hit h;bool ok=tr(o,d,ts,60000,h,0,prev);double tw=d.y<0?(WL-o[1])/d.y:1e18;bool ow=false;if(!ok&&tw<120000&&tw>ts){ow=true;h.t=tw;h.b=B_WATER;h.f=1;h.x=floor(o[0]+d.x*tw);h.y=46;h.z=floor(o[2]+d.z*tw);}
  if(!ok&&!ow)return col+sky(o,d,true)*T;
  double p[3]={o[0]+d.x*h.t,o[1]+d.y*h.t,o[2]+d.z*h.t};V n{0,0,0};if(h.f==0)n.x=d.x>0?-1:1;else if(h.f==1)n.y=d.y>0?-1:1;else n.z=d.z>0?-1:1;
  float fg=1-expf(-powf(h.t/E.fog,1.35f));fg*=expf(-max(0.,p[1]-WL)/900.);if(ow)fg=max(fg,1-expf(-(float)h.t/(E.fog*.8f)));V fc=fg>.001f?fogc(o,d):V{0,0,0};
  V s;float al=1;
  if(h.b==B_WATER&&n.y>0){float q=1/(1+h.t*.0012f);double wx=p[0]*.22,wz=p[2]*.22;float ax=(vn(wx,wz)-.5f)+.5f*(vn(wx*2.3+7,wz*2.3)-.5f)+(R.f()-.5f)*(1-q)*1.0f,az=(vn(wx+31,wz+17)-.5f)+.5f*(vn(wx*2.1,wz*2.1+9)-.5f)+(R.f()-.5f)*(1-q)*1.0f;V nn=nrm(V{ax*.10f,1,az*.10f});V r=d+nn*(-2*dot(d,nn));if(r.y<.004f)r.y=.004f;r=nrm(r);float cs=max(0.f,-dot(d,nn));float F=.03f+.97f*powf(1-cs,5);V rc;if(dep<1){double q2[3]={p[0],WL+.02,p[2]};rc=shade(q2,r,R,dep+1,.01);}else rc=sky(p,r,false);
   V deep=E.night?V{.004f,.007f,.014f}:(V{.018f,.055f,.085f}*(E.amb*1.6f+E.sc*.35f*max(E.sun.y,0.f)));s=mix(deep,rc,F);
  }else{
   float fp=h.t*pix/max(.12f,fabsf(dot(d,n)));float m=min(1.f,max(0.f,(fp-.05f)/.35f));const float*mc=C[h.b][h.f==1&&d.y<0];u8*tp=TX[h.b][h.f==1&&d.y<0][min(15,(int)(h.v*16))][min(15,(int)(h.u*16))];float tx[4];for(int k=0;k<4;k++)tx[k]=tp[k]*(1-m)+mc[k]*m;
   if(isL(h.b)||h.b==B_GRASS_BLOCK){float r=.86f+.28f*((hs(h.x>>1,h.y>>1,h.z>>1)&255)/255.f);for(int k=0;k<3;k++)tx[k]=min(255.f,tx[k]*r);}
   V a=lin(tx);bool g=isG(h.b);
   bool em=h.b==B_OCHRE_FROGLIGHT||h.b==B_SEA_LANTERN||h.b==B_PEARLESCENT_FROGLIGHT||h.b==B_VERDANT_FROGLIGHT||h.b==B_GLOWSTONE||h.b==B_SHROOMLIGHT||h.b==B_LANTERN;
   if(g&&E.night){u32 q=hs(h.x/5,h.y/4,h.z/5),qb=hs(h.x/48,h.y/90,h.z/48);float pr=.07f+.27f*((qb&255)/255.f);bool lit=(q&1023)<pr*1024;V w=(q>>12&7)==0?V{.75f,.9f,1.1f}:V{1.25f,.78f,.36f};V r=d+n*(-2*dot(d,n));float F=.06f+.6f*powf(1-fabsf(dot(d,n)),5);s=a*V{.03f,.035f,.05f}+sky(p,r,false)*F;if(lit)s=s+w*(.16f+.62f*((q>>16&255)/255.f));}
   else{
    double q[3]={p[0]+n.x*.003,p[1]+n.y*.003,p[2]+n.z*.003};float nl=dot(n,E.sun);V li{0,0,0};
    if(isL(h.b))nl=max(nl,.25f);
    if(nl>0){V sd=nrm(E.sun+V{(R.f()-.5f)*.012f,(R.f()-.5f)*.012f,(R.f()-.5f)*.012f});Hit x;if(!tr(q,sd,1e-3,6000,x,1,0))li=li+E.sc*nl;}
    float r1=R.f()*6.2831853f,r2=R.f(),rs=sqrtf(r2);V tq=fabsf(n.y)>.5f?V{1,0,0}:V{0,1,0};V bt=nrm(V{n.y*tq.z-n.z*tq.y,n.z*tq.x-n.x*tq.z,n.x*tq.y-n.y*tq.x});V tg{n.y*bt.z-n.z*bt.y,n.z*bt.x-n.x*bt.z,n.x*bt.y-n.y*bt.x};V rd=nrm(tg*(rs*cosf(r1))+bt*(rs*sinf(r1))+n*sqrtf(1-r2));Hit x;
    if(tr(q,rd,1e-3,90,x,1,0)){float k=min(1.f,(float)x.t/90);li=li+E.amb*(.22f+.5f*k)*.8f+(E.sc*V{.05f,.045f,.04f});}else li=li+E.amb*(rd.y>0?1.f:.55f);
    if(E.night){int X=(int)q[0]>>3,Y=(int)q[1]>>3,Z=(int)q[2]>>3;float fx=q[0]/8-.5f,fy=q[1]/8-.5f,fz=q[2]/8-.5f;int x0=floorf(fx),y0=floorf(fy),z0=floorf(fz);fx-=x0;fy-=y0;fz-=z0;float L=0;for(int i=0;i<8;i++){int xx=min(BX-1,max(0,x0+(i&1))),yy=min(BY-1,max(0,y0+(i>>1&1))),zz=min(BZ-1,max(0,z0+(i>>2)));float w=(i&1?fx:1-fx)*(i&2?fy:1-fy)*(i&4?fz:1-fz);float v=LG[((size_t)yy*BZ+zz)*BX+xx]/50.f;L+=w*v*v;}li=li+V{1.15f,.72f,.34f}*(L*.75f);if(h.y<75&&n.y>0)li=li+V{.05f,.034f,.018f};}
    s=a*li;if(em)s=s+a*(E.night?3.2f:.55f);
    if(g){V r=d+n*(-2*dot(d,n));float F=.10f+.75f*powf(1-fabsf(dot(d,n)),4);V rc=sky(p,r,true);if(dep<1&&h.t<2500){Hit y;if(tr(q,r,1e-3,1500,y,1,0)){V bc=lin(C[y.b][0]);rc=mix(bc*(E.amb*.8f+E.sc*.3f),rc,min(1.f,(float)y.t/1500));}}else if(r.y<.05f)rc=rc*.55f;al=h.t>1800?.86f:.62f;s=s*(1-F)*.8f+rc*F*1.15f;}
   }}
  s=mix(s,fc,fg);al=al+(1-al)*fg;col=col+s*(T*al);T*=1-al;if(T<.03f)break;prev=h.b;ts=h.t+1e-4;}
 if(T>.03f)col=col+V{.02f,.025f,.03f}*T;return col;}
int main(int c,char**a){ // ut x y z yaw pit fov W H spp lage [solyaw solhojd]
 IDX=(u32*)mp("idx.bin");BR=(u8*)mp("bricks.bin");LG=(u8*)mp("lightg.bin");FILE*f=fopen("tex.bin","rb");if(!fread(TX,1,sizeof TX,f))return 1;fclose(f);
 for(int b=0;b<121;b++)for(int k=0;k<2;k++){double q[4]={0};for(int i=0;i<256;i++){u8*p=TX[b][k][i/16][i%16];for(int j=0;j<3;j++)q[j]+=p[j]*(double)p[3];q[3]+=p[3];}for(int j=0;j<3;j++)C[b][k][j]=q[3]>0?q[j]/q[3]:0;C[b][k][3]=q[3]/256;if(b&&q[3]/256<235&&!isG(b)&&b!=B_WATER)cut[b]=true;}
 for(int y=0;y<BY;y++)for(int z=0;z<BZ;z++)for(int x=0;x<BX;x++)if(IDX[((size_t)y*BZ+z)*BX+x])CM[z][x]=y;for(int z=0;z<BZ;z++)for(int x=0;x<BX;x++)TM[z/8][x/8]=max(TM[z/8][x/8],CM[z][x]);
 double o[3]={atof(a[2])+3584,atof(a[3])-16,atof(a[4])+16384};float yaw=atof(a[5])*M_PI/180,pit=atof(a[6])*M_PI/180,fov=atof(a[7])*M_PI/180;int IW=atoi(a[8]),IH=atoi(a[9]),S=atoi(a[10]);string md=a[11];float sy=c>12?atof(a[12]):120,sh=c>13?atof(a[13]):35;sy*=M_PI/180;sh*=M_PI/180;
 E.sun=V{-sinf(sy)*cosf(sh),sinf(sh),cosf(sy)*cosf(sh)};E.night=false;
 if(md=="dag"){E.sc={3.1f,2.8f,2.35f};E.amb={.52f,.68f,.95f};E.zen={.10f,.27f,.72f};E.hor={.56f,.74f,.95f};E.glow={.9f,.75f,.5f};E.fog=17000;}
 else if(md=="kvall"){E.sc={3.1f,1.85f,.95f};E.amb={.42f,.46f,.66f};E.zen={.13f,.22f,.50f};E.hor={.95f,.62f,.40f};E.glow={1.5f,.75f,.26f};E.fog=19000;}
 else{E.night=true;E.sc={.045f,.055f,.09f};E.amb={.035f,.045f,.085f};E.zen={.006f,.010f,.030f};E.hor={.075f,.060f,.075f};E.glow={.02f,.02f,.03f};E.fog=15000;}
 V F{-sinf(yaw)*cosf(pit),-sinf(pit),cosf(yaw)*cosf(pit)},Rr{-cosf(yaw),0,-sinf(yaw)},U{-(sinf(yaw)*sinf(pit)),cosf(pit),cosf(yaw)*sinf(pit)};float tf=tanf(fov/2);pix=2*tf/IH;
 vector<float>I((size_t)IW*IH*3);atomic<int>row{0};auto job=[&]{while(true){int r=row++;if(r>=IH)break;for(int q=0;q<IW;q++){V s{0,0,0};Rng R{hs(q,r,5)};for(int k=0;k<S;k++){float jx=fmodf(.5f+k*.7548777f,1.f),jy=fmodf(.5f+k*.5698403f,1.f);float u=(2*(q+jx)/IW-1)*tf*IW/IH,v=(1-2*(r+jy)/IH)*tf;V l=shade(o,nrm(F+Rr*u+U*v),R,0,.05);float m=max(l.x,max(l.y,l.z));if(m>6)l=l*(6/m);s=s+l;}s=s*(1.f/S);float*O=&I[((size_t)r*IW+q)*3];O[0]=s.x;O[1]=s.y;O[2]=s.z;}}};
 vector<thread>t;for(int i=0;i<2;i++)t.emplace_back(job);for(auto&x:t)x.join();f=fopen(a[1],"wb");fwrite(&IW,4,1,f);fwrite(&IH,4,1,f);fwrite(I.data(),4,I.size(),f);fclose(f);}
