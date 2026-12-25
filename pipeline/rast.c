// gcc -O3 -march=native -shared -fPIC rast.c -o rast.so -lm
#include <stdint.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct{int64_t X0,Z0,W,H;}G;
static int cmpd(const void*a,const void*b){double x=*(double*)a,y=*(double*)b;return x<y?-1:x>y;}
// fyll polygon (flera ringar, even-odd) och anropa per span
#define SPANS(BODY) \
 double zmin=1e18,zmax=-1e18;for(int64_t i=0;i<n;i++){if(z[i]<zmin)zmin=z[i];if(z[i]>zmax)zmax=z[i];}\
 int64_t r0=(int64_t)ceil(zmin-Z0-.5),r1=(int64_t)floor(zmax-Z0-.5);if(r0<0)r0=0;if(r1>=H)r1=H-1;\
 double*xs=malloc(sizeof(double)*(n+4));\
 for(int64_t r=r0;r<=r1;r++){double cy=r+.5+Z0;int k=0;\
  for(int q=0;q<nr;q++){int64_t a=ro[q],b=ro[q+1];for(int64_t i=a;i<b;i++){int64_t j=i+1<b?i+1:a;double za=z[i],zb=z[j];\
   if((za<=cy)!=(zb<=cy))xs[k++]=x[i]+(cy-za)/(zb-za)*(x[j]-x[i]);}}\
  qsort(xs,k,sizeof(double),cmpd);\
  for(int i=0;i+1<k;i+=2){int64_t c0=(int64_t)ceil(xs[i]-X0-.5),c1=(int64_t)ceil(xs[i+1]-X0-.5)-1;if(c0<0)c0=0;if(c1>=W)c1=W-1;\
   for(int64_t c=c0;c<=c1;c++){int64_t p=r*W+c;BODY}}}free(xs);
void fill_i32(int32_t*g,int64_t W,int64_t H,double X0,double Z0,const double*x,const double*z,int64_t n,const int64_t*ro,int nr,int32_t v,int onlyzero){
 SPANS(if(!onlyzero||!g[p])g[p]=v;)}
void fill_u8(uint8_t*g,int64_t W,int64_t H,double X0,double Z0,const double*x,const double*z,int64_t n,const int64_t*ro,int nr,uint8_t v,const uint8_t*allow){
 SPANS(if(!allow||allow[g[p]])g[p]=v;)}
// alla ytor: topp = max, botten = min. y som plan
void surfaces(uint16_t*top,uint16_t*bot,int64_t W,int64_t H,double X0,double Z0,const double*X,const double*Z,const double*Y,const int64_t*off,int64_t nring){
 for(int64_t t=0;t<nring;t++){int64_t a=off[t],n=off[t+1]-a;if(n<3)continue;const double*x=X+a,*z=Z+a,*y=Y+a;
  double nx=0,ny=0,nz=0,mx=0,my=0,mz=0;for(int64_t i=0;i<n;i++){int64_t j=(i+1)%n;
   nx+=(y[i]-y[j])*(z[i]+z[j]);ny+=(z[i]-z[j])*(x[i]+x[j]-2*x[0]);nz+=(x[i]-x[j])*(y[i]+y[j]);mx+=x[i];my+=y[i];mz+=z[i];}
  // Newell mot lokalt origo for precision
  nx=ny=nz=0;double ox=x[0],oy=y[0],oz=z[0];for(int64_t i=0;i<n;i++){int64_t j=(i+1)%n;double xi=x[i]-ox,yi=y[i]-oy,zi=z[i]-oz,xj=x[j]-ox,yj=y[j]-oy,zj=z[j]-oz;
   nx+=(yi-yj)*(zi+zj);ny+=(zi-zj)*(xi+xj);nz+=(xi-xj)*(yi+yj);}
  double L=sqrt(nx*nx+ny*ny+nz*nz);if(L<.5||fabs(ny)/L<.08)continue;mx/=n;my/=n;mz/=n;
  double lo=1e9,hi=-1e9;for(int64_t i=0;i<n;i++){if(y[i]<lo)lo=y[i];if(y[i]>hi)hi=y[i];}
  int64_t ro[2]={0,n};int nr=1;
  SPANS(double v=my-(nx*(c+.5+X0-mx)+nz*(r+.5+Z0-mz))/ny;if(v<lo)v=lo;if(v>hi)v=hi;int q=(int)lrint((v+100)*10);if(q>top[p])top[p]=q;if(q<bot[p])bot[p]=q;)
 }}
// tjock linje, med varde och prioritet (skriver om pr>=prio)
void line_u8(uint8_t*g,uint8_t*pr,int64_t W,int64_t H,double X0,double Z0,const double*x,const double*z,int64_t n,double hw,uint8_t v,uint8_t prio,const uint8_t*allow){
 for(int64_t i=0;i+1<n;i++){double ax=x[i]-X0,az=z[i]-Z0,bx=x[i+1]-X0,bz=z[i+1]-Z0,dx=bx-ax,dz=bz-az,l2=dx*dx+dz*dz;
  int64_t r0=floor(fmin(az,bz)-hw-1),r1=ceil(fmax(az,bz)+hw+1),c0=floor(fmin(ax,bx)-hw-1),c1=ceil(fmax(ax,bx)+hw+1);
  if(r0<0)r0=0;if(c0<0)c0=0;if(r1>=H)r1=H-1;if(c1>=W)c1=W-1;
  for(int64_t r=r0;r<=r1;r++)for(int64_t c=c0;c<=c1;c++){double px=c+.5-ax,pz=r+.5-az,t=l2>0?(px*dx+pz*dz)/l2:0;if(t<0)t=0;if(t>1)t=1;double ex=px-t*dx,ez=pz-t*dz;
   if(ex*ex+ez*ez<=hw*hw){int64_t p=r*W+c;if(pr[p]<=prio&&(!allow||allow[g[p]])){g[p]=v;pr[p]=prio;}}}}}
void deck_line(uint16_t*dk,uint8_t*ds,int64_t W,int64_t H,double X0,double Z0,const double*x,const double*z,const double*y,int64_t n,double hw,int v){
 for(int64_t i=0;i+1<n;i++){double ax=x[i]-X0,az=z[i]-Z0,bx=x[i+1]-X0,bz=z[i+1]-Z0,dx=bx-ax,dz=bz-az,l2=dx*dx+dz*dz;
  int64_t r0=floor(fmin(az,bz)-hw-1),r1=ceil(fmax(az,bz)+hw+1),c0=floor(fmin(ax,bx)-hw-1),c1=ceil(fmax(ax,bx)+hw+1);
  if(r0<0)r0=0;if(c0<0)c0=0;if(r1>=H)r1=H-1;if(c1>=W)c1=W-1;
  for(int64_t r=r0;r<=r1;r++)for(int64_t c=c0;c<=c1;c++){double px=c+.5-ax,pz=r+.5-az,t=l2>0?(px*dx+pz*dz)/l2:0;if(t<0)t=0;if(t>1)t=1;double ex=px-t*dx,ez=pz-t*dz;
   if(ex*ex+ez*ez<=hw*hw){int64_t p=r*W+c;int q=lrint(y[i]+t*(y[i+1]-y[i]));if(q>dk[p]){dk[p]=q;ds[p]=v;}}}}}
