#define main gen_main
#include "../src/gen.cpp"
#undef main
#include <map>
static u8 TX[256][2][16][16][4];
int main(int c,char**a){string d="./";size_t N=(size_t)W*H;BID.open(d+"f_bid.npy",128,N);ROOF.open(d+"f_roof.npy",128,N);GY.open(d+"f_gy.npy",128,N);SF.open(d+"f_surf.npy",128,N);DK.open(d+"f_deck.npy",128,N);DS.open(d+"f_ds.npy",128,N);PIL.open(d+"f_pil.npy",128,N);
 struct stat s;stat("style.bin",&s);STY.open(d+"style.bin",0,s.st_size);stat("props.bin",&s);nP=s.st_size/20;PROP.open(d+"props.bin",0,nP);stat("vox.bin",&s);nV=s.st_size/16;VOX.open(d+"vox.bin",0,nV);
 FILE*f=fopen("tex.bin","rb");fread(TX,1,sizeof TX,f);fclose(f);
 double ex=atof(a[2]),ey=atof(a[3]),ez=atof(a[4]),yaw=atof(a[5])*M_PI/180,pit=atof(a[6])*M_PI/180,fov=atof(a[7])*M_PI/180;int IW=atoi(a[8]),IH=atoi(a[9]);double maxd=atof(a[10]);bool night=c>11;
 map<pair<int,int>,Reg*>M;mutex mu;map<pair<int,int>,int>lru;
 // yaw 0 = syd(+z), 90 = vast(-x), 180 = norr, som i spelet
 double fx=-sin(yaw)*cos(pit),fy=-sin(pit),fz=cos(yaw)*cos(pit),rx=-cos(yaw),rz=-sin(yaw),ux=-(sin(yaw)*sin(pit)),uy=cos(pit),uz=cos(yaw)*sin(pit);
 // vilka regioner syns
 vector<pair<int,int>>need;for(int z=-32;z<=16;z++)for(int x=-7;x<=7;x++){double cx=x*512+256-ex,cz=z*512+256-ez,dd=hypot(cx,cz);if(dd-365>maxd)continue;double l=hypot(fx,fz),dt=l>1e-3?(cx*fx+cz*fz)/l:dd,lt=fabs(cx*rx+cz*rz);if(l>.3&&(dt<-370||lt>tan(fov/2)*(double)max(1.0,(double)IW/IH)*fmax(dt,0)+600))continue;need.push_back({x,z});}
 fprintf(stderr,"%zu regioner\n",need.size());for(auto&n:need)M[n]=0;
 {atomic<size_t>k{0};vector<thread>t;for(int i=0;i<2;i++)t.emplace_back([&]{while(true){size_t j=k++;if(j>=need.size())break;Reg*R=new Reg;R->rx=need[j].first;R->rz=need[j].second;R->v.resize((size_t)HY*512*512);build(*R);lock_guard<mutex>g(mu);M[need[j]]=R;}});for(auto&x:t)x.join();}
 auto get=[&](int x,int y,int z)->int{if(y<MY)return B_BEDROCK;if(y>=MY+HY)return 0;auto it=M.find({x>>9,z>>9});if(it==M.end()||!it->second)return y<=62?(y==62||y>50?B_WATER:B_STONE):0;return it->second->at(x&511,y,z&511);};
 vector<u8>I((size_t)IW*IH*3);atomic<int>row{0};double tf=tan(fov/2);double lx=.45,ly=.8,lz=.38;
 auto job=[&]{while(true){int r=row++;if(r>=IH)break;for(int q=0;q<IW;q++){double u=(2*(q+.5)/IW-1)*tf*IW/IH,v=(1-2*(r+.5)/IH)*tf;double dx=fx+rx*u+ux*v,dy=fy+uy*v,dz=fz+rz*u+uz*v,l=sqrt(dx*dx+dy*dy+dz*dz);dx/=l;dy/=l;dz/=l;
   double sky[3]={night?12+30*fmax(0,1-dy*3):120+100*fmax(0,1-dy*2.2),night?16+28*fmax(0,1-dy*3):167+60*fmax(0,1-dy*2.2),night?36+30*fmax(0,1-dy*3):255-8*fmax(0,1-dy*2.2)};
   double col[3]={0,0,0},T=1;int X=floor(ex),Y=floor(ey),Z=floor(ez);int sx=dx>0?1:-1,sy=dy>0?1:-1,sz=dz>0?1:-1;double tx=dx?((dx>0?X+1-ex:ex-X)/fabs(dx)):1e9,ty=dy?((dy>0?Y+1-ey:ey-Y)/fabs(dy)):1e9,tz=dz?((dz>0?Z+1-ez:ez-Z)/fabs(dz)):1e9,ax=1/fabs(dx),ay=1/fabs(dy),az=1/fabs(dz),t=0;int face=1,last=-1;
   while(t<maxd&&T>.03){if(tx<ty&&tx<tz){t=tx;tx+=ax;X+=sx;face=0;}else if(ty<tz){t=ty;ty+=ay;Y+=sy;face=1;}else{t=tz;tz+=az;Z+=sz;face=2;}
    if((Y>MY+HY&&dy>0))break;int b=get(X,Y,Z);if(!b){last=0;continue;}bool gls=(b>=B_GLASS&&b<=B_GREEN_STAINED_GLASS)||b==B_WATER;if(gls&&b==last)continue;last=b;
    double hx=ex+dx*t,hy=ey+dy*t,hz=ez+dz*t;int a_,b_;auto F=[](double q){double w=q-floor(q);return min(15,(int)(w*16));};if(face==0){a_=F(hz);b_=15-F(hy);}else if(face==1){a_=F(hx);b_=F(hz);}else{a_=F(hx);b_=15-F(hy);}
    u8*p=TX[b][face==1&&dy<0?1:0][b_][a_];double al=p[3]/255.;bool lv=b>=B_OAK_LEAVES&&b<=B_SPRUCE_LEAVES;if(lv)al=al>.1?1:0;if(b==B_WATER)al=.75;if(gls&&b!=B_WATER&&al<.35)al=.35;if(al<.02)continue;
    double sh=face==1?(dy<0?1:.5):(face==0?.62:.82);
    if(!night&&sh>.55&&t<900){double qx=hx-dx*1e-3,qy=hy-dy*1e-3,qz=hz-dz*1e-3;int k;bool S=false;double px=qx,py=qy,pz=qz;for(k=0;k<420;k++){px+=lx*.8;py+=ly*.8;pz+=lz*.8;if(py>MY+HY)break;int bb=get(floor(px),floor(py),floor(pz));if(bb&&!(bb>=B_GLASS&&bb<=B_GREEN_STAINED_GLASS)&&bb!=B_SHORT_GRASS){S=true;break;}}if(S)sh*=.62;}
    bool em=b==B_OCHRE_FROGLIGHT||b==B_VERDANT_FROGLIGHT||b==B_LANTERN||b==B_PEARLESCENT_FROGLIGHT||b==B_GLOWSTONE||b==B_SHROOMLIGHT||b==B_SEA_LANTERN;if(night){if(em)sh=1.5;else{double g=0;static const int OX[]={1,-1,0,0,0,0},OZ[]={0,0,1,-1,0,0},OY[]={0,0,0,0,1,-1};if(t<500)for(int dd=1;dd<=4;dd++)for(int k=0;k<6;k++){int bb=get(X+OX[k]*dd,Y+OY[k]*dd,Z+OZ[k]*dd);if(bb==B_OCHRE_FROGLIGHT||bb==B_LANTERN||bb==B_PEARLESCENT_FROGLIGHT||bb==B_VERDANT_FROGLIGHT||bb==B_GLOWSTONE||bb==B_SHROOMLIGHT||bb==B_SEA_LANTERN)g=fmax(g,1-dd*.18);}sh*=.13+g*.9;}}
    double fg=1-exp(-t/(maxd*.55));fg*=fg;for(int k=0;k<3;k++)col[k]+=T*al*((p[k]*sh)*(1-fg)+sky[k]*fg);T*=1-al;}
   for(int k=0;k<3;k++)I[((size_t)r*IW+q)*3+k]=min(255.,col[k]+T*sky[k]);}}};
 vector<thread>t;for(int i=0;i<2;i++)t.emplace_back(job);for(auto&x:t)x.join();f=fopen(a[1],"wb");fprintf(f,"P6 %d %d 255\n",IW,IH);fwrite(I.data(),1,I.size(),f);fclose(f);}
