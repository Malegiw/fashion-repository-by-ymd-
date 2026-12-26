#include <math.h>
void rs(int nt,const float*P,int W,int H,int*id,float*bc,float*zb){ // P: nt*3*(x,y,z) px, z besar = dekat
 for(int t=0;t<nt;t++){const float*p=P+9*t;float x0=p[0],y0=p[1],x1=p[3],y1=p[4],x2=p[6],y2=p[7],A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(A)<1e-9f)continue;
 int ax=floorf(fminf(x0,fminf(x1,x2))-.5f),bx=ceilf(fmaxf(x0,fmaxf(x1,x2))),ay=floorf(fminf(y0,fminf(y1,y2))-.5f),by=ceilf(fmaxf(y0,fmaxf(y1,y2)));if(ax<0)ax=0;if(ay<0)ay=0;if(bx>=W)bx=W-1;if(by>=H)by=H-1;
 for(int y=ay;y<=by;y++)for(int x=ax;x<=bx;x++){float X=x+.5f,Y=y+.5f,b=((X-x0)*(y2-y0)-(x2-x0)*(Y-y0))/A,c=((x1-x0)*(Y-y0)-(X-x0)*(y1-y0))/A,a=1-b-c;if(a<-1e-4f||b<-1e-4f||c<-1e-4f)continue;float z=a*p[2]+b*p[5]+c*p[8];int i=y*W+x;if(id[i]<0||z>zb[i]){id[i]=t;zb[i]=z;bc[2*i]=b;bc[2*i+1]=c;}}}}
