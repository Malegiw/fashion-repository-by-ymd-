// Bahan: bayangan lembut yang mengeras di titik kontak, kulit, mata, kain dengan kerutan + sablon, rambut helai
import * as T from 'three';
import {cv} from './tex.js';
const C=T.ShaderChunk;
// sakelar tekstur dan normal map untuk semua kain dan kulit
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
// ---- kulit
const NOI=`float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
let sg;export function skinTile(){if(!sg){sg=new T.TextureLoader().load('h/skin.webp');sg.wrapS=sg.wrapT=T.RepeatWrapping;sg.anisotropy=8;sg.colorSpace=T.NoColorSpace}return sg}
const TFR=`mat3 tfr(vec3 e,vec3 n,vec2 uv){vec3 a=dFdx(e),b=dFdy(e);vec2 s=dFdx(uv),t=dFdy(uv);vec3 q=cross(b,n),r=cross(n,a),T_=q*s.x+r*t.x,B=q*s.y+r*t.y;float d=max(dot(T_,T_),dot(B,B)),k=d==0.?0.:inversesqrt(d);return mat3(T_*k,B*k,n);}`;
export function skin(mt,p,U,o={}){p.aob??={value:-1};const hd=!!o.head;mt.onBeforeCompile=s=>{Object.assign(s.uniforms,{uAOb:p.aob,tAO:AOU.tAO,uHC:U.hc,uHK:U.hk,uGx:GFX,tK:{value:skinTile()}},hd?{tH:o.head.det,tS:o.head.spec,uTint:o.head.tint,uHR:o.head.hr}:{});if(p.pop)Object.assign(s.uniforms,{uPop:p.pop});
  s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>\n${AOV}varying vec3 vP0;${hd?'attribute vec3 sk;varying vec3 vSk;':''}`).replace('#include <begin_vertex>',`#include <begin_vertex>\n${AOVM}vP0=position;${hd?'vSk=sk;':''}`);
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec2 vAO;varying vec3 vP0;uniform vec3 uHC;uniform float uHK;uniform vec2 uGx;uniform sampler2D tK;${hd?'varying vec3 vSk;uniform sampler2D tH,tS;uniform vec3 uTint,uHR;'+TFR:''}${NOI}`).replace('#include <lights_physical_pars_fragment>',C.lights_physical_pars_fragment.replace('reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );','{float nl=dot(geometryNormal,directLight.direction);vec3 w=vec3(.34,.13,.07);vec3 d=clamp((vec3(nl)+w)/(1.+w),0.,1.);d*=d*(3.-2.*d)*.35+.65;reflectedLight.directDiffuse+=d*directLight.color*BRDF_Lambert(material.diffuseColor);}'))
  .replace('#include <map_fragment>',`
 float m1=n3(vP0*38.),m2=n3(vP0*150.),fw=length(fwidth(vP0));vec3 sk=${hd?'vSk':'vec3(0.)'};float hw=sk.z;
 {float ax=smoothstep(-.02,.02,abs(vP0.x)-.30);vec3 k1=texture2D(tK,vP0.xy*vec2(5.2,5.2)).rgb,k2=texture2D(tK,vP0.zy*5.2+.37).rgb;vec3 kn=normalize(cross(dFdx(vP0),dFdy(vP0)));vec3 kk=1.+(mix(k1,k2,smoothstep(.45,.75,abs(kn.x)))-.5)*.62;
 float L0=dot(diffuseColor.rgb,vec3(.3,.59,.11));diffuseColor.rgb=mix(vec3(L0),diffuseColor.rgb,.90)*1.03;diffuseColor.rgb*=kk*mix(vec3(1.),vec3(1.025,.98,.96),(m1-.35)*.9);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.05,.83,.78),sk.x);}
 float sc=smoothstep(.12,.75,sk.y+(n3(vP0*420.)-.5)*.55*step(.02,sk.y)),hm=0.,sp=.25;
 ${hd?`vec3 hd=vec3(.5,.5,0.);if(hw>.001){vec3 a=texture2D(map,vMapUv).rgb;hd=texture2D(tH,vMapUv).rgb;sp=mix(.25,texture2D(tS,vMapUv).r,hw);hm=hd.b*hw;vec3 h=mix(a*uTint,uHC*clamp(dot(a,vec3(.33))/uHR.x,.35,2.6)*.9,smoothstep(.10,.75,hd.b)*uHR.y);diffuseColor.rgb=mix(diffuseColor.rgb,h,hw);}`:''}
 diffuseColor.rgb=mix(diffuseColor.rgb,uHC*.55,sc*uHK*${hd?'(1.-hm*.7)*mix(1.,smoothstep(.02,.35,hd.b),hw)':'1.'});diffuseColor.rgb=mix(vec3(.42),diffuseColor.rgb,uGx.x);`)
  .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
 ${hd?`if(hw>.001){vec2 d2=(hd.rg-.502)*2.*hw*uGx.y;mat3 t2=tfr(-vViewPosition,normal,vMapUv);normal=normalize(normal+t2[0]*d2.x+t2[1]*d2.y);}`:''}
 {float k=(1.-smoothstep(.00035,.0011,fw))*(1.-hw*.75);if(k>.01){vec3 q=vP0*1500.;float a=n3(q)+.6*n3(q*.45);vec3 dx=dFdx(vViewPosition),dy=dFdy(vViewPosition);float ax=dFdx(a),ay=dFdy(a);vec3 r1=cross(dy,normal),r2=cross(normal,dx);float dt=dot(dx,r1);vec3 g=sign(dt)*(ax*r1+ay*r2);normal=normalize(abs(dt)*normal-g*.00012*k*uGx.y);}}`)
  .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+(m2-.5)*.16+(m1-.5)*.10+max(sc*.25,hm*.12)-smoothstep(.22,.95,sp)*.24,.2,1.);`)
  .replace('#include <aomap_fragment>',aoF('vec3(.72,1.02,1.16)','.30'))};mt.customProgramCacheKey=()=>'s'+(hd?1:0)+SH.n;return mt}
// ---- rambut foto: warna & arah helai dari foto, tepi memudar ke kulit
export function hairTex(mt,p,U,o){p.aob??={value:-1};Object.assign(mt,{alphaToCoverage:true,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.ZeroFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor});mt.onBeforeCompile=s=>{Object.assign(s.uniforms,{uAOb:p.aob,tAO:AOU.tAO,uHC:U.hc,uRef:o.ref,uDt:U.dt,tN:{value:o.nrm||null}});
  s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>\n${AOV}${o.nrm?'attribute float rg;varying float vRg;':''}`).replace('#include <begin_vertex>',`#include <begin_vertex>\n${AOVM}${o.nrm?'vRg=rg;':''}`);
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec2 vAO;uniform vec3 uHC;uniform vec4 uRef;uniform float uDt;${o.nrm?'uniform sampler2D tN;varying float vRg;'+TFR:''}`).replace('#include <map_fragment>',`
 ${o.nrm?'vec3 a=texture2D(map,vMapUv).rgb;vec3 hn=texture2D(tN,vMapUv).rgb;float al=smoothstep(.12,.88,hn.b*vRg);':'vec3 a=texture2D(map,vec2(vMapUv.x,.5+clamp(vMapUv.y,.004,.996)*.5)).rgb;float al=texture2D(map,vec2(vMapUv.x,clamp(vMapUv.y,.004,.996)*.5)).r*1.15;'}
 float hl=dot(a,vec3(.333))/uRef.x;diffuseColor.rgb=mix(a*1.35+.0015,uHC*(.18+.82*pow(hl,.8)),uRef.y);float ig=fract(52.9829189*fract(dot(gl_FragCoord.xy+uDt*vec2(37.7,91.3),vec2(.06711056,.00583715))));if(uDt>0.){if(al<=ig)discard;al=1.;}else{al=clamp(al+(ig-.5)*.24*step(.02,al)*step(al,.98),0.,1.);if(al<.06)discard;}diffuseColor.a=al;`)
  .replace('#include <normal_fragment_maps>',o.nrm?`#include <normal_fragment_maps>\n{vec2 d2=(hn.rg-.502)*2.*1.25;mat3 t2=tfr(-vViewPosition,normal,vMapUv);normal=normalize(normal+t2[0]*d2.x+t2[1]*d2.y);}`:'#include <normal_fragment_maps>')
  .replace('#include <aomap_fragment>',aoF('vec3(1.05,1.,.95)','.4')+`\n{float hs=min(hl,1.7);reflectedLight.directSpecular*=.55+hs*.5;reflectedLight.indirectSpecular*=.35+hs*.35;}`)};mt.customProgramCacheKey=()=>'h'+(o.nrm?1:0)+SH.n;return mt}
// ---- mata
export function eye(mt,p,ec,tE,uFw,uEP,uEO){p.aob??={value:-1};mt.onBeforeCompile=s=>{Object.assign(s.uniforms,{uAOb:p.aob,tAO:AOU.tAO,uEC:ec,tE,uFw,uEP,uEO});s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform vec3 uEC;varying vec3 vN0;varying float vEs;'+AOV).replace('#include <begin_vertex>','#include <begin_vertex>\nvEs=position.x>0.?0.:1.;vN0=position-vec3(position.x>0.?uEC.x:-uEC.x,uEC.yz);'+AOVM);
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vN0;varying vec2 vAO;uniform sampler2D tE,uEP;uniform vec3 uFw;uniform float uEO;varying float vEs;'+NOI).replace('#include <color_fragment>',`#include <color_fragment>
 vec3 nn=normalize(vN0),fwd=uFw;float ed=dot(nn,fwd);vec3 rr=nn-fwd*ed;float th=acos(clamp(ed,-1.,1.))/1.39626*.93;vec2 eu=.5+.5*normalize(rr.xy+vec2(1e-6))*min(th,.98);diffuseColor.rgb=texture2D(tE,eu).rgb;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.33))),smoothstep(.30,.40,th)*.35)*mix(.66,.84,smoothstep(.30,.40,th));
 float ld=smoothstep(.62,-.05,nn.y);diffuseColor.rgb*=mix(.30,1.,ld);
 if(uEO>.5){vec2 q=vec2(clamp(.5+vN0.x/.034,.01,.99)*.5+vEs*.5,clamp(.5+vN0.y/.028,.01,.99));diffuseColor.rgb=texture2D(uEP,q).rgb;}`).replace('#include <aomap_fragment>',aoF('vec3(.9,1.,1.05)','.45'))};mt.customProgramCacheKey=()=>'e'+SH.n;return mt}
// ---- helai rambut
const st={};export function strand(name){return st[name]??=(async()=>{const r=await fetch(`m/${name}.json`);if(!r.ok)throw Error('Rambut tidak termuat');const j=await r.json(),b=Uint8Array.from(atob(j.z),c=>c.charCodeAt(0)),buf=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();const hl=new DataView(buf).getUint32(0,true),m=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,hl))),u=new Uint8Array(buf);let o=4+hl;const n=m.n,K=m.K,P=new Float32Array(n*K*3),rd=()=>{const t=n*3,r=new Int16Array(t),x=new Uint8Array(r.buffer);for(let k=0;k<2;k++)for(let i=0;i<t;i++)x[i*2+k]=u[o+k*t+i];o+=2*t;return r};
 const A=rd(),c=new Int32Array(n*3);for(let j=0;j<3;j++){let a=0;for(let i=0;i<n;i++){a=(a+A[j*n+i])<<16>>16;c[i*3+j]=a;P[(i*K)*3+j]=a/16000}}
 for(let k=1;k<K;k++){const D=rd();for(let j=0;j<3;j++)for(let i=0;i<n;i++){c[i*3+j]+=D[j*n+i];P[(i*K+k)*3+j]=c[i*3+j]/16000}}
 const W=u.subarray(o,o+n),R=u.subarray(o+n,o+3*n);o+=3*n;let base=null;if(m.bn){const rr=(n,c,A)=>{const s=A.BYTES_PER_ELEMENT,t=n*c,r=new A(t),x=new Uint8Array(r.buffer);for(let k=0;k<s;k++)for(let i=0;i<t;i++)x[i*s+k]=u[o+k*t+i];o+=t*s;const q=new A(t);for(let j=0;j<c;j++){let a=0;for(let i=0;i<n;i++){a+=r[j*n+i];q[i*c+j]=a}}return q};base={pos:rr(m.bn,3,Int16Array),nor:rr(m.bn,3,Int8Array),idx:Uint32Array.from(rr(m.bf*3,1,Int32Array))}}return{n,K,P,W,R,m,base}})().catch(e=>{delete st[name];throw e})}
export function strandGeo(s,step=1,keep){const{K,P}=s,ids=[];for(let i=0;i<s.n;i+=1){if(step>1&&(i*.6180339)%1>1/step)continue;if(keep){const k=(i*K+(K>>1))*3;if(!keep(P[k],P[k+1],P[k+2]))continue}ids.push(i)}const n=ids.length,V=n*K*2,p=new Float32Array(V*3),t=new Int8Array(V*4),d=new Uint8Array(V*4),ix=new Uint32Array(n*(K-1)*6);let v=0,q=0;for(const i of ids){for(let k=0;k<K;k++){const a=(i*K+Math.max(0,k-1))*3,b=(i*K+Math.min(K-1,k+1))*3,c=(i*K+k)*3;let x=P[b]-P[a],y=P[b+1]-P[a+1],z=P[b+2]-P[a+2];const l=Math.hypot(x,y,z)||1;for(let e=0;e<2;e++,v++){p[3*v]=P[c];p[3*v+1]=P[c+1];p[3*v+2]=P[c+2];t[4*v]=x/l*127;t[4*v+1]=y/l*127;t[4*v+2]=z/l*127;t[4*v+3]=e?127:-127;d[4*v]=k/(K-1)*255;d[4*v+1]=s.R[i];d[4*v+2]=s.R[s.n+i];d[4*v+3]=s.W[i]}if(k){const w=v-4;ix[q++]=w;ix[q++]=w+1;ix[q++]=w+2;ix[q++]=w+2;ix[q++]=w+1;ix[q++]=w+3}}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('tn',new T.BufferAttribute(t,4,true));g.setAttribute('da',new T.BufferAttribute(d,4,true));g.setIndex(new T.BufferAttribute(ix,1));g.boundingSphere=new T.Sphere(new T.Vector3(0,1.6,0),.6);return g}
export function hairMat({color,center,spec=1,wide=1,sto=false,ak=1}){const m=new T.ShaderMaterial({lights:true,side:T.DoubleSide,uniforms:T.UniformsUtils.merge([T.UniformsLib.lights,{uC:{value:new T.Color(color)},uO:{value:center||new T.Vector3()},uS:{value:spec},uPx:{value:.001},uDt:{value:sto?1:0},uWd:{value:wide},uAk:{value:ak},uE:{value:new T.Color('#ffffff')}}]),
 vertexShader:`attribute vec4 tn,da;uniform vec3 uO;uniform float uPx,uWd,uAk;varying vec3 vT,vVw,vN;varying vec4 vD;varying float vA;
#include <common>
#include <shadowmap_pars_vertex>
void main(){vec3 transformed=position;vec4 mv=modelViewMatrix*vec4(position,1.);vT=normalize(normalMatrix*tn.xyz);vN=normalize(normalMatrix*((position-uO)*vec3(1.,.85,1.)));vec3 S=normalize(cross(vT,normalize(mv.xyz)));float t=da.x,w=da.w*255./100.*.0005*uWd*mix(.6,1.,smoothstep(0.,.2,t))*mix(1.,.12,smoothstep(.55,1.,t));float wm=uPx*-mv.z*.62;vA=clamp(w/wm*uAk,.06,1.);w=max(w,wm);mv.xyz+=S*sign(tn.w)*w;vVw=-mv.xyz;vD=da;gl_Position=projectionMatrix*mv;
vec4 worldPosition=modelMatrix*vec4(position,1.);vec3 objectNormal=normalize(position-uO);vec3 transformedNormal=normalMatrix*objectNormal;
#include <shadowmap_vertex>
}`,fragmentShader:`uniform vec3 uC,uE;uniform float uS,uDt;varying vec3 vT,vVw,vN;varying vec4 vD;varying float vA;
#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
float lobe(vec3 T_,vec3 H,float p){float d=dot(T_,H);return pow(max(0.,1.-d*d),p*.5)*smoothstep(-1.,0.,d);}
void main(){if(uDt>0.&&fract(52.9829189*fract(dot(gl_FragCoord.xy+uDt*vec2(37.7,91.3)+vD.y*41.,vec2(.06711056,.00583715))))>vA*1.2)discard;vec3 T_=normalize(vT),V=normalize(vVw),N=normalize(vN);float t=vD.x,r=vD.y,dp=1.-vD.z;vec3 base=(uC*1.12+vec3(.0035,.0022,.0014))*mix(.55,1.65,r*r*.6+r*.4)*mix(.72,1.22,smoothstep(0.,.6,t));float ao=mix(1.,.34,dp)*mix(.55,1.,smoothstep(0.,.22,t));vec3 T1=normalize(T_+N*(-.10+(r-.5)*.34)),T2=normalize(T_+N*(.12+(r-.5)*.46));
 vec3 o=vec3(0.);float up=.5+.5*dot(N,normalize((viewMatrix*vec4(-.25,1.,.45,0.)).xyz));o+=base*uE*mix(.22,1.05,up)*ao;vec3 Le=normalize((viewMatrix*vec4(-.2,1.,.55,0.)).xyz);o+=(uE*.030+base*1.1)*lobe(T2,normalize(Le+V),16.)*up*up*ao*uS;
 #if NUM_DIR_LIGHTS > 0
 DirectionalLight L;
 #if NUM_DIR_LIGHT_SHADOWS > 0
 DirectionalLightShadow ls;
 #endif
 #pragma unroll_loop_start
 for(int i=0;i<NUM_DIR_LIGHTS;i++){
 {L=directionalLights[i];float sh=1.;
 #if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_DIR_LIGHT_SHADOWS )
 ls=directionalLightShadows[i];sh=getShadow(directionalShadowMap[i],ls.shadowMapSize,ls.shadowIntensity,ls.shadowBias-.0012,ls.shadowRadius,vDirectionalShadowCoord[i]);
 #endif
 {vec3 Ld=L.direction,H=normalize(Ld+V);float tl=dot(T_,Ld),nl=clamp((dot(N,Ld)+.30)/1.30,0.,1.),df=sqrt(max(0.,1.-tl*tl))*nl;vec3 c=L.color*sh*ao*RECIPROCAL_PI;o+=c*base*df*1.25;o+=c*uS*(vec3(.050)*lobe(T1,H,90.)+base*2.6*lobe(T2,H,22.))*nl;}}
 }
 #pragma unroll_loop_end
 #endif
 gl_FragColor=vec4(o,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
gl_FragColor.a=uDt>0.?1.:vA;}`});m.alphaToCoverage=!sto;m.userData.dt=sto?1:0;if(center)m.uniforms.uO.value=center;return m}
