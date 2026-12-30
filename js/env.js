// Suasana 3D di belakang model: cahaya panggang, normal map, parallax, alpha cutout, sprite, proyeksi kamera,
// pantulan cermin/lantai, dan depth of field. Suasana digambar dulu, dikaburkan sesuai jarak, lalu model digambar di atasnya
import * as T from 'three';
const V3=(x,y,z)=>new T.Vector3(x,y,z),D2R=Math.PI/180,cl=(v,a,b)=>Math.max(a,Math.min(b,v));
const tl=new T.TextureLoader(),tx=(u,srgb,rep=true)=>new Promise((ok,no)=>tl.load(u,t=>{t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.anisotropy=8;if(rep)t.wrapS=t.wrapT=T.RepeatWrapping;ok(t)},undefined,()=>no(Error('Suasana tidak termuat'))));
export const PLACES=[['studio','Studio polos'],['kamar','Kamar pas'],['catwalk','Catwalk'],['kota','Butik kota'],['foto','Foto saya']];
// cahaya tiap suasana: panel studio [lebar,tinggi,x,y,z,terang,warna], lampu utama, warna antarmuka
export const LIGHT={
 kamar:{ui:'#d8c4ac',amb:['#8f8378','#a88e74'],key:['#fff3e4',1.55,-3.4,3.6,3.2],rim:['#ffe3bd',.75,2.6,2.6,-3.2],sh:.30,ex:1.32,sat:.55,P:[[3.4,3.6,-4.2,2.3,2.6,4.6,'#f8f7ff'],[4.4,4.4,4.4,1.8,3.6,1.15,'#fff2e4'],[1.4,4,-3.8,1.9,-3,1.6,'#fff0de'],[1.6,4,3.8,2.2,-3,2.2,'#ffe2c4'],[5,4,0,5.6,.8,2.0,'#fff6ea']]},
 catwalk:{ui:'#17161b',amb:['#15151a','#1d1d24'],key:['#ffffff',2.0,-1.6,5.4,3.4],rim:['#dfe6ff',2.3,2.8,4.2,-3.4],sh:.42,ex:1,P:[[2.6,1.6,0,5.4,1.6,10,'#ffffff'],[2.6,1.2,0,5.2,-2.4,11,'#f3f5ff'],[1.1,3.4,-4.6,2.4,1.6,3.6,'#f6f8ff'],[1.1,3.4,4.6,2.4,1.6,2.6,'#eef2ff'],[.8,4,-4.4,2,-2.8,6,'#dfe8ff'],[.8,4,4.4,2,-2.8,6,'#dfe8ff'],[4,1.6,0,1.7,6,1.1,'#fff4ea']]},
 kota:{ui:'#b7a896',amb:['#8f9096','#8a7a69'],key:['#fff1dd',1.9,-3.6,4.0,3.0],rim:['#ffe6c4',1.0,3.2,2.6,-3.0],sh:.34,ex:1,P:[[6,5,-3.6,4,4.4,2.6,'#dfe8f6'],[4.4,4.4,4.6,1.8,3.4,1.5,'#f6ecdf'],[1.4,4,-4.6,1.9,-2.6,2.6,'#ffe9cd'],[1.4,4,4.6,2.1,-2.8,2.4,'#ffe6c6'],[7,6,0,5.8,.8,2.1,'#dbe6f7']]},
 foto:{ui:'#b9b4ae',amb:['#8c8c8c','#7d7a76'],key:['#fff6ea',1.7,-2.8,4.2,3.8],rim:['#f2f4ff',.8,3.4,3,-3.2],sh:.34,ex:1,P:[[4,4,-3.6,3,4.2,3.4,'#ffffff'],[4.4,4.8,4.6,1.8,3.4,1.5,'#ffffff'],[1.2,4.4,-4.8,1.9,-2.6,2.4,'#ffffff'],[1.2,4.4,4.6,2.1,-2.8,2.4,'#ffffff'],[5,4,0,5.6,.8,2.1,'#ffffff']]}};
// ---- bentuk dari berkas
async function mesh(name){const r=await fetch(`s/${name}.json`);if(!r.ok)throw Error('Suasana tidak termuat');const j=await r.json(),b=Uint8Array.from(atob(j.z),c=>c.charCodeAt(0)),B=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(),n=j.n;let o=0;const P=new Int16Array(B,o,n*3);o+=n*6;const N=new Int8Array(B,o,n*3);o+=n*3;const rest=B.slice(o),U=new Int32Array(rest,0,n*2),L=new Uint16Array(rest,n*8,n*2),I=new Uint32Array(rest.slice(n*12));
 const p=new Float32Array(n*3),q=new Float32Array(n*3),u=new Float32Array(n*2),l=new Float32Array(n*2);for(let i=0;i<n;i++){for(let c=0;c<3;c++){p[3*i+c]=P[c*n+i]/2000;q[3*i+c]=N[c*n+i]/127}for(let c=0;c<2;c++){u[2*i+c]=U[c*n+i]/1000;l[2*i+c]=L[c*n+i]/65535}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('normal',new T.BufferAttribute(q,3));g.setAttribute('uv',new T.BufferAttribute(u,2));g.setAttribute('uv1',new T.BufferAttribute(l,2));g.setIndex(new T.BufferAttribute(I,1));return{j,g}}
// ---- bahan suasana: warna x cahaya panggang, arah permukaan, parallax, kilap, pantulan. Kanal alfa menyimpan jarak untuk depth of field
const VS=`
#ifdef LM
attribute vec2 uv1;
#endif
varying vec3 vW,vN;varying vec2 vU,vL;varying float vD,vX;uniform float uWind;
#ifdef WIND
uniform float uT;
#endif
void main(){vU=uv;
#ifdef LM
vL=uv1;
#else
vL=vec2(0.);
#endif
vec3 q=position;
#ifdef WIND
{float a=uv.y;q.x+=sin(uT*1.1+position.y*3.+position.x*5.)*.010*WIND;q.z+=sin(uT*1.6+position.x*7.+position.y*4.)*.012*WIND;}
#endif
vec4 w=modelMatrix*vec4(q,1.);vW=w.xyz;vN=normalize(mat3(modelMatrix)*normal);vec4 m=viewMatrix*w;vD=-m.z;vX=m.x;gl_Position=projectionMatrix*m;}`;
const COM=`uniform vec4 uF1,uF2;uniform vec3 uTint,uL;uniform float uHide,uMx,uEx,uSat,uSide;varying vec3 vW,vN;varying vec2 vU,vL;varying float vD,vX;`; // uF1: tekstur, normal, parallax, cutout; uF2: light baking, pantulan
const FS=COM+`uniform sampler2D map,nmap,tLM,tR;uniform float uRep,uH,uGl,uSp,uNk;uniform vec3 uAvg,uSky;uniform mat4 uRM;
mat3 tb(vec3 n){vec3 a=dFdx(vW),b=dFdy(vW);vec2 s=dFdx(vU),t=dFdy(vU);vec3 q=cross(b,n),r=cross(n,a),A=q*s.x+r*t.x,B=q*s.y+r*t.y;float d=max(dot(A,A),dot(B,B)),k=d==0.?0.:inversesqrt(d);return mat3(A*k,B*k,n);}
void main(){if(vD<uHide&&vW.y>.04&&(abs(vX)<1.3||uSide>.45))discard;vec3 n=normalize(vN),V=normalize(cameraPosition-vW);if(!gl_FrontFacing)n=-n;vec2 uv=vU*uRep;vec3 c=uTint;
#ifdef MAP
 mat3 M=tb(n);
 #ifdef POM
 if(uF1.z>.5){vec3 v=vec3(dot(V,M[0]),dot(V,M[1]),max(dot(V,n),.12));vec2 st=v.xy/v.z*uH*uRep/float(POM);vec2 dx=dFdx(uv),dy=dFdy(uv);float h=1.,p=1.;vec2 u=uv;for(int i=0;i<POM;i++){float t=textureGrad(nmap,u,dx,dy).b;if(t>=h)break;p=t;u-=st;h-=1./float(POM);}float t=textureGrad(nmap,u,dx,dy).b,a=(t-h)/max(1e-4,(t-h)+(h+1./float(POM)-p));uv=u+st*clamp(a,0.,1.);}
 #endif
 vec4 tx=texture2D(map,uv);
 #ifdef CUT
 if(uF1.w>.5&&tx.a<.5)discard;
 #endif
 c=mix(uAvg,tx.rgb,uF1.x)*uTint;
#endif
 vec3 nn=n;
#ifdef NRM
 {vec2 e=(texture2D(nmap,uv).rg*2.-1.)*uNk*uF1.y;nn=normalize(n+M[0]*e.x+M[1]*e.y);}
#endif
 vec3 L=vec3(1.);
#ifdef LM
 L=pow(texture2D(tLM,vL).rgb,vec3(2.2))*uMx;L=mix(vec3(dot(L,vec3(.3,.59,.11))),L,uSat);L=mix(vec3(.62),L,uF2.x);
#endif
 vec3 li=normalize(uL);float sh=clamp(1.+1.15*(dot(nn,li)-dot(n,li)),.35,1.9);vec3 o=c*L*sh;
#ifdef EMI
 o=uTint*EMI;
#endif
 float fr=pow(1.-max(dot(nn,V),0.),5.);vec3 H=normalize(li+V);o+=L*uSp*(pow(max(dot(nn,H),0.),60.)*2.2+fr*uSky*1.4);
#ifdef REFL
 if(uF2.y>.5){vec4 q=uRM*vec4(vW,1.);vec2 r=q.xy/q.w+(nn.xz-n.xz)*.010;vec4 a=textureLod(tR,r,0.);float hd=clamp((a.a-vD)*.55,0.,5.);vec3 s=vec3(0.);float w=0.;for(int i=0;i<9;i++){float an=float(i)*2.4,ra=sqrt((float(i)+.5)/9.)*uGl*hd;vec4 e=textureLod(tR,r+vec2(cos(an)*.45,sin(an))*ra,hd*1.15);s+=min(e.rgb,vec3(4.));w+=1.;}o=o*(1.-REFL*.45)+s/w*(REFL+(1.-REFL)*pow(1.-max(dot(n,V),0.),3.)*.8);}
#endif
 if(!(dot(o,vec3(1.))<1e4))o=vec3(0.);gl_FragColor=vec4(o*uEx,vD);}`;
const MIR=COM+`uniform sampler2D tR;uniform mat4 uRM;void main(){vec3 o=vec3(.52,.54,.55);if(uF2.y>.5){vec4 q=uRM*vec4(vW,1.);o=texture2DProj(tR,q).rgb*vec3(.93,.955,.945);}vec2 e=min(vU,1.-vU)*vec2(.62,1.9);float b=smoothstep(.022,.0,min(e.x,e.y));o=o*(1.-b*.25)+b*.10;gl_FragColor=vec4(o*uEx,mix(uHide+.45,vD,.4));}`;
// proyeksi kamera: gambar dilempar dari kamera acuan ke bentuk sederhana, lalu dilihat dari kamera yang bergerak
const PRJ=COM+`uniform sampler2D map;uniform mat4 uPM;uniform vec3 uAvg;void main(){if(vD<uHide&&vW.y>.04&&(abs(vX)<1.3||uSide>.45))discard;if(uF2.z<.5){vec3 n=normalize(vN);float l=.35+.45*max(0.,dot(n,normalize(uL)))+.2*n.y;gl_FragColor=vec4(vec3(l*.75),vD);return;}vec4 q=uPM*vec4(vW,1.);vec2 u=q.xy/q.w*.5+.5;vec2 k=abs(u-.5)*2.;u=1.-abs(1.-mod(u,2.));vec3 c=mix(uAvg,texture2D(map,u).rgb,uF1.x);gl_FragColor=vec4(c*uEx*uTint,vD);}`;
// jendela butik: ruangan di baliknya dihitung per piksel (interior parallax), manekin memakai potongan transparan
const INT=COM+`uniform sampler2D map,tC;uniform vec3 uBox;uniform vec4 uCol;void main(){vec3 V=normalize(vW-cameraPosition);vec2 s=uBox.xy;float dp=uF1.z>.5?uBox.z:.02;vec3 p=vec3(vU*s,0.),d=vec3(V.x,V.y,-V.z);vec3 id=1./d,k=abs(id)*vec3(s*.5,dp*.5),m=-id*(p-vec3(s*.5,dp*.5));vec3 t=m+k;float h=min(t.x,min(t.y,t.z));vec3 q=p+d*h,o;vec2 a;
 if(h==t.z){a=q.xy/s;o=texture2D(map,vec2(a.x*.5,a.y)).rgb;}else if(h==t.x){a=vec2(q.z/dp,q.y/s.y);o=texture2D(map,vec2(.5+a.x*.25,a.y)).rgb*.8;}else{a=vec2(q.x/s.x,q.z/dp);o=d.y<0.?texture2D(map,vec2(.75+a.x*.25,a.y*.5)).rgb:texture2D(map,vec2(.75+a.x*.25,.5+a.y*.5)).rgb;}
 o*=mix(1.15,.62,q.z/max(dp,.01));
 float zc=.62;if(uF1.w>.5){float hz=zc/d.z;vec2 g=(p+d*hz).xy;for(int i=0;i<2;i++){float cx=i==0?uCol.x:uCol.y,id2=i==0?uCol.z:uCol.w;vec2 e=vec2((g.x-cx)/.92+.5,(g.y-.02)/1.94);if(e.x>0.&&e.x<1.&&e.y>0.&&e.y<1.){vec4 b=texture2D(tC,vec2((id2+e.x)/4.,e.y));if(b.a>.5)o=b.rgb*1.05;}}}
 float fr=pow(1.-abs(d.z),3.);o=o*(1.-.22*fr)+vec3(.62,.68,.74)*(.035+.35*fr)*smoothstep(.1,1.,vU.y+vU.x*.35);gl_FragColor=vec4(o*uEx*1.35,vD+.8);}`;
// papan sprite menghadap kamera: penonton, kilat kamera, daun gugur
const SVS=`attribute vec4 c,k;uniform float uT;varying vec2 vS;varying float vD,vA,vK;varying vec3 vW;uniform float uZ,uL0,uNear,uSide;
#include <common>
void main(){vec3 p=c.xyz;vec2 z=vec2(c.w*k.w,c.w);vA=1.;vec2 e=position.xy;
#ifdef FLASH
 float cy=uT*.55+k.x*37.,f=floor(cy),r=fract(sin(f*91.7+k.x*513.)*4375.5);float t=fract(cy)*9.;vK=floor(t);vA=(r<.42&&t<8.)?1.:0.;p.z=mod(p.z+uZ+uL0*.5,uL0)-uL0*.5;
#elif defined(LEAF)
 float t=uT*(.32+.22*k.y)+k.x*9.;float life=fract(t/3.2);p.y=c.y*(1.-life)+.02;p.x+=sin(t*2.1+k.x*20.)*.28+life*.9;p.z+=cos(t*1.7+k.x*11.)*.22;vK=mod(floor(t*7.+k.x*8.),8.);vA=smoothstep(0.,.06,life)*(1.-smoothstep(.95,1.,life));
#else
 float w=floor((p.z+uZ+uL0*.5)/uL0);p.z=mod(p.z+uZ+uL0*.5,uL0)-uL0*.5;vK=k.x*8.;float fr=mod(floor(uT*(2.2+k.y*2.)+k.x*17.),6.);fr=fr>3.?6.-fr:fr;vA=k.y;vK=mod(floor(k.x*8.)+w*3.,8.)+8.*fr;e.y+=.5;
#endif
 vec4 w4=modelMatrix*vec4(p,1.);vec4 m=viewMatrix*w4;vW=w4.xyz;
#ifdef CROWD
 vec3 rt=normalize(vec3(viewMatrix[0][0],0.,viewMatrix[2][0]));w4.xyz+=rt*e.x*z.x+vec3(0.,1.,0.)*e.y*z.y;m=viewMatrix*w4;
#else
 m.xy+=e*z;
#endif
 vec4 cv=viewMatrix*modelMatrix*vec4(p,1.);vD=-m.z;vS=position.xy+.5;
#ifdef CROWD
if(k.z>0.)vS.x=1.-vS.x;
#endif
gl_Position=projectionMatrix*m;
#ifndef LEAF
if(-cv.z<uNear&&(abs(cv.x)<1.5||uSide>.45))gl_Position=vec4(2.,2.,2.,1.);
#endif
}`;
const SFS=`uniform sampler2D map;uniform float uNear,uOn,uEx;varying vec2 vS;varying float vD,vA,vK;varying vec3 vW;void main(){if(uOn<.5)discard;float K=floor(vK+.5);
#ifdef CROWD
 vec2 u=vec2((mod(K,8.)+clamp(vS.x,.01,.99))/8.,1.-(floor(K/8.)+1.-clamp(vS.y,.004,.996))/4.);vec4 a=texture2D(map,u);if(a.a<.5)discard;float y=vS.y;gl_FragColor=vec4(a.rgb*mix(vec3(.05,.052,.065),vec3(.34,.35,.40),smoothstep(.40,1.,y))*.82*uEx,vD);
#else
 float row=ROW;vec4 a=texture2D(map,vec2((K+clamp(vS.x,.01,.99))/8.,(row+clamp(vS.y,.01,.99))*.5));a.a*=vA;if(a.a<.01)discard;
 #ifdef FLASH
 gl_FragColor=vec4(a.rgb*a.a*7.,0.);
 #else
 if(a.a<.5)discard;gl_FragColor=vec4(a.rgb*.85*uEx,vD);
 #endif
#endif
}`;
const QV='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
export class Env{
 constructor(st){this.st=st;this.small=st.small;this.s=new T.Scene();this.g=new T.Group();this.s.add(this.g);this.on=false;this.name='studio';this.fx={tex:1,nrm:1,plx:1,cut:1,spr:1,lm:1,shd:1,rfl:1,dof:1,prj:1};this.blur=.45;
  this.U={uF1:{value:new T.Vector4(1,1,1,1)},uF2:{value:new T.Vector4(1,1,0,0)},uL:{value:V3(-.5,.6,.6)},uHide:{value:0},uEx:{value:1},uSat:{value:1},uT:{value:0},uRM:{value:new T.Matrix4()},tR:{value:null},uWind:{value:1},uZ:{value:0},uL0:{value:4.8},uNear:{value:0},uSide:{value:0},uOn:{value:1}};
  const q=(f,u,o={})=>new T.ShaderMaterial({vertexShader:QV,fragmentShader:f,uniforms:u,depthTest:false,depthWrite:false,blending:T.NoBlending,...o});this.fs=new T.Scene();this.quad=new T.Mesh(new T.PlaneGeometry(2,2));this.quad.frustumCulled=false;this.fs.add(this.quad);this.fc=new T.Camera();
  // depth of field: lingkar kabur dihitung dari bukaan lensa dan jarak, ukuran setengah layar
  this.m1=q('varying vec2 v;uniform sampler2D t;uniform float uA,uD,uM;uniform vec2 px;void main(){vec4 s=vec4(0.);float w=0.,m=0.;for(int i=0;i<4;i++){vec4 a=texture2D(t,v+(vec2(i%2,i/2)-.5)*px);if(!(dot(a,vec4(1.))<1e5))a=vec4(0.,0.,0.,uD);float c=clamp(uA*(a.a-uD)/max(a.a,.1),-uM,uM);float k=1./(1.+max(a.r,max(a.g,a.b))*.15);s.rgb+=a.rgb*k;w+=k;m=max(m,abs(c));}gl_FragColor=vec4(s.rgb/w,m);}',{t:{value:null},uA:{value:0},uD:{value:9},uM:{value:20},px:{value:new T.Vector2()}});
  this.m2=q(`varying vec2 v;uniform sampler2D t;uniform vec2 px;uniform float uM;void main(){vec4 c=texture2D(t,v);vec3 s=c.rgb;float w=1.;float an=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*.55;for(int i=1;i<${this.small?26:52};i++){float r=sqrt(float(i)/${this.small?26:52}.)*uM,a=float(i)*2.39996+an;vec4 q=texture2D(t,v+vec2(cos(a),sin(a))*r*px);float k=min(q.a,c.a*2.+.6);k=smoothstep(r-.9,r+.9,k);s+=q.rgb*k;w+=k;}gl_FragColor=vec4(s/w,c.a);}`,{t:{value:null},uM:{value:20},px:{value:new T.Vector2()}});
  this.m4=q('varying vec2 v;uniform sampler2D t;uniform vec2 px;void main(){vec4 c=texture2D(t,v);vec3 s=c.rgb*2.;float w=2.;for(int i=0;i<8;i++){float a=float(i)*.7854;vec4 q=texture2D(t,v+vec2(cos(a),sin(a))*px*(i%2==0?1.5:2.4));float k=smoothstep(.4,2.2,min(q.a,c.a));s+=q.rgb*k;w+=k;}gl_FragColor=vec4(s/w,c.a);}',{t:{value:null},px:{value:new T.Vector2()}});
  this.m3=q(`varying vec2 v;uniform sampler2D t,b;uniform float uOn;float hh(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}void main(){vec4 a=texture2D(t,v);vec3 c=a.rgb;if(uOn>.5){vec4 q=texture2D(b,v);c=mix(c,q.rgb,smoothstep(.35,1.1,q.a));}gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
gl_FragColor.rgb+=(hh(gl_FragCoord.xy)-.5)*.012;}`,{t:{value:null},b:{value:null},uOn:{value:1}});
  this.vc=new T.PerspectiveCamera();this.cx=0;this.cy=0;this.px=[0,0];addEventListener('pointermove',e=>{this.px=[e.clientX/innerWidth*2-1,e.clientY/innerHeight*2-1];if(this.on&&e.pointerType==='mouse')st.kick()},{passive:true})}
 mat(o={}){const{fs=FS,vs=VS,u={},d={},...r}=o,U=this.U;return new T.ShaderMaterial({vertexShader:vs,fragmentShader:fs,defines:d,uniforms:{...U,uTint:{value:new T.Color('#ffffff')},uAvg:{value:new T.Color(.5,.5,.5)},uMx:{value:1},map:{value:null},nmap:{value:null},tLM:{value:null},uRep:{value:1},uH:{value:.02},uGl:{value:.01},uSp:{value:0},uNk:{value:1},uSky:{value:new T.Color(1,1,1)},uPM:{value:new T.Matrix4()},...Object.fromEntries(Object.entries(u).map(([k,v])=>[k,{value:v}]))},...r})}
 col(h){return new T.Color(h)}
 clear(){this.g.traverse(o=>{o.geometry?.dispose();for(const m of[].concat(o.material||[])){for(const k of['map','nmap','tLM','tC'])m.uniforms?.[k]?.value?.dispose?.();m.dispose()}});this.g.clear();this.mv=null;this.plane=null;this.mir=null;this.orbit=false;this.U.uL0.value=4.8}
 async set(name){const my=this.k=(this.k||0)+1,st=this.st;if(name==='studio'){this.on=false;this.name=name;this.clear();st.mood(null);return}
  const G=await this['b_'+name]();if(this.k!==my){G.g.traverse(o=>o.geometry?.dispose());return false}this.clear();this.g.add(G.g);Object.assign(this,{mv:null,plane:null,mir:null,orbit:false},G,{g:this.g});this.name=name;this.on=true;st.mood(G.light||LIGHT[name]);this.flags();st.kick();return true}
 flags(){const f=this.fx,U=this.U;U.uF1.value.set(f.tex,f.nrm,f.plx,f.cut);U.uF2.value.set(f.lm,f.rfl,f.prj,0);U.uOn.value=f.spr;this.st.kick()}
 // ---- kamar pas
 async b_kamar(){const[{j,g},lm,ky,kn,pl,li,ln,kr,krn,da]=await Promise.all([mesh('kamar'),tx('s/kamar_lm.webp',0,false),tx('s/kayu.webp',1),tx('s/kayu_n.webp'),tx('s/plester_n.webp'),tx('s/linen.webp',1),tx('s/linen_n.webp'),tx('s/karpet.webp',1),tx('s/karpet_n.webp'),tx('s/daun.webp',1,false)]);
  const b={uMx:j.mx,tLM:lm},C=h=>this.col(h),M=(h,o={})=>this.mat({d:{LM:1,...o.d},u:{...b,uTint:C(h),...o.u},side:o.side??T.FrontSide}),pw=(h,n,rep,k,o={})=>this.mat({d:{LM:1,MAP:1,NRM:1,...o.d},u:{...b,uTint:C(h),map:o.map||this.white(),nmap:n,uRep:rep,uNk:k,uAvg:C(o.avg||'#ffffff'),...o.u},side:o.side??T.FrontSide});
  const S={kayu:pw('#dcdcdc',kn,1/.96,.55,{map:ky,avg:'#b28a62',u:{uSp:.16,uSky:C('#ffe9cf')}}),dinding:pw('#e6dccd',pl,.45,.16),langit:M('#efeae2'),depan:pw('#d9cdbd',pl,.45,.16),sisi:pw('#e6dccd',pl,.45,.16),putih:M('#efeae2'),bilah:pw('#a27a56',kn,1/.96,.3,{map:ky,avg:'#cda37a',u:{uTint:C('#b5a797'),uSp:.05}}),linen:pw('#f2e8da',ln,5,.55,{map:li,avg:'#cdbfab',side:T.DoubleSide}),kuningan:M('#c29a52',{u:{uSp:.55,uSky:C('#ffe2ad')}}),beludru:M('#8a5548',{u:{uSp:.05,uSky:C('#ffb7a0')}}),rajut1:pw('#d9cbb6',krn,4,.35),rajut2:pw('#6e7a66',krn,4,.35),karpet:pw('#f5eadb',krn,1.6,1.1,{map:kr,avg:'#bfb09b',d:{POM:this.small?10:18},u:{uH:.016}}),pot:M('#ded6ca',{u:{uSp:.05}}),batang:M('#5a4632'),daun:this.mat({d:{LM:1,MAP:1,CUT:1,WIND:'.35'},u:{...b,uTint:C('#ffffff'),map:da,uAvg:C('#48693a'),uSp:.03},side:T.DoubleSide}),lampu:this.mat({d:{EMI:'5.5'},u:{uTint:C('#ffd9ad')}})};
  {const k=j.g.find(a=>a[0]==='karpet'),P=g.attributes.position,I=g.index.array,sn=new Set();if(k)for(let i=k[1];i<k[1]+k[2];i++)sn.add(I[i]);for(const v of sn)P.setY(v,P.getY(v)*.2)}const o=new T.Mesh(g,j.g.map(([n,s,c],i)=>{g.addGroup(s,c,i);return S[n]}));o.frustumCulled=false;const G=new T.Group();G.add(o);
  // cermin berdiri: diarahkan supaya punggung model terlihat dari kamera
  const mr=new T.Group(),W=.66,H=1.92,gl=new T.Mesh(new T.PlaneGeometry(W,H),this.mat({fs:MIR}));gl.position.y=H/2+.05;const fr=new T.Mesh(this.frameGeo(W,H),this.mat({u:{uTint:C('#b78f4b'),uSp:.5,uSky:C('#ffe2ad')}}));fr.position.y=H/2+.05;fr.material.uniforms.uTint.value.multiplyScalar(.75);const sd=new T.Mesh(new T.PlaneGeometry(1.15,.5),new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.SrcAlphaFactor,blendDst:T.OneMinusSrcAlphaFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor,vertexShader:'varying vec2 v;void main(){v=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 v;void main(){float r=length(v*vec2(1.,1.));gl_FragColor=vec4(.10,.06,.03,.55*pow(1.-smoothstep(0.,1.,r),1.6));}'}));sd.rotation.x=-Math.PI/2;sd.position.y=.004;mr.add(gl,fr,sd);G.add(mr);
  return{g:G,mir:mr,plane:{o:gl,w:W,h:H},light:LIGHT.kamar}}
 white(){return this.wt??=(()=>{const t=new T.DataTexture(new Uint8Array([255,255,255,255]),1,1);t.needsUpdate=true;t.dispose=()=>{};return t})()}
 frameGeo(W,H){const s=new T.Shape(),t=.026,r=(p,w,h)=>{p.moveTo(-w,-h);p.lineTo(w,-h);p.lineTo(w,h);p.lineTo(-w,h);p.closePath()};r(s,W/2+t,H/2+t);const k=new T.Path();r(k,W/2-.002,H/2-.002);s.holes.push(k);const g=new T.ExtrudeGeometry(s,{depth:.05,bevelEnabled:true,bevelSize:.004,bevelThickness:.004,bevelSegments:2});g.translate(0,0,-.038);return g}
 // ---- catwalk: aula berputar bersama kamera, lantai memantul, penonton dan kilat kamera berupa sprite
 async b_catwalk(){const[{j,g},lm,fl,fn,sp,cr]=await Promise.all([mesh('catwalk'),tx('s/catwalk_lm.webp',0,false),tx('s/lantai.webp',1),tx('s/lantai_n.webp'),tx('s/sprite.webp',1,false),tx('s/orang.webp',1,false)]),C=h=>this.col(h),b={uMx:j.mx,tLM:lm},G=new T.Group(),mvG=new T.Group(),stG=new T.Group();
  const S={lantai:this.mat({d:{LM:1,MAP:1,NRM:1,REFL:'.34'},u:{...b,uTint:C('#8d8f98'),map:fl,nmap:fn,uRep:.42,uNk:.04,uAvg:C('#85868c'),uGl:.0075}}),panggung:this.mat({d:{LM:1,MAP:1,NRM:1,REFL:'.30'},u:{...b,uTint:C('#d5d6dc'),map:fl,nmap:fn,uRep:.42,uNk:.04,uAvg:C('#85868c'),uGl:.0075}}),dinding:this.mat({d:{LM:1},u:{...b,uTint:C('#2c2c33')}}),bangku:this.mat({d:{LM:1},u:{...b,uTint:C('#d9d9de')}}),rangka:this.mat({d:{LM:1},u:{...b,uTint:C('#3a3a42'),uSp:.12}}),lampu:this.mat({d:{EMI:'6.'},u:{uTint:C('#f4f6ff')}}),garis:this.mat({d:{EMI:'3.2'},u:{uTint:C('#eaf0ff')}}),portal:this.mat({d:{EMI:'(.30+.55*smoothstep(0.,3.4,vW.y))'},u:{uTint:C('#e3e8f6')}})};
  const mk=(want,L)=>{const q=new T.BufferGeometry();for(const k in g.attributes)q.setAttribute(k,g.attributes[k]);const ix=[],ms=[],I=g.index.array;let s=0;for(const[n,a,c]of j.g)if(want(n)){for(let i=a;i<a+c;i++)ix.push(I[i]);q.addGroup(s,c,ms.length);ms.push(S[n]);s+=c}q.setIndex(ix);const m=new T.Mesh(q,ms);m.frustumCulled=false;return m},still=new Set(['dinding','portal','lantai','panggung','garis']);stG.add(mk(n=>still.has(n)));const mod=mk(n=>!still.has(n)),L=j.len;for(const k of[-2,-1,0,1,2]){const m=k?mod.clone():mod;m.position.z=k*L;mvG.add(m)}
  const n=[],rnd=(s=>()=>(s=s*16807%2147483647)/2147483647)(77);for(const sd of[-1,1])for(let r=0;r<3;r++)for(let i=0;i<Math.floor(L*5/.62);i++)n.push([sd*(1.95+r*.78+rnd()*.06),r*.26+.0,(i+.5*(r%2)+rnd()*.3)*.62-L*2.5,1.40+rnd()*.12,rnd(),rnd(),sd,.653]);
  const cd=this.sprites(n,{d:{CROWD:1},map:cr});cd.material.uniforms.uL0={value:L*5};const f=[];for(let i=0;i<34;i++){const sd=i%2?1:-1,r=i%3;f.push([sd*(2.05+r*.78),1.25+r*.26+rnd()*.25,(rnd()-.5)*L*5,.62+rnd()*.5,rnd(),rnd(),0,1])}const fs=this.sprites(f,{d:{FLASH:1,ROW:'1.'},map:sp,blend:T.AdditiveBlending});fs.material.uniforms.uL0={value:L*5};G.add(stG,mvG,cd,fs);
  return{g:G,mv:{g:mvG,L},orbit:true,plane:{floor:true},light:LIGHT.catwalk}}
 sprites(n,{d,map,blend}){const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute([-.5,-.5,0,.5,-.5,0,.5,.5,0,-.5,.5,0],3));g.setIndex([0,1,2,0,2,3]);g.setAttribute('c',new T.InstancedBufferAttribute(new Float32Array(n.flatMap(a=>a.slice(0,4))),4));g.setAttribute('k',new T.InstancedBufferAttribute(new Float32Array(n.flatMap(a=>a.slice(4,8))),4));g.instanceCount=n.length;const m=new T.Mesh(g,new T.ShaderMaterial({vertexShader:SVS,fragmentShader:SFS,defines:d,uniforms:{...this.U,map:{value:map}},side:T.DoubleSide,...(blend?{transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor}:{})}));m.frustumCulled=false;m.renderOrder=blend?5:1;return m}
 // ---- butik kota: gambar hasil render dilempar dari kamera acuan ke bentuk bangunan
 pcam(c){const k=new T.PerspectiveCamera(c.fov,c.w/c.h,.1,100);k.position.set(...c.p);k.lookAt(...c.t);k.updateMatrixWorld();k.updateProjectionMatrix();return new T.Matrix4().multiplyMatrices(k.projectionMatrix,k.matrixWorldInverse)}
 async b_kota(){const[{j,g},pl,it,cr,da,sp,bt,bn]=await Promise.all([mesh('kota'),tx('s/kota.webp',1,false),tx('s/toko.webp',1,false),tx('s/manekin.webp',1,false),tx('s/daun.webp',1,false),tx('s/sprite.webp',1,false),tx('s/batu.webp',1),tx('s/batu_n.webp')]),C=h=>this.col(h),G=new T.Group(),PM=this.pcam(j.cam),S={},P=this.mat({fs:PRJ,u:{map:pl,uPM:PM,uAvg:C('#8b7b6a')},side:T.DoubleSide});
  const ms=j.g.map(([n,s,c],i)=>{g.addGroup(s,c,i);return S[n]??=n==='daun'?this.mat({d:{MAP:1,CUT:1,WIND:'1.6'},u:{map:da,uAvg:C('#48693a'),uTint:C('#d8d3b4'),uSp:.02},side:T.DoubleSide}):n.startsWith('kaca')?this.mat({fs:INT,u:{map:it,tC:cr,uBox:V3(...j.win[n].box),uCol:new T.Vector4(...j.win[n].who)}}):P}),o=new T.Mesh(g,ms);o.frustumCulled=false;G.add(o);
  // batu trotoar di sekitar kaki: parallax occlusion supaya celahnya punya kedalaman saat didekati
  const rg=new T.RingGeometry(0,1.5,48,6);rg.rotateX(-Math.PI/2);{const p=rg.attributes.position,u=rg.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,p.getX(i)+20,-p.getZ(i)+20)}const rm=this.mat({d:{MAP:1,NRM:1,POM:this.small?10:20},u:{map:bt,nmap:bn,uRep:1/1.6,uH:.022,uNk:.9,uAvg:C('#a0978b'),uTint:C('#ffffff')},transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.SrcAlphaFactor,blendDst:T.OneMinusSrcAlphaFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor});rm.uniforms.uPl={value:pl};rm.uniforms.uPM.value=PM;rm.fragmentShader='uniform sampler2D uPl;uniform mat4 uPM;'+FS.replace('gl_FragColor=vec4(o*uEx,vD);',`vec4 q9=uPM*vec4(vW,1.);vec3 pj=textureLod(uPl,q9.xy/q9.w*.5+.5,4.5).rgb;float r9=length(vW.xz);gl_FragColor=vec4(o*pj/vec3(.33,.30,.26)*uEx,(1.-smoothstep(.55,1.45,r9))*uF1.x);`);pl.generateMipmaps=true;const ring=new T.Mesh(rg,rm);ring.position.y=.003;ring.renderOrder=2;G.add(ring);
  const rnd=(s=>()=>(s=s*16807%2147483647)/2147483647)(31),n=[];for(let i=0;i<16;i++)n.push([-2.6+rnd()*5,2.6+rnd()*.9,-2.6+rnd()*2.1,.075+rnd()*.05,rnd(),rnd(),0,1]);G.add(this.sprites(n,{d:{LEAF:1,ROW:'0.'},map:sp}));
  return{g:G,light:LIGHT.kota}}
 // ---- foto sendiri: lantai dan dinding sederhana, foto dilempar dari kamera acuan
 async b_foto(){const f=this.photo;if(!f)throw Error('Pilih foto tempat dulu.');const G=new T.Group(),t=new T.CanvasTexture(f.c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;const W=f.c.width,H=f.c.height;
  // f.fl = letak garis lantai di foto (0 bawah, 1 atas): baris itu diarahkan tepat ke pertemuan lantai dan dinding 3D
  const st=this.st,cp=st.cam.position,cy=cp.y||1.36,cz=Math.max(6,cp.z||9.4),i=st.inset,tn=Math.tan(st.cam.fov*D2R/2),sy=1.14+Math.abs(i.t-i.b)/st.h,sx=1.14+Math.abs(i.l-i.r)/st.w,tv=tn*Math.max(sy,sx*(st.w/st.h)/(W/H))*(f.sc||1),dz=f.dz||3.2,th=Math.atan(cy/(cz+dz))+Math.atan((2*(f.fl??.32)-1)*tv),PM=this.pcam({fov:2*Math.atan(tv)/D2R,w:W,h:H,p:[0,cy,cz],t:[0,cy-Math.tan(th)*10,cz-10]}),M=this.mat({fs:PRJ,u:{map:t,uPM:PM,uAvg:this.col(f.avg||'#8a8580')},side:T.DoubleSide});
  const fl=new T.PlaneGeometry(40,dz+7);fl.rotateX(-Math.PI/2);fl.translate(0,0,(7-dz)/2);const w=new T.PlaneGeometry(40,16);w.translate(0,8,-dz);G.add(new T.Mesh(fl,M),new T.Mesh(w,M));G.children.forEach(o=>o.frustumCulled=false);const L=structuredClone(LIGHT.foto);if(f.mood){L.ui=f.mood.ui;L.key[0]=f.mood.key;L.P.forEach((p,i)=>p[6]=f.mood.P[i]);L.amb=f.mood.amb}return{g:G,light:L}}
 // ---- tiap bingkai
 step(dt,t,yaw,walk){const e=k=>1-Math.exp(-dt*k),f=this.fx,U=this.U;U.uT.value=t;const re=this.st.reduce,dr=f.plx&&!this.orbit&&!re?1:0,tx_=dr*(this.px[0]*.055+.012*Math.sin(t*.21)),ty=dr*(-this.px[1]*.012);this.cx+=(tx_-this.cx)*e(3);this.cy+=(ty-this.cy)*e(3);this.g.rotation.y=this.orbit?yaw:0;U.uSide.value=this.orbit?Math.abs(Math.sin(yaw)):0;if(this.mv){this.mv.g.position.z=((walk+this.mv.L/2)%this.mv.L+this.mv.L)%this.mv.L-this.mv.L/2;U.uZ.value=walk}}
 place(cam,fr){const d=cam.position.length();this.U.uNear.value=d+.25;this.U.uHide.value=d-.45;if(this.mir){const zc=-1.38,hw=fr.w*(d-zc)/d/2,x=cl(hw-.40,.50,1.34);const c=V3(cam.position.x,0,cam.position.z),m=V3(x,0,zc),n=c.sub(m).normalize().add(V3(0,0,.05).sub(m).normalize());this.mir.position.copy(m);this.mir.rotation.y=Math.atan2(n.x,n.z)}}
 sizes(w,h){const pr=this.st.r.getPixelRatio(),q=this.q??=this.small?.8:1,W=Math.max(8,w*pr*q|0),H=Math.max(8,h*pr*q|0);if(this.E&&this.E.width===W&&this.E.height===H)return;for(const k of['E','A','B','R'])this[k]?.dispose();const o={type:T.HalfFloatType,depthBuffer:false,generateMipmaps:false};this.E=new T.WebGLRenderTarget(W,H,{...o,depthBuffer:true,samples:this.small?2:4});this.A=new T.WebGLRenderTarget(W>>1,H>>1,o);this.B=new T.WebGLRenderTarget(W>>1,H>>1,o)}
 pass(m,to){const r=this.st.r;this.quad.material=m;r.setRenderTarget(to);r.render(this.fs,this.fc)}
 // pantulan bidang: kamera dicerminkan, hanya kotak layar yang memuat cermin/lantai yang digambar
 reflect(cam,hq){const p=this.plane;if(!p||!this.fx.rfl)return;const r=this.st.r,n=V3(0,1,0),o=V3(0,0,0),cn=[];if(p.floor)cn.push(V3(-9,0,-9),V3(9,0,-9),V3(9,0,4),V3(-9,0,4));else{p.o.updateWorldMatrix(true,false);n.set(0,0,1).transformDirection(p.o.matrixWorld);o.setFromMatrixPosition(p.o.matrixWorld);for(const[a,b]of[[-1,-1],[1,-1],[1,1],[-1,1]])cn.push(V3(a*p.w/2,b*p.h/2,0).applyMatrix4(p.o.matrixWorld))}
  if(V3().subVectors(cam.position,o).dot(n)<=.01){return}cam.updateMatrixWorld();let x0=1,x1=-1,y0=1,y1=-1;if(p.floor){x0=-1;x1=1;y0=-1;y1=V3(0,0,-9).project(cam).y+.02}else for(const c of cn){c.project(cam);x0=Math.min(x0,c.x);x1=Math.max(x1,c.x);y0=Math.min(y0,c.y);y1=Math.max(y1,c.y)}x0=cl(x0-.01,-1,1);x1=cl(x1+.01,-1,1);y0=cl(y0-.01,-1,1);y1=cl(y1+.01,-1,1);if(x1-x0<.02||y1-y0<.02)return;
  const v=this.vc,rf=q=>q.clone().sub(n.clone().multiplyScalar(2*V3().subVectors(q,o).dot(n))),dir=V3(0,0,-1).transformDirection(cam.matrixWorld),up=V3(0,1,0).transformDirection(cam.matrixWorld),rd=q=>q.clone().sub(n.clone().multiplyScalar(2*q.dot(n)));v.position.copy(rf(cam.position));v.up.copy(rd(up));v.lookAt(rf(cam.position.clone().add(dir)));v.near=cam.near;v.far=cam.far;v.updateMatrixWorld();v.projectionMatrix.copy(cam.projectionMatrix);
  // bidang potong miring supaya yang di balik cermin tidak ikut
  const pl=new T.Plane().setFromNormalAndCoplanarPoint(n,o).applyMatrix4(v.matrixWorldInverse),c4=new T.Vector4(pl.normal.x,pl.normal.y,pl.normal.z,pl.constant),E=v.projectionMatrix.elements,q=new T.Vector4((Math.sign(c4.x)+E[8])/E[0],(Math.sign(c4.y)+E[9])/E[5],-1,(1+E[10])/E[14]);c4.multiplyScalar(2/c4.dot(q));E[2]=c4.x;E[6]=c4.y;E[10]=c4.z+1-.003;E[14]=c4.w;
  // gambar cermin dibalik kiri-kanan oleh matriks tekstur; potong ke kotak yang terlihat
  const e8=2*cam.projectionMatrix.elements[8],xs=[-x1-e8,-x0-e8],cr=new T.Matrix4().makeScale(2/(xs[1]-xs[0]),2/(y1-y0),1).multiply(new T.Matrix4().makeTranslation(-(xs[0]+xs[1])/2,-(y0+y1)/2,0));v.projectionMatrix.premultiply(cr);v.projectionMatrixInverse.copy(v.projectionMatrix).invert();
  const wx=(x1-x0)/2*this.st.w,wy=(y1-y0)/2*this.st.h,k=(hq||r.getPixelRatio())*(p.floor?(this.small?.42:.55):1),mW=p.floor?1024:900,s=Math.min(1,mW/(Math.max(wx,wy*.6)*k)),RW=Math.max(16,Math.round(wx*k*s/16)*16),RH=Math.max(16,Math.round(wy*k*s/16)*16);if(!this.R||Math.abs(this.R.width-RW)>32||Math.abs(this.R.height-RH)>32){this.R?.dispose();this.R=new T.WebGLRenderTarget(RW,RH,{type:T.HalfFloatType,samples:p.floor?0:this.small?2:4,generateMipmaps:!!p.floor,minFilter:p.floor?T.LinearMipmapLinearFilter:T.LinearFilter})}
  this.U.uRM.value.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(v.projectionMatrix).multiply(v.matrixWorldInverse);const hid=[];if(p.o)hid.push(this.mir);else this.g.traverse(m=>{if(m.userData.noR)hid.push(m)});hid.forEach(m=>m.visible=false);const h0=this.U.uHide.value,n0=this.U.uNear.value;if(!p.floor)this.U.uHide.value=0;this.U.tR.value=null;const f2=this.U.uF2.value.y;this.U.uF2.value.y=0;this.draw(v,this.R);this.U.uF2.value.y=f2;this.U.uHide.value=h0;this.U.uNear.value=n0;hid.forEach(m=>m.visible=true);this.U.tR.value=this.R.texture}
 // suasana + model ke satu sasaran (untuk pantulan dan foto)
 draw(cam,to,ac=true,live=false){const r=this.st.r,s=this.st.s,bg=s.background,a=r.autoClear,sh=r.shadowMap.autoUpdate,cc=new T.Color(),ca=r.getClearAlpha();r.getClearColor(cc);r.setRenderTarget(to);r.setClearColor(0,1);r.autoClear=false;if(ac)r.clear();r.shadowMap.autoUpdate=false;r.render(this.s,cam);s.background=null;r.shadowMap.autoUpdate=live;r.render(s,cam);s.background=bg;r.autoClear=a;r.shadowMap.autoUpdate=sh;r.setClearColor(cc,ca);r.setRenderTarget(null)}
 // bukaan lensa dalam meter, jarak fokus = model
 lens(){return this.fx.dof?this.blur*this.blur*.52:0}
 render(cam){const st=this.st,r=st.r,f=this.fx;this.sizes(st.w,st.h);this.reflect(cam);const sh=r.shadowMap.autoUpdate,cc=new T.Color(),ca=r.getClearAlpha();r.getClearColor(cc);r.shadowMap.autoUpdate=false;r.setRenderTarget(this.E);r.setClearColor(0,1);r.clear();r.render(this.s,cam);r.setClearColor(cc,ca);
  const d=cam.position.distanceTo(V3(0,cam.position.y,0)),H=this.A.height,A=this.lens()*.5*H/(2*Math.tan(cam.fov*D2R/2)*d),mx=H*.045,dof=A>.4;if(dof){const u=this.m1.uniforms;u.t.value=this.E.texture;u.uA.value=A;u.uD.value=d+.12;u.uM.value=mx;u.px.value.set(1/this.E.width,1/this.E.height);this.pass(this.m1,this.A);const w=this.m2.uniforms;w.t.value=this.A.texture;w.uM.value=Math.min(mx,A*.62+1);w.px.value.set(1/this.A.width,1/this.A.height);this.pass(this.m2,this.B);const z=this.m4.uniforms;z.t.value=this.B.texture;z.px.value.copy(w.px.value);this.pass(this.m4,this.A)}
  r.shadowMap.autoUpdate=sh;const o=this.m3.uniforms;o.t.value=this.E.texture;o.b.value=this.A.texture;o.uOn.value=dof?1:0;const ac=r.autoClear;this.pass(this.m3,null);const bg=st.s.background;st.s.background=null;r.autoClear=false;r.clearDepth();r.render(st.s,cam);r.autoClear=ac;st.s.background=bg}
}
