// Panggung 3D: hanya pakaian. Atasan dan bawahan melayang seperti foto katalog, tanpa orang.
import * as T from 'three';
import {CAT,tplOf} from './data.js';
import {weave,FAB,paintBase,cv,lum,mix} from './tex.js';
import {cloth,softShadow,AOU} from './mat.js';
import {AO} from './ao.js';
import {Baker} from './gpu.js';
import {backTpl} from './fit.js';

const Q=16000,MAIN=0,RIB=1,HARD=2,D2R=Math.PI/180;
const ss=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)};

// ---- berkas model: JSON berisi data terkompres, disimpan per kanal dan per selisih
const cache={};
export function model(name){return cache[name]??=(async()=>{
 const r=await fetch(`m/${name}.json`);if(!r.ok)throw Error('Model '+name+' tidak termuat');
 const b=Uint8Array.from(atob((await r.json()).z),c=>c.charCodeAt(0));
 const buf=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const hl=new DataView(buf).getUint32(0,true),m=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,hl))),u=new Uint8Array(buf);let o=4+hl;
 const rd=(n,c,A)=>{const s=A.BYTES_PER_ELEMENT,t=n*c,r=new A(t),x=new Uint8Array(r.buffer);for(let k=0;k<s;k++)for(let i=0;i<t;i++)x[i*s+k]=u[o+k*t+i];o+=t*s;const q=new A(t);for(let j=0;j<c;j++){let a=0;for(let i=0;i<n;i++){a+=r[j*n+i];q[i*c+j]=a}}return q};
 const n=m.n,g={name,m,pos:rd(n,3,Int16Array),nor:rd(n,3,Int8Array),uv:rd(n,2,Uint16Array),uv2:rd(n,2,Uint16Array),sn:rd(n,3,Int16Array),si:rd(n,4,Uint8Array),sw:rd(n,4,Uint8Array),idx:Uint32Array.from(rd(m.f*3,1,Int32Array))};
 if(name.startsWith('shorts'))for(const k of Object.keys(m.lm))if(k.startsWith('knee'))delete m.lm[k];
 if(name.startsWith('tank')){delete m.lm.slBL;delete m.lm.slBR;tanpaLengan(g)}
 return g})().catch(e=>{delete cache[name];throw e})}

// nomor tulang lengan di berkas model: dipakai untuk mengenali kain lengan
const BAHU={m:1.494,f:1.409};
const LENGAN=new Set([5,6,7,8,9,10]);
const bobotLengan=(g,v)=>{let w=0;for(let c=0;c<4;c++)if(LENGAN.has(g.si[4*v+c]))w+=g.sw[4*v+c];return w/255};
// tank top: sisa kain di lengan atas dibuang
function tanpaLengan(g){const ym=BAHU[g.name.slice(-1)]-.055,r=[],gr=[];g.m.groups.forEach(([k,s,c])=>{const st=r.length;for(let i=s;i<s+c;i+=3){const t=[g.idx[i],g.idx[i+1],g.idx[i+2]];if(!t.some(v=>g.pos[3*v+1]/Q<ym&&bobotLengan(g,v)>.42))r.push(...t)}gr.push([k,st,r.length-st])});g.idx=new Uint32Array(r);g.m.groups=gr;
 const pr=g.name.endsWith('m'),B=pr?.172:.160,lo=pr?1.22:1.18,hi=pr?1.46:1.34;for(let i=0;i<g.m.n;i++){const y=g.pos[3*i+1]/Q,x=g.pos[3*i]/Q,b=B-.20*Math.max(0,y-lo-.11);if(y>lo&&y<hi&&Math.abs(x)>b)g.pos[3*i]=Math.sign(x)*b*Q}}
// tepi bawah badan baju, tanpa lengan yang bisa menjuntai lebih rendah
const kelim=g=>g.kl??=(()=>{let y=9;for(let i=0;i<g.m.n;i++)if(bobotLengan(g,i)<=.5)y=Math.min(y,g.pos[3*i+1]/Q);return y})();

const wrc={},kerut=n=>wrc[n]??=new Promise(ok=>new T.TextureLoader().load(`w/${n}.webp`,t=>{t.flipY=false;t.anisotropy=4;t.colorSpace=T.NoColorSpace;ok(t)},undefined,()=>{delete wrc[n];ok(null)}));
const SABLON=new Set(['kaos','tanktop','polo','kaos-panjang','sweater','hoodie']);

export class Panggung{
 constructor(canvas,{diam=false}={}){
  const kecil=this.kecil=Math.min(innerWidth,innerHeight)<700;this.c=canvas;this.diam=diam;softShadow(kecil?10:18,kecil?6:9);
  const r=this.r=new T.WebGLRenderer({canvas,antialias:true,alpha:true,powerPreference:'high-performance'});
  r.toneMapping=T.NeutralToneMapping;r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap;r.setClearColor(0,0);
  this.ao=new AO(r,kecil);this.baker=new Baker(r);
  const s=this.s=new T.Scene();this.cam=new T.PerspectiveCamera(17,1,.1,60);
  const key=this.key=new T.DirectionalLight('#fffaf6',1.75),z=kecil?1536:2048;key.position.set(-2.5,4.3,4.3);key.target.position.set(0,.9,0);key.castShadow=true;key.shadow.mapSize.set(z,z);Object.assign(key.shadow.camera,{left:-1.5,right:1.5,top:1.45,bottom:-1.45,near:1,far:11});Object.assign(key.shadow,{bias:-.0004,normalBias:.007,radius:1.6});s.add(key,key.target);
  const rim=new T.DirectionalLight('#eef2ff',.9);rim.position.set(3.4,3,-3.2);s.add(rim);
  // bayangan jatuh yang lembut di bawah pakaian
  this.lantai=new T.Mesh(new T.PlaneGeometry(1,1),new T.ShaderMaterial({transparent:true,depthWrite:false,vertexShader:'varying vec2 v;void main(){v=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 v;void main(){float r=1.-smoothstep(0.,1.,length(v));gl_FragColor=vec4(.12,.10,.06,.30*r*r);}'}));this.lantai.rotation.x=-Math.PI/2;this.lantai.scale.set(1.05,.62,1);s.add(this.lantai);
  this.putar=new T.Group();s.add(this.putar);this.bag={};this.u={t:{value:0},tw:{value:0},leg:{value:new T.Vector4(0,0,1,0)}};
  this.yaw=this.ke=-.22;this.laju=0;this.zum=1;this.f={y:.8,h:1.8};this.cahaya();this.sentuh();
  new ResizeObserver(()=>{this.ukur();this.gambar()}).observe(canvas);this.ukur()}
 // pantulan ruang foto: kotak cahaya besar di kiri depan, panel isi kanan, dua panel tepi, langit-langit putih
 cahaya(){const s=new T.Scene(),P=(w,h,x,y,z,i,c='#fff')=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(i),side:T.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,1,0);s.add(m)};
  s.add(new T.Mesh(new T.SphereGeometry(9,24,16),new T.MeshBasicMaterial({side:T.BackSide,color:new T.Color(.44,.437,.43)})));const f=new T.Mesh(new T.CircleGeometry(7,32),new T.MeshBasicMaterial({color:new T.Color(.46,.455,.45)}));f.rotation.x=-Math.PI/2;f.position.y=-1.2;s.add(f);
  P(4,4,-3.6,3,4.2,4.4,'#fffaf5');P(4.4,4.8,4.6,1.8,3.4,1.55,'#f6f8ff');P(1.2,4.4,-4.8,1.9,-2.6,3.6);P(1.2,4.4,4.6,2.1,-2.8,3.8,'#f4f7ff');P(5,4,0,5.6,.8,2.2);
  const pm=new T.PMREMGenerator(this.r);this.s.environment=pm.fromScene(s,.03).texture;s.traverse(o=>{o.geometry?.dispose();o.material?.dispose()})}

 // ---- pakaian
 geo(g){const G=new T.BufferGeometry(),n=g.m.n,p=new Float32Array(n*3);for(let i=0;i<p.length;i++)p[i]=g.pos[i]/Q;G.setAttribute('position',new T.BufferAttribute(p,3));
  const N=new Int8Array(n*4);for(let i=0;i<n;i++)for(let c=0;c<3;c++)N[4*i+c]=g.nor[3*i+c];G.setAttribute('normal',new T.InterleavedBufferAttribute(new T.InterleavedBuffer(N,4),3,0,true));
  G.setAttribute('uv',new T.BufferAttribute(g.uv,2,true));const u=new Float32Array(n*2);for(let i=0;i<u.length;i++)u[i]=g.uv2[i]/65535;G.setAttribute('uv1',new T.BufferAttribute(u,2));
  G.setIndex(new T.BufferAttribute(g.idx,1));g.m.groups.forEach(([,s,c],i)=>G.addGroup(s,c,i));G.boundingSphere=new T.Sphere(new T.Vector3(0,.95,0),1.3);return G}
 kain(it,map,jenis,p,x){const f=FAB[jenis]||FAB.oxford,rep=(f[0]||12)*(f[3]||2.6),licin=jenis==='satin'||jenis==='nilon';
  const m=new T.MeshPhysicalMaterial({map,roughness:f[2],sheen:licin?.5:.42,sheenRoughness:licin?.3:.62,sheenColor:mix(it.color,'#ffffff',licin?.5:.35),side:T.DoubleSide,specularIntensity:licin?1:.55});
  m.normalMap=(weave(jenis)||weave('oxford')).clone();m.normalMap.channel=1;m.normalMap.repeat.setScalar(rep*65535/Q);m.normalScale.setScalar(licin?.02:f[1]*1.15);
  return cloth(m,p,this.u,{full:true,rep,det:x.det,wr:x.wr,ws:{satin:1,nilon:1.1,denim:.95,wol:.8,rajut:.8,fleece:.9,rib:.25,oxford:.62,katun:.66,linen:.7,twill:.8}[jenis]??.88})}
 tekstur(it,g,foto){
  if(foto?.front?.cut&&it.lm){const depan=Object.assign(foto.front,{tpl:g.m,lm:it.lm,look:it.look}),blk=foto.back?.cut&&it.lmBack?Object.assign(foto.back,{tpl:backTpl(g),lm:it.lmBack,look:it.look}):null,s=SABLON.has(it.cat);
   const b=this.baker.bake({front:depan,back:blk,mode:it.back||'polos',soft:!s,gloss:s?1:.45,plain:h=>paintBase({color:h,tpl:it.tpl,fab:it.fab},g.m,1024)},this.kecil?1536:2048);if(!b.an.pattern)it.color=b.an.hex;return b}
  const t=new T.CanvasTexture(paintBase(it,g.m,this.kecil?768:1024));t.colorSpace=T.SRGBColorSpace;t.flipY=false;t.anisotropy=8;return{map:t}}
 lepas(k){const b=this.bag[k];if(!b)return;this.putar.remove(b.mesh);b.geo.dispose();for(const t of[b.map,b.det])t&&(t.userData.rt||t).dispose();b.mats.forEach(m=>{m.normalMap?.dispose();m.dispose()});delete this.bag[k]}
 async pakai(k,i,g,foto){
  if(!i){this.lepas(k);return}const it={...i,tpl:tplOf(i),fab:i.fab||CAT[i.cat].fab},nama=`${it.tpl}_${g}`,[G,wr]=await Promise.all([model(nama),kerut(nama)]),{map,det}=this.tekstur(it,G,foto);
  const luar=CAT[i.cat].slot==='luaran',ay=luar?[1.15,.85,.35]:k==='atas'?[1.1,.85,.22]:['skirta','skirtp','skirtm'].includes(it.tpl)?[G.m.top-.10,G.m.hem,1]:[-1,-2,0];
  const p={bias:k==='atas'?.012:0,pop:{value:0},sway:ay},gelap=lum(it.color)<.08,keras=it.pat==='kotak'?it.c2:gelap?'#4a4a4e':mix(it.color,'#ffffff',.55);
  const mats=G.m.groups.map(([j])=>j===MAIN?this.kain(it,map,it.fab,p,{det,wr}):j===RIB?this.kain(it,map,'rib',p,{det,wr}):cloth(j===HARD?new T.MeshStandardMaterial({color:keras,roughness:luar?.3:.45,metalness:luar?.85:0}):new T.MeshStandardMaterial({map,color:'#b5b0aa',roughness:1,side:T.DoubleSide}),p,this.u));
  this.lepas(k);const geo=this.geo(G),mesh=new T.Mesh(geo,mats);mesh.castShadow=mesh.receiveShadow=true;mesh.frustumCulled=false;this.putar.add(mesh);this.bag[k]={mesh,geo,mats,map,det,G,p}}
 // pasang satu setelan. foto: {atas,bawah} berisi potongan foto bila ada
 async setelan({atas,bawah},g,foto={}){const k=this.giliran=(this.giliran||0)+1;await Promise.all([this.pakai('atas',atas,g,foto.atas),this.pakai('bawah',bawah,g,foto.bawah)]);if(k!==this.giliran)return false;this.rapat();return true}
 // pinggang bawahan dirapatkan supaya masuk di balik baju, lalu bayangan kontak dihitung ulang
 rapat(){const{atas:a,bawah:b}=this.bag;if(a&&b){const h=kelim(a.G),r=/^skirt|^wide/.test(b.G.name)?.14:.005,A=b.geo.attributes.position,{pos,sn}=b.G;for(let i=0;i<b.G.m.n;i++){const k=ss(h-r,h+.05,pos[3*i+1]/Q)*1.15;for(let c=0;c<3;c++)A.array[3*i+c]=(pos[3*i+c]+sn[3*i+c]*k)/Q}A.needsUpdate=true}
  const L=Object.values(this.bag);this.ao.run(L.map(q=>({g:q.geo,aob:q.p.aob,occ:true})));let y0=9,y1=-9;for(const q of L){const P=q.geo.attributes.position.array;for(let i=1;i<P.length;i+=3){y0=Math.min(y0,P[i]);y1=Math.max(y1,P[i])}}this.batas=[y0,y1];this.lantai.position.y=y0-.07;this.f={y:(y0+y1)/2-.01,h:(y1-y0)*1.13};this.gambar()}

 // ---- kamera dan gerak
 ukur(){const w=this.c.clientWidth||2,h=this.c.clientHeight||2;this.w=w;this.h=h;this.r.setPixelRatio(Math.min(devicePixelRatio||1,this.kecil?1.75:2));this.r.setSize(w,h,false)}
 sisi(i){this.tepi={l:0,r:0,t:0,b:0,...i};this.gambar()}
 bidik(){const{l,r,t,b}=this.tepi||{l:0,r:0,t:0,b:0},W=this.w,H=this.h,v=Math.tan(this.cam.fov*D2R/2)*2,tinggi=Math.max(this.f.h*H/Math.max(80,H-t-b),1.02*H/Math.max(80,W-l-r))/this.zum,d=tinggi/v;this.cam.aspect=W/H;this.cam.position.set(0,this.f.y+d*.05,d);this.cam.lookAt(0,this.f.y,0);this.cam.setViewOffset(W,H,-(l-r)/2,-(t-b)/2,W,H);this.cam.updateProjectionMatrix()}
 sentuh(){const c=this.c,P=new Map();let j=0;c.style.touchAction='none';
  c.addEventListener('pointerdown',e=>{P.set(e.pointerId,e);c.setPointerCapture(e.pointerId);this.pegang=true;this.laju=0;j=0;this.jalan()});
  c.addEventListener('pointermove',e=>{const o=P.get(e.pointerId);if(!o)return;P.set(e.pointerId,e);if(P.size===2){const[a,b]=[...P.values()],d=Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY);if(j)this.dekat(d/j);j=d;return}const dx=(e.clientX-o.clientX)*.0085;this.yaw+=dx;this.ke=this.yaw;this.laju=this.laju*.6+dx*24;this.bebas=true});
  const up=e=>{P.delete(e.pointerId);if(!P.size)this.pegang=false};c.addEventListener('pointerup',up);c.addEventListener('pointercancel',up);
  c.addEventListener('wheel',e=>{e.preventDefault();this.dekat(Math.exp(-e.deltaY*.0012))},{passive:false})}
 dekat(k){this.zum=Math.max(.8,Math.min(3,this.zum*k));this.jalan()}
 hadap(belakang){const p=2*Math.PI,a=belakang?Math.PI-.22:-.22;this.ke=a+Math.round((this.yaw-a)/p)*p;this.laju=0;this.bebas=true;this.jalan()}
 buka(){this.hidup=true;this.zum=1;this.bebas=false;this.yaw=this.diam?-.22:-1.5;this.ke=-.22;this.ukur();this.jalan()}
 tutup(){this.hidup=false;cancelAnimationFrame(this.raf);this.raf=0}
 jalan(){if(this.hidup&&!this.raf){this.jam=performance.now();this.raf=requestAnimationFrame(t=>this.putaran(t))}}
 putaran(t){this.raf=0;if(!this.hidup)return;if(document.hidden){setTimeout(()=>this.jalan(),400);return}const dt=Math.min(.05,(t-this.jam)/1000);this.jam=t;const y0=this.yaw;
  if(!this.pegang){if(Math.abs(this.laju)>.05){this.yaw+=this.laju*dt;this.laju*=Math.exp(-dt*2.4);this.ke=this.yaw}else{this.laju=0;if(!this.bebas&&!this.diam)this.ke=-.22+Math.sin(t/1000*.35)*.5;this.yaw+=(this.ke-this.yaw)*(1-Math.exp(-dt*3.4))}}
  const w=(this.yaw-y0)/Math.max(dt,.001),U=this.u;this.tv=(this.tv||0)+((-w*.10-U.tw.value)*60-(this.tv||0)*7)*dt;U.tw.value=this.diam?0:Math.max(-.5,Math.min(.5,U.tw.value+this.tv*dt));U.t.value=this.diam?2.2:t/1000;
  this.gambar();if(!this.diam||this.pegang||this.laju||Math.abs(this.ke-this.yaw)>.002)this.raf=requestAnimationFrame(t=>this.putaran(t))}
 gambar(){if(!this.w||this.memotret)return;this.putar.rotation.y=this.yaw;this.bidik();this.r.render(this.s,this.cam)}

 // ---- potret latar transparan untuk gambar di roda: banyak contoh cahaya dirata-rata.
 // Hasil {c, kotak:[x0,y0,x1,y1]} dengan satuan yang sama dengan model, jadi baju dan celana pas saat ditumpuk
 potret({ppu=560,n=64,pad=.02}={}){this.memotret=true;const r=this.r;let X0=9,X1=-9,Y0=9,Y1=-9;for(const q of Object.values(this.bag)){const P=q.geo.attributes.position.array;for(let i=0;i<P.length;i+=3){X0=Math.min(X0,P[i]);X1=Math.max(X1,P[i]);Y0=Math.min(Y0,P[i+1]);Y1=Math.max(Y1,P[i+1])}}
  X0-=pad;X1+=pad;Y0-=pad;Y1+=pad;const w=Math.round((X1-X0)*ppu),h=Math.round((Y1-Y0)*ppu),RT=()=>new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,depthBuffer:true}),A=RT(),B=RT(),d=14,cam=new T.PerspectiveCamera(1,1,d-3,d+3),cx=(X0+X1)/2,cy=(Y0+Y1)/2;
  const quad=(f,u)=>new T.ShaderMaterial({depthTest:false,depthWrite:false,transparent:true,uniforms:u,toneMapped:false,vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 v;uniform sampler2D t;uniform float k;'+f});
  const jumlah=quad('void main(){vec4 c=texture2D(t,v);gl_FragColor=vec4(min(c.rgb,vec3(12.)),c.a)*k;}',{t:{value:A.texture},k:{value:1/n}});Object.assign(jumlah,{blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor});
  const akhir=quad('void main(){vec4 c=texture2D(t,v);float a=c.a;gl_FragColor=vec4(a>1e-3?c.rgb/a:vec3(0.),1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\ngl_FragColor=k>.5?vec4(vec3(a),1.):gl_FragColor;}',{t:{value:B.texture},k:{value:0}});akhir.toneMapped=true;
  const qs=new T.Scene(),qm=new T.Mesh(new T.PlaneGeometry(2,2),jumlah),qc=new T.Camera();qm.frustumCulled=false;qs.add(qm);const lama={p:this.key.position.clone(),i:this.key.intensity,e:this.s.environmentIntensity,y:this.yaw};
  this.putar.rotation.y=0;this.u.tw.value=0;this.lantai.visible=false;const halton=(b,i)=>{let f=1,x=0;while(i){f/=b;x+=f*(i%b);i=i/b|0}return x};r.setRenderTarget(B);r.clear();
  for(let i=0;i<n;i++){const a=halton(2,i+1),b=halton(3,i+1);if(i%2){const t=a*6.2832,q=Math.sqrt(b)*.95;this.key.position.set(-3.1+q*Math.cos(t)*.8,4.1+q*Math.sin(t)*.8,3.9+q*Math.cos(t)*.6);this.key.intensity=lama.i*2}else{const y=.12+.88*a,t=b*6.2832,m=Math.sqrt(1-y*y);this.key.position.set(Math.cos(t)*m*6,.9+y*6,Math.sin(t)*m*6);this.key.intensity=2.15}
   this.s.environmentIntensity=.84;const hh=(Y1-Y0)/2*(d-3)/d,ww=(X1-X0)/2*(d-3)/d,jx=(halton(5,i+1)-.5)*2*ww/w,jy=(halton(7,i+1)-.5)*2*hh/h;cam.position.set(cx,cy,d);cam.rotation.set(0,0,0);cam.projectionMatrix.makePerspective(-ww+jx,ww+jx,hh+jy,-hh+jy,d-3,d+3);cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
   r.setRenderTarget(A);r.clear();r.render(this.s,cam);const ac=r.autoClear;r.autoClear=false;r.setRenderTarget(B);r.render(qs,qc);r.autoClear=ac}
  r.setRenderTarget(null);const pr=r.getPixelRatio();r.setPixelRatio(1);r.setSize(w,h,false);qm.material=akhir;const ambil=k=>{akhir.uniforms.k.value=k;r.render(qs,qc);const c=cv(w,h),q=c.getContext('2d',{willReadFrequently:true});q.drawImage(this.c,0,0);return[c,q,q.getImageData(0,0,w,h)]};const[c,q,D]=ambil(0),[,,M]=ambil(1);for(let i=3;i<D.data.length;i+=4)D.data[i]=M.data[i-3];q.putImageData(D,0,0);
  A.dispose();B.dispose();this.key.position.copy(lama.p);this.key.intensity=lama.i;this.s.environmentIntensity=lama.e;this.lantai.visible=true;r.setPixelRatio(pr);this.memotret=false;this.ukur();this.gambar();return{c,kotak:[X0,Y0,X1,Y1].map(v=>+v.toFixed(4))}}
}
