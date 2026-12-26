// XPBD small-step cloth with body SDF collision and light self collision
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef double D;
typedef struct{const float*g;int nx,ny,nz;D ox,oy,oz,h;}S;
static D samp(const S*s,D x,D y,D z,D*n){
  D fx=(x-s->ox)/s->h,fy=(y-s->oy)/s->h,fz=(z-s->oz)/s->h;
  if(fx<1||fy<1||fz<1||fx>=s->nx-2||fy>=s->ny-2||fz>=s->nz-2)return 1;
  int i=fx,j=fy,k=fz;D a=fx-i,b=fy-j,c=fz-k;
  #define Q(I,J,K) s->g[((I)*s->ny+(J))*s->nz+(K)]
  D c000=Q(i,j,k),c100=Q(i+1,j,k),c010=Q(i,j+1,k),c110=Q(i+1,j+1,k),c001=Q(i,j,k+1),c101=Q(i+1,j,k+1),c011=Q(i,j+1,k+1),c111=Q(i+1,j+1,k+1);
  D x00=c000+(c100-c000)*a,x10=c010+(c110-c010)*a,x01=c001+(c101-c001)*a,x11=c011+(c111-c011)*a;
  D y0=x00+(x10-x00)*b,y1=x01+(x11-x01)*b;
  if(n){n[2]=y1-y0;n[1]=((x10-x00)*(1-c)+(x11-x01)*c);
    n[0]=((c100-c000)*(1-b)+(c110-c010)*b)*(1-c)+((c101-c001)*(1-b)+(c111-c011)*b)*c;
    D l=sqrt(n[0]*n[0]+n[1]*n[1]+n[2]*n[2])+1e-9;n[0]/=l;n[1]/=l;n[2]/=l;}
  return y0+(y1-y0)*c;
}
void sim(int N,D*x,const D*rest,int E,const int*e,const D*el,int B,const int*b,const D*bl,
  const D*pin,const D*tgt,const D*side,const D*grav,const float*g,const int*gn,const D*go,D gh,
  int frames,int sub,D cs,D cb,D thick,D mu,D selfr,D damp){
  S s={g,gn[0],gn[1],gn[2],go[0],go[1],go[2],gh};
  D*p=malloc(sizeof(D)*3*N),*v=calloc(3*N,sizeof(D));D dt=1.0/60/sub,i2=1/(dt*dt);D as=cs*i2,ab=cb*i2;
  int HS=1<<16;int*head=malloc(sizeof(int)*HS),*nx=malloc(sizeof(int)*N);int*pa=malloc(sizeof(int)*2*N*24);int np=0;
  for(int f=0;f<frames;f++){
    if(selfr>0){ // rebuild candidate pairs
      memset(head,-1,sizeof(int)*HS);D c=selfr*1.6;np=0;
      #define HH(a,b,c) (((a)*73856093u^(b)*19349663u^(c)*83492791u)&(HS-1))
      for(int i=0;i<N;i++){unsigned h=HH((unsigned)(int)floor(x[3*i]/c),(unsigned)(int)floor(x[3*i+1]/c),(unsigned)(int)floor(x[3*i+2]/c));nx[i]=head[h];head[h]=i;}
      for(int i=0;i<N;i++){int X=floor(x[3*i]/c),Y=floor(x[3*i+1]/c),Z=floor(x[3*i+2]/c);int cnt=0;
        for(int a=-1;a<2;a++)for(int bb=-1;bb<2;bb++)for(int d=-1;d<2;d++)for(int j=head[HH((unsigned)(X+a),(unsigned)(Y+bb),(unsigned)(Z+d))];j>=0;j=nx[j])if(j>i&&cnt<24){
          D dx=x[3*i]-x[3*j],dy=x[3*i+1]-x[3*j+1],dz=x[3*i+2]-x[3*j+2];if(dx*dx+dy*dy+dz*dz>c*c)continue;
          dx=rest[3*i]-rest[3*j];dy=rest[3*i+1]-rest[3*j+1];dz=rest[3*i+2]-rest[3*j+2];if(dx*dx+dy*dy+dz*dz<9*selfr*selfr)continue;
          int dup=0;for(int q=np-cnt;q<np;q++)if(pa[2*q+1]==j)dup=1;if(dup)continue;
          pa[2*np]=i;pa[2*np+1]=j;np++;cnt++;}}
    }
    D ramp=f<10?f/10.0:1;
    for(int t=0;t<sub;t++){
      for(int i=0;i<N;i++){for(int k=0;k<3;k++){v[3*i+k]*=damp;}v[3*i+1]-=9.81*grav[i]*dt*ramp;for(int k=0;k<3;k++){p[3*i+k]=x[3*i+k];x[3*i+k]+=v[3*i+k]*dt;}}
      for(int q=0;q<E;q++){int i=e[2*q],j=e[2*q+1];D dx=x[3*i]-x[3*j],dy=x[3*i+1]-x[3*j+1],dz=x[3*i+2]-x[3*j+2];D l=sqrt(dx*dx+dy*dy+dz*dz)+1e-12;D c=(l-el[q]);D a=c>0?as:as*3;D lam=-c/(2+a)/l;
        x[3*i]+=dx*lam;x[3*i+1]+=dy*lam;x[3*i+2]+=dz*lam;x[3*j]-=dx*lam;x[3*j+1]-=dy*lam;x[3*j+2]-=dz*lam;}
      for(int q=0;q<B;q++){int i=b[2*q],j=b[2*q+1];D dx=x[3*i]-x[3*j],dy=x[3*i+1]-x[3*j+1],dz=x[3*i+2]-x[3*j+2];D l=sqrt(dx*dx+dy*dy+dz*dz)+1e-12;D c=l-bl[q];if(c>0)continue;D lam=-c/(2+ab)/l;
        x[3*i]+=dx*lam;x[3*i+1]+=dy*lam;x[3*i+2]+=dz*lam;x[3*j]-=dx*lam;x[3*j+1]-=dy*lam;x[3*j+2]-=dz*lam;}
      if(t%4==0)for(int q=0;q<np;q++){int i=pa[2*q],j=pa[2*q+1];D dx=x[3*i]-x[3*j],dy=x[3*i+1]-x[3*j+1],dz=x[3*i+2]-x[3*j+2];D l2=dx*dx+dy*dy+dz*dz;if(l2>=selfr*selfr||l2<1e-12)continue;D l=sqrt(l2);D lam=.5*(selfr-l)/l*.6;
        x[3*i]+=dx*lam;x[3*i+1]+=dy*lam;x[3*i+2]+=dz*lam;x[3*j]-=dx*lam;x[3*j+1]-=dy*lam;x[3*j+2]-=dz*lam;}
      for(int i=0;i<N;i++){D n[3];D d=samp(&s,x[3*i],x[3*i+1],x[3*i+2],n);
        if(d<thick){D m=thick-d;for(int k=0;k<3;k++)x[3*i+k]+=n[k]*m;
          D r[3],rn=0;for(int k=0;k<3;k++){r[k]=x[3*i+k]-p[3*i+k];rn+=r[k]*n[k];}D tl=0;for(int k=0;k<3;k++){r[k]-=rn*n[k];tl+=r[k]*r[k];}tl=sqrt(tl)+1e-12;D fr=mu*m/tl;if(fr>1)fr=1;for(int k=0;k<3;k++)x[3*i+k]-=r[k]*fr;}
        if(side[i]!=0&&x[3*i]*side[i]<.003)x[3*i]=.003*side[i];
        if(x[3*i+1]<.004)x[3*i+1]=.004;
        if(pin[i]>0)for(int k=0;k<3;k++)x[3*i+k]+=(tgt[3*i+k]-x[3*i+k])*pin[i];
        for(int k=0;k<3;k++)v[3*i+k]=(x[3*i+k]-p[3*i+k])/dt;}
    }}
  free(p);free(v);free(head);free(nx);free(pa);
}
