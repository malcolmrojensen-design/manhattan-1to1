#define main gen_main
#include "../src/gen.cpp"
#undef main
#include <atomic>
#include <sys/mman.h>
static const int BX=W/8,BZ=H/8,BY=HY/8;
int main(){string d="./";size_t N=(size_t)W*H;BID.open(d+"f_bid.npy",128,N);ROOF.open(d+"f_roof.npy",128,N);GY.open(d+"f_gy.npy",128,N);SF.open(d+"f_surf.npy",128,N);DK.open(d+"f_deck.npy",128,N);DS.open(d+"f_ds.npy",128,N);PIL.open(d+"f_pil.npy",128,N);
 struct stat s;stat("style.bin",&s);STY.open(d+"style.bin",0,s.st_size);stat("props.bin",&s);nP=s.st_size/20;PROP.open(d+"props.bin",0,nP);stat("vox.bin",&s);nV=s.st_size/16;VOX.open(d+"vox.bin",0,nV);
 size_t NI=(size_t)BX*BZ*BY;vector<u32>IDX(NI,0);vector<float>L((size_t)BX*BZ*BY/1,0.f);
 const size_t HS=1u<<25;vector<u32>HT(HS,0);FILE*fp=fopen("bricks.bin","wb");vector<uint64_t>HV;HV.reserve(12000000);u32 nb=0;mutex mu;atomic<int>J{0};int NX=W/512,NZ=H/512;
 auto job=[&]{Reg R;R.v.resize((size_t)HY*512*512);vector<u8>buf;while(true){int j=J++;if(j>=NX*NZ)break;int ix=j%NX,iz=j/NX;R.rx=X0/512+ix;R.rz=Z0/512+iz;fill(R.v.begin(),R.v.end(),0);build(R);
  for(auto&q:R.v)if((q>=B_SHORT_GRASS&&q<=B_OXEYE_DAISY)||q==B_RAIL)q=0;
  vector<pair<u32,u32>>loc;vector<uint64_t>hh;buf.clear();
  for(int by=0;by<BY;by++)for(int bz=0;bz<64;bz++)for(int bx=0;bx<64;bx++){u8 t[512];bool un=true;for(int y=0;y<8;y++)for(int z=0;z<8;z++)memcpy(t+(y*8+z)*8,&R.v[((size_t)(by*8+y)*512+bz*8+z)*512+bx*8],8);uint64_t w0;memcpy(&w0,t,8);if(w0!=t[0]*0x0101010101010101ull)un=false;else for(int i=8;i<512;i+=8){uint64_t w;memcpy(&w,t+i,8);if(w!=w0){un=false;break;}}
   size_t id=((size_t)by*BZ+iz*64+bz)*BX+ix*64+bx;if(un){IDX[id]=t[0];continue;}
   int lm=0;for(int i=0;i<512;i++)lm+=t[i]==B_LANTERN?6:(t[i]==B_GLOWSTONE||t[i]==B_SHROOMLIGHT||t[i]==B_SEA_LANTERN||t[i]==B_PEARLESCENT_FROGLIGHT||t[i]==B_VERDANT_FROGLIGHT)?1:0;L[id]=min(lm,40);
   uint64_t h=1469598103934665603ull;for(int i=0;i<512;i+=8){uint64_t w;memcpy(&w,t+i,8);h=(h^w)*0x9E3779B97F4A7C15ull;h^=h>>29;}if(!h)h=1;hh.push_back(h);loc.push_back({(u32)(id&0xffffffff),0});buf.insert(buf.end(),t,t+512);}
  lock_guard<mutex>g(mu);for(size_t i=0;i<loc.size();i++){size_t k=hh[i]&(HS-1);while(HT[k]&&HV[HT[k]-1]!=hh[i])k=(k+1)&(HS-1);if(!HT[k]){fwrite(&buf[i*512],1,512,fp);HV.push_back(hh[i]);HT[k]=++nb;}IDX[loc[i].first]=HT[k]+255;}
  if(j%60==0)fprintf(stderr,"%d %u\n",j,nb);}};
 vector<thread>t;for(int i=0;i<2;i++)t.emplace_back(job);for(auto&x:t)x.join();fclose(fp);fp=fopen("idx.bin","wb");fwrite(IDX.data(),4,NI,fp);fclose(fp);
 // sprid ljus
 for(int p=0;p<3;p++){vector<float>M(L);for(int y=1;y<BY-1;y++)for(int z=1;z<BZ-1;z++)for(int x=1;x<BX-1;x++){size_t i=((size_t)y*BZ+z)*BX+x;L[i]=M[i]*.4f+.1f*(M[i-1]+M[i+1]+M[i-BX]+M[i+BX]+M[i-(size_t)BX*BZ]+M[i+(size_t)BX*BZ]);}}
 vector<u8>Q(NI);for(size_t i=0;i<NI;i++)Q[i]=min(255.f,sqrtf(L[i])*50);fp=fopen("lightg.bin","wb");fwrite(Q.data(),1,NI,fp);fclose(fp);fprintf(stderr,"tegel %u\n",nb);}
