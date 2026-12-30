// Pemanggang tekstur di GPU: foto dilengkungkan ke pola, bayangan foto diratakan, sablon dipisah dari kain
import * as T from 'three';
import {tps,fillOut,cv,blurCv} from './tex.js';
import {pairs,contour01,analyse} from './fit.js';
const VS='varying vec2 vU;attribute vec2 w;void main(){vU=w;gl_Position=vec4(position.xy,0.,1.);}';
const COM=`precision highp float;varying vec2 vU;uniform sampler2D tC,tI,tM;uniform vec3 b0;float al(vec2 u){return smoothstep(.72,.985,texture2D(tM,u).r)*step(abs(u.x-.5),.5)*step(abs(u.y-.5),.5);}uniform float ei,ec,gain,mode;
float Lm(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
float ill(vec2 u){float v=texture2D(tI,u).r;return v*v*2.56;}
float prt(vec3 cc){float y=Lm(cc),yb=Lm(b0),r=log2((y+.035)/(yb+.035));vec3 d=cc/(y+.035)-b0/(yb+.035);return max(smoothstep(.20,.36,length(d)),max(smoothstep(.50,.82,r),smoothstep(.85,1.30,-r)));}
`;
const FA=COM+`void main(){vec3 c=texture2D(tC,vU).rgb;float al0=al(vU);if(mode>1.5){gl_FragColor=vec4(c,1.);return;}float il=ill(vU);vec3 cc=c/il,cs=c/pow(il,ei);if(mode>.5){gl_FragColor=vec4(min(cs*mix(1.,gain,.6),vec3(1.)),1.);return;}
 float p=prt(cc)*al0,s=(Lm(cs)+.004)/(Lm(b0)+.004);s=clamp(s,.12,3.);vec3 f=mix(cs*pow(s,ec-1.),b0*pow(s,ec),.55);vec3 pr=cc*gain;float g=Lm(pr);pr=max(vec3(0.),mix(vec3(g),pr,1.06));f=mix(b0,f,al0);gl_FragColor=vec4(min(mix(f,pr,p),vec3(1.)),1.);}`;
const FD=COM+`uniform float kp;
vec2 hp(vec2 u){vec3 c=texture2D(tC,u,.6).rgb/ill(u);float a=al(u),p=(mode<.5?prt(c):0.)*a;float h=clamp(log2((Lm(c)+.03)/(Lm(b0)+.03)),-1.4,1.);return vec2(h*(1.-p)*a,p);}
void main(){if(mode>.5){gl_FragColor=vec4(.5,.5,0.,1.);return;}vec2 dx=dFdx(vU),dy=dFdy(vU);vec2 c=hp(vU);vec2 g=vec2(0.);float e=0.;for(int i=1;i<=3;i++){float r=float(i)*float(i)*.9;vec2 a=hp(vU+dx*r),b=hp(vU-dx*r),d=hp(vU+dy*r),f=hp(vU-dy*r);float ok=(1.-max(max(a.y,b.y),max(d.y,f.y)))*al(vU)*al(vU+dx*r*1.6)*al(vU-dx*r*1.6)*al(vU+dy*r*1.6)*al(vU-dy*r*1.6);g+=vec2(a.x-b.x,d.x-f.x)/r*ok*1.3;if(i==1)g+=vec2(a.y-b.y,d.y-f.y)*.55*kp;}
 g*=1.1;vec2 n=clamp(-g,vec2(-.9),vec2(.9));gl_FragColor=vec4(n*.5+.5,c.y*kp,1.);}`;
const G=56;
const alphaMap=c=>{const k=Math.min(1,640/Math.max(c.width,c.height)),w=Math.max(4,Math.round(c.width*k)),h=Math.max(4,Math.round(c.height*k)),a=cv(w,h),q=a.getContext('2d',{willReadFrequently:true});{const t=cv(w,h),z=t.getContext('2d');z.imageSmoothingQuality='high';z.drawImage(c,0,0,w,h);q.drawImage(blurCv(t,Math.max(1.4,w/260)),0,0)}const d=q.getImageData(0,0,w,h),D=d.data;for(let i=0;i<D.length;i+=4){D[i]=D[i+1]=D[i+2]=D[i+3];D[i+3]=255}q.putImageData(d,0,0);return a};
export class Baker{
 constructor(r){this.r=r;this.cam=new T.Camera();this.s=new T.Scene();const n=(G+1)**2,p=new Float32Array(n*3),ix=[];for(let j=0;j<=G;j++)for(let i=0;i<=G;i++){const k=3*(j*(G+1)+i);p[k]=i/G;p[k+1]=j/G}for(let j=0;j<G;j++)for(let i=0;i<G;i++){const a=j*(G+1)+i,b=a+G+1;ix.push(a,b,a+1,a+1,b,b+1)}this.p0=p;
  const g=this.g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(p),3));g.setAttribute('w',new T.BufferAttribute(new Float32Array(n*2),2));g.setIndex(ix);const u=()=>({tC:{value:null},tI:{value:null},tM:{value:null},b0:{value:new T.Vector3()},ei:{value:1},ec:{value:.35},gain:{value:1},mode:{value:0},kp:{value:1}});this.u=u();
  const m=f=>new T.ShaderMaterial({vertexShader:VS,fragmentShader:f,uniforms:this.u,depthTest:false,depthWrite:false,side:T.DoubleSide,toneMapped:false});this.mA=m(FA);this.mD=m(FD);this.q=new T.Mesh(g,this.mA);this.q.frustumCulled=false;this.s.add(this.q);
  const b=u();this.mB=new T.ShaderMaterial({vertexShader:VS,fragmentShader:'varying vec2 vU;uniform sampler2D tC;void main(){gl_FragColor=vec4(texture2D(tC,vU).rgb,1.);}',uniforms:b,depthTest:false,depthWrite:false,side:T.DoubleSide,toneMapped:false});}
 // sel: 0 depan, 1 belakang. map(u,v) → uv sumber
 cell(rt,k,map,mat){const P=this.g.attributes.position,W=this.g.attributes.w;for(let i=0;i<P.count;i++){const u=this.p0[3*i],v=this.p0[3*i+1],q=map(u,v);P.setXY(i,(u+k)-1,v*2-1);W.setXY(i,q[0],q[1])}P.needsUpdate=W.needsUpdate=true;this.q.material=mat;const r=this.r,o=r.getRenderTarget(),ac=r.autoClear;r.autoClear=false;r.setRenderTarget(rt);r.render(this.s,this.cam);r.setRenderTarget(o);r.autoClear=ac}
 rt(n,srgb){const t=new T.WebGLRenderTarget(n*2,n,{depthBuffer:false,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter,colorSpace:srgb?T.SRGBColorSpace:T.NoColorSpace,anisotropy:8});return t}
 // o:{front:side, back:side|null, mode, plain:canvas(n) dasar belakang}, side:{cut,lm,tpl,look}
 bake(o,n){const A=this.rt(n,true),D=this.rt(n>>1,false),r=this.r,U=this.u;const col=new T.Color(),al=r.getClearAlpha();r.getClearColor(col);const ot=r.getRenderTarget();
  const run=(side,k,flip)=>{const a=side.an??=analyse(side.cut),src=side.fill??=fillOut(side.cut),tc=new T.CanvasTexture(src);tc.colorSpace=T.SRGBColorSpace;tc.flipY=false;tc.anisotropy=8;const ti=new T.CanvasTexture(a.ill);ti.flipY=false;ti.generateMipmaps=false;ti.minFilter=T.LinearFilter;
   const tm=new T.CanvasTexture(side.am??=alphaMap(side.cut));tm.flipY=false;tm.generateMipmaps=false;tm.minFilter=T.LinearFilter;U.tM.value=tm;const pr=pairs(side.tpl,side.lm,side.ct??=contour01(side.cut),side.cut.width/side.cut.height),f=tps(pr.src,pr.dst),b=o.base||a.base;U.tC.value=tc;U.tI.value=ti;U.b0.value.set(...a.base);U.mode.value=side.look==='asli'?2:a.pattern?1:0;U.gain.value=a.gain;U.ei.value=a.pattern?.55:o.soft?.45:1;U.ec.value=o.soft?.8:.38;U.kp.value=o.gloss??1;const mp=flip?(u,v)=>f(1-u,v):(u,v)=>f(u,v);this.cell(A,k,mp,this.mA);this.cell(D,k,mp,this.mD);tc.dispose();ti.dispose();tm.dispose();side.fill=null;return a};
  r.setRenderTarget(D);r.setClearColor(new T.Color().setRGB(.5,.5,0,T.LinearSRGBColorSpace),1);r.clear();r.setRenderTarget(A);r.setClearColor('#808080',1);r.clear();r.setRenderTarget(ot);r.setClearColor(col,al);
  const af=run(o.front,0,false);if(o.back)run(o.back,1,false);else if(o.mode==='cermin')run(o.front,1,true);else{const hex='#'+new T.Color().setRGB(...(o.front.look==='asli'||af.pattern?af.base:af.base),T.LinearSRGBColorSpace).getHexString();const c=o.plain(hex),t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.flipY=false;this.mB.uniforms.tC.value=t;this.cell(A,1,(u,v)=>[u*.5+.5,v],this.mB);t.dispose()}
  A.texture.userData.rt=A;D.texture.userData.rt=D;return{map:A.texture,det:D.texture,an:af}}
}
