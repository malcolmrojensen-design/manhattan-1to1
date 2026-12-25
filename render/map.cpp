#define main gen_main
#include "../src/gen.cpp"
#undef main
#include <atomic>
static u8 TX[121][2][16][16][4];static float C[121][2][3];static vector<short>TOP;static short MXT[H/32+20][W/32];
static inline int tp(int x,int z){return x<0||z<0||x>=W||z>=H?62:TOP[(size_t)z*W+x];}
int main(int c,char**a){string d="./";size_t N=(size_t)W*H;BID.open(d+"f_bid.npy",128,N);ROOF.open(d+"f_roof.npy",128,N);GY.open(d+"f_gy.npy",128,N);SF.open(d+"f_surf.npy",128,N);DK.open(d+"f_deck.npy",128,N);DS.open(d+"f_ds.npy",128,N);PIL.open(d+"f_pil.npy",128,N);
 struct stat s;stat("style.bin",&s);STY.open(d+"style.bin",0,s.st_size);stat("props.bin",&s);nP=s.st_size/20;PROP.open(d+"props.bin",0,nP);stat("vox.bin",&s);nV=s.st_size/16;VOX.open(d+"vox.bin",0,nV);
 FILE*f=fopen("tex.bin","rb");fread(TX,1,sizeof TX,f);fclose(f);
 for(int b=0;b<121;b++)for(int k=0;k<2;k++){double q[4]={0};for(int i=0;i<256;i++){u8*p=TX[b][k][i/16][i%16];for(int j=0;j<3;j++)q[j]+=p[j]*(double)p[3];q[3]+=p[3];}
  bool g=b>=B_GLASS&&b<=B_GREEN_STAINED_GLASS;double m=g?.62:1;double in[3]={72,92,118};for(int j=0;j<3;j++)C[b][k][j]=(q[3]>0?q[j]/q[3]:0)*m+in[j]*(1-m);}
 const float k=.5f;int EX=290;int OH=H+EX;auto skip=[](int b){return b==0||(b>=B_SHORT_GRASS&&b<=B_OXEYE_DAISY)||b==B_RAIL;};
 TOP.assign(N,62);atomic<int>J{0};int RX0=X0/512,RZ0=Z0/512,NX=W/512,NZ=H/512;
 f=fopen("top.bin","rb");if(f&&fread(TOP.data(),2,N,f)==N){fclose(f);}else{if(f)fclose(f);vector<thread>t;for(int i=0;i<2;i++)t.emplace_back([&]{Reg R;R.v.resize((size_t)HY*512*512);while(true){int j=J++;if(j>=NX*NZ)break;int ix=j%NX,iz=j/NX;R.rx=RX0+ix;R.rz=RZ0+iz;fill(R.v.begin(),R.v.end(),0);build(R);
   vector<short>h(512*512,0);int left=512*512;for(int y=MY+HY-1;y>=MY&&left;y--){u8*p=&R.v[(size_t)(y-MY)*512*512];for(int i=0;i<512*512;i++)if(!h[i]&&!skip(p[i])){h[i]=y;left--;}}
   for(int z=0;z<512;z++)memcpy(&TOP[(size_t)(iz*512+z)*W+ix*512],&h[z*512],1024);}});for(auto&x:t)x.join();f=fopen("top.bin","wb");fwrite(TOP.data(),2,N,f);fclose(f);}
 fprintf(stderr,"hojdkarta klar\n");for(int z=0;z<H/32+20;z++)for(int x=0;x<W/32;x++){short m=62;if(z<H/32)for(int j=0;j<32;j++)for(int i=0;i<32;i++)m=max(m,TOP[(size_t)(z*32+j)*W+x*32+i]);MXT[z][x]=m;}
 vector<u8>I((size_t)W*OH*3);int cx0=c>2?atoi(a[2]):0,cx1=c>3?atoi(a[3]):NX,rz0=c>4?atoi(a[4]):0,rz1=c>5?atoi(a[5]):NZ;J=cx0;
 auto job=[&]{Reg*A=new Reg,*B=new Reg;A->v.resize((size_t)HY*512*512);B->v.resize(A->v.size());auto ld=[&](Reg*R,int ix,int iz){R->rx=RX0+ix;R->rz=RZ0+iz;fill(R->v.begin(),R->v.end(),0);if(iz>=0&&iz<NZ)build(*R);};
  while(true){int ix=J++;if(ix>=cx1)break;ld(B,ix,rz1);
   for(int iz=rz1-1;iz>=rz0-1;iz--){swap(A,B);ld(B,ix,iz);/*B = norra, A = sodra*/
    auto get=[&](int x,int y,int z)->int{if(z<0||z>=H)return y<=62?B_WATER:0;return (z>=(iz+1)*512?A:B)->at(x,y,z&511);};
    int v0=max(iz*512,-EX),v1=iz*512+512;for(int v=v0;v<v1;v++)for(int x=0;x<512;x++){int gx=ix*512+x;float col[3]={0,0,0};
     int mm=62;for(int q=max(v,0)>>5;q<=max(v+EX,0)>>5&&q<H/32+20;q++)mm=max(mm,(int)MXT[q][gx>>5]);
     for(int ss=0;ss<2;ss++){float vf=v+.25f+.5f*ss;int hb=0,hf=0,hx=gx,hy=0,hz=0;for(int y=mm;y>=MY;y--){float zl=vf+k*(y-62);int z1=(int)floorf(zl+k),z2=(int)floorf(zl);if(y>tp(gx,z1)&&y>tp(gx,z2))continue;int b=get(x,y,z1);if(!skip(b)){hb=b;hf=1;hy=y;hz=z1;break;}if(z2!=z1){b=get(x,y,z2);if(!skip(b)){hb=b;hf=0;hy=y;hz=z2;break;}}}
      float r[3];for(int j=0;j<3;j++)r[j]=C[hb][hf][j];u32 q=hs(gx,hz*131+hy,7);float n=((q&255)/255.f-.5f);bool lv=hb>=B_OAK_LEAVES&&hb<=B_SPRUCE_LEAVES;
      if(hb==B_WATER){r[0]=46;r[1]=92;r[2]=146;n*=.05f;}else n*=lv?.34f:.09f;float sh=(hf?1.02f:.80f)*(1+n);if(hf&&hb!=B_WATER){int e=0;for(int j=0;j<4;j++){static const int ox[]={1,-1,0,0},oz[]={0,0,1,-1};if(tp(hx+ox[j],hz+oz[j])>hy+2)e++;}sh*=1-.07f*e;}
      bool S=false;float px=hx+.5f,pz=hz+(hf?.5f:1.3f),py=hy+(hf?1.f:.5f);for(int i=0;i<620;i++){px-=.80f;pz+=.60f;py+=1.55f;if(py>620)break;int Xq=(int)px,Zq=(int)pz;if(Xq<0||Zq>=H||Zq<0)break;if((i&15)==0){int m=0;for(int g=0;g<=1;g++)for(int w=0;w<=1;w++)m=max(m,(int)MXT[min((Zq>>5)+g,H/32-1)][max((Xq>>5)-w,0)]);if(py>m){px-=.80f*15;pz+=.60f*15;py+=1.55f*15;i+=15;continue;}}if(tp(Xq,Zq)>=py){S=true;break;}}
      if(S){r[0]*=.55f;r[1]*=.60f;r[2]*=.70f;}for(int j=0;j<3;j++)col[j]+=r[j]*sh*.5f;}
     u8*o=&I[((size_t)(v+EX)*W+gx)*3];for(int j=0;j<3;j++)o[j]=(u8)min(255.f,max(0.f,col[j]*1.06f));}}
   fprintf(stderr,"kolumn %d\n",ix);}};
 vector<thread>t;for(int i=0;i<2;i++)t.emplace_back(job);for(auto&x:t)x.join();f=fopen(a[1],"wb");fwrite(I.data(),1,I.size(),f);fclose(f);printf("%d %d\n",W,OH);}
