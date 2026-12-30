// Tekstur: tenunan (normal map), pola, detail jahitan, dan lengkung foto ke pola baju
import * as T from 'three';
const cv=(w,h=w)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
export {cv};
// Safari belum punya filter pada canvas 2D: kabur dibuat dengan mengecilkan lalu membesarkan bertahap
const hasF=(()=>{try{return'filter'in CanvasRenderingContext2D.prototype&&!/nofilter/.test(location.search)}catch{return false}})();
export function blurCv(src,b){const w=src.width,h=src.height;if(hasF){const c=cv(w,h),q=c.getContext('2d');q.filter=`blur(${b}px)`;q.drawImage(src,0,0);return c}
 const f=Math.max(1,Math.round(Math.log2(Math.max(1.4,b*1.15)))),S=[src];for(let i=1;i<=f;i++){const p=S[i-1],c=cv(Math.max(1,Math.ceil(p.width/2)),Math.max(1,Math.ceil(p.height/2))),q=c.getContext('2d');q.imageSmoothingQuality='high';q.drawImage(p,0,0,p.width/2,p.height/2);S.push(c)}let u=S[f];for(let i=f-1;i>=0;i--){const c=i?cv(S[i].width,S[i].height):cv(w,h),q=c.getContext('2d');q.imageSmoothingEnabled=true;q.imageSmoothingQuality='high';q.drawImage(u,0,0,u.width*2,u.height*2);u=c}return u}
// ---- tenunan
const H={
 jersey:(x,y)=>{const u=x*24,v=y*24;return .5+.5*Math.abs(Math.sin(Math.PI*(u+.35*Math.abs(((v%1)+1)%1-.5))))},
 rajut:(x,y)=>{const u=(x*9)%1,v=(y*11+ (Math.abs(u-.5))*1.0)%1;return Math.pow(Math.sin(Math.PI*u),.6)*(.45+.55*Math.sin(Math.PI*v))},
 pique:(x,y)=>.5+.5*Math.sin(x*2*Math.PI*16)*Math.sin(y*2*Math.PI*16),
 oxford:(x,y)=>.5+.25*Math.sin(x*2*Math.PI*26)*(Math.floor(y*52)%2?1:-1)+.25*Math.sin(y*2*Math.PI*26),
 twill:(x,y)=>.5+.5*Math.sin((x*18+y*18)*2*Math.PI),
 denim:(x,y,r)=>.5+.42*Math.sin((x*20+y*20)*2*Math.PI)+.16*(r-.5),
 linen:(x,y,r)=>.5+.3*Math.sin(x*2*Math.PI*20)+.3*Math.sin(y*2*Math.PI*18)+.35*(r-.5),
 fleece:(x,y,r)=>r,wol:(x,y,r)=>.5+.3*Math.sin((x*22-y*22)*2*Math.PI)+.3*(r-.5),
 kulit:null,rib:(x)=>Math.pow(.5+.5*Math.sin(x*2*Math.PI*10),.6),
};
// [ulang per meter, kekuatan, kekasaran, pengali kerapatan]
export const FAB={jersey:[9,.18,.90,4.6],rajut:[11,.7,.95,1.5],pique:[14,.34,.88,2.2],oxford:[16,.26,.80,2],katun:[16,.2,.82,2.2],twill:[14,.3,.84,2.6],denim:[12,.5,.86,3.2],linen:[10,.34,.9,3],fleece:[8,.4,1,2],wol:[14,.32,.95,2],satin:[0,0,.40],nilon:[0,0,.46],kulit:[8,.22,.42,2],logam:[0,0,.28],rib:[24,.5,.92,1.15]};
const nc={};
export function weave(name){
 name=name==='katun'?'oxford':name;if(!H.hasOwnProperty(name))return null;if(nc[name])return nc[name];
 const n=128,h=new Float32Array(n*n);let s=7;const rnd=()=>(s=(s*16807)%2147483647)/2147483647;
 if(name==='kulit'){const P=[...Array(70)].map(()=>[rnd(),rnd()]);for(let y=0;y<n;y++)for(let x=0;x<n;x++){let a=9,b=9;for(const p of P){let dx=Math.abs(x/n-p[0]),dy=Math.abs(y/n-p[1]);dx=Math.min(dx,1-dx);dy=Math.min(dy,1-dy);const d=dx*dx+dy*dy;if(d<a){b=a;a=d}else if(d<b)b=d}h[y*n+x]=Math.min(1,(Math.sqrt(b)-Math.sqrt(a))*22)}}
 else for(let y=0;y<n;y++)for(let x=0;x<n;x++)h[y*n+x]=H[name](x/n,y/n,rnd());
 if(name==='fleece'){for(let k=0;k<2;k++){const g=h.slice();for(let y=0;y<n;y++)for(let x=0;x<n;x++){let t=0;for(let j=-1;j<2;j++)for(let i=-1;i<2;i++)t+=g[((y+j+n)%n)*n+(x+i+n)%n];h[y*n+x]=t/9}}}
 const c=cv(n),q=c.getContext('2d'),d=q.createImageData(n,n);
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){const dx=h[y*n+(x+1)%n]-h[y*n+(x+n-1)%n],dy=h[((y+1)%n)*n+x]-h[((y+n-1)%n)*n+x],l=Math.hypot(dx,dy,.7),i=4*(y*n+x);d.data[i]=128-127*dx/l;d.data[i+1]=128-127*dy/l;d.data[i+2]=127+127*.7/l;d.data[i+3]=255}
 q.putImageData(d,0,0);const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.channel=1;t.anisotropy=4;return nc[name]=t;
}
// ---- warna
export const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
export const toHex=a=>'#'+a.map(v=>Math.max(0,Math.min(255,Math.round(v))).toString(16).padStart(2,'0')).join('');
export const lum=h=>{const[a,b,c]=hex(h).map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*a+.7152*b+.0722*c};
export const mix=(a,b,t)=>{a=hex(a);b=hex(b);return toHex(a.map((v,i)=>v+(b[i]-v)*t))};
export function hsl(h){let[r,g,b]=hex(h).map(v=>v/255);const M=Math.max(r,g,b),m=Math.min(r,g,b),l=(M+m)/2,d=M-m;if(!d)return[0,0,l];const s=d/(1-Math.abs(2*l-1));let k=M===r?((g-b)/d)%6:M===g?(b-r)/d+2:(r-g)/d+4;return[(k*60+360)%360,s,l]}
// ---- pola bawaan digambar pada pola datar baju
const top=t=>t.lm&&t.lm.slTL,legs=t=>t.lm&&t.lm.crotch,L=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];
function motif(q,it,ppm,rng){ // mengisi area lokal 2 m x 2 m
 const a=it.color,b=it.c2,p=it.pat;q.fillStyle=a;q.fillRect(-2*ppm,-2*ppm,4*ppm,4*ppm);if(!p)return;const R=2*ppm;
 if(p==='stripe'){q.fillStyle=b;for(let y=-R;y<R;y+=.030*ppm)q.fillRect(-R,y,2*R,.010*ppm)}
 if(p==='kotak'){const s=.0168*ppm;q.fillStyle=b;for(let i=-R;i<R;i+=s){q.globalAlpha=.80;q.fillRect(i,-R,s*.13,2*R);q.fillRect(-R,i,2*R,s*.13);q.globalAlpha=.42;q.fillRect(i+s*.24,-R,s*.07,2*R);q.fillRect(-R,i+s*.24,2*R,s*.07)}q.globalAlpha=1}
 if(p==='plaid'){const s=.085*ppm;for(let i=-R;i<R;i+=s){q.fillStyle=b;q.globalAlpha=.62;q.fillRect(i,-R,s*.34,2*R);q.fillRect(-R,i,2*R,s*.34);q.globalAlpha=.55;q.fillStyle='#e9d9c0';q.fillRect(i+s*.62,-R,s*.035,2*R);q.fillRect(-R,i+s*.62,2*R,s*.035)}q.globalAlpha=1}
 if(p==='kawung'){const s=.052*ppm;for(let j=-R,k=0;j<R;j+=s/2,k++)for(let i=-R+(k%2?s/2:0);i<R;i+=s){q.save();q.translate(i,j);q.fillStyle=b;for(let r=0;r<4;r++){q.rotate(Math.PI/2);q.beginPath();q.ellipse(s*.19,s*.19*0+0,s*.17,s*.095,0,0,7);q.save();q.rotate(Math.PI/4);q.beginPath();q.ellipse(s*.2,0,s*.155,s*.09,0,0,7);q.fill();q.fillStyle=a;q.beginPath();q.arc(s*.17,0,s*.02,0,7);q.arc(s*.24,0,s*.02,0,7);q.fill();q.fillStyle=b;q.restore()}q.beginPath();q.arc(0,0,s*.03,0,7);q.fill();q.restore()}}
 if(p==='leaf'){const n=520;for(let i=0;i<n;i++){q.save();q.translate((rng()-.5)*2.2*ppm,(rng()-.5)*2.2*ppm);q.rotate(rng()*6.3);const s=(.035+.05*rng())*ppm;q.strokeStyle=q.fillStyle=i%3?b:'#e8855f';q.globalAlpha=i%3?.92:.95;for(let k=0;k<9;k++){const t=k/8;for(const g of[-1,1]){q.beginPath();q.moveTo(t*s*2,0);q.quadraticCurveTo(t*s*2+s*.5,g*s*.32*(1-t*.6),t*s*2+s*.62,g*s*.95*(1.05-t*.75));q.quadraticCurveTo(t*s*2+s*.28,g*s*.42*(1-t*.6),t*s*2,0);q.fill()}}q.restore()}q.globalAlpha=1}
 if(p==='floral'){for(let i=0;i<820;i++){q.save();q.translate((rng()-.5)*2.2*ppm,(rng()-.5)*2.2*ppm);q.rotate(rng()*6.3);const s=(.008+.012*rng())*ppm;q.fillStyle='#5f7f58';q.beginPath();q.ellipse(s*1.5,s*.4,s*.95,s*.3,.5,0,7);q.fill();q.fillStyle=i%4?b:'#e6a23c';for(let k=0;k<5;k++){q.rotate(1.2566);q.beginPath();q.ellipse(s*.62,0,s*.62,s*.42,0,0,7);q.fill()}q.fillStyle='#f7dc8a';q.beginPath();q.arc(0,0,s*.3,0,7);q.fill();q.restore()}}
}
function sleevePoly(lm,S,n){const s=S==='L',a=lm['arm'+S],t=lm['slT'+S],b=lm['slB'+S],k=lm['neck'+S];let u=(a[0]-k[0])/(t[0]-k[0]);u=Math.max(.05,Math.min(.8,u));const h=L(k,t,u);h[1]-=.01;const ex=(p,q,e)=>L(q,p,1+e);return{p:[a,h,ex(t,h,.2),ex(b,a,.2)].map(p=>p.map(v=>v*n)),h,ang:Math.atan2((t[1]+b[1])/2-(a[1]+h[1])/2,(t[0]+b[0])/2-(a[0]+h[0])/2)}}
const poly=(q,P)=>{q.beginPath();P.forEach((p,i)=>i?q.lineTo(...p):q.moveTo(...p));q.closePath()};
function seams(q,n,meta,it,back){ // garis jahitan halus
 const lm=meta.lm,ppm=n/meta.mpu,dk=lum(it.color)<.06,ln=(a=.22)=>{q.strokeStyle=dk?`rgba(255,255,255,${a*.55})`:`rgba(0,0,0,${a})`;q.lineWidth=Math.max(1,.0016*ppm)},st=(c)=>{q.strokeStyle=c;q.lineWidth=Math.max(1,.0013*ppm);q.setLineDash([.0042*ppm,.0026*ppm])},P=p=>[p[0]*n,p[1]*n],dn=(it.fab||'')==='denim',sc=dn?(dk?'rgba(190,150,90,.75)':'rgba(222,150,72,.95)'):dk?'rgba(255,255,255,.16)':'rgba(0,0,0,.20)';
 q.save();
 if(top({lm})&&it.tpl!=='tank')for(const S of'LR'){const s=sleevePoly(lm,S,1),a=P(lm['arm'+S]),h=P(s.h),c=S==='L'?1:-1;ln();q.beginPath();q.moveTo(...a);q.quadraticCurveTo((a[0]+h[0])/2-c*.018*ppm,(a[1]+h[1])/2,h[0],h[1]);q.stroke();const t=P(lm['slT'+S]),b=P(lm['slB'+S]);st(sc);q.beginPath();const k=.014*ppm,dx=(a[0]-b[0]),dy=(a[1]-b[1]),l=Math.hypot(dx,dy);q.moveTo(t[0]+dx/l*k,t[1]+dy/l*k);q.lineTo(b[0]+dx/l*k,b[1]+dy/l*k);q.stroke();q.setLineDash([])}
 if(lm.hemL&&!lm.slTL||lm.slTL){const a=P(lm.hemR),b=P(lm.hemL);if(!['sweater','hoodie','jacket'].includes(it.tpl)){st(sc);const k=.015*ppm;q.beginPath();q.moveTo(a[0]-20,a[1]-k);q.lineTo(b[0]+20,b[1]-k);q.stroke();q.setLineDash([])}}
 if(legs({lm})){const wL=P(lm.waistL),wR=P(lm.waistR),cr=P(lm.crotch),cx=cr[0];
  ln(.3);q.beginPath();q.moveTo(cx,Math.min(wL[1],wR[1]));q.lineTo(...cr);q.stroke();
  for(const[w,g]of[[wL,1],[wR,-1]]){if(!back){st(sc);for(const o of[0,.006]){q.beginPath();q.moveTo(cx+(w[0]-cx)*.52,w[1]+.040*ppm);q.quadraticCurveTo(cx+(w[0]-cx)*.60+0,w[1]+(.105+o)*ppm,w[0]+g*.03*ppm,w[1]+(.115+o)*ppm);q.stroke()}q.setLineDash([])}
   else if(it.tpl!=='jogger'){const x=cx+(w[0]-cx)*.50,y=w[1]+.085*ppm,a=.066*ppm,b=.078*ppm;ln(.35);poly(q,[[x-a,y],[x+a,y],[x+a*.94,y+b*1.25],[x,y+b*1.7],[x-a*.94,y+b*1.25]]);q.stroke();st(sc);poly(q,[[x-a*.92,y+.006*ppm],[x+a*.92,y+.006*ppm],[x+a*.86,y+b*1.2],[x,y+b*1.62],[x-a*.86,y+b*1.2]]);q.stroke();q.setLineDash([])}}
  if(!back){st(sc);q.beginPath();q.moveTo(cx+.030*ppm,wL[1]+.036*ppm);q.lineTo(cx+.030*ppm,cr[1]-.09*ppm);q.quadraticCurveTo(cx+.028*ppm,cr[1]-.055*ppm,cx,cr[1]-.045*ppm);q.stroke();q.setLineDash([])}
  if(dn)for(const S of'LR'){const a=P(lm['hemO'+S]),b=P(lm['hemI'+S]),mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2;const kx=cx+(mx-cx)*.62,ky=cr[1]+(my-cr[1])*.12;for(const[x,y,rx,ry,al]of[[kx,ky,.05,.17,.30],[mx,cr[1]+(my-cr[1])*.52,.045,.10,.18]]){const g=q.createRadialGradient(0,0,0,0,0,1);g.addColorStop(0,`rgba(225,235,248,${dk?al*.35:al})`);g.addColorStop(1,'rgba(225,235,248,0)');q.save();q.translate(x,y);q.scale(rx*ppm,ry*ppm);q.fillStyle=g;q.fillRect(-1,-1,2,2);q.restore()}}
 }
 q.restore();
}
export function paintBase(it,meta,n=1024){
 const c=cv(n*2,n),q=c.getContext('2d'),ppm=n/meta.mpu;
 for(let k=0;k<2;k++){let s=11;const rng=()=>(s=(s*16807)%2147483647)/2147483647;q.save();q.beginPath();q.rect(k*n,0,n,n);q.clip();q.translate(k*n,0);
  q.save();q.translate(n/2,n/2);motif(q,it,ppm,rng);q.restore();
  if(it.pat&&top(meta))for(const S of'LR'){const P=sleevePoly(meta.lm,S,n);q.save();poly(q,P.p);q.clip();q.translate(P.p[0][0],P.p[0][1]);q.rotate(P.ang-(S==='L'?0:Math.PI)+(it.pat==='stripe'||it.pat==='plaid'||it.pat==='kotak'?Math.PI/2*(S==='L'?-1:1):0)*1);motif(q,it,ppm,rng);q.restore()}
  if((it.fab||'')==='denim'||it.fab==='linen'){const li=it.fab==='linen';q.globalAlpha=li?.05:.06;for(let i=0;i<n*(li?16:22);i++){q.fillStyle=rng()>.5?'#fff':'#000';const l=2+rng()*(li?14:7);li&&i%2?q.fillRect(rng()*n,rng()*n,l,1):q.fillRect(rng()*n,rng()*n,1,l)}q.globalAlpha=1}
  if(!it.noseam)seams(q,n,meta,it,k===1);q.restore()}
 return c;
}
// ---- foto → pola
export function tps(src,dst){ // peta src(template) -> dst(foto)
 const n=src.length,N=n+3,A=[...Array(N)].map(()=>new Float64Array(N+2)),U=r=>r<1e-12?0:r*Math.log(r);
 for(let i=0;i<n;i++){for(let j=0;j<n;j++){const dx=src[i][0]-src[j][0],dy=src[i][1]-src[j][1];A[i][j]=U(dx*dx+dy*dy)+(i===j?1e-4:0)}A[i][n]=1;A[i][n+1]=src[i][0];A[i][n+2]=src[i][1];A[n][i]=1;A[n+1][i]=src[i][0];A[n+2][i]=src[i][1];A[i][N]=dst[i][0];A[i][N+1]=dst[i][1]}
 for(let i=0;i<N;i++){let p=i;for(let r=i+1;r<N;r++)if(Math.abs(A[r][i])>Math.abs(A[p][i]))p=r;[A[i],A[p]]=[A[p],A[i]];const d=A[i][i]||1e-9;for(let r=0;r<N;r++)if(r!==i){const f=A[r][i]/d;if(f)for(let c=i;c<N+2;c++)A[r][c]-=f*A[i][c]}}
 const w=A.map((r,i)=>[r[N]/(r[i]||1e-9),r[N+1]/(r[i]||1e-9)]);
 return(x,y)=>{let a=w[n][0]+w[n+1][0]*x+w[n+2][0]*y,b=w[n][1]+w[n+1][1]*x+w[n+2][1]*y;for(let i=0;i<n;i++){const dx=x-src[i][0],dy=y-src[i][1],u=U(dx*dx+dy*dy);a+=w[i][0]*u;b+=w[i][1]*u}return[a,b]};
}
export function fillOut(img){ // perluas warna tepi ke area transparan
 const w=img.width,h=img.height,c=cv(w,h),q=c.getContext('2d',{willReadFrequently:true});q.drawImage(img,0,0);q.globalCompositeOperation='destination-over';let s=img,sw=w,sh=h;
 for(let k=0;k<9&&sw>2&&sh>2;k++){const nw=Math.max(1,sw>>1),nh=Math.max(1,sh>>1),t=cv(nw,nh);t.getContext('2d').drawImage(s,0,0,nw,nh);s=t;sw=nw;sh=nh;q.drawImage(t,0,0,w,h);q.drawImage(t,0,0,w,h)}
 return c;
}
