// Bahan: bayangan lembut yang mengeras di titik kontak, kain dengan kerutan dan sablon
import * as T from 'three';
import {cv} from './tex.js';
const C=T.ShaderChunk;
// sakelar tekstur dan normal map untuk semua kain
export const GFX={value:new T.Vector2(1,1)};
// ---- bayangan area (PCSS)
export const SH={n:14,b:7};
const SF=C.shadowmap_pars_fragment;export function softShadow(n,b){SH.n=n;SH.b=b;const a=SF,i=a.indexOf('if ( frustumTest ) {')+20;
C.shadowmap_pars_fragment=(a.slice(0,i)+`
 {float ign=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2831853;vec2 tx=1./shadowMapSize;float zb=0.,nb=0.;
 for(int i=0;i<SHB;i++){float r=sqrt((float(i)+.5)/float(SHB)),t=float(i)*2.39996+ign;vec2 o=vec2(cos(t),sin(t))*r*.011;float d=unpackRGBAToDepth(texture2D(shadowMap,shadowCoord.xy+o));if(d<shadowCoord.z-.0004){zb+=d;nb+=1.;}}
 if(nb<.5)return 1.;zb/=nb;float pen=clamp((shadowCoord.z-zb)*.42*shadowRadius,1.1*tx.x,.0135);float s=0.;
 for(int i=0;i<SHN;i++){float r=sqrt((float(i)+.5)/float(SHN)),t=float(i)*2.39996+ign;s+=texture2DCompare(shadowMap,shadowCoord.xy+vec2(cos(t),sin(t))*r*pen,shadowCoord.z-r*pen*.10);}
 return mix(1.,s/float(SHN),shadowIntensity);}
`+a.slice(i)).replace(/SHB/g,String(b)).replace(/SHN/g,String(n))}

// ---- butiran halus yang bisa diulang
let gr;export function grain(){if(gr)return gr;const n=256,c=cv(n),q=c.getContext('2d'),d=q.createImageData(n,n),f=(fr,s)=>{const g=[];let r=s;const R=()=>(r=(r*16807)%2147483647)/2147483647;for(let i=0;i<fr*fr;i++)g.push(R());return(x,y)=>{const u=x/n*fr,v=y/n*fr,i=u|0,j=v|0,a=u-i,b=v-j,A=a*a*(3-2*a),B=b*b*(3-2*b),G=(p,q)=>g[(q%fr)*fr+p%fr];return(G(i,j)*(1-A)+G(i+1,j)*A)*(1-B)+(G(i,j+1)*(1-A)+G(i+1,j+1)*A)*B}};
 const a=f(16,3),b=f(48,5),e=f(128,9),h=f(8,21),k=f(256,33);for(let y=0;y<n;y++)for(let x=0;x<n;x++){const i=4*(y*n+x);d.data[i]=255*(.45*a(x,y)+.35*b(x,y)+.2*e(x,y));d.data[i+1]=255*(.35*e(x,y)+.65*k(x,y));d.data[i+2]=255*(.6*h(x,y)+.4*a(x,y));d.data[i+3]=255}q.putImageData(d,0,0);gr=new T.CanvasTexture(c);gr.wrapS=gr.wrapT=T.RepeatWrapping;gr.anisotropy=4;return gr}
const one=(r,g,b)=>{const t=new T.DataTexture(new Uint8Array([r,g,b,255]),1,1);t.needsUpdate=true;return t};
export const N0=one(128,128,0),W0=one(128,128,128);
// ---- AO per titik
export const AOU={tAO:{value:null}};
const AOV='uniform highp sampler2D tAO;uniform int uAOb;varying vec2 vAO;',AOVM='{int k=gl_VertexID+uAOb;vec4 q=texelFetch(tAO,ivec2(k%256,k/256),0);vAO=uAOb<0||q.g+q.a<1e-3?vec2(1.):clamp(q.rb/max(q.ga,vec2(1e-4)),0.,1.);}';
const aoF=(tint,dir)=>`#include <aomap_fragment>
{float a=max(smoothstep(.02,.97,gl_FrontFacing?vAO.x:vAO.y),gl_FrontFacing?.10:.24);vec3 A=pow(vec3(max(a,.02)),${tint});reflectedLight.indirectDiffuse*=A;reflectedLight.indirectSpecular*=a*a*.9+.1*a;reflectedLight.directDiffuse*=mix(vec3(1.),A,${dir});reflectedLight.directSpecular*=mix(1.,a,.6);
#ifdef USE_SHEEN
sheenSpecularIndirect*=a;
#endif
}`;
const DET=`uniform sampler2D tD,tW,tG;uniform vec3 uW;uniform vec2 uGx;`; // uW: kuat kerutan, kuat lipatan foto, kilap sablon
// kain: ayunan + pop + kerutan + detail foto
export function cloth(mt,p,u,o={}){const bias=p.bias;if(bias)p.biasU??={value:bias};p.aob??={value:-1};const D={tD:{value:o.det||N0},tW:{value:o.wr||W0},tG:{value:grain()},uW:{value:new T.Vector3(o.ws??1,1,1)},uGx:GFX};mt.userData.D=D;const full=!!o.full&&!!mt.normalMap;
 mt.onBeforeCompile=s=>{Object.assign(s.uniforms,{uT:u.t,uTw:u.tw,uPop:p.pop,uSw:{value:new T.Vector3(...p.sway)},uAOb:p.aob,tAO:AOU.tAO},full?D:{},bias?{uBi:p.biasU}:{},p.skirt?{uLeg:u.leg}:{});
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform float uT,uTw,uPop,uBi;uniform vec3 uSw;uniform vec4 uLeg;'+AOV).replace('#include <begin_vertex>',`#include <begin_vertex>
 ${AOVM}{float w=smoothstep(uSw.x,uSw.y,position.y)*uSw.z;float a=uTw*w;float ca=cos(a),sa=sin(a);transformed.xz=vec2(ca*transformed.x+sa*transformed.z,-sa*transformed.x+ca*transformed.z);transformed.x+=sin(uT*1.3+position.y*5.+position.z*4.)*.0035*w;transformed.z+=sin(uT*1.7+position.x*7.)*.003*w;transformed+=normal*uPop*(.55+.45*sin(position.y*26.+position.x*18.));}${p.skirt?`{float l=uLeg.x,r=uLeg.y,sd=position.x>0.?l:r,k=smoothstep(.02,.16,abs(position.x))*.55,F=max(0.,mix(max(l,r),sd,k)),B=min(0.,mix(min(l,r),sd,k)),a=mix(B,F,smoothstep(-.07,.07,position.z-uLeg.w))*smoothstep(.06,-.10,position.y-uLeg.z);float c=cos(a),s=sin(a);vec2 q=transformed.yz-uLeg.zw;transformed.yz=vec2(c*q.x+s*q.y,-s*q.x+c*q.y)+uLeg.zw;}`:''}`).replace('#include <project_vertex>',bias?`#include <project_vertex>\n{vec4 bp=projectionMatrix*vec4(mvPosition.xyz+vec3(0.,0.,uBi),1.);gl_Position.z=bp.z/bp.w*gl_Position.w;}`:'#include <project_vertex>');
  let f=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vAO;'+(full?DET:'')).replace('#include <aomap_fragment>',aoF('vec3(1.0,1.04,1.08)','.22'));
  if(full)f=f.replace('#include <map_fragment>',`#include <map_fragment>
 vec4 dt=texture2D(tD,vMapUv);vec3 gn=texture2D(tG,vNormalMapUv/${o.rep.toFixed(2)}*9.).rgb;float prn=dt.b*uW.z;diffuseColor.rgb*=1.+(gn.r-.5)*.12*(1.-prn)+(gn.g-.5)*.07*(1.-prn);diffuseColor.rgb=mix(vec3(.42),diffuseColor.rgb,uGx.x);`).replace('#include <normal_fragment_maps>',`
 {vec3 mapN=texture2D(normalMap,vNormalMapUv).xyz*2.-1.;mapN.xy*=normalScale*(1.-.8*prn)*uGx.y;vec3 nb=normal;normal=normalize(tbn*mapN);mat3 t2=getTangentFrame(-vViewPosition,nb,vMapUv);
 #ifdef DOUBLE_SIDED
 t2[0]*=faceDirection;t2[1]*=faceDirection;
 #endif
 vec2 wv=vec2(vMapUv.x,vMapUv.y*.5);vec2 w2=(vec2(texture2D(tW,wv).r,texture2D(tW,wv+vec2(0.,.5)).r)-.502)*1.6*uW.x;vec2 d2=(dt.rg-.502)*2.*uW.y;vec2 e2=(w2+d2)*uGx.y;normal=normalize(normal+t2[0]*e2.x+t2[1]*e2.y);}`).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor+(gn.b-.5)*.10,.46,prn*.85);')+'';
  if(full&&mt.sheen>0)f=f.replace('#include <lights_physical_fragment>','#include <lights_physical_fragment>\nmaterial.sheenColor*=1.-.9*prn;');
  s.fragmentShader=f};mt.customProgramCacheKey=()=>'c'+(bias?1:0)+(p.skirt?'R':'')+(full?'F'+o.rep.toFixed(2):'')+SH.n;return mt}
