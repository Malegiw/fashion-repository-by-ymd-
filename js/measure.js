// Pita ukur: lingkar dada, pinggang, pinggul, lebar bahu, dan panjang kaki dibaca langsung dari badan 3D,
// lalu bentuk badan dicari supaya angkanya sama dengan ukuran asli (cm)
import {solve} from './shape.js';
const Q=16000,KS=['berat','kurus','otot','bahu','dada','perut','pinggul','kaki'];
export const CM=['bahu','dada','perut','pinggul','kaki'];
// perkiraan ukuran dari tinggi dan berat. Titik tengahnya badan dasar: rata-rata mahasiswa Indonesia (170 cm/64 kg dan 157 cm/51 kg).
// Rata-rata Indonesia di AV; dada dan pinggul naik seperti akar berat per tinggi, pinggang lebih cepat (pola survei ANSUR II)
const AV={m:{r:37.65,dada:[93,.5],perut:[79.5,.69],pinggul:[91,.5],bahu:[.2574,.0009],kaki:.4795},f:{r:32.48,dada:[81,.5],perut:[71,.66],pinggul:[90.5,.5],bahu:[.2360,.0008],kaki:.472}},OF={bahu:2.5,dada:6,perut:8,pinggul:6,kaki:4};
export function auto(g,p){const a=AV[g],h=p.h/100,x=p.kg/h/a.r,o={};for(const k of['dada','perut','pinggul'])o[k]=a[k][0]*x**a[k][1];o.bahu=p.h*(a.bahu[0]+a.bahu[1]*(p.kg/h-a.r)*.5);o.kaki=p.h*a.kaki;for(const k of CM)o[k]=Math.round((o[k]+(p[k]||0)*OF[k])*2)/2;return o}
export const cmOf=(g,p)=>({...auto(g,p),...p.cm});
const hull=P=>{P.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const c=(o,a,b)=>(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]),h=[];for(const s of[P,[...P].reverse()]){const k=h.length;for(const p of s){while(h.length>k+1&&c(h[h.length-2],h[h.length-1],p)<=0)h.pop();h.push(p)}h.pop()}let L=0;for(let i=0;i<h.length;i++){const a=h[i],b=h[(i+1)%h.length];L+=Math.hypot(a[0]-b[0],a[1]-b[1])}return L};
export function tape(b0,S){ // b0: model badan asli (sebelum dibentuk)
 const m=b0.m,B=m.bones,J=m.joints,pos=b0.pos0||b0.pos,arm=new Set(['armL','armR','foreL','foreR','handL','handR','head'].map(k=>B.indexOf(k))),[X,Y,Z]=S.n,h=1/S.h,[x0,y0,z0]=S.lo,cl=(v,n)=>v<0?0:v>n-1.001?n-1.001:v;
 const fa=(k,x,y,z,o)=>{const F=S.F[k],d=F.d,L=X*Y*Z,sg=x<0?-1:1,a=cl((x*sg-x0)*h,X),b=cl((y-y0)*h,Y),c=cl((z-z0)*h,Z),i=a|0,j=b|0,l=c|0,u=a-i,v=b-j,w=c-l;for(let e=0;e<3;e++){let s=0;for(let q=0;q<8;q++)s+=d[e*L+((i+(q>>2))*Y+j+(q>>1&1))*Z+l+(q&1)]*(q>>2?u:1-u)*(q>>1&1?v:1-v)*(q&1?w:1-w);o[e]=s*F.k*(e?1:sg)}return o};
 // titik badan tanpa lengan dan kepala
 const id=new Int32Array(m.n).fill(-1),V=[];for(let i=0;i<m.n;i++){let w=0;for(let c=0;c<4;c++)if(arm.has(b0.si[4*i+c]))w+=b0.sw[4*i+c];if(w<64&&pos[3*i+1]/Q>J.shinL[1]){id[i]=V.length;V.push(i)}}
 const n=V.length,P0=new Float32Array(n*3),D=KS.map(()=>new Float32Array(n*3)),o=[0,0,0];V.forEach((i,q)=>{for(let c=0;c<3;c++)P0[3*q+c]=pos[3*i+c]/Q;KS.forEach((k,f)=>{fa(k,P0[3*q],P0[3*q+1],P0[3*q+2],o);D[f].set(o,3*q)})});
 const T=[],[,s0,c0]=m.groups[0];for(const[,s,c]of m.groups.slice(0,2))for(let f=s;f<s+c;f+=3){const a=id[b0.idx[f]],b=id[b0.idx[f+1]],c=id[b0.idx[f+2]];if(a>=0&&b>=0&&c>=0)T.push(a,b,c)}
 const pt=(x,y,z)=>{const p=[x,y,z],d=KS.map(k=>fa(k,x,y,z,[0,0,0]));return k=>p.map((v,c)=>v+KS.reduce((s,n,f)=>s+k[n]*d[f][c],0))},sh=pt(J.armL[0],J.armL[1],J.armL[2]),leg=pt(J.legL[0],J.legL[1],J.legL[2]),top=pt(.02,S.top-.02,0);
 // selangkangan: titik terendah di garis tengah
 let cy=9;for(let t=0;t<T.length;t+=3)for(let e=0;e<3;e++){const a=T[t+e]*3,b=T[t+(e+1)%3]*3,p=P0[a],r=P0[b];if(p*r<=0&&p!==r){const y=P0[a+1]+(P0[b+1]-P0[a+1])*p/(p-r);if(y>J.shinL[1]+.1&&y<cy)cy=y}}const cr=pt(0,cy,0);
 const P=new Float32Array(n*3);
 const read=k=>{P.set(P0);KS.forEach((q,f)=>{const a=k[q],d=D[f];if(a)for(let i=0;i<P.length;i++)P[i]+=a*d[i]});const s=sh(k),l=leg(k),ring=y=>{const R=[];for(let t=0;t<T.length;t+=3)for(let e=0;e<3;e++){const a=T[t+e]*3,b=T[t+(e+1)%3]*3,p=P[a+1]-y,r=P[b+1]-y;if(p*r<0){const u=p/(p-r);R.push([P[a]+(P[b]-P[a])*u,P[a+2]+(P[b+2]-P[a+2])*u])}}return R.length>4?hull(R):0},span=s[1]-l[1];
  const mx=(a,b,n)=>{let v=0;for(let i=0;i<=n;i++)v=Math.max(v,ring(a+(b-a)*i/n));return v};
  return{bahu:s[0]*2+(b0.name==='body_f'?.084:.108),dada:mx(s[1]-.17*span/.5,s[1]-.26*span/.5,4),perut:ring(l[1]+span*.37),pinggul:mx(l[1]-.09,l[1]+.05,5),kaki:cr(k)[1],top:top(k)[1]+.02}};
 return{read,g:m.name||'',cm(q){const r=read(q.k);return Object.fromEntries(CM.map(k=>[k,r[k]*q.s*100]))},
  // cari bobot supaya ukuran yang diisi tercapai
  fit(p,want){const ks=CM.filter(k=>want[k]>0),q=solve(S,p,this);for(let it=0;it<7;it++){const r=read(q.k),e=ks.map(k=>want[k]/100/q.s-r[k]);if(Math.max(...e.map(Math.abs))<.0012)break;const M=ks.map(()=>[]);ks.forEach((k,c)=>{const t={...q.k,[k]:q.k[k]+.15},z=read(t);ks.forEach((u,i)=>{M[i][c]=(z[u]-r[u])/.15+(i===c?1e-4:0)})});const d=lin(M,e);ks.forEach((k,c)=>{q.k[k]=Math.max(-2.4,Math.min(2.6,q.k[k]+Math.max(-.9,Math.min(.9,d[c]))))});Object.assign(q,solve(S,p,this,q.k))}return q}}}
function lin(M,b){const n=b.length;M=M.map((r,i)=>[...r,b[i]]);for(let i=0;i<n;i++){let p=i;for(let j=i+1;j<n;j++)if(Math.abs(M[j][i])>Math.abs(M[p][i]))p=j;[M[i],M[p]]=[M[p],M[i]];const d=M[i][i]||1e-9;for(let j=0;j<n;j++)if(j!==i){const f=M[j][i]/d;for(let k=i;k<=n;k++)M[j][k]-=f*M[i][k]}}return M.map((r,i)=>r[n]/(r[i]||1e-9))}
