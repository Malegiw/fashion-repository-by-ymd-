#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float F;
// quasi-static PBD: X posisi, X0 dasar, N normal, lo/hi batas offset normal
void relax(int n,F*X,const F*X0,const F*N,const F*lo,const F*hi,int m,const int*e,const F*L,int b,const int*be,const F*bL,int it,F ks,F kb,F ka,F kt){
 for(int t=0;t<it;t++){
  for(int q=0;q<m;q++){int i=t&1?m-1-q:q;int a=3*e[2*i],c=3*e[2*i+1];F dx=X[c]-X[a],dy=X[c+1]-X[a+1],dz=X[c+2]-X[a+2],l=sqrtf(dx*dx+dy*dy+dz*dz)+1e-9f,f=.5f*ks*(l-L[i])/l;X[a]+=dx*f;X[a+1]+=dy*f;X[a+2]+=dz*f;X[c]-=dx*f;X[c+1]-=dy*f;X[c+2]-=dz*f;}
  for(int i=0;i<b;i++){int a=3*be[2*i],c=3*be[2*i+1];F dx=X[c]-X[a],dy=X[c+1]-X[a+1],dz=X[c+2]-X[a+2],l=sqrtf(dx*dx+dy*dy+dz*dz)+1e-9f,f=.5f*kb*(l-bL[i])/l;X[a]+=dx*f;X[a+1]+=dy*f;X[a+2]+=dz*f;X[c]-=dx*f;X[c+1]-=dy*f;X[c+2]-=dz*f;}
  for(int i=0;i<n;i++){F*x=X+3*i;const F*o=X0+3*i,*r=N+3*i;F d=(x[0]-o[0])*r[0]+(x[1]-o[1])*r[1]+(x[2]-o[2])*r[2];F tx=x[0]-o[0]-d*r[0],ty=x[1]-o[1]-d*r[1],tz=x[2]-o[2]-d*r[2];F k=1-kt;d*=1-ka;if(d<lo[i])d=lo[i];if(d>hi[i])d=hi[i];x[0]=o[0]+tx*k+d*r[0];x[1]=o[1]+ty*k+d*r[1];x[2]=o[2]+tz*k+d*r[2];}
 }}
void raster(int f,const F*uv,const F*val,int W,int H,F*out,unsigned char*ms){ // uv px per corner, val 2 per corner
 for(int t=0;t<f;t++){const F*u=uv+6*t,*v=val+6*t;F x0=u[0],y0=u[1],x1=u[2],y1=u[3],x2=u[4],y2=u[5];F A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(A)<1e-9f)continue;
  int ax=(int)floorf(fminf(x0,fminf(x1,x2))-.5f),bx=(int)ceilf(fmaxf(x0,fmaxf(x1,x2))),ay=(int)floorf(fminf(y0,fminf(y1,y2))-.5f),by=(int)ceilf(fmaxf(y0,fmaxf(y1,y2)));if(ax<0)ax=0;if(ay<0)ay=0;if(bx>=W)bx=W-1;if(by>=H)by=H-1;
  for(int y=ay;y<=by;y++)for(int x=ax;x<=bx;x++){F px=x+.5f,py=y+.5f;F b=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/A,c=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/A,a=1-b-c;if(a<-.02f||b<-.02f||c<-.02f)continue;int i=y*W+x;out[2*i]=a*v[0]+b*v[2]+c*v[4];out[2*i+1]=a*v[1]+b*v[3]+c*v[5];ms[i]=1;}}}

// haluskan offset normal: menekan gelombang pendek supaya lipatan panjang yang tumbuh
void relax2(int n,F*X,const F*X0,const F*N,const F*lo,const F*hi,int m,const int*e,const F*L,int b,const int*be,const F*bL,int it,F ks,F kb,F ka,F kt,F beta,int every){
 F*d=malloc(4*n),*s=malloc(4*n);int*c=malloc(4*n);
 for(int t=0;t<it;t+=every){relax(n,X,X0,N,lo,hi,m,e,L,b,be,bL,every,ks,kb,ka,kt);if(beta<=0)continue;
  for(int i=0;i<n;i++)d[i]=(X[3*i]-X0[3*i])*N[3*i]+(X[3*i+1]-X0[3*i+1])*N[3*i+1]+(X[3*i+2]-X0[3*i+2])*N[3*i+2];
  for(int p=0;p<2;p++){memset(s,0,4*n);memset(c,0,4*n);for(int i=0;i<m;i++){int a=e[2*i],q=e[2*i+1];s[a]+=d[q];s[q]+=d[a];c[a]++;c[q]++;}
   for(int i=0;i<n;i++)if(c[i]){F v=beta*(s[i]/c[i]-d[i]);d[i]+=v;X[3*i]+=v*N[3*i];X[3*i+1]+=v*N[3*i+1];X[3*i+2]+=v*N[3*i+2];}}}
 free(d);free(s);free(c);}
