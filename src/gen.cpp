// g++ -O3 -march=native -std=c++17 gen.cpp -o gen -lz -lpthread ; gen <datadir> <utdir> <tradar> [rx0 rx1 rz0 rz1]
#include "blocks.h"
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <algorithm>
#include <thread>
#include <atomic>
#include <mutex>
#include <zlib.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
using namespace std;typedef uint8_t u8;typedef uint32_t u32;typedef int64_t i64;
static const int X0=-3584,Z0=-16384,W=7680,H=25088,MY=16,HY=624;
template<class T>struct Mp{T*d;void open(string f,size_t off,size_t n){int fd=::open(f.c_str(),O_RDONLY);if(fd<0){perror(f.c_str());exit(1);}d=(T*)((char*)mmap(0,off+n*sizeof(T),PROT_READ,MAP_SHARED,fd,0)+off);close(fd);}};
static Mp<int32_t>BID;static Mp<int16_t>ROOF;static Mp<u8>GY,SF,DS,PIL,STY;static Mp<uint16_t>DK;
struct Pr{int x,z,t,p,r;};struct Vx{int x,y,z,b;};static Mp<Pr>PROP;static Mp<Vx>VOX;static size_t nP,nV;
static inline u32 hs(u32 a,u32 b=0,u32 c=0){u32 h=a*374761393u+b*668265263u+c*2147483647u+0x9E3779B9u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=0x85ebca6b;return h^(h>>13);}
struct Reg{int rx,rz;vector<u8>v;
 inline u8&at(int x,int y,int z){return v[((size_t)(y-MY)*512+z)*512+x];}
 inline void set(int wx,int y,int wz,u8 b,bool airOnly=false){int x=wx-rx*512,z=wz-rz*512;if(x<0||z<0||x>511||z>511||y<MY||y>=MY+HY)return;u8&q=at(x,y,z);if(!airOnly||q==0||q==B_SHORT_GRASS||(q>=B_DANDELION&&q<=B_OXEYE_DAISY))q=b;}};
static inline bool in(int x,int z){return x>=0&&z>=0&&x<W&&z<H;}
#define P(x,z) ((size_t)(z)*W+(x))
static inline int topAt(int x,int z){if(!in(x,z))return 62;size_t p=P(x,z);int r=BID.d[p]?ROOF.d[p]:0;if(DK.d[p]&&r>=DK.d[p]-2&&r)r=DK.d[p]-2;return max(r,(int)GY.d[p]);}
static const u8 SG[]={B_RED_CONCRETE,B_BLUE_CONCRETE,B_GREEN_CONCRETE,B_ORANGE_CONCRETE,B_WHITE_CONCRETE,B_BLACK_CONCRETE,B_YELLOW_CONCRETE,B_PURPLE_CONCRETE,B_LIGHT_BLUE_CONCRETE,B_LIME_CONCRETE,B_MAGENTA_CONCRETE};
static u8 facade(int id,const u8*s,int gx,int gz,int y,int g,int top,bool ex,bool ez,bool overB,int sfOut){
 int pat=s[0],wall=s[1],acc=s[2],gl=s[3],fh=s[4],gr=s[6],sd=s[8],s2=s[10];int u=(ex&&!ez)?gz+Z0+16384:gx+X0+3584;u+=sd%5;bool corner=ex&&ez;int v=y-g-1,H0=top-g;
 // Times Square: lysande skarmar
 {int wx=gx+X0,wz=gz+Z0;if(!overB&&!corner&&wx>-640&&wx<-395&&wz>-1235&&wz<-690&&v>=5&&v<H0-2&&v<62&&(sfOut!=1||1)){
  int pw=9+sd%8,ph=9+(sd>>2)%8,a=u/pw,b=(v-5)/ph,i=u%pw,j=(v-5)%ph;u32 q=hs(id,a+(ez?500:0),b);if((int)(q%100)<(v<30?86:52)&&(b+1)*ph+5<H0-1){
   if(i==0||j==0)return B_BLACK_CONCRETE;static const u8 LT[]={B_SEA_LANTERN,B_OCHRE_FROGLIGHT,B_PEARLESCENT_FROGLIGHT,B_VERDANT_FROGLIGHT,B_GLOWSTONE,B_SHROOMLIGHT};u8 c1=SG[(q>>7)%11],c2=SG[(q>>11)%11],lt=LT[(q>>15)%6];
   switch((q>>19)%6){case 0:return ((i+j)&3)<2?lt:c1;case 1:return j%3==1?c1:lt;case 2:{int dx=2*i-pw,dy=2*j-ph;return dx*dx+dy*dy<pw*ph/2?lt:c1;}case 3:return hs(q,i/2,j/2)%3?(hs(q,i/2,j/2)&8?c1:c2):lt;case 4:return i%3==1?lt:(j<ph/2?c1:c2);default:return (hs(q,i,3)%ph)>(u32)j?lt:c2;}}}}
 if(y==top)return acc;
 if(gr==1&&H0>6&&v<4&&!overB){ // butik
  if(v==3)return SG[hs(id,u/9,ez)%11];if(corner||u%6==0)return wall;if(u%12==3&&v<2)return 0;return B_GLASS;}
 if(gr==2&&H0>20&&v<6&&!overB){if(v==5)return acc;if(corner||u%8==0)return acc;if((u%16==4||u%16==5)&&v<3)return 0;return gl;}
 if(gr==0&&v<3&&!overB&&(sfOut==6||sfOut==1||sfOut==20)&&!corner){int per=H0<20?7:15;if(u%per==3&&v<2)return 0;if(u%per==3&&v==2)return acc;}
 int k=v%fh,f=v/fh;
 switch(pat){
  case 0:if(corner)return wall;if(overB&&(s2%3))return ((k==1||k==2)&&u%9==4&&H0>9)?gl:wall;
   if(fh==4){if(k==3&&(s2&1))return acc;if(k==0&&(s2&2)&&f%4==0)return acc;return((k==1||k==2)&&((s2&4)?(u%4==1||u%4==2):(u%3!=0)))?gl:wall;}
   return((k==1||k==2)&&((s2&4)?u%3==1:(u%4==1||u%4==2)))?gl:((k==0&&(s2&8)&&u%4&&!(s2&4))?acc:wall);
  case 1:if(corner||u%4==0)return wall;return k==0?acc:(((s2&1)&&u%4==2&&v%8==4)?acc:gl);
  case 2:if(k==0)return (f%2||!(s2&1))?acc:wall;if(!corner&&u%6==0&&(s2&2))return wall;return gl;
  case 3:if(corner||u%9==0)return wall;return(k>=1&&k<=2)?gl:wall;
  case 4:if(corner||overB)return wall;return(u%5==2&&v>=3&&v<min(12,H0-4))?gl:((v%9==8)?acc:wall);
  case 5:return(corner||u%5==0||v%fh==0)?wall:gl;}
 return wall;}
static void tree(Reg&R,int x,int y,int z,int kind,int sp,u32 h){
 static const u8 LG[]={B_OAK_LOG,B_BIRCH_LOG,B_DARK_OAK_LOG,B_CHERRY_LOG,B_SPRUCE_LOG},LV[]={B_OAK_LEAVES,B_BIRCH_LEAVES,B_DARK_OAK_LEAVES,B_CHERRY_LEAVES,B_SPRUCE_LEAVES};
 u8 lg=LG[sp%5],lv=LV[sp%5];if(sp==0&&h%4==1)lv=B_AZALEA_LEAVES;
 if(kind==1){int t=4+h%2;if(sp==3&&h%5){lg=B_OAK_LOG;lv=B_OAK_LEAVES;}for(int i=1;i<=t+1;i++)R.set(x,y+i,z,lg);R.set(x,y,z,B_COARSE_DIRT);
  for(int d=t-1;d<=t+3;d++){int r=d<t+1?2:(d<t+3?1:0);for(int a=-r;a<=r;a++)for(int b=-r;b<=r;b++)if(!(abs(a)==r&&abs(b)==r&&r&&(hs(x+a,d,z+b)&1)))R.set(x+a,y+d,z+b,lv,true);}return;}
 if(sp==4){int t=9+h%7;for(int i=1;i<=t;i++)R.set(x,y+i,z,lg);for(int d=3;d<=t+1;d++){double r=(t+2-d)*.34+((d&1)?.7:0);int q=r;for(int a=-q;a<=q;a++)for(int b=-q;b<=q;b++)if(a*a+b*b<=r*r+.4)R.set(x+a,y+d,z+b,lv,true);}return;}
 int t=6+h%6;double rx=2.6+(h>>4)%3*.7,ry=2.4+(h>>7)%3*.5;for(int i=1;i<=t;i++)R.set(x,y+i,z,lg);int q=ceil(rx);
 for(int a=-q;a<=q;a++)for(int b=-q;b<=q;b++)for(int d=-3;d<=3;d++){double e=a*a/(rx*rx)+b*b/(rx*rx)+d*d/(ry*ry)+((hs(x+a,d+50,z+b)&255)/255.-.5)*.45;if(e<1)R.set(x+a,y+t+d,z+b,lv,true);}}
static void prop(Reg&R,const Pr&p){int gx=p.x-X0,gz=p.z-Z0;if(!in(gx,gz))return;size_t q=P(gx,gz);int y=GY.d[q];u32 h=hs(p.x,p.z,7);
 switch(p.t){
 case 1:case 2:tree(R,p.x,y,p.z,p.t,p.p,h);break;
 case 3:for(int i=1;i<=5;i++)R.set(p.x,y+i,p.z,B_POLISHED_BLACKSTONE_WALL);R.set(p.x,y+6,p.z,B_LANTERN);break;
 case 4:for(int i=1;i<=3;i++)R.set(p.x,y+i,p.z,B_POLISHED_BLACKSTONE_WALL);R.set(p.x,y+4,p.z,(h&1)?B_RED_CONCRETE:B_LIME_CONCRETE);R.set(p.x,y+5,p.z,B_YELLOW_CONCRETE);break;
 case 5:{static const u8 C[]={B_BLACK_CONCRETE,B_WHITE_CONCRETE,B_LIGHT_GRAY_CONCRETE,B_BLUE_CONCRETE,B_RED_CONCRETE,B_POLISHED_ANDESITE,B_GREEN_CONCRETE,0,0,B_YELLOW_CONCRETE,B_WHITE_CONCRETE};u8 c=C[p.p%11];
  if(p.p==10){for(int a=-5;a<=5;a++)for(int b=0;b<2;b++)for(int d=1;d<=3;d++){u8 k=d==1?B_BLUE_CONCRETE:(d==2?((a+5)%3?B_BLACK_STAINED_GLASS:B_WHITE_CONCRETE):B_WHITE_CONCRETE);p.r?R.set(p.x+b,y+d,p.z+a,k,true):R.set(p.x+a,y+d,p.z+b,k,true);}break;}
  for(int a=-2;a<=2;a++)for(int b=0;b<2;b++){u8 k=(abs(a)==2&&0)?B_BLACK_CONCRETE:c;p.r?R.set(p.x+b,y+1,p.z+a,k,true):R.set(p.x+a,y+1,p.z+b,k,true);
   if(abs(a)<=1){u8 t=B_BLACK_STAINED_GLASS;p.r?R.set(p.x+b,y+2,p.z+a,t,true):R.set(p.x+a,y+2,p.z+b,t,true);if(p.p==9&&a==0&&b==0)p.r?R.set(p.x,y+3,p.z,B_LANTERN,true):R.set(p.x,y+3,p.z,B_LANTERN,true);}}}break;
 case 7:{int r=ROOF.d[q];for(int a=-1;a<=1;a+=2)for(int b=-1;b<=1;b+=2)for(int d=1;d<=3;d++)R.set(p.x+a,r+d,p.z+b,B_DARK_OAK_FENCE);u8 k=p.p?B_SPRUCE_PLANKS:B_DARK_OAK_PLANKS;
  for(int d=4;d<=7;d++)for(int a=-2;a<=2;a++)for(int b=-2;b<=2;b++)if(abs(a)+abs(b)<4)R.set(p.x+a,r+d,p.z+b,k);
  for(int a=-2;a<=2;a++)for(int b=-2;b<=2;b++)if(abs(a)+abs(b)<4)R.set(p.x+a,r+8,p.z+b,abs(a)<2&&abs(b)<2?B_DARK_OAK_PLANKS:B_DARK_OAK_SLAB);R.set(p.x,r+9,p.z,B_DARK_OAK_SLAB);}break;
 case 8:{int r=ROOF.d[q];int w=1+(h&1),l=2,t=2+(h>>3)%2;for(int a=-l;a<=l;a++)for(int b=-w;b<=w;b++)for(int d=1;d<=t;d++)R.set(p.x+a,r+d,p.z+b,d==t?(((a+b)&1)?B_GRAY_CONCRETE:B_LIGHT_GRAY_CONCRETE):B_LIGHT_GRAY_CONCRETE);}break;
 case 9:for(int a=-2;a<=2;a++)for(int b=-1;b<=1;b++){bool e=abs(b)==1||a==2;if(e)R.set(p.x+a,y+1,p.z+b,B_GREEN_CONCRETE);else for(int d=0;d<3;d++){R.set(p.x+a,y-d,p.z+b,d<a+2?0:B_SMOOTH_STONE);}}
  for(int b=-1;b<=1;b+=2){R.set(p.x-2,y+2,p.z+b,B_POLISHED_BLACKSTONE_WALL);R.set(p.x-2,y+3,p.z+b,B_VERDANT_FROGLIGHT);}break;}}
static void build(Reg&R){int bx=R.rx*512-X0,bz=R.rz*512-Z0;fill(R.v.begin(),R.v.end(),0);
 for(int z=0;z<512;z++)for(int x=0;x<512;x++){int gx=bx+x,gz=bz+z;size_t p=P(gx,gz);int g=GY.d[p],s=SF.d[p],b=BID.d[p],rf=b?ROOF.d[p]:0,dk=DK.d[p];u32 h=hs(gx,gz);int wx=gx+X0,wz=gz+Z0;
  if(rf>=MY+HY-2)rf=MY+HY-3;
  R.at(x,MY,z)=B_BEDROCK;
  if(s==0){int fl=50;static const int D[]={3,8,16,30};for(int i=0;i<4;i++){bool l=false;for(int a=-1;a<=1&&!l;a++)for(int c=-1;c<=1;c++){int nx=gx+a*D[i],nz=gz+c*D[i];if(in(nx,nz)&&SF.d[P(nx,nz)]){l=true;break;}}if(l){fl=59-i*2;break;}}
   for(int y=MY+1;y<=fl-4;y++)R.at(x,y,z)=B_STONE;for(int y=fl-3;y<=fl;y++)R.at(x,y,z)=B_GRAVEL;for(int y=fl+1;y<=62;y++)R.at(x,y,z)=B_WATER;}
  else{bool pave=(s>=2&&s<=6)||s==20||s==13||b;for(int y=MY+1;y<=g-4;y++)R.at(x,y,z)=B_STONE;for(int y=g-3;y<g;y++)R.at(x,y,z)=pave?B_STONE:B_DIRT;u8 t=B_SMOOTH_STONE,up=0;
   int ck=hs(wx>>3,wz>>3,3)%100;
   switch(s){case 1:t=ck<38?B_GRASS_BLOCK:(ck<70?B_POLISHED_ANDESITE:B_LIGHT_GRAY_CONCRETE);if(t==B_GRASS_BLOCK&&h%9==0)up=B_SHORT_GRASS;break;
    case 2:t=B_GRAY_CONCRETE;break;case 3:case 5:t=B_WHITE_CONCRETE;break;case 4:t=B_YELLOW_CONCRETE;break;case 6:t=B_SMOOTH_STONE;break;
    case 7:t=B_GRASS_BLOCK;if(h%100<11)up=B_SHORT_GRASS;else if(h%100==12)up=B_DANDELION+(h>>9)%3;break;case 8:t=B_ANDESITE;break;
    case 9:t=h%10<5?B_GRASS_BLOCK:(h%10<8?B_PODZOL:B_MOSS_BLOCK);if(h%100<22)up=B_SHORT_GRASS;break;
    case 10:t=((wx/6+wz/6)&1)?B_GRASS_BLOCK:B_MOSS_BLOCK;break;case 11:t=B_GREEN_TERRACOTTA;break;case 12:t=ck<50?B_LIGHT_BLUE_CONCRETE:B_ORANGE_TERRACOTTA;break;
    case 13:t=(wx%4==0&&(wz/7)%2)?B_WHITE_CONCRETE:B_GRAY_CONCRETE;break;case 14:t=B_GRAVEL;break;case 15:t=B_SAND;break;case 16:t=B_SPRUCE_PLANKS;break;case 17:t=B_RED_TERRACOTTA;break;
    case 18:t=B_WATER;R.at(x,g-1,z)=B_WATER;R.at(x,g-2,z)=B_GRAVEL;break;case 19:t=B_GRASS_BLOCK;if(wx%3==0&&wz%4==0&&h%3)up=B_STONE_BRICK_WALL;break;case 20:t=((wx+wz)&1)?B_POLISHED_ANDESITE:B_LIGHT_GRAY_CONCRETE;break;
    case 21:t=B_STONE_BRICKS;break;case 22:t=B_GREEN_TERRACOTTA;break;case 23:t=B_WATER;R.at(x,g-1,z)=B_LIGHT_BLUE_TERRACOTTA;break;case 24:t=B_COARSE_DIRT;break;}
   R.at(x,g,z)=b?B_SMOOTH_STONE:t;if(!b&&up)R.at(x,g+1,z)=up;}
  if(dk&&b&&rf>=dk-2)rf=dk-2;
  if(b&&rf>g){const u8*st=STY.d+(size_t)b*12;static const int DX[]={1,-1,0,0},DZ[]={0,0,1,-1};int nt[4],nb[4],ns[4];int same=0;bool edge=false;
   for(int i=0;i<4;i++){int nx=gx+DX[i],nz=gz+DZ[i];nt[i]=topAt(nx,nz);nb[i]=in(nx,nz)?BID.d[P(nx,nz)]:0;ns[i]=in(nx,nz)?SF.d[P(nx,nz)]:0;if(nt[i]==rf)same++;if(nt[i]<rf)edge=true;}
   bool nearF=false;for(int i=0;i<4;i++)if(topAt(gx+DX[i]*3,gz+DZ[i]*3)<rf-1)nearF=true;int fh=st[4];
   for(int y=g+1;y<=rf;y++){bool ex=nt[0]<y||nt[1]<y,ez=nt[2]<y||nt[3]<y;u8 k;
    if(y==rf&&!edge){k=st[5];}
    else if(ex||ez){bool ov=true;int so=0;for(int i=0;i<4;i++)if(nt[i]<y){if(!nb[i])ov=false,so=ns[i];}
     k=(y==rf&&rf-g<6)?st[1]:facade(b,st,gx,gz,y,g,rf,ex,ez,ov,so);}
    else{bool party=false;for(int i=0;i<4;i++)if(nb[i]!=b&&nb[i]&&b<nb[i])party=true;
     int v=y-g-1,off=st[6]==1&&rf-g>6?0:0;if(party)k=st[1];
     else if(v>0&&(v+off)%fh==0&&y<rf-1){bool lamp=(gx%4==1&&gz%4==1&&nearF&&hs(b,v/fh,(gx/9)*977+gz/9)%100<34);k=lamp?B_OCHRE_FROGLIGHT:(rf-g<24?B_OAK_PLANKS:B_SMOOTH_STONE);}
     else k=0;}
    R.at(x,y,z)=k;}
   if((st[9]&8)&&edge&&same>=2&&rf-g>7)R.at(x,rf+1,z)=st[1];}
  else if(!b&&s!=0&&!dk){ // brandstegar
   static const int DX[]={1,-1,0,0},DZ[]={0,0,1,-1};if(s==6||s==1)for(int i=0;i<4;i++){int nx=gx+DX[i],nz=gz+DZ[i];if(!in(nx,nz))continue;size_t q=P(nx,nz);int nb=BID.d[q];if(!nb)continue;const u8*st=STY.d+(size_t)nb*12;if(!(st[9]&1))break;
     int u=(i<2?gz:gx)+st[8]%5;if(u%11>3)break;int ng=GY.d[q],r=ROOF.d[q];for(int y=ng+1+st[4];y<r-1;y+=st[4])R.at(x,y,z)=B_IRON_TRAPDOOR;break;}}
  if(dk>=MY+3){bool e=false;static const int DX[]={1,-1,0,0},DZ[]={0,0,1,-1};for(int i=0;i<4;i++){int nx=gx+DX[i],nz=gz+DZ[i];if(in(nx,nz)&&!DK.d[P(nx,nz)]&&GY.d[P(nx,nz)]<dk-1)e=true;}
   if(dk>g||s==0){int d=DS.d[p];R.at(x,dk,z)=d==2?B_GRAY_CONCRETE:(d==14?B_ANDESITE:B_POLISHED_ANDESITE);if(dk-1>g)R.at(x,dk-1,z)=B_LIGHT_GRAY_CONCRETE;if(e&&dk+1<MY+HY)R.at(x,dk+1,z)=B_LIGHT_GRAY_CONCRETE;
    if(PIL.d[p]&&!b)for(int y=g+1;y<dk-1;y++)R.at(x,y,z)=B_STONE_BRICKS;}}
 }
 // saker sorterade pa z
 int wz0=R.rz*512-16,wz1=R.rz*512+528,wx0=R.rx*512-16,wx1=R.rx*512+528;size_t lo=0,hi=nP;while(lo<hi){size_t m=(lo+hi)/2;if(PROP.d[m].z<wz0)lo=m+1;else hi=m;}
 for(size_t i=lo;i<nP&&PROP.d[i].z<wz1;i++)if(PROP.d[i].x>=wx0&&PROP.d[i].x<wx1)prop(R,PROP.d[i]);
 for(size_t i=0;i<nV;i++)R.set(VOX.d[i].x,VOX.d[i].y,VOX.d[i].z,VOX.d[i].b);}
struct O{string s;void b(int v){s.push_back((char)v);}void sh(int v){b(v>>8);b(v);}void i(u32 v){b(v>>24);b(v>>16);b(v>>8);b(v);}void l(uint64_t v){i(v>>32);i((u32)v);}void n(int t,const char*k){b(t);int L=strlen(k);sh(L);s.append(k,L);}void st(const char*k){int L=strlen(k);sh(L);s.append(k,L);}};
static void chunk(Reg&R,int cx,int cz,O&o){o.s.clear();o.b(10);o.sh(0);o.n(3,"DataVersion");o.i(5023);o.n(3,"xPos");o.i(R.rx*32+cx);o.n(3,"zPos");o.i(R.rz*32+cz);o.n(3,"yPos");o.i(MY/16);o.n(4,"LastUpdate");o.l(1);o.n(4,"InhabitedTime");o.l(0);o.n(8,"Status");o.st("minecraft:full");
 o.n(9,"block_entities");o.b(10);o.i(0);o.n(9,"block_ticks");o.b(10);o.i(0);o.n(9,"fluid_ticks");o.b(10);o.i(0);o.n(10,"structures");o.n(10,"References");o.b(0);o.n(10,"starts");o.b(0);o.b(0);
 const int NS=HY/16;o.n(9,"sections");o.b(10);o.i(NS);
 for(int sy=0;sy<NS;sy++){int mp[256];memset(mp,-1,sizeof mp);u8 pal[256];int np=0;static thread_local u8 ix[4096];int c=0;for(int y=0;y<16;y++)for(int z=0;z<16;z++){const u8*q=&R.at(cx*16,MY+sy*16+y,cz*16+z);for(int x=0;x<16;x++){u8 b=q[x];if(mp[b]<0){mp[b]=np;pal[np++]=b;}ix[c++]=mp[b];}}
  o.n(1,"Y");o.b(MY/16+sy);o.n(10,"block_states");o.n(9,"palette");o.b(10);o.i(np);for(int k=0;k<np;k++)o.s+=PALN[pal[k]];
  if(np>1){int bits=4;while((1<<bits)<np)bits++;int per=64/bits,nl=(4096+per-1)/per;o.n(12,"data");o.i(nl);int k=0;for(int a=0;a<nl;a++){uint64_t w=0;for(int j=0;j<per&&k<4096;j++,k++)w|=(uint64_t)ix[k]<<(j*bits);o.l(w);}}
  o.b(0);o.n(10,"biomes");o.n(9,"palette");o.b(8);o.i(1);o.st("minecraft:plains");o.b(0);o.b(0);}
 o.b(0);}
int main(int c,char**a){string d=string(a[1])+"/",out=string(a[2])+"/";int T=atoi(a[3]);int r0=-7,r1=7,q0=-32,q1=16;if(c>7){r0=atoi(a[4]);r1=atoi(a[5]);q0=atoi(a[6]);q1=atoi(a[7]);}size_t N=(size_t)W*H;
 BID.open(d+"f_bid.npy",128,N);ROOF.open(d+"f_roof.npy",128,N);GY.open(d+"f_gy.npy",128,N);SF.open(d+"f_surf.npy",128,N);DK.open(d+"f_deck.npy",128,N);DS.open(d+"f_ds.npy",128,N);PIL.open(d+"f_pil.npy",128,N);
 struct stat s;stat((d+"style.bin").c_str(),&s);STY.open(d+"style.bin",0,s.st_size);stat((d+"props.bin").c_str(),&s);nP=s.st_size/20;PROP.open(d+"props.bin",0,nP);stat((d+"vox.bin").c_str(),&s);nV=s.st_size/16;VOX.open(d+"vox.bin",0,nV);
 vector<pair<int,int>>J;for(int z=q0;z<=q1;z++)for(int x=r0;x<=r1;x++)J.push_back({x,z});atomic<size_t>k{0};atomic<int>done{0};mutex mu;
 auto job=[&]{Reg R;R.v.resize((size_t)HY*512*512);O o;vector<u8>z;while(true){size_t i=k++;if(i>=J.size())break;R.rx=J[i].first;R.rz=J[i].second;char fn[600];snprintf(fn,600,"%sr.%d.%d.mca",out.c_str(),R.rx,R.rz);struct stat q;if(!stat(fn,&q)&&q.st_size>8192){done++;continue;}
   int bx=R.rx*512-X0,bz=R.rz*512-Z0;bool need[1024];int cnt=0;for(int cz=0;cz<32;cz++)for(int cx=0;cx<32;cx++){bool n=false;for(int zz=-34;zz<50&&!n;zz+=2)for(int xx=-34;xx<50;xx+=2){int gx=bx+cx*16+xx,gz=bz+cz*16+zz;if(in(gx,gz)){size_t p=P(gx,gz);if(SF.d[p]||DK.d[p]){n=true;break;}}}need[cz*32+cx]=n;cnt+=n;}
   for(size_t v=0;v<nV;v++){int x=VOX.d[v].x-R.rx*512,zz=VOX.d[v].z-R.rz*512;if(x>=0&&zz>=0&&x<512&&zz<512&&!need[(zz>>4)*32+(x>>4)]){need[(zz>>4)*32+(x>>4)]=true;cnt++;}}
   if(cnt){build(R);string f(8192,'\0');for(int cz=0;cz<32;cz++)for(int cx=0;cx<32;cx++){if(!need[cz*32+cx])continue;chunk(R,cx,cz,o);uLongf L=compressBound(o.s.size());z.resize(L);compress2(z.data(),&L,(const u8*)o.s.data(),o.s.size(),6);size_t pos=f.size()/4096,sec=(L+5+4095)/4096;int e=(cz*32+cx)*4;f[e]=pos>>16;f[e+1]=pos>>8;f[e+2]=pos;f[e+3]=sec;u32 ts=1798200000u;f[4096+e]=ts>>24;f[4097+e]=ts>>16;f[4098+e]=ts>>8;f[4099+e]=ts;
     size_t st=f.size();f.resize(st+sec*4096,'\0');u32 q=L+1;f[st]=q>>24;f[st+1]=q>>16;f[st+2]=q>>8;f[st+3]=q;f[st+4]=2;memcpy(&f[st+5],z.data(),L);}
    string tmp=string(fn)+".tmp";FILE*F=fopen(tmp.c_str(),"wb");if(!F||fwrite(f.data(),1,f.size(),F)!=f.size()){perror(fn);exit(2);}fclose(F);rename(tmp.c_str(),fn);}
   int n=++done;{lock_guard<mutex>g(mu);printf("%d/%zu r.%d.%d %d\n",n,J.size(),R.rx,R.rz,cnt);fflush(stdout);}}};
 vector<thread>t;for(int i=0;i<T;i++)t.emplace_back(job);for(auto&x:t)x.join();}
