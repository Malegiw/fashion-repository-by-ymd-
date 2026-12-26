// Kepala dari foto manusia: bentuk (geseran titik), kulit, detail, kilap, mata
import * as T from 'three';
export const HEADS={m:['m1','m2','m3'],f:['f1','f2','f3']};
const tl=new T.TextureLoader(),tx=(u,srgb)=>new Promise((ok,no)=>tl.load(u,t=>{t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.anisotropy=8;t.generateMipmaps=true;ok(t)},undefined,()=>no(Error('Wajah tidak termuat'))));
const c={};export function loadHead(id){return c[id]??=(async()=>{const r=await fetch(`h/${id}.json`);if(!r.ok)throw Error('Wajah tidak termuat');const j=await r.json();const[map,det,spec,eye]=await Promise.all([tx(`h/${id}.webp`,1),tx(`h/${id}_d.webp`),tx(`h/${id}_s.webp`),tx(`h/${id}_e.webp`,1)]);
 return{id,g:j.g,tone:j.tone,hair:j.hair,eyes:j.eye,d:i16(j.d),map,det,spec,eye}})().catch(e=>{delete c[id];throw e})}
const i16=s=>{const b=Uint8Array.from(atob(s),c=>c.charCodeAt(0)),q=new Int16Array(b.buffer),n=q.length/3,o=new Float32Array(q.length);for(let i=0;i<n;i++)for(let k=0;k<3;k++)o[3*i+k]=q[k*n+i]/32000;return o};
export const patchIds=m=>m.hu_??=(()=>{const b=Uint8Array.from(atob(m.hu),c=>c.charCodeAt(0)),q=new Int16Array(b.buffer),o=new Uint32Array(q.length);let a=0;for(let i=0;i<q.length;i++)o[i]=a+=q[i];return o})();
// medan geseran: rata-rata tertimbang titik kepala terdekat
export function field(P0,ids,d,sig){const H=sig*2,G=new Map(),ky=(x,y,z)=>x*73856093^y*19349663^z*83492791,q=v=>Math.floor(v/H);for(let k=0;k<ids.length;k++){const i=ids[k]*3,a=ky(q(P0[i]),q(P0[i+1]),q(P0[i+2]));let l=G.get(a);l?l.push(k):G.set(a,[k])}
 return(x,y,z,o)=>{let w=1e-9,a=0,b=0,c=0;const X=q(x),Y=q(y),Z=q(z);for(let i=-1;i<2;i++)for(let j=-1;j<2;j++)for(let l=-1;l<2;l++){const L=G.get(ky(X+i,Y+j,Z+l));if(L)for(const k of L){const t=ids[k]*3,u=P0[t]-x,v=P0[t+1]-y,s=P0[t+2]-z,g=Math.exp(-(u*u+v*v+s*s)/(sig*sig))+1e-7;w+=g;a+=g*d[3*k];b+=g*d[3*k+1];c+=g*d[3*k+2]}}const f=w>1e-8?1/w:0;o[0]=a*f;o[1]=b*f;o[2]=c*f;return o}}

// rambut asli hasil foto: cangkang, kartu helai, bulu mata
const un=(b,n,k,T_)=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0)),q=new(T_||Int16Array)(u.buffer),c=q.length/n,o=T_?new Uint32Array(q.length):new Float32Array(q.length);for(let i=0;i<n;i++)for(let j=0;j<c;j++)o[i*c+j]=q[j*n+i]/(T_?1:k);return o},pk=p=>p&&{n:p.n,f:p.f,pos:un(p.pos,p.n,16000),nor:un(p.nor,p.n,32000),uv:un(p.uv,p.n,30000),rg:p.rg&&un(p.rg,p.n,30000),idx:un(p.idx,p.f,1,Uint16Array)};
const hc={};export function loadHair(id){return hc[id]??=(async()=>{const r=await fetch(`h/${id}_h.json`);if(!r.ok)throw Error('Rambut tidak termuat');const j=await r.json(),[map,nrm,cm,lm]=await Promise.all([tx(`h/${id}_h.webp`,1),tx(`h/${id}_hn.webp`),j.cards&&tx(`h/${id}_hc.webp`,1),j.lash&&tx(`h/${id}_l.webp`,1)]);return{id,color:j.color,shell:pk(j.shell),cards:pk(j.cards),lash:pk(j.lash),map,nrm,cm,lm}})().catch(e=>{delete hc[id];throw e})}
